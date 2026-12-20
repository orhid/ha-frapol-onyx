import pytest

from custom_components.frapol_onyx.definitions import SWITCHES


class MockHub:
    def __init__(self, value):
        self.value = value

    async def async_write_register_bit(self, address, bit, enabled):
        if enabled:
            self.value |= bit
        else:
            self.value &= ~bit


@pytest.mark.asyncio
async def test_bitmask_switch_preserves_other_bits():
    """Changing one bit must preserve all other bits."""
    hub = MockHub(0b10101)

    await hub.async_write_register_bit(144, 0b00010, True)

    assert hub.value == 0b10111

    await hub.async_write_register_bit(144, 0b00100, False)

    assert hub.value == 0b10011


def test_additional_device_bits():
    """Check all additional-device switch bit assignments."""
    definitions = {
        item.key: item.bit
        for item in SWITCHES
        if item.address == 144
    }

    assert definitions == {
        "additional_cooler": 0x01,
        "additional_compressor": 0x02,
        "additional_secondary_heater": 0x04,
        "additional_gwc": 0x08,
        "additional_duct_ac": 0x10,
    }
