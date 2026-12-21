from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .definitions import ALARM_REGISTERS
from .entity import FrapolEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Frapol buttons."""
    coordinator = entry.runtime_data

    async_add_entities(
        [
            FrapolFilterResetButton(
                coordinator,
                "supply_filter_reset",
                1,
            ),
            FrapolFilterResetButton(
                coordinator,
                "extract_filter_reset",
                2,
            ),
            FrapolAlarmResetButton(coordinator),
        ]
    )


class FrapolFilterResetButton(FrapolEntity, ButtonEntity):
    """Button to reset a filter's operating time."""

    def __init__(self, coordinator, key: str, value: int):
        super().__init__(coordinator, key)
        self._value = value
        self._attr_translation_key = key
        self._attr_entity_category = EntityCategory.CONFIG

    async def async_press(self) -> None:
        """Trigger the filter-runtime reset."""
        await self.coordinator.hub.async_write_register(143, self._value)
        await self.coordinator.async_request_refresh()


class FrapolAlarmResetButton(FrapolEntity, ButtonEntity):
    """Button to reset all Frapol alarms."""

    def __init__(self, coordinator):
        super().__init__(coordinator, "reset_all_alarms")
        self._attr_name = "Reset all alarms"
        self._attr_entity_category = EntityCategory.CONFIG
        self._attr_icon = "mdi:alert-remove"

    async def async_press(self) -> None:
        """Write zero to all alarm registers."""
        for address in ALARM_REGISTERS:
            await self.coordinator.hub.async_write_register(address, 0)

        await self.coordinator.async_request_refresh()
