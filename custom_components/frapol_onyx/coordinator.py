import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)
from pymodbus.exceptions import ModbusException

from .const import DOMAIN
from .definitions import (
    BINARY_SENSORS,
    POWER_REGISTER,
    READ_REGISTERS,
    SENSORS,
)
from .hub import FrapolHub

_LOGGER = logging.getLogger(__name__)


class FrapolCoordinator(DataUpdateCoordinator):
    """Coordinate Frapol Onyx data updates."""

    def __init__(
        self,
        hass: HomeAssistant,
        hub: FrapolHub,
        scan_interval: int,
        device_id,
    ) -> None:
        self.hub = hub
        self.device_id = device_id

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )

    async def _async_update_data(self) -> dict:
        """Fetch sensor and control register values."""
        data = {}

        try:
            for definition in BINARY_SENSORS:
                raw_value = await self.hub.async_read_register(definition.address)
                data[definition.key] = bool(raw_value)

            for sensor in SENSORS:
                try:
                    raw_value = await self.hub.async_read_register(sensor.address)
                except ModbusException as err:
                    if not sensor.optional:
                        raise

                    _LOGGER.warning(
                        "Optional sensor %s (register %s) is unavailable: %s",
                        sensor.key,
                        sensor.address,
                        err,
                    )
                    data[sensor.key] = None
                    continue

                if raw_value in sensor.invalid_values:
                    data[sensor.key] = None
                    continue

                if sensor.signed and raw_value >= 32768:
                    raw_value -= 65536

                value = raw_value * sensor.scale + sensor.offset
                data[sensor.key] = round(value, sensor.precision)

            data["power"] = (await self.hub.async_read_register(POWER_REGISTER)) == 1

            registers = {}

            for address in READ_REGISTERS:
                try:
                    registers[address] = await self.hub.async_read_register(address)
                except ModbusException as err:
                    _LOGGER.warning(
                        "Unable to read optional control register %s: %s",
                        address,
                        err,
                    )

            data["registers"] = registers

            return data

        except (ModbusException, ConnectionError, OSError) as err:
            raise UpdateFailed(f"Error communicating with Frapol Onyx: {err}") from err
