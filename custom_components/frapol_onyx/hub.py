import asyncio
import logging

from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException

_LOGGER = logging.getLogger(__name__)


class FrapolHub:
    """Handle Modbus communication with Frapol Onyx."""

    def __init__(
        self,
        host: str,
        port: int,
        slave: int,
        timeout: int,
        retries: int,
    ) -> None:
        self.slave = slave
        self._lock = asyncio.Lock()
        self.client = AsyncModbusTcpClient(
            host=host,
            port=port,
            timeout=timeout,
            retries=retries,
        )

    async def async_connect(self) -> None:
        """Connect to the Modbus gateway."""
        async with self._lock:
            if not await self.client.connect():
                raise ConnectionError("Unable to connect to Frapol gateway")

    async def async_close(self) -> None:
        """Close the connection."""
        async with self._lock:
            self.client.close()

    async def _async_ensure_connected(self) -> None:
        """Ensure the Modbus client is connected."""
        if not self.client.connected and not await self.client.connect():
            raise ConnectionError("Modbus connection unavailable")

    async def async_read_register(self, address: int) -> int:
        """Read one holding register."""
        async with self._lock:
            await self._async_ensure_connected()

            result = await self.client.read_holding_registers(
                address=address,
                count=1,
                device_id=self.slave,
            )

            if result.isError():
                raise ModbusException(f"Error reading register {address}: {result}")

            return result.registers[0]

    async def async_write_register(
        self,
        address: int,
        value: int,
    ) -> None:
        """Write one holding register."""
        async with self._lock:
            await self._async_ensure_connected()

            result = await self.client.write_register(
                address=address,
                value=value,
                device_id=self.slave,
            )

            if result.isError():
                raise ModbusException(f"Error writing register {address}: {result}")

    async def async_write_register_bit(
        self,
        address: int,
        bit: int,
        enabled: bool,
    ) -> None:
        """Update one bit in a register without changing other bits."""
        async with self._lock:
            await self._async_ensure_connected()

            read_result = await self.client.read_holding_registers(
                address=address,
                count=1,
                device_id=self.slave,
            )

            if read_result.isError():
                raise ModbusException(f"Error reading register {address}: {read_result}")

            current_value = read_result.registers[0]

            new_value = current_value | bit if enabled else current_value & ~bit

            write_result = await self.client.write_register(
                address=address,
                value=new_value,
                device_id=self.slave,
            )

            if write_result.isError():
                raise ModbusException(f"Error writing register {address}: {write_result}")
