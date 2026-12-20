from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.frapol_onyx.button import FrapolFilterResetButton
from custom_components.frapol_onyx.coordinator import FrapolCoordinator
from custom_components.frapol_onyx.definitions import (
    NUMBERS,
    SELECTS,
    SWITCHES,
)
from custom_components.frapol_onyx.number import (
    FrapolNumber,
    _decode_signed,
)
from custom_components.frapol_onyx.select import FrapolSelect
from custom_components.frapol_onyx.switch import (
    FrapolPowerSwitch,
    FrapolRegisterSwitch,
)


def get_definition(definitions, key):
    """Find a definition by key."""
    return next(item for item in definitions if item.key == key)


def make_coordinator(hass, data=None, device_id="test_device"):
    coordinator = FrapolCoordinator(
        hass=hass,
        hub=SimpleNamespace(
            async_read_register=AsyncMock(),
            async_write_register=AsyncMock(),
            async_write_register_bit=AsyncMock(),
        ),
        scan_interval=30,
        device_id=device_id,
    )
    coordinator.data = data if data is not None else {"registers": {}}
    coordinator.async_request_refresh = AsyncMock()
    return coordinator


def test_decode_signed_positive():
    """Test positive signed register values."""
    assert _decode_signed(0) == 0
    assert _decode_signed(100) == 100
    assert _decode_signed(32767) == 32767


def test_decode_signed_negative():
    """Test negative signed register values."""
    assert _decode_signed(32768) == -32768
    assert _decode_signed(65535) == -1


def test_number_native_value(hass):
    """Test number decoding."""
    definition = get_definition(NUMBERS, "supply_temperature_correction")
    coordinator = make_coordinator(hass, data={"registers": {definition.address: 65535}})

    entity = FrapolNumber(coordinator, definition)

    assert entity.native_value == -0.1


def test_number_native_value_missing(hass):
    """Test missing number register."""
    definition = get_definition(NUMBERS, "supply_temperature_correction")
    coordinator = make_coordinator(hass, data={"registers": {}})

    entity = FrapolNumber(coordinator, definition)

    assert entity.native_value is None


def test_number_dynamic_limits(hass):
    """Test dynamic temperature limits."""
    definition = get_definition(NUMBERS, "day_comfort_temperature")
    coordinator = make_coordinator(hass, data={"registers": {599: 16, 600: 28}})

    entity = FrapolNumber(coordinator, definition)

    assert entity.native_min_value == 16.0
    assert entity.native_max_value == 28.0


def test_number_dynamic_limits_fallback(hass):
    """Test default limits when dynamic registers are unavailable."""
    definition = get_definition(NUMBERS, "day_comfort_temperature")
    coordinator = make_coordinator(hass, data={"registers": {}})

    entity = FrapolNumber(coordinator, definition)

    assert entity.native_min_value == definition.minimum
    assert entity.native_max_value == definition.maximum


@pytest.mark.asyncio
async def test_number_set_positive_value(hass):
    """Test writing a positive number."""
    definition = get_definition(NUMBERS, "supply_fan_speed_1")
    coordinator = make_coordinator(hass)

    entity = FrapolNumber(coordinator, definition)

    await entity.async_set_native_value(2500)

    coordinator.hub.async_write_register.assert_awaited_once_with(
        definition.address,
        2500,
    )
    coordinator.async_request_refresh.assert_awaited_once()


@pytest.mark.asyncio
async def test_number_set_negative_signed_value(hass):
    """Test writing a negative signed number."""
    definition = get_definition(NUMBERS, "supply_temperature_correction")
    coordinator = make_coordinator(hass)

    entity = FrapolNumber(coordinator, definition)

    await entity.async_set_native_value(-0.5)

    coordinator.hub.async_write_register.assert_awaited_once_with(
        definition.address,
        65531,
    )
    coordinator.async_request_refresh.assert_awaited_once()


def test_select_current_option(hass):
    """Test reading a selected option."""
    definition = get_definition(SELECTS, "operating_mode")
    coordinator = make_coordinator(hass, data={"registers": {69: 2}})

    entity = FrapolSelect(coordinator, definition)

    assert entity.current_option == "speed_2"


def test_select_unknown_value(hass):
    """Test an unknown select register value."""
    definition = get_definition(SELECTS, "operating_mode")
    coordinator = make_coordinator(hass, data={"registers": {69: 99}})

    entity = FrapolSelect(coordinator, definition)

    assert entity.current_option is None


def test_select_missing_register(hass):
    """Test missing select register."""
    definition = get_definition(SELECTS, "operating_mode")
    coordinator = make_coordinator(hass, data={"registers": {}})

    entity = FrapolSelect(coordinator, definition)

    assert entity.current_option is None


def test_seasonal_mode_read_mapping(hass):
    """Test the multiple read values representing automatic seasonal mode."""
    definition = get_definition(SELECTS, "seasonal_mode")

    for raw_value in (4, 5, 6):
        coordinator = make_coordinator(hass, data={"registers": {102: raw_value}})
        entity = FrapolSelect(coordinator, definition)

        assert entity.current_option == "auto"


@pytest.mark.asyncio
async def test_select_option(hass):
    """Test writing a selected option."""
    definition = get_definition(SELECTS, "seasonal_mode")
    coordinator = make_coordinator(hass)

    entity = FrapolSelect(coordinator, definition)

    await entity.async_select_option("auto")

    coordinator.hub.async_write_register.assert_awaited_once_with(
        102,
        3,
    )
    coordinator.async_request_refresh.assert_awaited_once()


