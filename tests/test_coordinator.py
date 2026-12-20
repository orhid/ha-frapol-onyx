from unittest.mock import AsyncMock

import pytest
from homeassistant.helpers.update_coordinator import UpdateFailed
from pymodbus.exceptions import ModbusException

from custom_components.frapol_onyx.coordinator import FrapolCoordinator
from custom_components.frapol_onyx.definitions import (
    BINARY_SENSORS,
    CONTROL_REGISTERS,
    POWER_REGISTER,
    READ_REGISTERS,
    SENSORS,
)


class MockHub:
    """Mock Frapol Modbus communication."""

    def __init__(self, values):
        self.values = values
        self.reads = []

    async def async_read_register(self, address):
        """Return a mocked register value."""
        self.reads.append(address)

        if address not in self.values:
            raise ModbusException(f"Register {address} unavailable")

        return self.values[address]


def make_register_values(overrides=None):
    """Create values for every defined sensor and the power register."""
    values = {sensor.address: 0 for sensor in SENSORS}
    values.update({sensor.address: 0 for sensor in BINARY_SENSORS})
    values[POWER_REGISTER] = 1

    if overrides:
        values.update(overrides)

    return values


def make_coordinator(hass, hub):
    """Create a coordinator for tests."""
    return FrapolCoordinator(
        hass,
        hub,
        30,
        device_id="test-frapol-onyx",
    )


@pytest.mark.asyncio
async def test_temperature_decoding(hass):
    """Test signed and scaled temperature register decoding."""
    values = make_register_values(
        {
            201: 215,
            202: 65526,
            203: 225,
            206: 180,
            207: 190,
            208: 210,
            209: 200,
        }
    )

    hub = MockHub(values)
    coordinator = make_coordinator(hass, hub)

    data = await coordinator._async_update_data()

    assert data["comfort_temperature"] == 215
    assert data["outdoor_temperature"] == -1.0
    assert data["leading_temperature"] == 22.5
    assert data["intake_temperature"] == 18.0
    assert data["exhaust_temperature"] == 19.0
    assert data["supply_temperature"] == 21.0
    assert data["extract_temperature"] == 20.0
    assert data["power"] is True


@pytest.mark.asyncio
async def test_power_off(hass):
    """Test power register interpretation when the unit is off."""
    values = make_register_values({POWER_REGISTER: 0})

    coordinator = make_coordinator(hass, MockHub(values))

    data = await coordinator._async_update_data()

    assert data["power"] is False


@pytest.mark.asyncio
async def test_power_on(hass):
    """Test power register interpretation when the unit is on."""
    values = make_register_values({POWER_REGISTER: 1})

    coordinator = make_coordinator(hass, MockHub(values))

    data = await coordinator._async_update_data()

    assert data["power"] is True


@pytest.mark.asyncio
async def test_all_defined_sensors_are_read(hass):
    """Ensure the coordinator reads sensors, power, and control registers."""
    values = make_register_values()
    values.update({address: 0 for address in CONTROL_REGISTERS})

    hub = MockHub(values)
    coordinator = make_coordinator(hass, hub)

    data = await coordinator._async_update_data()

    expected_sensor_keys = {sensor.key for sensor in SENSORS}

    assert expected_sensor_keys.issubset(data)
    assert "power" in data

    expected_reads = (
        [sensor.address for sensor in BINARY_SENSORS]
        + [sensor.address for sensor in SENSORS]
        + [POWER_REGISTER]
        + list(READ_REGISTERS)
    )

    assert sorted(hub.reads) == sorted(expected_reads)


@pytest.mark.asyncio
async def test_all_defined_sensors_have_values(hass):
    """Ensure every sensor has a value in the coordinator result."""
    values = make_register_values()

    coordinator = make_coordinator(hass, MockHub(values))

    data = await coordinator._async_update_data()

    for sensor in SENSORS:
        assert sensor.key in data
        assert data[sensor.key] == 0


@pytest.mark.asyncio
async def test_missing_sensor_register_is_none(hass):
    """Missing optional sensor registers should not fail the update."""
    values = make_register_values()
    hub = MockHub(values)
    hub.values.pop(625, None)

    coordinator = FrapolCoordinator(
        hass=hass,
        hub=hub,
        scan_interval=30,
        device_id="test_device",
    )

    data = await coordinator._async_update_data()

    assert data["supply_duct_pressure"] is None


@pytest.mark.asyncio
async def test_required_sensor_failure_raises_update_failed(hass):
    """A failure reading a required sensor should fail the update."""
    values = make_register_values()
    hub = MockHub(values)
    hub.async_read_register = AsyncMock(side_effect=ModbusException("Connection failure"))

    coordinator = FrapolCoordinator(
        hass=hass,
        hub=hub,
        scan_interval=30,
        device_id="test_device",
    )

    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


@pytest.mark.asyncio
async def test_missing_power_register_raises_update_failed(hass):
    """Test that a missing power register causes an update failure."""
    values = make_register_values()
    del values[POWER_REGISTER]

    coordinator = make_coordinator(hass, MockHub(values))

    with pytest.raises(UpdateFailed, match="Error communicating with Frapol Onyx"):
        await coordinator._async_update_data()


@pytest.mark.asyncio
async def test_modbus_failure_raises_update_failed(hass):
    """Test communication failure handling."""
    coordinator = make_coordinator(hass, MockHub({}))

    with pytest.raises(UpdateFailed):
        await coordinator._async_update_data()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        (32768, -3276.8),
        (65535, -0.1),
        (0, 0.0),
        (100, 10.0),
        (250, 25.0),
    ],
)
async def test_signed_temperature_boundaries(hass, raw_value, expected):
    """Test signed temperature conversion at representative boundaries."""
    values = make_register_values({202: raw_value})

    coordinator = make_coordinator(hass, MockHub(values))

    data = await coordinator._async_update_data()

    assert data["outdoor_temperature"] == expected


@pytest.mark.asyncio
async def test_temperature_invalid_max_value_is_none(hass):
    """A raw temperature value of 32767 represents an invalid reading."""
    values = make_register_values({202: 32767})
    coordinator = make_coordinator(hass, MockHub(values))

    data = await coordinator._async_update_data()

    assert data["outdoor_temperature"] is None


@pytest.mark.asyncio
async def test_optional_sensor_failure_does_not_fail_update(hass):
    """An unavailable optional sensor must not fail the coordinator."""
    values = make_register_values()
    hub = MockHub(values)
    hub.values.pop(625)

    coordinator = make_coordinator(hass, hub)
    data = await coordinator._async_update_data()

    assert data["supply_duct_pressure"] is None
    assert data["power"] is True


@pytest.mark.asyncio
async def test_binary_sensor_values_are_boolean(hass):
    """Binary status registers should be exposed as booleans."""
    values = make_register_values(
        {
            215: 1,
            217: 0,
            218: 1,
        }
    )

    coordinator = make_coordinator(hass, MockHub(values))
    data = await coordinator._async_update_data()

    assert data["gwc_active"] is True
    assert data["gwc_regeneration"] is False
    assert data["cooler_active"] is True
