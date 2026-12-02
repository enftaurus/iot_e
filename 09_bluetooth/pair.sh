#!/bin/bash
# Program 15 - Bluetooth M2M pairing step - run on BOTH Pis:  bash pair.sh
# Note the SERVER Pi's MAC address from the scan list - it goes into CLIENT.py
{
      echo "power on"
      sleep 1
      echo "agent on"
      sleep 1
      echo "default-agent"
      sleep 1
      echo "discoverable on"
      sleep 1
      echo "scan on"
      sleep 1
      sleep 20
} | bluetoothctl
