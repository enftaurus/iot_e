# Connections: Sensors and Modules to the ETS-IoT Kit (Raspberry Pi 3)

Most devices on the ETS-IoT kit are **already on the board**: the OLED, BME280, two MCP23017 expanders (with LEDs, push buttons and buzzer) and the MCP3008 ADC. For these, you only need to know the bus and address. External sensors (ultrasonic, PIR, servo, soil moisture) plug into the kit's headers with 3 or 4 jumper wires.

## Quick reference

| # | Program | Device | Bus / interface | Address / pins | External wiring? |
|---|---|---|---|---|---|
| 1 | OLED | SSD1306 128×64 | I2C | 0x3C, reset RST = GPIO 24 | No, on board |
| 2, 3 | ZigBee | XBee module on USB adapter | USB serial (UART) | `/dev/ttyUSB0` (Pi), `COMx` (Windows), 9600 baud | Plug XBee into USB |
| 4–8 | LEDs, buttons, buzzer | MCP23017 #1 | I2C | 0x20 · LEDs pins 0–8 · buttons 9, 10 · buzzer 11 | No, on board |
| 9, 10, 18 | BME280 | Bosch BME280 | I2C | 0x76 or 0x77 | No, on board |
| 11 | Ultrasonic | HC-SR04 | Direct GPIO | TRIG = pin 16, ECHO = pin 18 | Yes, 4 wires |
| 12 | PIR | HC-SR501 type | Via MCP23017 #2 (I2C) | 0x21, OUT → GPA0 (pin 0) | Yes, 3 wires |
| 13 | Servo | SG90 type | Direct GPIO (PWM) | Signal = pin 22 | Yes, 3 wires |
| 14 | Soil moisture | Probe + module | Via MCP3008 ADC (SPI) | SPI0 CE0, channel A0 | Yes, 3 wires |
| 15–17 | Bluetooth | Pi 3 built-in radio | Bluetooth (RFCOMM) | Server Pi's MAC, port 1 | No |
| 19 | MQTT | – | Wi-Fi / LAN | test.mosquitto.org:1883 | Internet only |

**Pin numbers:** the programs that use GPIO directly (ultrasonic and servo) use `GPIO.setmode(GPIO.BOARD)`. That means **physical header pin numbers**, not BCM GPIO numbers:

| Physical (BOARD) pin | BCM GPIO | Used for |
|---|---|---|
| 3 | GPIO 2 (SDA1) | I2C data (OLED, BME280, MCP23017s) |
| 5 | GPIO 3 (SCL1) | I2C clock |
| 8 / 10 | GPIO 14 / 15 (TXD / RXD) | UART (not used; the XBee is on USB) |
| 16 | GPIO 23 | Ultrasonic TRIG |
| 18 | GPIO 24 | Ultrasonic ECHO |
| 19 / 21 / 23 / 24 | GPIO 10 / 9 / 11 / 8 | SPI MOSI / MISO / SCLK / CE0 (MCP3008) |
| 22 | GPIO 25 | Servo signal |
| 2, 4 | 5 V | Sensor power |
| 1, 17 | 3.3 V | Logic power |
| 6, 9, 14, 20, 25, 30, 34, 39 | GND | Ground |

---

## 1. OLED display (SSD1306, 128×64): `oled.py`

The OLED is mounted on the kit and wired to the Pi's **I2C bus 1** (SDA = physical pin 3, SCL = physical pin 5). It answers at I2C address **0x3C**. The legacy `Adafruit_SSD1306` driver is also given a reset pin, **RST = 24**. The driver pulses that pin low then high at start-up so the display controller begins in a known state. There is no wiring to do. If `i2cdetect -y 1` does not show `3c`, then either I2C is not enabled in `raspi-config` or the display is not seated properly.

## 2–3. ZigBee (XBee): coordinator / end device

Each XBee module sits on a USB adapter board (XBee Explorer style). An FTDI chip on the board converts USB to the XBee's UART. On the Pi, the module appears as **`/dev/ttyUSB0`**. On Windows it appears as a **COM port** (Device Manager → Ports). Both sides use **9600 baud, 8 data bits, no parity, 1 stop bit**, which is the XBee default. The radio settings (PAN ID, coordinator enable, destination address) are stored inside the XBee itself and set once using XCTU. See the README for the full XCTU procedure.

## 4–8. LEDs, push buttons and buzzer through MCP23017 (0x20)

| MCP23017 (0x20) pin | Port bit | Connected to | Mode in code |
|---|---|---|---|
| 0 – 8 | GPA0 – GPA7, GPB0 | On-board LEDs (programs use 0, 4, 8) | OUTPUT |
| 9 | GPB1 | Push button 1 | INPUT with pull-up |
| 10 | GPB2 | Push button 2 | INPUT with pull-up |
| 11 | GPB3 | Buzzer | OUTPUT |

