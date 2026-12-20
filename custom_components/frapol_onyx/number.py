from homeassistant.components.number import (
    NumberEntity,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .definitions import NUMBERS
from .entity import FrapolEntity

PRIMARY_CONTROL_NUMBERS = {
    "day_comfort_temperature",
    "night_comfort_temperature",
}


def _decode_signed(value: int) -> int:
    """Decode a signed 16-bit Modbus register."""
    return value - 65536 if value >= 32768 else value


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Frapol number entities."""
    coordinator = entry.runtime_data

    async_add_entities(FrapolNumber(coordinator, definition) for definition in NUMBERS)


class FrapolNumber(FrapolEntity, NumberEntity):
    """Frapol number backed by a holding register."""

    def __init__(self, coordinator, definition):
        super().__init__(coordinator, definition.key)
        self.definition = definition
        self._attr_translation_key = definition.key
        self._attr_native_min_value = definition.minimum
        self._attr_native_max_value = definition.maximum
        self._attr_native_step = definition.step
        self._attr_mode = NumberMode.BOX

        if definition.key not in PRIMARY_CONTROL_NUMBERS:
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def native_min_value(self) -> float:
        """Return the minimum allowed value."""
        if self.definition.dynamic_temperature_limits:
            registers = self.coordinator.data.get("registers", {})
            return float(registers.get(599, self.definition.minimum))

        return self.definition.minimum

    @property
    def native_max_value(self) -> float:
        """Return the maximum allowed value."""
        if self.definition.dynamic_temperature_limits:
            registers = self.coordinator.data.get("registers", {})
            return float(registers.get(600, self.definition.maximum))

        return self.definition.maximum

    @property
    def native_value(self) -> float | None:
        """Return the current value."""
        registers = self.coordinator.data.get("registers", {})
        raw_value = registers.get(self.definition.address)

        if raw_value is None:
            return None

        if self.definition.signed:
            raw_value = _decode_signed(raw_value)

        return round(
            raw_value * self.definition.scale,
            2,
        )

    async def async_set_native_value(self, value: float) -> None:
        """Write a new value to the controller."""
        raw_value = round(value / self.definition.scale)

        if self.definition.signed and raw_value < 0:
            raw_value += 65536

        await self.coordinator.hub.async_write_register(
            self.definition.address,
            raw_value,
        )
        await self.coordinator.async_request_refresh()