@pytest.mark.asyncio
async def test_select_invalid_option(hass):
    """Test rejecting an unsupported option."""
    definition = get_definition(SELECTS, "seasonal_mode")
    coordinator = make_coordinator(hass)

    entity = FrapolSelect(coordinator, definition)

    with pytest.raises(ValueError, match="Unsupported option"):
        await entity.async_select_option("invalid")

    coordinator.hub.async_write_register.assert_not_awaited()


def test_register_switch_on(hass):
    """Test a regular register switch."""
    definition = get_definition(SWITCHES, "schedule_enabled")
    coordinator = make_coordinator(hass, data={"registers": {60: 1}})

    entity = FrapolRegisterSwitch(coordinator, definition)

    assert entity.is_on is True


def test_register_switch_off(hass):
    """Test an off register switch."""
    definition = get_definition(SWITCHES, "schedule_enabled")
    coordinator = make_coordinator(hass, data={"registers": {60: 0}})

    entity = FrapolRegisterSwitch(coordinator, definition)

    assert entity.is_on is False


def test_register_switch_missing_register(hass):
    """Test a missing register defaults to off."""
    definition = get_definition(SWITCHES, "schedule_enabled")
    coordinator = make_coordinator(hass, data={"registers": {}})

    entity = FrapolRegisterSwitch(coordinator, definition)

    assert entity.is_on is False


def test_bitmask_switch_on(hass):
    """Test reading an enabled bitmask switch."""
    definition = get_definition(SWITCHES, "additional_cooler")
    coordinator = make_coordinator(hass, data={"registers": {144: 0b00001}})

    entity = FrapolRegisterSwitch(coordinator, definition)

    assert entity.is_on is True


def test_bitmask_switch_off(hass):
    """Test reading a disabled bitmask switch."""
    definition = get_definition(SWITCHES, "additional_cooler")
    coordinator = make_coordinator(hass, data={"registers": {144: 0b00010}})

    entity = FrapolRegisterSwitch(coordinator, definition)

    assert entity.is_on is False


@pytest.mark.asyncio
async def test_register_switch_turn_on(hass):
    """Test enabling a regular switch."""
    definition = get_definition(SWITCHES, "schedule_enabled")
    coordinator = make_coordinator(hass)

    entity = FrapolRegisterSwitch(coordinator, definition)

    await entity.async_turn_on()

    coordinator.hub.async_write_register.assert_awaited_once_with(
        60,
        1,
    )
    coordinator.async_request_refresh.assert_awaited_once()


@pytest.mark.asyncio
async def test_register_switch_turn_off(hass):
    """Test disabling a regular switch."""
    definition = get_definition(SWITCHES, "schedule_enabled")
    coordinator = make_coordinator(hass)

    entity = FrapolRegisterSwitch(coordinator, definition)

    await entity.async_turn_off()

    coordinator.hub.async_write_register.assert_awaited_once_with(
        60,
        0,
    )


@pytest.mark.asyncio
async def test_bitmask_switch_turn_on(hass):
    """Test enabling a bitmask switch."""
    definition = get_definition(SWITCHES, "additional_cooler")
    coordinator = make_coordinator(hass)

    entity = FrapolRegisterSwitch(coordinator, definition)

    await entity.async_turn_on()

    coordinator.hub.async_write_register_bit.assert_awaited_once_with(
        144,
        0x01,
        True,
    )


@pytest.mark.asyncio
async def test_bitmask_switch_turn_off(hass):
    """Test disabling a bitmask switch."""
    definition = get_definition(SWITCHES, "additional_cooler")
    coordinator = make_coordinator(hass)

    entity = FrapolRegisterSwitch(coordinator, definition)

    await entity.async_turn_off()

    coordinator.hub.async_write_register_bit.assert_awaited_once_with(
        144,
        0x01,
        False,
    )


def test_power_switch_state(hass):
    """Test power switch state."""
    coordinator = make_coordinator(hass, {"power": True, "registers": {}})

    entity = FrapolPowerSwitch(coordinator)

    assert entity.is_on is True


@pytest.mark.asyncio
async def test_power_switch_turn_on(hass):
    """Test turning the unit on."""
    coordinator = make_coordinator(hass)
    entity = FrapolPowerSwitch(coordinator)

    await entity.async_turn_on()

    coordinator.hub.async_write_register.assert_awaited_once_with(59, 1)
    coordinator.async_request_refresh.assert_awaited_once()


@pytest.mark.asyncio
async def test_power_switch_turn_off(hass):
    """Test turning the unit off."""
    coordinator = make_coordinator(hass)
    entity = FrapolPowerSwitch(coordinator)

    await entity.async_turn_off()

    coordinator.hub.async_write_register.assert_awaited_once_with(59, 0)
    coordinator.async_request_refresh.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("supply_filter_reset", 1),
        ("extract_filter_reset", 2),
    ],
)
async def test_filter_reset_button(hass, key, value):
    """Test filter reset commands."""
    coordinator = make_coordinator(hass)
    entity = FrapolFilterResetButton(coordinator, key, value)

    await entity.async_press()

    coordinator.hub.async_write_register.assert_awaited_once_with(
        143,
        value,
    )
    coordinator.async_request_refresh.assert_awaited_once()