```
Raspberry Pi 3                 MCP23017 (I2C address 0x20, on the kit)
  pin 3  SDA  -------------->  SDA
  pin 5  SCL  -------------->  SCL
  3.3 V / GND -------------->  VDD / VSS
```

The buttons are wired between the expander pin and ground, and the code turns on the chip's internal **pull-up** resistor (`mcp.pullup(pin, 1)`). So a **released button reads high (1)** and a **pressed button reads low (0)**. This is why the programs test `== 0` for "pressed".

With the legacy library, `mcp.input(pin)` returns the pin's bit value, not 0/1. A released button on pin 10 returns `1024` (2¹⁰). The fixed programs print `mcp.input(pin) >> pin` to show 0/1.

## 9, 10, 18. BME280 (temperature, pressure, humidity)

The BME280 is on the kit and shares **I2C bus 1** with the OLED and expanders. Its address is **0x76** (or **0x77** if the module's SDO pin is tied high). The programs use the kit's own driver, `BME280lib.py`, from `/home/pi/ETS_IoT KIT demo/DemoCode/BME280`. Its `readBME280All()` function returns `(temperature °C, pressure hPa, humidity %)`. No wiring is needed. Programs 10 and 18 also need the Pi to be connected to the Internet.

## 11. Ultrasonic sensor (HC-SR04): `ultra.py`

```
ETS-IoT kit                    HC-SR04
  5V        ---------------->  VCC
  RPi pin 16 (GPIO 23) ------>  TRIG
  RPi pin 18 (GPIO 24) <------  ECHO
  GND       ---------------->  GND
```

The HC-SR04 needs **5 V** to power its transmitter, so VCC goes to 5 V. TRIG is an input to the sensor: the Pi drives it with a 10 µs high pulse. ECHO is an output from the sensor and stays high for as long as the sound takes to go out and return. The bare HC-SR04 drives ECHO at **5 V**, but Pi GPIO pins only tolerate **3.3 V**. When the sensor is wired outside the kit, put a voltage divider on ECHO (for example 1 kΩ in series and 2 kΩ to ground, which gives about 3.3 V). Use the kit's labelled sensor header as the manual shows.

## 12. PIR motion sensor through MCP23017 (0x21): `pir.py`

```
ETS-IoT kit                        PIR sensor (HC-SR501 type)
  5V             --------------->  VCC
  GPA0 of MCP23017 @ 0x21 <-------  OUT
  GND            --------------->  GND
```

The PIR module runs on 5 V (it has its own 3.3 V regulator) and its OUT pin gives a **3.3 V digital high when motion is detected**. On this kit it is read through the **second** expander, at address **0x21**, on pin **GPA0** (pin 0 in code). The code reads `mcp.input(0)`: **1 = person detected**, **0 = no person**. After power-up, give the PIR **30–60 seconds** to settle before trusting its output.

## 13. Servo motor (SG90): `motor.py`

```
ETS-IoT kit                    Servo
  5V                 ------->  Red    (VCC, +5 V)
  RPi pin 22 (GPIO 25) ----->  Orange (signal / PWM)  - some servos use yellow or white
  GND                ------->  Brown  (GND)           - some servos use black
```

The servo motor draws its current from the **5 V** line, not from the GPIO pin. The GPIO pin only supplies a low-current PWM **control signal**. Always connect the servo's ground to the Pi's ground, so the signal has a common reference.

## 14. Soil moisture sensor through MCP3008 (ADC): `soil.py`

```
ETS-IoT kit                    Soil moisture module
  5V             ------------>  VCC
  GND            ------------>  GND
  A0 (MCP3008 CH0) <---------  AO (analog output)
```

The probe gives an **analog voltage**. The Raspberry Pi has **no built-in ADC**, so the kit routes the signal into an **MCP3008**. This is a 10-bit, 8-channel analog-to-digital converter connected to the Pi over **SPI** (port 0, device 0 → `/dev/spidev0.0`: MOSI pin 19, MISO pin 21, SCLK pin 23, CE0 pin 24). `mcp.read_adc(0)` reads channel A0 and returns 0–1023. SPI must be enabled in `raspi-config`.

## 15–17. Bluetooth (two Pis)

No wiring. The Raspberry Pi 3 has a built-in Bluetooth 4.1 radio (Classic and Low Energy), on the same chip as Wi-Fi. The two Pis are paired with `bluetoothctl`. The server (`LL.py`) listens on **RFCOMM channel 1**. The client (`CLIENT.py`) connects to the **server Pi's Bluetooth MAC address**, which you find with `hciconfig` or the scan in `pair.sh`.

## 18–19. MQTT

No wiring. The Pi needs Internet access to reach the public broker **test.mosquitto.org** on **TCP port 1883**. Some college networks block port 1883. If the subscriber never prints "connected", try a phone hotspot.
