from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature


@dataclass(frozen=True)
class SensorDefinition:
    """Definition of a Frapol sensor."""

    key: str
    address: int
    signed: bool = False
    scale: float = 1.0
    offset: float = 0.0
    precision: int = 0
    device_class: SensorDeviceClass | None = None
    state_class: SensorStateClass | None = None
    unit: str | None = None


@dataclass(frozen=True)
class SwitchDefinition:
    """Definition of a writable Frapol switch."""

    key: str
    address: int
    bit: int | None = None


@dataclass(frozen=True)
class SelectOption:
    """Option for a Frapol select entity."""

    value: str
    write_value: int
    read_values: tuple[int, ...]


@dataclass(frozen=True)
class SelectDefinition:
    """Definition of a writable Frapol select."""

    key: str
    address: int
    options: tuple[SelectOption, ...]


@dataclass(frozen=True)
class NumberDefinition:
    """Definition of a writable Frapol number."""

    key: str
    address: int
    minimum: float
    maximum: float
    step: float
    scale: float = 1.0
    signed: bool = False
    dynamic_temperature_limits: bool = False


# ---------------------------------------------------------------------------
# Read-only sensors
#
# Float-like values are provisionally decoded as signed int16 * 0.1.
# This is an assumption to verify against the controller.
# ---------------------------------------------------------------------------

def _temperature(key: str, address: int) -> SensorDefinition:
    """Create a temperature sensor definition."""
    return SensorDefinition(
        key=key,
        address=address,
        signed=True,
        scale=0.1,
        precision=1,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    )


def _float_sensor(
    key: str,
    address: int,
    unit: str | None = None,
) -> SensorDefinition:
    """Create a provisional signed, scaled sensor definition."""
    return SensorDefinition(
        key=key,
        address=address,
        signed=True,
        scale=0.1,
        precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        unit=unit,
    )


def _integer_sensor(
    key: str,
    address: int,
    unit: str | None = None,
) -> SensorDefinition:
    """Create an unsigned integer sensor definition."""
    return SensorDefinition(
        key=key,
        address=address,
        state_class=SensorStateClass.MEASUREMENT,
        unit=unit,
    )


def _status_sensor(key: str, address: int) -> SensorDefinition:
    """Create an unsigned status sensor."""
    return SensorDefinition(key=key, address=address)


SENSORS = (
    # Air quality
    _float_sensor("co2", 82, "ppm"),
    _float_sensor("relative_humidity", 84, "%"),

    # Unit status and temperatures
    _status_sensor("unit_status", 200),
    _integer_sensor("comfort_temperature", 201, UnitOfTemperature.CELSIUS),
    _temperature("outdoor_temperature", 202),
    _temperature("leading_temperature", 203),
    _temperature("intake_temperature", 206),
    _temperature("exhaust_temperature", 207),
    _temperature("supply_temperature", 208),
    _temperature("extract_temperature", 209),
    _temperature("additional_temperature", 210),
    _temperature("simple_touch_temperature", 211),
    _temperature("advanced_plus_temperature", 212),
    _temperature("primary_heater_temperature", 213),
    _temperature("secondary_heater_temperature", 214),

    # Ground heat exchanger
    _status_sensor("gwc_active", 215),
    _temperature("gwc_temperature", 216),
    _status_sensor("gwc_regeneration", 217),

    # Cooler
    _status_sensor("cooler_active", 218),
    _integer_sensor("cooler_output", 219, "%"),
    _integer_sensor("cooler_lockout_time", 220),

    # Unit runtime and service
    _integer_sensor("operating_days", 221, "d"),
    _integer_sensor("days_until_service", 222, "d"),
    _integer_sensor("days_until_lockout", 223, "d"),

    # Filters
    _status_sensor("supply_filter_replacement_required", 225),
    _status_sensor("extract_filter_replacement_required", 228),
    _float_sensor("supply_filter_dirt_level", 230, "%"),
    _integer_sensor("supply_filter_operating_days", 231, "d"),
    _float_sensor("extract_filter_dirt_level", 232, "%"),
    _integer_sensor("extract_filter_operating_days", 233, "d"),

    # Compressor
    _float_sensor("compressor_output", 234, "%"),
    _status_sensor("compressor_alarm", 235),
    _status_sensor("compressor_defrost", 236),

    # Secondary heater
    _status_sensor("secondary_heater_type", 237),
    _status_sensor("secondary_heater_active", 238),
    _float_sensor("secondary_heater_output", 239, "%"),
    _status_sensor("secondary_heater_temperature_limit_exceeded", 240),

    # Primary heater
    _status_sensor("primary_heater_type", 241),
    _status_sensor("primary_heater_active", 242),
    _float_sensor("primary_heater_output", 243, "%"),
    _status_sensor("primary_heater_temperature_limit_exceeded", 244),

    # Fans
    _status_sensor("supply_fan_running", 246),
    _integer_sensor("supply_fan_output", 247, "%"),
    _status_sensor("extract_fan_running", 248),
    _integer_sensor("extract_fan_output", 249, "%"),

    # Duct pressure and airflow
    _float_sensor("supply_duct_pressure", 625, "Pa"),
    _float_sensor("extract_duct_pressure", 626, "Pa"),
    _float_sensor("supply_airflow", 627, "m³/s"),
    _float_sensor("extract_airflow", 628, "m³/s"),
)


