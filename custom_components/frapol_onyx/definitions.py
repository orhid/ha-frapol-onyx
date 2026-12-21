from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.const import (
    EntityCategory,
    UnitOfTemperature,
)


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
    invalid_values: tuple[int, ...] = ()
    optional: bool = False
    category: EntityCategory | None = None
    value_map: tuple[tuple[int, str], ...] = ()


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


def _temperature(
    key: str, address: int, category: EntityCategory | None = None
) -> SensorDefinition:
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
        invalid_values=(32767,),
        category=category,
    )


def _float_sensor(
    key: str,
    address: int,
    unit: str | None = None,
    *,
    scale: float = 1.0,
    offset: float = 0.0,
    precision: int = 0,
    optional: bool = False,
    category: EntityCategory | None = None,
) -> SensorDefinition:
    """Create a provisional signed, scaled sensor definition."""
    return SensorDefinition(
        key=key,
        address=address,
        signed=True,
        scale=scale,
        offset=offset,
        precision=precision,
        state_class=SensorStateClass.MEASUREMENT,
        unit=unit,
        optional=optional,
        invalid_values=(32767,),
    )


def _integer_sensor(
    key: str,
    address: int,
    unit: str | None = None,
    invalid_values: tuple[int, ...] = (65535,),
    category: EntityCategory | None = None,
) -> SensorDefinition:
    """Create an unsigned integer sensor definition."""
    return SensorDefinition(
        key=key,
        address=address,
        state_class=SensorStateClass.MEASUREMENT,
        unit=unit,
        invalid_values=invalid_values,
        category=category,
    )


def _status_sensor(
    key: str,
    address: int,
    category: EntityCategory | None = None,
    value_map: tuple[tuple[int, str], ...] = (),
) -> SensorDefinition:
    """Create an unsigned status sensor."""
    return SensorDefinition(key=key, address=address, category=category, value_map=value_map)


@dataclass(frozen=True)
class BinarySensorDefinition:
    """Definition of a binary Frapol sensor."""

    key: str
    address: int


BINARY_SENSORS = (
    BinarySensorDefinition("gwc_active", 215),
    BinarySensorDefinition("gwc_regeneration", 217),
    BinarySensorDefinition("cooler_active", 218),
    BinarySensorDefinition("supply_filter_replacement_required", 225),
    BinarySensorDefinition("extract_filter_replacement_required", 228),
    BinarySensorDefinition("compressor_alarm", 235),
    BinarySensorDefinition("compressor_defrost", 236),
    BinarySensorDefinition("secondary_heater_active", 238),
    BinarySensorDefinition("secondary_heater_temperature_limit_exceeded", 240),
    BinarySensorDefinition("primary_heater_active", 242),
    BinarySensorDefinition("primary_heater_temperature_limit_exceeded", 244),
    BinarySensorDefinition("supply_fan_running", 246),
    BinarySensorDefinition("extract_fan_running", 248),
)


