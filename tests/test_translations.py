import json
from pathlib import Path

from custom_components.frapol_onyx.definitions import (
    ALARMS,
    BINARY_SENSORS,
    SELECTS,
    SENSORS,
)

BASE_PATH = Path(__file__).parent.parent / "custom_components" / "frapol_onyx"


def load_translation(language):
    """Load a translation file."""
    path = BASE_PATH / "translations" / f"{language}.json"

    with path.open(encoding="utf-8") as file:
        return json.load(file)


def test_all_sensors_have_translations():
    """Ensure every ordinary sensor has EN and PL names."""
    expected_keys = {sensor.key for sensor in SENSORS}

    for language in ("en", "pl"):
        entities = load_translation(language)["entity"]["sensor"]

        assert set(entities) == expected_keys

        for key in expected_keys:
            assert entities[key].get("name")


def test_all_binary_sensors_have_translations():
    """Ensure every binary sensor has EN and PL names."""
    expected_keys = {sensor.key for sensor in BINARY_SENSORS} | {alarm.key for alarm in ALARMS}

    for language in ("en", "pl"):
        entities = load_translation(language)["entity"]["binary_sensor"]

        assert set(entities) == expected_keys

        for key in expected_keys:
            assert entities[key].get("name")


def test_all_select_options_have_translations():
    """Ensure every select option has EN and PL translations."""
    for language in ("en", "pl"):
        entities = load_translation(language)["entity"]["select"]

        for definition in SELECTS:
            assert definition.key in entities

            translated_options = entities[definition.key].get("state", {})
            expected_options = {option.value for option in definition.options}

            assert set(translated_options) == expected_options, (
                f"Incorrect {language} options for {definition.key}"
            )


def test_power_switch_has_translations():
    """Ensure the power switch has EN and PL names."""
    for language in ("en", "pl"):
        translations = load_translation(language)

        assert translations["entity"]["switch"]["unit_power"]["name"]


def test_status_sensor_values_have_translations():
    """Ensure mapped sensor values have EN and PL translations."""
    mapped_sensors = [sensor for sensor in SENSORS if sensor.value_map]

    for language in ("en", "pl"):
        entities = load_translation(language)["entity"]["sensor"]

        for sensor in mapped_sensors:
            translated_states = entities[sensor.key].get("state", {})
            expected_states = {state for _, state in sensor.value_map}

            assert set(translated_states) == expected_states, (
                f"Incorrect {language} state translations for {sensor.key}"
            )