# ---------------------------------------------------------------------------
# Writable switches
# ---------------------------------------------------------------------------

SWITCHES = (
    SwitchDefinition("schedule_enabled", 60),
    SwitchDefinition("auto_mode", 78),
    SwitchDefinition("fireplace_mode", 90),
    SwitchDefinition("alarm_enabled", 127),
    SwitchDefinition("filter_replacement_procedure", 139),
    SwitchDefinition("gwc_enabled", 564),

    # Register 144 bitmask
    SwitchDefinition("additional_cooler", 144, 0x01),
    SwitchDefinition("additional_compressor", 144, 0x02),
    SwitchDefinition("additional_secondary_heater", 144, 0x04),
    SwitchDefinition("additional_gwc", 144, 0x08),
    SwitchDefinition("additional_duct_ac", 144, 0x10),
)


# ---------------------------------------------------------------------------
# Writable selects
# ---------------------------------------------------------------------------

SELECTS = (
    SelectDefinition(
        "schedule_day",
        61,
        (
            SelectOption("monday", 0, (0,)),
            SelectOption("tuesday", 1, (1,)),
            SelectOption("wednesday", 2, (2,)),
            SelectOption("thursday", 3, (3,)),
            SelectOption("friday", 4, (4,)),
            SelectOption("saturday", 5, (5,)),
            SelectOption("sunday", 6, (6,)),
        ),
    ),
    SelectDefinition(
        "operating_mode",
        69,
        (
            SelectOption("off", 0, (0,)),
            SelectOption("speed_1", 1, (1,)),
            SelectOption("speed_2", 2, (2,)),
            SelectOption("speed_3", 3, (3,)),
            SelectOption("pause", 5, (5,)),
        ),
    ),
    SelectDefinition(
        "timed_mode",
        85,
        (
            SelectOption("none", 0, (0,)),
            SelectOption("away", 1, (1,)),
            SelectOption("party", 2, (2,)),
            SelectOption("ventilation", 3, (3,)),
        ),
    ),
    SelectDefinition(
        "temperature_schedule_mode",
        92,
        (
            SelectOption("schedule", 0, (0,)),
            SelectOption("day_temperature", 1, (1,)),
            SelectOption("night_temperature", 2, (2,)),
        ),
    ),
    SelectDefinition(
        "seasonal_mode",
        102,
        (
            SelectOption("disabled", 0, (0,)),
            SelectOption("summer", 1, (1,)),
            SelectOption("winter", 2, (2,)),
            SelectOption("auto", 3, (4, 5, 6)),
            SelectOption("ventilation", 4, (8,)),
        ),
    ),
    SelectDefinition(
        "gwc_mode",
        121,
        (
            SelectOption("winter", 0, (0,)),
            SelectOption("summer", 1, (1,)),
            SelectOption("auto", 2, (2,)),
        ),
    ),
    SelectDefinition(
        "leading_control_sensor",
        393,
        (
            SelectOption("supply", 0, (0,)),
            SelectOption("extract", 1, (1,)),
            SelectOption("t5_panel", 2, (2,)),
            SelectOption("simple_touch", 3, (3,)),
        ),
    ),
)


# ---------------------------------------------------------------------------
# Writable numbers
# ---------------------------------------------------------------------------

NUMBERS = (
    NumberDefinition("supply_fan_speed_1", 70, 0, 7000, 1),
    NumberDefinition("supply_fan_speed_2", 71, 0, 7000, 1),
    NumberDefinition("supply_fan_speed_3", 72, 0, 7000, 1),
    NumberDefinition("extract_fan_speed_1", 74, 0, 7000, 1),
    NumberDefinition("extract_fan_speed_2", 75, 0, 7000, 1),
    NumberDefinition("extract_fan_speed_3", 76, 0, 7000, 1),

    NumberDefinition(
        "day_comfort_temperature",
        93,
        0,
        255,
        1,
        dynamic_temperature_limits=True,
    ),
    NumberDefinition(
        "night_comfort_temperature",
        94,
        0,
        255,
        1,
        dynamic_temperature_limits=True,
    ),
    NumberDefinition("heat_exchanger_cleaning_hour", 138, 1, 24, 1),

    NumberDefinition(
        "supply_temperature_correction",
        419,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "extract_temperature_correction",
        420,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "intake_temperature_correction",
        421,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "exhaust_temperature_correction",
        422,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "gwc_temperature_correction",
        423,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "additional_temperature_correction",
        424,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "scp_temperature_correction",
        425,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
)


POWER_REGISTER = 59

# Registers read to expose the current values of writable entities.
CONTROL_REGISTERS = tuple(
    sorted(
        {
            *(definition.address for definition in SWITCHES),
            *(definition.address for definition in SELECTS),
            *(definition.address for definition in NUMBERS),
            599,
            600,
        }
    )
)
