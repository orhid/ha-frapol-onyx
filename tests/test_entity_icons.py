from custom_components.frapol_onyx.definitions import (
    NUMBERS,
    SELECTS,
    SENSORS,
    SWITCHES,
)
from custom_components.frapol_onyx.entity import ENTITY_ICONS


def test_all_defined_entities_have_icons():
    """Ensure every definition has a corresponding icon."""
    keys = {
        *(definition.key for definition in SENSORS),
        *(definition.key for definition in SWITCHES),
        *(definition.key for definition in SELECTS),
        *(definition.key for definition in NUMBERS),
        "unit_power",
        "supply_filter_reset",
        "extract_filter_reset",
    }

    assert keys <= ENTITY_ICONS.keys()
