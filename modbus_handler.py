from typing import Any
from pymodbus.client import ModbusSerialClient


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

        if self.client.connected:
            return True

        return self.client.connect()

    def test_connection(self: ModbusHandler) -> bool:

        if not self.client.connected:
            if not self.client.connect():
                print("Failed to open serial port!")
                return False

        try:
            result = self.client.read_holding_registers(
                address=1304,
                count=1,
                device_id=self.address
            )

            if not result.isError():
                print("Modbus communication successful!")
                print(f"Personality: {result.registers[0]}")
                return True

            else:
                print(f"Modbus communication failed: {result}")
                return False

        except Exception as e:
            print(f"Modbus exception: {e}")
            return False

# Used for personality reading,
    def read_register(self, register: int, reg_count: int) -> list | None:

        if not self.ensure_connection():
            print("Failed to connect!")
            return None

        result = self.client.read_holding_registers(
            address=register,
            count=reg_count,
            device_id=self.address
        )

        if not result.isError():
            return list(result.registers)

        print(f"Read failed: {result}")
        return None

    def write_register(self, register: int, value: Any) -> bool:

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


test = ModbusHandler()
test.test_connection()
test.write_register(register=1304, value=3)
test.test_connection()


"""modbus_debug.scan_slaves('COM5')
modbus_debug.test_serial_port('COM5')

import pymodbus
print(pymodbus.__version__)

available = modbus_debug.find_serial_ports()
modbus_debug.detect_settings("COM5")"""
'''
import pymodbus
print("PySerial version:", serial.VERSION)
print("PySerial location:", serial.__file__)
print("PyModbus version:", pymodbus.__version__)'''
