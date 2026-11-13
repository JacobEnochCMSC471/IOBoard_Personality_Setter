#!/bin/bash

PERSONALITY_REGISTER=1304
FIRMWARE_VER_REGISTER=1100

# Find the directory containing this script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Load existing functions
source "$SCRIPT_DIR/ioboard-funs.sh"

# Read the requested action
ACTION=$1

case "$ACTION" in

    write_personality)
    echo "Entered write_personality case" >&2

    export MODPOLL="$2"
    export BAUDRATE="$3"
    export COMPORT="$4"
    export PARITY="$5"
    export MODBUS_ADDRESS="$6"

    echo "Communication settings loaded" >&2
    echo "Personality argument: $7" >&2

    declare -f set_personality

    echo "About to call set_personality" >&2

    set_personality "$7"

    echo "Finished calling set_personality" >&2

    exit $?
    ;;

    read_personality)
      export MODPOLL="$2"
      export BAUDRATE="$3"
      export COMPORT="$4"
      export PARITY="$5"
      export MODBUS_ADDRESS="$6"

      modbus_poll $PERSONALITY_REGISTER 1 "4"
      exit $?
    ;;

    read_firmware_version)
      export MODPOLL="$2"
      export BAUDRATE="$3"
      export COMPORT="$4"
      export PARITY="$5"
      export MODBUS_ADDRESS="$6"

      modbus_poll $FIRMWARE_VER_REGISTER 2 "4:i32"
      exit $?
    ;;
    *)
      echo "Unknown command: $ACTION"
      exit 1
      ;;

esac