#!/bin/bash
# Pre-exam check for the ETS-IoT kit Raspberry Pi.  Run:  bash check_pi.sh
# Changes nothing - it only looks. Every FAIL line says what to do.

ok=0; bad=0
pass() { echo "  PASS  $1"; ok=$((ok+1)); }
fail() { echo "  FAIL  $1"; echo "        -> $2"; bad=$((bad+1)); }

LEGACY=/home/pi/Adafruit-Raspberry-Pi-Python-Code-legacy/Adafruit_MCP230xx
BME="/home/pi/ETS_IoT KIT demo/DemoCode/BME280"

py_has() {   # py_has <python> <program numbers> <import statement>
    if $1 -c "import sys; sys.path.append('$LEGACY'); sys.path.append('$BME'); $3" >/dev/null 2>&1; then
        pass "$1  $3   (programs $2)"
    else
        fail "$1  $3   (programs $2)" "missing for $1 - install it for THIS python (sudo pip / sudo apt), or run the program with the other python"
    fi
}

echo "== Python interpreters"
python  -c "import sys; assert sys.version_info[0]==2" 2>/dev/null && pass "python  = $(python -V 2>&1)" || fail "python is not Python 2" "the Python-2 programs need 'python' (2.7)"
python3 -c "import sys" 2>/dev/null && pass "python3 = $(python3 -V 2>&1)" || fail "python3 missing" "sudo apt install python3"

echo "== Libraries for Python 2 programs (run with: python file.py)"
py_has python "1"        "import Adafruit_SSD1306, PIL"
py_has python "4-8, 12"  "from Adafruit_MCP230xx import Adafruit_MCP230XX"
py_has python "4-8, 12"  "import smbus"
py_has python "11"       "import RPi.GPIO"
py_has python "16, 17"   "import bluetooth"
py_has python "18"       "import paho.mqtt.publish, BME280lib"
py_has python "Zigbee"   "import serial"

echo "== Libraries for Python 3 programs (run with: python3 file.py)"
py_has python3 "2, 3, Zigbee" "import serial; serial.Serial.read_until"
py_has python3 "9, 10"   "import BME280lib, urllib.request"
py_has python3 "13"      "import RPi.GPIO"
py_has python3 "14"      "import Adafruit_MCP3008, Adafruit_GPIO.SPI"
py_has python3 "19"      "import paho.mqtt.client"

echo "== Kit folders"
[ -f "$LEGACY/Adafruit_MCP230xx.py" ] && pass "$LEGACY" || fail "legacy Adafruit library folder not found" "find it with: find /home/pi -name Adafruit_MCP230xx.py  and fix the sys.path line"
[ -f "$BME/BME280lib.py" ] && pass "$BME/BME280lib.py" || fail "BME280lib.py not found" "find it with: find /home/pi -name 'BME280lib*'  and fix the path line"

echo "== I2C devices (need: 20, 21 = MCP23017, 3c = OLED, 76/77 = BME280)"
if command -v i2cdetect >/dev/null && [ -e /dev/i2c-1 ]; then
    scan=$(i2cdetect -y 1 2>/dev/null)
    for a in 20 21 3c; do echo "$scan" | grep -qw "$a" && pass "I2C 0x$a found" || fail "I2C 0x$a not found" "check the kit board / OLED is connected and powered"; done
    echo "$scan" | grep -qwE "76|77" && pass "I2C BME280 (0x76/0x77) found" || fail "BME280 not on I2C" "check the BME280 module"
else
    fail "I2C bus not enabled" "sudo raspi-config -> Interface Options -> I2C -> Enable, then reboot"
fi

echo "== SPI (program 14, MCP3008)"
[ -e /dev/spidev0.0 ] && pass "/dev/spidev0.0 present" || fail "SPI not enabled" "sudo raspi-config -> Interface Options -> SPI -> Enable, then reboot"

echo "== ZigBee XBee on USB (programs 2, 3)"
if ls /dev/ttyUSB* >/dev/null 2>&1; then
    pass "serial port(s): $(ls /dev/ttyUSB* | tr '\n' ' ')"
    [ -w /dev/ttyUSB0 ] && pass "/dev/ttyUSB0 is writable by $(whoami)" || fail "no permission on /dev/ttyUSB0" "sudo usermod -aG dialout $(whoami) then log out/in, or run with sudo"
    ls /dev/ttyUSB* | grep -qx /dev/ttyUSB0 || fail "XBee is not ttyUSB0" "change port='/dev/ttyUSB0' in the code to the port listed above"
else
    fail "no /dev/ttyUSB* - XBee not plugged in" "plug the XBee USB board into the Pi and run again"
fi

echo "== Bluetooth (programs 15-17)"
if command -v hciconfig >/dev/null && hciconfig 2>/dev/null | grep -q "UP RUNNING"; then
    pass "Bluetooth adapter up - this Pi's MAC: $(hciconfig | grep -o '\([0-9A-F]\{2\}:\)\{5\}[0-9A-F]\{2\}' | head -1)  (put the SERVER Pi's MAC in CLIENT.py)"
else
    fail "Bluetooth adapter not up" "sudo hciconfig hci0 up   (and: sudo rfkill unblock bluetooth)"
fi

echo "== Internet (programs 10, 18, 19)"
net() { python3 -c "import socket; socket.create_connection(('$1', $2), 5)" >/dev/null 2>&1; }
net api.thingspeak.com 80 && pass "api.thingspeak.com:80 reachable" || fail "cannot reach ThingSpeak" "connect the Pi to Wi-Fi / LAN with Internet"
net test.mosquitto.org 1883 && pass "test.mosquitto.org:1883 reachable" || fail "cannot reach the MQTT broker" "college network may block port 1883 - try a phone hotspot"

echo
echo "Result: $ok passed, $bad failed"
