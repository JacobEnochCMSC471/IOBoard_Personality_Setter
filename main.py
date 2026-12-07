import sys
import modbus_handler
from general_functions import *
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile
from PySide6.QtGui import QPixmap

asset_dir = Path("UI/Assets")
PRESET_FILE = asset_dir / "preset.csv"


def toggle_buttons_off(buttons_list) -> None:
    for button in buttons_list:
        button.setEnabled(False)


def toggle_buttons_on(buttons_list) -> None:
    for button in buttons_list:
        button.setEnabled(True)


class PersonalitySetter(QDialog):

    def __init__(self):
        super().__init__()
        self.mbus_client = modbus_handler.ModbusHandler()

        # Read the personalities.csv file and populate the dictionary for index/name pairs.
        self.personality_dict = load_personalities(asset_dir / "personalities.csv")

        # Load the UI file
        loader = QUiLoader()
        ui_file = QFile("./ui/PersonalitySetterUI.ui", loader)
        ui_file.open(QFile.OpenModeFlag.ReadOnly)

        self.ui = loader.load(ui_file)
        ui_file.close()

        # Set pixel maps (images) for connection test status lights
        self.ui.goodConnectionOffLabel.setPixmap(QPixmap(str(asset_dir /"green_lamp_off.png")))
        self.ui.goodConnectionOnLabel.setPixmap(QPixmap(str(asset_dir /"green_lamp_on.png")))

        self.ui.warningConnectionOffLabel.setPixmap(QPixmap(str(asset_dir /"yellow_lamp_off.png")))
        self.ui.warningConnectionOnLabel.setPixmap(QPixmap(str(asset_dir /"yellow_lamp_on.png")))

        self.ui.badConnectionOffLabel.setPixmap(QPixmap(str(asset_dir /"red_lamp_off.png")))
        self.ui.badConnectionOnLabel.setPixmap(QPixmap(str(asset_dir /"red_lamp_on.png")))

        # Populate the personality combo box with current personalities
        if not self.personality_dict:
            self.ui.mainErrorMsgLabel.setText(
                "Personalities config file not found! Verify that UI/Assets/personalities.csv exists."
            )

        else:
            for key, name in self.personality_dict.items():
                self.ui.personalityComboBox.addItem(
                    f"{key}: {name}",
                    key
                )

        self.pushButtons = [
            self.ui.checkPersonalityPushButton,
            self.ui.writePersonalityPushButton,
            self.ui.readBoardFirmwareVersionPushButton,
            self.ui.testConnectionPushButton
        ]

        toggle_buttons_off(self.pushButtons)

        # Connect write personality button click to write_personality function
        self.ui.writePersonalityPushButton.clicked.connect(
            self.write_personality
        )
        # Connect load settings button click to write_comms_settings function
        self.ui.loadModbusSettingsPushButton.clicked.connect(
            self.write_comms_settings
        )
        # Connect read personality button click to read_personality function
        self.ui.checkPersonalityPushButton.clicked.connect(
            self.read_personality
        )

        # Connect test connection button click to test_modbus_connection function
        self.ui.testConnectionPushButton.clicked.connect(
            self.test_modbus_connection
        )

        # Connect read board firmware button click to read_board_firmware function
        self.ui.readBoardFirmwareVersionPushButton.clicked.connect(
            self.read_board_firmware_version
        )

        self.ui.saveModbusSettingsPresetPushButton.clicked.connect(
            self.save_settings_as_preset
        )

        self.ui.loadPresetModbusSettingsPushButton.clicked.connect(
            self.load_settings_as_preset
        )

        self.ui.detectComPortsPushButton.clicked.connect(
            self.check_com_ports
        )



    # Write a new personality value to the PERSONALITY_REGISTER of the board
    def write_personality(self) -> None:
        print("Write Personality button clicked!")

        # Get selected personality
        personality_to_write = int(self.ui.personalityComboBox.currentData())

        res = self.mbus_client.write_register(register=modbus_handler.PERSONALITY_REGISTER, value=personality_to_write)

        if res:
            self.ui.mainErrorMsgLabel.setText("Write Personality Succeeded!")

        else:
            self.ui.mainErrorMsgLabel.setText("Modbus write failed! Check wiring and connection settings.")

        return

    # Write user-defined comms settings to the class to be used later.
    def write_comms_settings(self) -> bool:
        print("Write Comms Settings button clicked!")
        self.ui.mainErrorMsgLabel.setText("")
        self.ui.currentBoardFirmwareVersionNumLabel.setText("Firmware Version")
        self.ui.currentPersonalityNumLabel.setText("Personality Number")
        self.ui.currentPersonalityTextLabel.setText("Personality Name")

        baud = int(self.ui.modBusSettingsBaudRateComboBox.currentText())
        com_port = self.ui.modBusSettingsPortComboBox.currentText()
        bit_parity = self.ui.modBusSettingsParityComboBox.currentText()

        if bit_parity == "Even":
            bit_parity = "E"

        elif bit_parity == "Odd":
            bit_parity = "O"

        else:
            bit_parity = "N"

        modbus_address = int(self.ui.modBusSettingsSpinBox.value())
        stop_bits = 1
        bytesize = 8

        test_conn = self.mbus_client.set_new_settings(baudrate=baud, port=com_port, parity=bit_parity, address=modbus_address,stopbits=stop_bits, bytesize=bytesize)

        if test_conn:
            self.ui.mainErrorMsgLabel.setText("Connection successful! Settings saved!")
            toggle_buttons_on(self.pushButtons)
            return True

        else:
            self.ui.mainErrorMsgLabel.setText("Connection unsuccessful! Verify settings and load again.")
            toggle_buttons_off(self.pushButtons)
            return False

    def read_personality(self) -> None:
        print("Read Personality button clicked!")
        self.ui.mainErrorMsgLabel.setText("")

        personality = self.mbus_client.read_register(register=1304,reg_count=1)

        if isinstance(personality, list):
            personality = personality[0]
            print(f"Personality: {personality}")
            self.ui.mainErrorMsgLabel.setText("Board personality read successfully!")

            personality_text = self.personality_dict.get(
                personality,
                "Unknown Personality"
            )

            self.ui.currentPersonalityNumLabel.setText(str(personality))
            self.ui.currentPersonalityTextLabel.setText(personality_text)

        else:
            self.ui.mainErrorMsgLabel.setText("Board personality read unsuccessfully! Verify settings/wiring and try again.")

    # Allow the user to test current modbus settings and "ping" modbus by doing a read on register 1304 (personality).
    def test_modbus_connection(self) -> None:
        self.ui.mainErrorMsgLabel.setText("")
        print("Test Modbus connection button clicked!")
        # Set all lights back to off if not already done & reset error message
        self.ui.greenLightStack.setCurrentIndex(0)
        self.ui.yellowLightStack.setCurrentIndex(0)
        self.ui.redLightStack.setCurrentIndex(0)
        self.ui.mainErrorMsgLabel.setText("")

        result = self.mbus_client.test_connection()

        # Success error code, turn on green light and display success message
        if result == 0:
            self.ui.greenLightStack.setCurrentIndex(1)
            self.ui.mainErrorMsgLabel.setText("Connection Successful!")
            # Green light ON

        # Some error happened, display the message and turn on the red light.
        elif result == -2:
            err_msg = ("Modbus connection timed out. Check wiring and settings.\n"
                       "---Typical I/O Board Settings---\n"
                       "Baud Rate: 38400\n"
                       "Com Port: Check Device Manager.\n"
                       "Parity Bit: none\n"
                       "Modbus Address: See dip switches/drawings for reference.")

            print(err_msg)
            self.ui.mainErrorMsgLabel.setText(err_msg)
            self.ui.yellowLightStack.setCurrentIndex(1)

        elif result == -1 or result == -3:
            err_msg = ("Modbus connection failed. Check wiring and settings.\n"
                       "---Typical I/O Board Settings---\n"
                       "Baud Rate: 38400\n"
                       "Com Port: Check Device Manager.\n"
                       "Parity Bit: none\n"
                       "Modbus Address: See dip switches/drawings for reference.")

            print(err_msg)
            self.ui.mainErrorMsgLabel.setText(err_msg)
            self.ui.redLightStack.setCurrentIndex(1)

    # Read board firmware version from FIRMWARE_REGISTER
    def read_board_firmware_version(self ) -> None:
        print("Read Firmware button clicked!")
        self.ui.mainErrorMsgLabel.setText("")

        result = self.mbus_client.read_register(register=modbus_handler.FIRMWARE_REGISTER,reg_count=2)

        if result:

            firmware = (result[1] << 16) | result[0]
            self.ui.currentBoardFirmwareVersionNumLabel.setText(str(firmware))
            self.ui.mainErrorMsgLabel.setText("Firmware version read successfully!")

        else:
            self.ui.mainErrorMsgLabel.setText("Personality read unsuccessfully! Verify settings/wiring and try again.")

    def save_settings_as_preset(self) -> None:
        self.ui.mainErrorMsgLabel.setText("")

        if self.mbus_client.parity == "E":
            parity = "Even"

        elif self.mbus_client.parity == "O":
            parity = "Odd"

        else:
            parity = "None"

        settings = {
            "baud": self.mbus_client.baudrate,
            "port": self.mbus_client.port,
            "parity": parity,
            "address": self.mbus_client.address,
        }

        try:
            with open(PRESET_FILE, "w", newline="") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=settings.keys())
                writer.writeheader()
                writer.writerow(settings)

            self.ui.mainErrorMsgLabel.setText("Preset saved successfully.")

        except OSError as err:
            self.ui.mainErrorMsgLabel.setText(f"Could not save preset: {err}")


    def load_settings_as_preset(self) -> None:
            self.ui.mainErrorMsgLabel.setText("")

            try:
                # Parse CSV that contains preset values
                with open(PRESET_FILE, "r",newline="") as csvfile:
                    reader = csv.DictReader(csvfile)

                    required_fields = {
                        "baud", "port", "parity", "address"
                    }

                    if not reader.fieldnames or not required_fields.issubset(reader.fieldnames):
                        raise ValueError("Preset file is missing required columns.")

                    row = next(reader, None)

                    if row is None:
                        raise ValueError("Preset file is empty.")

                    # Parse and validate values before changing the application settings
                    baud_rate = row["baud"]
                    com_port = row["port"]
                    bit_parity = row["parity"]
                    modbus_address = int(row["address"])

                # Find index so display/selection boxes can be updated with loaded values
                baud_index = self.ui.modBusSettingsBaudRateComboBox.findText(baud_rate)
                port_index = self.ui.modBusSettingsPortComboBox.findText(com_port)
                parity_index = self.ui.modBusSettingsParityComboBox.findText(bit_parity)

                # Update UI with new values that were loaded from file
                #self.ui.modPollLocationLineEdit.setText(mod_poll_path)
                self.ui.modBusSettingsBaudRateComboBox.setCurrentIndex(baud_index)
                self.ui.modBusSettingsPortComboBox.setCurrentIndex(port_index)
                self.ui.modBusSettingsParityComboBox.setCurrentIndex(parity_index)
                self.ui.modBusSettingsSpinBox.setValue(modbus_address)

                # Verify filepath and, if correct, load settings into local vars
                if self.write_comms_settings():
                    self.ui.mainErrorMsgLabel.setText("Preset loaded successfully.")

                else:
                    # Update error message label to inform user of successful load.
                    self.ui.mainErrorMsgLabel.setText("Preset not loaded successfully. Check preset.csv formatting/contents or save another preset.")

                csvfile.close()

            except FileNotFoundError:
                self.ui.mainErrorMsgLabel.setText("Preset file not found. Make sure that UI/Assets/preset.csv exists.")

            except (ValueError, KeyError) as err:
                self.ui.mainErrorMsgLabel.setText(f"Invalid preset: {err}")

            except OSError as err:
                self.ui.mainErrorMsgLabel.setText(f"Could not load preset: {err}")

    def check_com_ports(self) -> None:
        self.ui.activeComPortsListWidget.clear()

        com_ports = self.mbus_client.detect_com_ports()

        if com_ports:
            self.ui.activeComPortsListWidget.addItems(com_ports)
            self.ui.mainErrorMsgLabel.setText("ComPorts detected!")

        else:
            self.ui.mainErrorMsgLabel.setText("ComPorts not detected! Verify connections and try again.")



if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = PersonalitySetter()
    window.ui.show()

    sys.exit(app.exec())