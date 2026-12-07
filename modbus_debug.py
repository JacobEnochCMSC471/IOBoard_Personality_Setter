import time
import serial
import serial.tools.list_ports
from pymodbus.client import ModbusSerialClient


# Code pulled from https://www.pymodbus.com/docs/rtu-client#test-serial-port for debug purposes
def find_serial_ports():
    """List available serial ports."""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        print(f"{port.device}: {port.description}")
        if 'USB' in port.description or 'USB' in port.hwid:
            print(f"  (USB-to-serial adapter)")
    return [port.device for port in ports]

def detect_settings(port):
    """Try common baud/parity combinations to find a responding slave."""
    bauds = [9600, 19200, 38400, 57600, 115200]
    parities = ['N', 'E', 'O']

    for baud in bauds:
        for parity in parities:
            client = ModbusSerialClient(
                port=port, baudrate=baud, parity=parity, timeout=15
            )
            if not client.connect():
                continue
            for slave in range(1,248):
                result = client.read_holding_registers(1304, count=1, device_id=slave)

                if not result.isError():
                    print(f"Found: {baud} baud, parity={parity}, slave={slave}")
                    client.close()
                    return baud, parity, slave
            client.close()
    print("No working configuration found")
    return None

def scan_slaves(port, baudrate=38400, max_id=32):
    """Scan for responding slave devices."""
    client = ModbusSerialClient(port=port, baudrate=baudrate, timeout=0.3)
    if not client.connect():
        print("Connection failed")
        return []
    found = []
    for slave_id in range(1, max_id + 1):
        try:
            result = client.read_holding_registers(1304, count=1, device_id=slave_id)
            if not result.isError():
                found.append(slave_id)
                print(f"  Found slave {slave_id}")
        except Exception:
            pass
        time.sleep(0.05)
    client.close()
    print(f"Found {len(found)} devices: {found}")
    return found

def test_serial_port(port, baudrate=38400):
    """Verify the serial port opens and can send/receive."""
    try:
        ser = serial.Serial(port=port, baudrate=baudrate, timeout=1)
        print(f"Opened {port} at {baudrate} baud")
        # Send a Modbus read request for slave 1, register 0, count 1
        ser.write(b'\x01\x03\x00\x00\x00\x01\x84\x0A')
        time.sleep(0.1)
        if ser.in_waiting > 0:
            data = ser.read(ser.in_waiting)
            print(f"Received {len(data)} bytes: {data.hex()}")
        else:
            print("No response (check wiring and slave power)")
        ser.close()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
'''
for port in find_serial_ports():

    detect_settings(port)'''