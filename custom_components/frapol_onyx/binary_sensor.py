from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .definitions import ALARMS
from .entity import FrapolEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Frapol alarm binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(FrapolAlarmBinarySensor(coordinator, alarm) for alarm in ALARMS)


class FrapolAlarmBinarySensor(FrapolEntity, BinarySensorEntity):
    """Representation of an individual Frapol alarm."""

    def __init__(self, coordinator, alarm) -> None:
        super().__init__(coordinator, alarm.key)

        self.alarm = alarm
        self.entity_description = BinarySensorEntityDescription(
            key=alarm.key,
            device_class=BinarySensorDeviceClass.PROBLEM,
            entity_category=EntityCategory.DIAGNOSTIC,
        )

        self._attr_name = f"{alarm.code} - {alarm.description}"
        self._attr_extra_state_attributes = {
            "alarm_code": alarm.code,
            "modbus_register": alarm.address,
            "bit_mask": hex(alarm.bit),
            "acknowledgement": alarm.acknowledgement,
        }

    @property
    def is_on(self) -> bool | None:
        """Return whether this alarm bit is active."""
        registers = self.coordinator.data.get("registers", {})

        if self.alarm.address not in registers:
            return None

        return bool(registers[self.alarm.address] & self.alarm.bit)
