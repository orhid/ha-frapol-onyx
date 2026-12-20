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


# Read-only sensors. Writable registers are deliberately not included here.
SENSORS = (
    SensorDefinition(
        key="comfort_temperature",
        address=201,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    ),
    SensorDefinition(
        key="outdoor_temperature",
        address=202,
        signed=True,
        scale=0.1,
        precision=1,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    ),
    SensorDefinition(
        key="leading_temperature",
        address=203,
        signed=True,
        scale=0.1,
        precision=1,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    ),
    SensorDefinition(
        key="intake_temperature",
        address=206,
        signed=True,
        scale=0.1,
        precision=1,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    ),
    SensorDefinition(
        key="exhaust_temperature",
        address=207,
        signed=True,
        scale=0.1,
        precision=1,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    ),
    SensorDefinition(
        key="supply_temperature",
        address=208,
        signed=True,
        scale=0.1,
        precision=1,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    ),
    SensorDefinition(
        key="extract_temperature",
        address=209,
        signed=True,
        scale=0.1,
        precision=1,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        unit=UnitOfTemperature.CELSIUS,
    ),
)


SWITCHES = (
    SwitchDefinition("schedule_enabled", 60),
    SwitchDefinition("auto_mode", 78),
    SwitchDefinition("fireplace_mode", 90),
    SwitchDefinition("alarm_enabled", 127),
    SwitchDefinition("filter_replacement_procedure", 139),
    SwitchDefinition("gwc_enabled", 564),
    # Register 144 is a bitmask. Each switch changes only its own bit.
    SwitchDefinition("additional_cooler", 144, 0x01),
    SwitchDefinition("additional_compressor", 144, 0x02),
    SwitchDefinition("additional_secondary_heater", 144, 0x04),
    SwitchDefinition("additional_gwc", 144, 0x08),
    SwitchDefinition("additional_duct_ac", 144, 0x10),
)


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
        "temperature_correction_419",
        419,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "temperature_correction_420",
        420,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "temperature_correction_421",
        421,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "temperature_correction_422",
        422,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "temperature_correction_423",
        423,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "temperature_correction_424",
        424,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
    NumberDefinition(
        "temperature_correction_425",
        425,
        -5,
        5,
        0.1,
        scale=0.1,
        signed=True,
    ),
)


POWER_REGISTER = 59

# Additional registers read to expose the current values of writable entities.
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
