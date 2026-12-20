from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .definitions import POWER_REGISTER, SWITCHES
from .entity import FrapolEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Frapol switches."""
    coordinator = entry.runtime_data

    entities = [FrapolPowerSwitch(coordinator)]
    entities.extend(FrapolRegisterSwitch(coordinator, definition) for definition in SWITCHES)

    async_add_entities(entities)


class FrapolPowerSwitch(FrapolEntity, SwitchEntity):
    """Frapol unit power switch."""

    def __init__(self, coordinator):
        super().__init__(coordinator, "unit_power")
        self._attr_translation_key = "unit_power"

    @property
    def is_on(self) -> bool:
        """Return power state."""
        return self.coordinator.data.get("power", False)

    async def async_turn_on(self, **kwargs) -> None:
        """Turn the unit on."""
        await self.coordinator.hub.async_write_register(POWER_REGISTER, 1)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the unit off."""
        await self.coordinator.hub.async_write_register(POWER_REGISTER, 0)
        await self.coordinator.async_request_refresh()


class FrapolRegisterSwitch(FrapolEntity, SwitchEntity):
    """Frapol switch backed by a holding register."""

    def __init__(self, coordinator, definition):
        super().__init__(coordinator, definition.key)
        self.definition = definition
        self._attr_translation_key = definition.key

        if definition.key != "fireplace_mode":
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        """Return the current switch state."""
        registers = self.coordinator.data.get("registers", {})
        value = registers.get(self.definition.address, 0)

        if self.definition.bit is not None:
            return bool(value & self.definition.bit)

        return value == 1

    async def async_turn_on(self, **kwargs) -> None:
        """Enable the setting."""
        await self._write_state(True)

    async def async_turn_off(self, **kwargs) -> None:
        """Disable the setting."""
        await self._write_state(False)

    async def _write_state(self, enabled: bool) -> None:
        """Write the requested switch state."""
        if self.definition.bit is not None:
            await self.coordinator.hub.async_write_register_bit(
                self.definition.address,
                self.definition.bit,
                enabled,
            )
        else:
            await self.coordinator.hub.async_write_register(
                self.definition.address,
                1 if enabled else 0,
            )

        await self.coordinator.async_request_refresh()
