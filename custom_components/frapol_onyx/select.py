from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .definitions import SELECTS
from .entity import FrapolEntity

PRIMARY_CONTROL_SELECTS = {
    "operating_mode",
    "timed_mode",
    "seasonal_mode",
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Frapol select entities."""
    coordinator = entry.runtime_data

    async_add_entities(FrapolSelect(coordinator, definition) for definition in SELECTS)


class FrapolSelect(FrapolEntity, SelectEntity):
    """Frapol select backed by a holding register."""

    def __init__(self, coordinator, definition):
        super().__init__(coordinator, definition.key)
        self.definition = definition
        self._attr_translation_key = definition.key
        self._attr_options = [option.value for option in definition.options]

        if definition.key not in PRIMARY_CONTROL_SELECTS:
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def current_option(self) -> str | None:
        """Return the currently selected option."""
        registers = self.coordinator.data.get("registers", {})
        raw_value = registers.get(self.definition.address)

        if raw_value is None:
            return None

        for option in self.definition.options:
            if raw_value in option.read_values:
                return option.value

        return None

    async def async_select_option(self, option: str) -> None:
        """Write the selected option to the controller."""
        selected = next(
            (item for item in self.definition.options if item.value == option),
            None,
        )

        if selected is None:
            raise ValueError(f"Unsupported option: {option}")

        await self.coordinator.hub.async_write_register(
            self.definition.address,
            selected.write_value,
        )
        await self.coordinator.async_request_refresh()
