from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pymodbus.exceptions import ModbusException

from custom_components.frapol_onyx.hub import FrapolHub


@pytest.fixture
def mock_client():
    """Provide a mocked Modbus TCP client."""
    with patch("custom_components.frapol_onyx.hub.AsyncModbusTcpClient") as client_class:
        client = client_class.return_value
        client.connected = True
        client.connect = AsyncMock(return_value=True)
        client.close = MagicMock()
        client.read_holding_registers = AsyncMock()
        client.write_register = AsyncMock()

        yield client_class, client


def make_hub():
    """Create a hub with representative connection settings."""
    return FrapolHub(
        host="192.168.1.254",
        port=4196,
        slave=1,
        timeout=5,
        retries=3,
    )


def make_response(*, error=False, registers=None):
    """Create a mocked Modbus response."""
    response = MagicMock()
    response.isError.return_value = error
    response.registers = registers or []
    return response


def test_hub_initialization(mock_client):
    """Test Modbus client initialization."""
    client_class, _ = mock_client

    make_hub()

    client_class.assert_called_once_with(
        host="192.168.1.254",
        port=4196,
        timeout=5,
        retries=3,
    )


@pytest.mark.asyncio
async def test_connect_success(mock_client):
    """Test successful connection."""
    _, client = mock_client
    hub = make_hub()

    await hub.async_connect()

    client.connect.assert_awaited_once()


@pytest.mark.asyncio
async def test_connect_failure(mock_client):
    """Test connection failure."""
    _, client = mock_client
    client.connect.return_value = False

    hub = make_hub()

    with pytest.raises(ConnectionError, match="Unable to connect"):
        await hub.async_connect()


@pytest.mark.asyncio
async def test_close(mock_client):
    """Test closing the Modbus connection."""
    _, client = mock_client
    hub = make_hub()

    await hub.async_close()

    client.close.assert_called_once()


@pytest.mark.asyncio
async def test_read_register_success(mock_client):
    """Test reading a holding register."""
    _, client = mock_client
    client.read_holding_registers.return_value = make_response(registers=[215])

    hub = make_hub()

    result = await hub.async_read_register(201)

    assert result == 215
    client.read_holding_registers.assert_awaited_once_with(
        address=201,
        count=1,
        device_id=1,
    )


@pytest.mark.asyncio
async def test_read_register_reconnects(mock_client):
    """Test reconnecting before reading when disconnected."""
    _, client = mock_client
    client.connected = False
    client.read_holding_registers.return_value = make_response(registers=[123])

    hub = make_hub()

    result = await hub.async_read_register(82)

    assert result == 123
    client.connect.assert_awaited_once()
    client.read_holding_registers.assert_awaited_once()


@pytest.mark.asyncio
async def test_read_register_connection_failure(mock_client):
    """Test read failure when reconnection fails."""
    _, client = mock_client
    client.connected = False
    client.connect.return_value = False

    hub = make_hub()

    with pytest.raises(ConnectionError, match="Modbus connection unavailable"):
        await hub.async_read_register(201)

    client.read_holding_registers.assert_not_awaited()


@pytest.mark.asyncio
async def test_read_register_modbus_error(mock_client):
    """Test handling an error response from Modbus."""
    _, client = mock_client
    client.read_holding_registers.return_value = make_response(error=True)

    hub = make_hub()

    with pytest.raises(ModbusException, match="Error reading register 201"):
        await hub.async_read_register(201)


@pytest.mark.asyncio
async def test_write_register_success(mock_client):
    """Test writing a holding register."""
    _, client = mock_client
    client.write_register.return_value = make_response()

    hub = make_hub()

    await hub.async_write_register(59, 1)

    client.write_register.assert_awaited_once_with(
        address=59,
        value=1,
        device_id=1,
    )


@pytest.mark.asyncio
async def test_write_register_reconnects(mock_client):
    """Test reconnecting before writing when disconnected."""
    _, client = mock_client
    client.connected = False
    client.write_register.return_value = make_response()

    hub = make_hub()

    await hub.async_write_register(59, 0)

    client.connect.assert_awaited_once()
    client.write_register.assert_awaited_once()


@pytest.mark.asyncio
async def test_write_register_connection_failure(mock_client):
    """Test write failure when reconnection fails."""
    _, client = mock_client
    client.connected = False
    client.connect.return_value = False

    hub = make_hub()

    with pytest.raises(ConnectionError, match="Modbus connection unavailable"):
        await hub.async_write_register(59, 1)

    client.write_register.assert_not_awaited()


@pytest.mark.asyncio
async def test_write_register_modbus_error(mock_client):
    """Test handling a Modbus write error response."""
    _, client = mock_client
    client.write_register.return_value = make_response(error=True)

    hub = make_hub()

    with pytest.raises(ModbusException, match="Error writing register 59"):
        await hub.async_write_register(59, 1)
