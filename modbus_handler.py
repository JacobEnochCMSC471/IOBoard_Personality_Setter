import modbus_debug
import serial.tools.list_ports
from pymodbus.client import ModbusSerialClient

# "C:/Users/JacobEnoch/OneDrive - Novatec, Inc/Desktop/modpoll/modpoll/win/modpoll.exe",38400,COM5,none,1

class modbus_handler:
    def __init__(self):
        self.baudrate = 38400   # Unlikely to change for boards
        self.port = "COM5"
        self.parity = 'N'       # Unlikely to change for boards
        self.stopbits = 1       # Unlikely to change for boards
        self.bytesize = 8       # Unlikely to change for boards


    def set_new_settings(self: modbus_handler, baudrate: int, port: str, parity: str, stopbits: int, bytesize: int) -> None:
        self.baudrate = baudrate
        self.port = port
        self.parity = parity
        self.stopbits = stopbits
        self.bytesize = bytesize


    def test_connection(self: modbus_handler) -> None:
        client = ModbusSerialClient(
            port=self.port,
            baudrate=self.baudrate,
            bytesize=self.bytesize,
            parity=self.parity,
            stopbits=self.stopbits,
            timeout=3
        )

        if client.connect():
            result = client.read_holding_registers(1304, count=1, device_id=1)

            if not result.isError():
                print(result.registers)

            client.close()
        else:
            print("Connection failed")


test = modbus_handler()

test.test_connection()

'''modbus_debug.scan_slaves('COM5')
modbus_debug.test_serial_port('COM5')

import pymodbus
print(pymodbus.__version__)

available = modbus_debug.find_serial_ports()
modbus_debug.detect_settings("COM5")

import pymodbus
print("PySerial version:", serial.VERSION)
print("PySerial location:", serial.__file__)
print("PyModbus version:", pymodbus.__version__)'''
