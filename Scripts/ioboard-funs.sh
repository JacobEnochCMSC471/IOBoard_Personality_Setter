#!/bin/bash

#. ioboard-lib.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/ioboard-lib.sh"
: <<'EOF'
read_common_output_registers()
{
	echo "COMMON OUTPUT REGISTERS"
	modbus_read_values $OUTPUT_REGISTERS_COMMON 14 "4:i32"
}

read_heater_registers()
{
	echo "HEATER OUTPUT REGISTERS"
	#do_modpoll -1 -a $MODBUS_ADDRESS -r $OUTPUT_REGISTERS_HEATER -c 11 -b 38400 -p none -o 5.0 -0 -t 4:i32 $COMPORT 
	modbus_poll $OUTPUT_REGISTERS_HEATER 11 "4:i32" 
}

read_common_input_registers()
{
	echo "COMMON INPUT REGISTERS"
	#do_modpoll -1 -a $MODBUS_ADDRESS -r $INPUT_REGISTERS_COMMON -c 5 -b 38400 -p none -o 5.0 -0 $COMPORT 
	modbus_poll $INPUT_REGISTERS_COMMON 5 
}

read_heater_input_registers()
{
	echo "HEATER INPUT REGISTERS"
	#do_modpoll -1 -a $MODBUS_ADDRESS -r $INPUT_REGISTERS_HEATER -c 22 -b 38400 -p none -o 5.0 -0 $COMPORT 
	modbus_poll $INPUT_REGISTERS_HEATER 22
}

read_station_input_registers()
{
	echo "STATION INPUT REGISTERS" >&2
	#do_modpoll -1 -a $MODBUS_ADDRESS -r $INPUT_REGISTERS_STATION -c 14 -b 38400 -p none -o 5.0 -0 $COMPORT 
	modbus_poll $INPUT_REGISTERS_STATION 14
}

read_heater_setpoints()
{
	#setpoints=$(do_modpoll -1 -a $MODBUS_ADDRESS -r 2001 -c 3 -b 38400 -p none -o 5.0 -0 $COMPORT  | fgrep "[" | tr -d " " | awk -F : '{print $2}' | tr "\n" " ")
	#echo "$setpoints"
	modbus_read_values 2001 3
}

set_heater_setpoints()
{
	#do_modpoll -a $MODBUS_ADDRESS -r 2001 -b 38400 -p none -o 5.0 -0 $COMPORT 6000 6500 7000
	#do_modpoll -a $MODBUS_ADDRESS -r 2001 -b 38400 -p none -o 5.0 -0 $COMPORT $@
	modbus_set_single_reg_values 2001 "$@"
}

set_heater1_pids()
{
	local register=$1

	modbus_set_single_reg_values 2010 "$@"
}

read_initial_registers() {
	echo "READ COMMON OUTPUT REGISTERS" >&2
	read_common_output_registers
	read_common_input_registers
	read_heater_registers
	read_heater_input_registers
	read_station_input_registers
}
EOF