SENSORS = (
    # Air quality.
    # Encoding is provisional pending raw-register verification.
    _float_sensor("co2", 82, "ppm", scale=1, precision=0),
    _float_sensor("relative_humidity", 84, "%", scale=1, precision=0),
    # Unit status and temperatures.
    _status_sensor("unit_status", 200, EntityCategory.DIAGNOSTIC),
    _integer_sensor("comfort_temperature", 201, UnitOfTemperature.CELSIUS, (255,)),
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
    # Ground heat exchanger.
    _temperature("gwc_temperature", 216),
    # Cooler.
    _integer_sensor("cooler_output", 219, "%", invalid_values=(255,)),
    _integer_sensor(
        "cooler_lockout_time", 220, invalid_values=(255,), category=EntityCategory.DIAGNOSTIC
    ),
    # Unit runtime and service.
    _integer_sensor("operating_days", 221, "d", category=EntityCategory.DIAGNOSTIC),
    _integer_sensor("days_until_service", 222, "d", category=EntityCategory.DIAGNOSTIC),
    _integer_sensor(
        "days_until_lockout", 223, "d", invalid_values=(255,), category=EntityCategory.DIAGNOSTIC
    ),
    # Filters.
    _float_sensor("supply_filter_dirt_level", 230, "%"),
    _integer_sensor("supply_filter_operating_days", 231, "d", category=EntityCategory.DIAGNOSTIC),
    _float_sensor("extract_filter_dirt_level", 232, "%"),
    _integer_sensor("extract_filter_operating_days", 233, "d", category=EntityCategory.DIAGNOSTIC),
    # Compressor.
    _float_sensor("compressor_output", 234, "%"),
    # Primary and secondary heater.
    _status_sensor(
        "primary_heater_type",
        241,
        EntityCategory.DIAGNOSTIC,
        ((0, "none"), (1, "electric"), (2, "water")),
    ),
    _float_sensor("primary_heater_output", 243, "%"),
    _status_sensor(
        "secondary_heater_type",
        237,
        EntityCategory.DIAGNOSTIC,
        ((0, "none"), (1, "electric"), (2, "water")),
    ),
    _float_sensor("secondary_heater_output", 239, "%"),
    # Fans.
    _integer_sensor("supply_fan_output", 247, "%", invalid_values=(255,)),
    _integer_sensor("extract_fan_output", 249, "%", invalid_values=(255,)),
    # Duct pressure and airflow.
    _float_sensor("supply_duct_pressure", 625, "Pa", optional=True),
    _float_sensor("extract_duct_pressure", 626, "Pa", optional=True),
    _float_sensor("supply_airflow", 627, "m³/s", optional=True),
    _float_sensor("extract_airflow", 628, "m³/s", optional=True),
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


@dataclass(frozen=True)
class AlarmDefinition:
    """Definition of a Frapol alarm bit."""

    code: str
    address: int
    bit: int
    description: str
    acknowledgement: str

    @property
    def key(self) -> str:
        return f"alarm_{self.code.lower()}"


ALARM_REGISTERS = (49, 50, 51, 52, 53)

ALARMS = (
    # register 49
    AlarmDefinition("E2", 49, 0x0004, "Supply pressure/flow sensor communication error", "None"),
    AlarmDefinition("E3", 49, 0x0008, "Extract pressure/flow sensor communication error", "None"),
    AlarmDefinition("E4", 49, 0x0010, "Supply temperature sensor damaged; unit stopped", "None"),
    AlarmDefinition(
        "E5", 49, 0x0020, "Temperature sensor after heat exchanger damaged; unit stopped", "None"
    ),
    AlarmDefinition("E6", 49, 0x0040, "Exhaust temperature sensor damaged; unit stopped", "None"),
    AlarmDefinition(
        "E7", 49, 0x0080, "Supply filter pressure/flow sensor communication error", "None"
    ),
    AlarmDefinition(
        "E8", 49, 0x0100, "Extract filter pressure/flow sensor communication error", "None"
    ),
    AlarmDefinition("E9", 49, 0x0200, "Intake temperature sensor damaged; unit stopped", "None"),
    AlarmDefinition("E10", 49, 0x0400, "Extract temperature sensor damaged; unit stopped", "None"),
    AlarmDefinition("E11", 49, 0x0800, "Fire alarm system signal; unit stopped", "None"),
    AlarmDefinition("E12", 49, 0x1000, "Rotary heat exchanger operation not confirmed", "Service"),
    AlarmDefinition("E13", 49, 0x2000, "Ground heat exchanger temperature sensor damaged", "None"),
    AlarmDefinition("E15", 49, 0x8000, "Supply air temperature too high; unit stopped", "None"),
    # register 50
    AlarmDefinition(
        "E16",
        50,
        0x0001,
        "Secondary electric heater overheated; thermostat triggered three times",
        "Service",
    ),
    AlarmDefinition("E17", 50, 0x0002, "General service inspection required", "Service"),
    AlarmDefinition("E18", 50, 0x0004, "Periodic service inspection approaching", "User"),
    AlarmDefinition("E19", 50, 0x0008, "Unauthorised start; unit locked", "None"),
    AlarmDefinition("E20", 50, 0x0010, "Primary electric heater overheated", "Service"),
    AlarmDefinition(
        "E21", 50, 0x0020, "Thermostat signal; possible primary heater overheating", "None"
    ),
    AlarmDefinition(
        "E22", 50, 0x0040, "Thermostat signal; possible secondary heater overheating", "None"
    ),
    AlarmDefinition("E23", 50, 0x0080, "Supply air temperature too low; fan stopped", "None"),
    AlarmDefinition("E24", 50, 0x0100, "Secondary water heater thermostat active; heating", "None"),
    AlarmDefinition("E25", 50, 0x0200, "Primary water heater thermostat active; heating", "None"),
    AlarmDefinition("E27", 50, 0x0800, "Installer settings error", "None"),
    AlarmDefinition("E28", 50, 0x1000, "Heater thermostat triggered", "Service"),
    AlarmDefinition(
        "E29", 50, 0x2000, "Heater thermostat triggered three times; confirmation required", "None"
    ),
    AlarmDefinition("E30", 50, 0x4000, "Unit manufacturer settings error", "None"),
    AlarmDefinition("E31", 50, 0x8000, "Leading temperature sensor damaged", "None"),
    # register 51
    AlarmDefinition("E34", 51, 0x0004, "Supply fan operation not confirmed", "User"),
    AlarmDefinition("E35", 51, 0x0008, "Supply filter replacement approaching", "User"),
    AlarmDefinition("E36", 51, 0x0010, "Extract filter replacement approaching", "User"),
    AlarmDefinition("E37", 51, 0x0020, "Supply filter dirty; service required", "Service"),
    AlarmDefinition("E38", 51, 0x0040, "Extract filter dirty; service required", "Service"),
    AlarmDefinition("E41", 51, 0x0200, "Emergency mode; filters exhausted", "None"),
    AlarmDefinition("E42", 51, 0x0400, "Filter replacement procedure", "None"),
    AlarmDefinition("E43", 51, 0x0800, "Unauthorised Modbus parameter modification", "None"),
    AlarmDefinition("E44", 51, 0x1000, "Extract fan operation not confirmed", "User"),
    # register 52
    AlarmDefinition("E53", 52, 0x0020, "Compressor alarm", "None"),
    AlarmDefinition(
        "E54", 52, 0x0040, "Supply fan operation not confirmed; service required", "Service"
    ),
    AlarmDefinition(
        "E55", 52, 0x0080, "Extract fan operation not confirmed; service required", "Service"
    ),
    AlarmDefinition("E56", 52, 0x0100, "Compressor defrost alarm", "None"),
    AlarmDefinition("E57", 52, 0x0200, "Humidity sensor error", "None"),
    AlarmDefinition("E58", 52, 0x0400, "CO₂ sensor error", "None"),
    AlarmDefinition("E59", 52, 0x0800, "Multiplexer communication error", "None"),
    AlarmDefinition("E60", 52, 0x1000, "Constant airflow; pressure sensor error", "None"),
    AlarmDefinition("E61", 52, 0x2000, "Humidity reading unavailable; panel disconnected", "None"),
    AlarmDefinition(
        "E62", 52, 0x4000, "Leading temperature reading unavailable; panel disconnected", "None"
    ),
    AlarmDefinition("E63", 52, 0x8000, "Auto mode; air quality sensor error", "None"),
    # register 53
    AlarmDefinition("E64", 53, 0x0001, "Smoke detector signal active", "None"),
    AlarmDefinition("E65", 53, 0x0002, "Condensate pump failure", "None"),
    AlarmDefinition("E66", 53, 0x0004, "Temperature sensor after primary heater damaged", "None"),
    AlarmDefinition("E67", 53, 0x0008, "Temperature sensor after secondary heater damaged", "None"),
    AlarmDefinition(
        "E68", 53, 0x0010, "Heater operating temperature exceeded; primary heater disabled", "None"
    ),
    AlarmDefinition(
        "E69", 53, 0x0020, "Heater operating temperature exceeded; confirmation required", "Service"
    ),
    AlarmDefinition("E70", 53, 0x0040, "Cooler error alarm", "None"),
    AlarmDefinition("E71", 53, 0x0080, "Cooler alarm activated too many times", "Service"),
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

READ_REGISTERS = tuple(sorted(set(CONTROL_REGISTERS) | set(ALARM_REGISTERS)))
