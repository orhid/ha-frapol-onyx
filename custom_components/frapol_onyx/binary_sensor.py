from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .definitions import ALARMS, BINARY_SENSORS
from .entity import FrapolEntity

BINARY_SENSOR_CLASSES = {
    "gwc_active": BinarySensorDeviceClass.RUNNING,
    "gwc_regeneration": BinarySensorDeviceClass.RUNNING,
    "cooler_active": BinarySensorDeviceClass.RUNNING,
    "supply_filter_replacement_required": BinarySensorDeviceClass.PROBLEM,
    "extract_filter_replacement_required": BinarySensorDeviceClass.PROBLEM,
    "compressor_alarm": BinarySensorDeviceClass.PROBLEM,
    "compressor_defrost": BinarySensorDeviceClass.RUNNING,
    "secondary_heater_active": BinarySensorDeviceClass.RUNNING,
    "secondary_heater_temperature_limit_exceeded": BinarySensorDeviceClass.PROBLEM,
    "primary_heater_active": BinarySensorDeviceClass.RUNNING,
    "primary_heater_temperature_limit_exceeded": BinarySensorDeviceClass.PROBLEM,
    "supply_fan_running": BinarySensorDeviceClass.RUNNING,
    "extract_fan_running": BinarySensorDeviceClass.RUNNING,
    "primary_heater_type": BinarySensorDeviceClass.RUNNING,
    "secondary_heater_type": BinarySensorDeviceClass.RUNNING,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Frapol binary sensors."""
    coordinator = entry.runtime_data

    entities = [FrapolStatusBinarySensor(coordinator, definition) for definition in BINARY_SENSORS]
    entities.extend(FrapolAlarmBinarySensor(coordinator, alarm) for alarm in ALARMS)

    async_add_entities(entities)


class FrapolStatusBinarySensor(FrapolEntity, BinarySensorEntity):
    """Representation of a binary Frapol status register."""

    def __init__(self, coordinator, definition) -> None:
        super().__init__(coordinator, definition.key)

        self.entity_description = BinarySensorEntityDescription(
            key=definition.key,
            translation_key=definition.key,
            device_class=BINARY_SENSOR_CLASSES.get(definition.key),
            entity_category=EntityCategory.DIAGNOSTIC,
        )

    @property
    def is_on(self) -> bool | None:
        """Return the current binary state."""
        value = self.coordinator.data.get(self.entity_description.key)

        if value is None:
            return None

        return bool(value)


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
