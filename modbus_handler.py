from typing import Any
from pymodbus.client import ModbusSerialClient
from pymodbus.exceptions import ModbusIOException

import modbus_debug

FIRMWARE_REGISTER = 1100
PERSONALITY_REGISTER = 1304

class ModbusHandler:

    def __init__(self):
        # Default communication settings
        self.baudrate = 38400
        self.port = "COM5"
        self.parity = "N"
        self.stopbits = 1
        self.bytesize = 8
        self.address = 1
        self.timeout = 3

        self.client = None

        self._create_client()

    # Create client using current settings
    def _create_client(self) -> None:

        self.client = ModbusSerialClient(
            port=self.port,
            baudrate=self.baudrate,
            bytesize=self.bytesize,
            parity=self.parity,
            stopbits=self.stopbits,
            timeout=self.timeout
        )

    # Update settings and recreate client
    def set_new_settings(
        self,
        baudrate: int,
        port: str,
        parity: str,
        stopbits: int,
        address: int,
        bytesize: int = 8
    ) -> bool:

        # Close existing connection
        if self.client and self.client.connected:
            self.client.close()

        # Update stored settings
        self.baudrate = baudrate
        self.port = port
        self.parity = parity
        self.stopbits = stopbits
        self.bytesize = bytesize
        self.address = address

        # Recreate client
        self._create_client()

        # Attempt connection
        return self.client.connect()

    # Ensure connection exists
    def ensure_connection(self) -> bool:

        if self.client is None:
            return False

        if self.client.connected:
            return True

        return self.client.connect()

    def test_connection(self) -> int:

        if not self.ensure_connection():
            print("Failed to open serial port!")
            return -1

        try:
            result = self.client.read_holding_registers(
                address=PERSONALITY_REGISTER,
                count=1,
                device_id=self.address
            )

            if isinstance(result, ModbusIOException):
                print(f"Modbus timeout: {result}")
                return -2

            if result.isError():
                print(f"Modbus communication failed: {result}")
                return -3

            print("Modbus communication successful!")
            print(f"Personality: {result.registers[0]}")
            return 0

        except ModbusIOException as e:
            print(f"Modbus exception: {e}")
            return -2

# Used for personality reading,
    def read_register(self, register: int, reg_count: int) -> list | bool:

        try:
            if not self.ensure_connection():
                print("Failed to connect!")
                return False

            result = self.client.read_holding_registers(
                address=register,
                count=reg_count,
                device_id=self.address
            )

            if isinstance(result, ModbusIOException) or result.isError():
                print(f"Read failed: {result}")
                return False

            return list(result.registers)

        except Exception as e:
            print(f"Read exception: {e}")
            return False

    def write_register(self, register: int, value: Any) -> bool:

        try:
            if not self.ensure_connection():
                print("Failed to connect!")
                return False

            result = self.client.write_register(
                address=register,
                value=value,
                device_id=self.address
            )

            if not result.isError():
                print("Write succeeded!")
                return True

            print(f"Write failed: {result}")
            return False

        except Exception as e:
            print(f"Read exception: {e}")
            return False

    def detect_com_ports(self) -> list | None:
        try:
            if not self.ensure_connection():
                print("Failed to connect!")
                return None

            active_ports = modbus_debug.find_serial_ports()

            if active_ports:
                print("Active ports discovered! {}".format(active_ports))
                return active_ports

            print(f"No ports discovered!")
            return None

        except Exception as e:
            print(f"Read exception: {e}")
            return None