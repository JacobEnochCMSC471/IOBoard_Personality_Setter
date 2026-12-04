import sys
import os
import subprocess
import re

from pymodbus.client import ModbusSerialClient

import modbus_handler

from general_functions import *
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile
from PySide6.QtGui import QPixmap

FIRMWARE_REGISTER = 1100
PERSONALITY_REGISTER = 1304

SCRIPT_DIR = Path("Scripts")
BASH_SCRIPT = SCRIPT_DIR / "action_runner.sh"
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

        self.mod_poll_path = self.baud_rate = self.com_port = self.bit_parity = self.modbus_address = ""

        # Read the personalities.csv file and populate the dictionary for index/name pairs.
        self.personality_dict = load_personalities(asset_dir / "personalities.csv")

        self.mbus_client = modbus_handler.ModbusHandler()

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

    # Write a new personality value to the PERSONALITY_REGISTER of the board
    def write_personality(self) -> None:
        print("Write Personality button clicked!")

        # Get selected personality
        personality_to_write = int(self.ui.personalityComboBox.currentData())

        res = self.mbus_client.write_register(register=1304, value=personality_to_write)

        if res:
            self.ui.mainErrorMsgLabel.setText("Write Personality Succeeded!")

        else:
            self.ui.mainErrorMsgLabel.setText("Modbus write failed! Check wiring and connection settings.")

        return
        '''try:
            # Execute Bash script
            result = subprocess.run(
                [
                    "bash",
                    str(BASH_SCRIPT),
                    "write_personality",
                    self.mod_poll_path,
                    self.baud_rate,
                    self.com_port,
                    self.bit_parity,
                    self.modbus_address,
                    personality_to_write
                ],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )

            if result.returncode == 0:
                return

            else:
                print(result.stderr)
                self.ui.mainErrorMsgLabel.setText(result.stderr)

        except subprocess.TimeoutExpired:
            print("Write personality timeout!")
            err_msg = ("Timeout after personality write occurred.\n"
                       "Board will reboot automatically after a new personality is loaded.\n"
                       "To verify successful write, read personality after board reboots.")
            self.ui.mainErrorMsgLabel.setText(err_msg)
'''


    # Write user-defined comms settings to the class to be used later.
    def write_comms_settings(self) -> bool:
        print("Write Comms Settings button clicked!")
        self.ui.mainErrorMsgLabel.setText("")
        self.ui.currentBoardFirmwareVersionNumLabel.setText("Firmware Version")
        self.ui.currentPersonalityNumLabel.setText("Personality Number")
        self.ui.currentPersonalityTextLabel.setText("Personality Name")

        #temp_path = self.ui.modPollLocationLineEdit.text().strip('"').strip("'")
        '''
        if os.path.isfile(temp_path):
            self.mod_poll_path = temp_path
            toggle_buttons_on(self.pushButtons)

        else:
            # Display error message and turn off buttons to prevent errors if filepath is wrong.
            self.ui.mainErrorMsgLabel.setText("File does not exist!\nCheck ModPoll.exe filepath.")
            toggle_buttons_off(self.pushButtons)
            return False'''

        self.baud_rate = int(self.ui.modBusSettingsBaudRateComboBox.currentText())
        self.com_port = self.ui.modBusSettingsPortComboBox.currentText()
        self.bit_parity = self.ui.modBusSettingsParityComboBox.currentText()
        self.modbus_address = int(self.ui.modBusSettingsSpinBox.value())

        self.ui.mainErrorMsgLabel.setText("Settings Saved!")

        return True

    def read_personality(self) -> None:
        print("Read Personality button clicked!")
        self.ui.mainErrorMsgLabel.setText("")
        personality = -1
        # Execute Bash script
        result = subprocess.run(
            [
                "bash",
                str(BASH_SCRIPT),
                "read_personality",
                self.mod_poll_path,
                self.baud_rate,
                self.com_port,
                self.bit_parity,
                self.modbus_address
            ],
            capture_output=True,
            text=True,
            timeout=2,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        if result.returncode == 0:
            match = re.search(r"\[1304]:\s*(\d+)", result.stdout)

            if match:
                personality = int(match.group(1))

            print(f"Personality: {personality}")
            self.ui.mainErrorMsgLabel.setText("Board personality read successfully!")

        else:
            print(result.stderr)
            self.ui.mainErrorMsgLabel.setText(result.stderr)
            return

        # personality_text = self.personality_dict[personality]

        personality_text = self.personality_dict.get(
            personality,
            "Unknown Personality"
        )

        self.ui.currentPersonalityNumLabel.setText(str(personality))
        self.ui.currentPersonalityTextLabel.setText(personality_text)

    # Allow the user to test current modbus settings and "ping" modbus by doing a read on register 1304 (personality).
    def test_modbus_connection(self) -> None:
        self.ui.mainErrorMsgLabel.setText("")
        print("Test Modbus connection button clicked!")
        # Set all lights back to off if not already done & reset error message
        self.ui.greenLightStack.setCurrentIndex(0)
        self.ui.yellowLightStack.setCurrentIndex(0)
        self.ui.redLightStack.setCurrentIndex(0)
        self.ui.mainErrorMsgLabel.setText("")

        # Call the shell script action_runner with the parameters to try connecting via modbus.
        try:
            result = subprocess.run(
                [
                    "bash",
                    str(BASH_SCRIPT),
                    "read_personality",
                    self.mod_poll_path,
                    self.baud_rate,
                    self.com_port,
                    self.bit_parity,
                    self.modbus_address
                ],
                capture_output=True,
                text=True,
                timeout=2,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            # Success error code, turn on green light and display success message
            if result.returncode == 0:
                self.ui.greenLightStack.setCurrentIndex(1)
                self.ui.mainErrorMsgLabel.setText("Connection Successful!")
                # Green light ON

            # Some error happened, display the message and turn on the red light.
            elif result.returncode != 0:
                error_msg = result.stderr
                print(error_msg)
                self.ui.mainErrorMsgLabel.setText(error_msg)
                self.ui.redLightStack.setCurrentIndex(1)

        # Modbus timeout error occurred, indicating that likely port was opened but incorrect settings. Turn yellow on.
        except subprocess.TimeoutExpired:
            print("Modbus connection timed out")

            err_msg = ("Modbus connection timed out. Check wiring and settings.\n"
                       "---Typical I/O Board Settings---\n"
                       "Baud Rate: 38400\n"
                       "Com Port: Check Device Manager.\n"
                       "Parity Bit: none\n"
                       "Modbus Address: See dip switches/drawings for reference.")

            self.ui.yellowLightStack.setCurrentIndex(1)
            self.ui.mainErrorMsgLabel.setText(err_msg)

        # Any other exception: show the error and turn on red light.
        except Exception as e:
            self.ui.mainErrorMsgLabel.setText(str(e))
            self.ui.redLightStack.setCurrentIndex(1)

    # Read board firmware version from FIRMWARE_REGISTER
    def read_board_firmware_version(self ) -> None:
        print("Read Firmware button clicked!")
        self.ui.mainErrorMsgLabel.setText("")
        firmware_ver = ""

        # Execute Bash script - call action_runner.sh with parameters to run read_firmware_version case.
        result = subprocess.run(
            [
                "bash",
                str(BASH_SCRIPT),
                "read_firmware_version",
                self.mod_poll_path,
                self.baud_rate,
                self.com_port,
                self.bit_parity,
                self.modbus_address
            ],
            capture_output=True,
            text=True,
            timeout=2,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        # If successful, find the exact line that contains [1100]. Firmware version returned here.
        if result.returncode == 0:
            match = re.search(r"\[1100]:\s*(\d+)", result.stdout)

            # Grab the first match (there should only be one)
            if match:
                firmware_ver = match.group(1)

            print(f"Firmware Version: {firmware_ver}")
            self.ui.mainErrorMsgLabel.setText("Board firmware version read successfully!")

        else:
            print(result.stderr)
            self.ui.mainErrorMsgLabel.setText(result.stderr)

        # Set the UI label to display the firmware version
        self.ui.currentBoardFirmwareVersionNumLabel.setText(str(firmware_ver))

    def save_settings_as_preset(self) -> None:
        self.ui.mainErrorMsgLabel.setText("")

        settings = {
            "modpoll_loc": self.mod_poll_path,
            "baud": self.baud_rate,
            "port": self.com_port,
            "parity": self.bit_parity,
            "address": self.modbus_address,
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
                        "modpoll_loc", "baud", "port", "parity", "address"
                    }

                    if not reader.fieldnames or not required_fields.issubset(reader.fieldnames):
                        raise ValueError("Preset file is missing required columns.")

                    row = next(reader, None)

                    if row is None:
                        raise ValueError("Preset file is empty.")

                    # Parse and validate values before changing the application settings
                    mod_poll_path = row["modpoll_loc"]
                    baud_rate = row["baud"]
                    com_port = row["port"]
                    bit_parity = row["parity"]
                    modbus_address = int(row["address"])

                    csvfile.close()

                # Find index so display/selection boxes can be updated with loaded values
                baud_index = self.ui.modBusSettingsBaudRateComboBox.findText(baud_rate)
                port_index = self.ui.modBusSettingsPortComboBox.findText(com_port)
                parity_index = self.ui.modBusSettingsParityComboBox.findText(bit_parity)

                # Update UI with new values that were loaded from file
                self.ui.modPollLocationLineEdit.setText(mod_poll_path)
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


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = PersonalitySetter()
    window.ui.show()

    sys.exit(app.exec())