from custom_components.frapol_onyx.definitions import SELECTS


def test_seasonal_mode_mapping():
    """Test seasonal mode read and write values."""
    definition = next(
        item for item in SELECTS if item.key == "seasonal_mode"
    )

    expected = {
        "disabled": (0, (0,)),
        "summer": (1, (1,)),
        "winter": (2, (2,)),
        "auto": (3, (4, 5, 6)),
        "ventilation": (4, (8,)),
    }

    actual = {
        option.value: (option.write_value, option.read_values)
        for option in definition.options
    }

    assert actual == expected
