from typing import Any

import modbus_debug
from pymodbus.client import ModbusSerialClient

# "C:/Users/JacobEnoch/OneDrive - Novatec, Inc/Desktop/modpoll/modpoll/win/modpoll.exe",38400,COM5,none,1

class ModbusHandler:
    def __init__(self):
        self.client = ModbusSerialClient()
        self.baudrate = 38400   # Unlikely to change for boards
        self.port = "COM5"
        self.parity = 'N'       # Unlikely to change for boards
        self.stopbits = 1       # Unlikely to change for boards
        self.bytesize = 8       # Unlikely to change for boards
        self.address = 1        # Will change depending on # of boards + channels


    def set_new_settings(self: ModbusHandler, baudrate: int, port: str, parity: str, stopbits: int, address: int, bytesize: int = 8) -> bool:
        self.baudrate = baudrate
        self.port = port
        self.parity = parity
        self.stopbits = stopbits
        self.bytesize = bytesize
        self.address = address

        if self.client.connected:
            self.client.close()

        self.client = ModbusSerialClient(
            port=self.port,
            baudrate=self.baudrate,
            bytesize=self.bytesize,
            parity=self.parity,
            stopbits=self.stopbits,
            timeout=3
        )

        if self.client.connect():
            print("New Connection successful!")
            return True

        else:
            print("New Connection Failed!")
            return False

    def test_connection(self: ModbusHandler) -> bool:
        """client = ModbusSerialClient(
            port=self.port,
            baudrate=self.baudrate,
            bytesize=self.bytesize,
            parity=self.parity,
            stopbits=self.stopbits,
            timeout=3
        )"""

        if not self.client.connected:
            self.client.connect()

        if self.client.connected:
            result = self.client.read_holding_registers(1304, count=1, device_id=1)

            if not result.isError():
                print("Connection Test Passed!")
                print(result.registers[0])
                return True

            else:
                print("Connection Test Failed!")
                return False

        return False

# Used for personality reading,
    def read_register(self: ModbusHandler, register: int, reg_count: int) -> list|None:
        if not self.client.connected:
            self.client.connect()

        if self.client.connected:
            result = self.client.read_holding_registers(register, count=reg_count, device_id=self.address)

            if not result.isError():
                return list(result.registers)

            else:
                return None

        else:
            print("Read Personality Failed To Connect!")
            return None


    def write_register(self: ModbusHandler, register: int, reg_count: int, value: Any) -> bool:
        if not self.client.connected:
            self.client.connect()

        if self.client.connected:
            result = self.client.write_register(
                address=register,  # register number
                value=value,  # value to write
                device_id=self.address  # device address (unit ID)
            )

            if not result.isError():
                print("Write register succeeded!")
                print(result)
                return True

            elif result.isError():
                print("Write register failed!")
                print(result)
                return False

        return False


# test = ModbusHandler()

# test.test_connection()

'''

modbus_debug.scan_slaves('COM5')
modbus_debug.test_serial_port('COM5')

import pymodbus
print(pymodbus.__version__)

available = modbus_debug.find_serial_ports()
modbus_debug.detect_settings("COM5")

import pymodbus
print("PySerial version:", serial.VERSION)
print("PySerial location:", serial.__file__)
print("PyModbus version:", pymodbus.__version__)'''
