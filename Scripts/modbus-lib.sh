#!/bin/bash

MODPOLL="${MODPOLL:-$MODBUS_LIB_DIR/modpoll.exe}"
BAUDRATE="${BAUDRATE:-38400}"
COMPORT="${COMPORT:-COM9}"
PARITY="${PARITY:-none}"
MODBUS_ADDRESS="${MODBUS_ADDRESS:-3}"

do_modpoll() {

    echo "Executing: $MODPOLL $*"

    "$MODPOLL" "$@"

    local result=$?

    echo "ModPoll exit code: $result" >&2

    return $result
}

modbus_poll() {
	local register=$1
	local count=$2
	local datatype=$3
	local type_option=""

	if [ -z "$count" ]; then
		count=1
	fi
	if [ -n "$datatype" ]; then
		type_option="-t $datatype"
	fi
	do_modpoll -1 -a $MODBUS_ADDRESS -r $register -c $count -b $BAUDRATE -p $PARITY $type_option -o 5.0 -0 $COMPORT
}


