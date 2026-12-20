from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import FrapolCoordinator

ENTITY_ICONS = {
    # Air quality
    "co2": "mdi:molecule-co2",
    "relative_humidity": "mdi:water-percent",
    # Unit status and temperatures
    "unit_status": "mdi:information-outline",
    "comfort_temperature": "mdi:thermometer",
    "outdoor_temperature": "mdi:thermometer",
    "leading_temperature": "mdi:thermometer-check",
    "intake_temperature": "mdi:thermometer-chevron-down",
    "exhaust_temperature": "mdi:thermometer-chevron-up",
    "supply_temperature": "mdi:thermometer-chevron-down",
    "extract_temperature": "mdi:thermometer-chevron-up",
    "additional_temperature": "mdi:thermometer",
    "simple_touch_temperature": "mdi:thermometer",
    "advanced_plus_temperature": "mdi:thermometer",
    "primary_heater_temperature": "mdi:thermometer-plus",
    "secondary_heater_temperature": "mdi:thermometer-plus",
    # Ground heat exchanger
    "gwc_active": "mdi:heat-wave",
    "gwc_temperature": "mdi:thermometer",
    "gwc_regeneration": "mdi:refresh",
    # Cooler
    "cooler_active": "mdi:snowflake",
    "cooler_output": "mdi:snowflake",
    "cooler_lockout_time": "mdi:timer-lock",
    # Runtime and service
    "operating_days": "mdi:calendar-clock",
    "days_until_service": "mdi:wrench-clock",
    "days_until_lockout": "mdi:lock-clock",
    # Filters
    "supply_filter_replacement_required": "mdi:air-filter",
    "extract_filter_replacement_required": "mdi:air-filter",
    "supply_filter_dirt_level": "mdi:air-filter",
    "supply_filter_operating_days": "mdi:calendar-clock",
    "extract_filter_dirt_level": "mdi:air-filter",
    "extract_filter_operating_days": "mdi:calendar-clock",
    # Compressor
    "compressor_output": "mdi:engine",
    "compressor_alarm": "mdi:alert",
    "compressor_defrost": "mdi:snowflake-melt",
    # Heaters
    "secondary_heater_type": "mdi:radiator",
    "secondary_heater_active": "mdi:radiator",
    "secondary_heater_output": "mdi:heat-percent",
    "secondary_heater_temperature_limit_exceeded": "mdi:thermometer-alert",
    "primary_heater_type": "mdi:radiator",
    "primary_heater_active": "mdi:radiator",
    "primary_heater_output": "mdi:heat-percent",
    "primary_heater_temperature_limit_exceeded": "mdi:thermometer-alert",
    # Fans
    "supply_fan_running": "mdi:fan",
    "supply_fan_output": "mdi:fan",
    "extract_fan_running": "mdi:fan",
    "extract_fan_output": "mdi:fan",
    # Airflow and pressure
    "supply_duct_pressure": "mdi:gauge",
    "extract_duct_pressure": "mdi:gauge",
    "supply_airflow": "mdi:air-filter",
    "extract_airflow": "mdi:air-filter",
    # Switches
    "unit_power": "mdi:power",
    "schedule_enabled": "mdi:calendar-clock",
    "auto_mode": "mdi:autorenew",
    "fireplace_mode": "mdi:fireplace",
    "alarm_enabled": "mdi:alarm-check",
    "filter_replacement_procedure": "mdi:air-filter",
    "gwc_enabled": "mdi:heat-wave",
    "additional_cooler": "mdi:snowflake",
    "additional_compressor": "mdi:engine",
    "additional_secondary_heater": "mdi:radiator",
    "additional_gwc": "mdi:heat-wave",
    "additional_duct_ac": "mdi:air-conditioner",
    # Selects
    "schedule_day": "mdi:calendar-week",
    "operating_mode": "mdi:fan-speed-3",
    "timed_mode": "mdi:timer-cog",
    "temperature_schedule_mode": "mdi:calendar-clock",
    "seasonal_mode": "mdi:weather-partly-snowy",
    "gwc_mode": "mdi:thermostat",
    "leading_control_sensor": "mdi:thermometer-check",
    # Numbers
    "supply_fan_speed_1": "mdi:fan-speed-1",
    "supply_fan_speed_2": "mdi:fan-speed-2",
    "supply_fan_speed_3": "mdi:fan-speed-3",
    "extract_fan_speed_1": "mdi:fan-speed-1",
    "extract_fan_speed_2": "mdi:fan-speed-2",
    "extract_fan_speed_3": "mdi:fan-speed-3",
    "day_comfort_temperature": "mdi:weather-sunny",
    "night_comfort_temperature": "mdi:weather-night",
    "heat_exchanger_cleaning_hour": "mdi:clock-outline",
    "supply_temperature_correction": "mdi:thermometer",
    "extract_temperature_correction": "mdi:thermometer",
    "intake_temperature_correction": "mdi:thermometer",
    "exhaust_temperature_correction": "mdi:thermometer",
    "gwc_temperature_correction": "mdi:thermometer",
    "additional_temperature_correction": "mdi:thermometer",
    "scp_temperature_correction": "mdi:thermometer",
    # Buttons
    "supply_filter_reset": "mdi:air-filter",
    "extract_filter_reset": "mdi:air-filter",
}


class FrapolEntity(CoordinatorEntity[FrapolCoordinator]):
    """Base class for Frapol entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator,
        unique_id: str,
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = unique_id
        self._attr_icon = ENTITY_ICONS.get(
            unique_id,
            "mdi:hvac",
        )

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name="Frapol Onyx",
            manufacturer=MANUFACTURER,
            model=MODEL,
        )
