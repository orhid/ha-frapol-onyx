import pytest
from homeassistant.data_entry_flow import FlowResultType


@pytest.mark.asyncio
async def test_options_flow_form(
    hass,
    mock_config_entry,
    mock_hub,
    enable_custom_integrations,
):
    """Test displaying the options form."""
    mock_config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)

    result = await hass.config_entries.options.async_init(mock_config_entry.entry_id)

    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "init"


@pytest.mark.asyncio
async def test_options_flow_saves_values(
    hass,
    mock_config_entry,
    mock_hub,
    enable_custom_integrations,
):
    """Test saving advanced configuration options."""
    mock_config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)

    result = await hass.config_entries.options.async_init(mock_config_entry.entry_id)

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={
            "slave": 2,
            "timeout": 10,
            "retries": 5,
            "scan_interval": 60,
        },
    )

    assert result["type"] == FlowResultType.CREATE_ENTRY
    assert result["data"] == {
        "slave": 2,
        "timeout": 10,
        "retries": 5,
        "scan_interval": 60,
    }
