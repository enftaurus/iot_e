# IoT Lab: Theory for Every Experiment

This file covers the theory behind every program in this repo, plus the topics expected in the external (BLE, LoRa, MQTT vs HTTP, ThingSpeak, Raspberry Pi OS…). The ZigBee chapter is a summary. The full ZigBee theory is in [`02_zigbee/THEORY.md`](02_zigbee/THEORY.md). For quick-answer practice, see [`VIVA_QUESTIONS.md`](VIVA_QUESTIONS.md). For wiring, see [`CONNECTIONS.md`](CONNECTIONS.md).

## Contents

1. [Internet of Things: the big picture](#1-internet-of-things-the-big-picture)
2. [Raspberry Pi](#2-raspberry-pi)
3. [Communication buses: I2C, SPI, UART, PWM](#3-communication-buses-i2c-spi-uart-pwm)
4. [OLED display (SSD1306)](#4-oled-display-ssd1306): program 1
5. [ZigBee](#5-zigbee): programs 2, 3
6. [MCP23017 I/O expander, LEDs, buttons, buzzer](#6-mcp23017-io-expander-leds-push-buttons-and-buzzer): programs 4–8
7. [BME280 environmental sensor](#7-bme280-temperature-pressure-and-humidity-sensor): program 9
8. [ThingSpeak and HTTP](#8-thingspeak-cloud-platform-and-http): program 10
9. [Ultrasonic sensor HC-SR04](#9-ultrasonic-sensor-hc-sr04): program 11
10. [PIR motion sensor](#10-pir-passive-infrared-motion-sensor): program 12
11. [Servo motor](#11-servo-motor): program 13
12. [Soil moisture sensor, analog vs digital, MCP3008](#12-soil-moisture-sensor-analog-vs-digital-output-and-the-mcp3008-adc): program 14
13. [Bluetooth Classic and BLE](#13-bluetooth-classic-and-bluetooth-low-energy-ble): programs 15–17
14. [MQTT](#14-mqtt): programs 18, 19
15. [MQTT vs HTTP](#15-mqtt-vs-http)
16. [LoRa and LoRaWAN](#16-lora-and-lorawan)
17. [Comparing the wireless technologies](#17-comparing-the-wireless-technologies)

---

## 1. Internet of Things: the big picture

The **Internet of Things (IoT)** is the network of physical objects ("things") that carry sensors, actuators, processing and communication. These objects can collect data about the physical world, share it over a network, and act on it with little or no human involvement. A smart irrigation system is a typical example. A soil moisture sensor measures the soil. A small computer such as a Raspberry Pi reads the value and sends it to a cloud platform like ThingSpeak. The cloud stores and graphs it, and when the soil is too dry a pump is switched on automatically. Every experiment in this lab is one piece of such a system.

IoT systems are usually described in **layers**:

| Layer | What it does | Examples in this lab |
|---|---|---|
| **Perception / sensing layer** | Sensors measure the physical world. Actuators change it | BME280, HC-SR04, PIR, soil probe · LEDs, buzzer, servo, OLED |
| **Network / transport layer** | Moves data between devices and to the Internet | ZigBee, Bluetooth, Wi-Fi, LoRa, I2C/SPI on the board |
| **Processing / middleware layer** | Stores, filters and analyses data. Brokers messages | Raspberry Pi, MQTT broker (Mosquitto), ThingSpeak's MATLAB analysis |
| **Application layer** | What the user sees and uses | ThingSpeak charts, dashboards, phone apps, alerts |

IoT protocols are chosen by trading off **range, data rate, power, cost and network size**. Bluetooth/BLE and ZigBee cover short range (a room or building) at low power. Wi-Fi covers short range at high data rate but uses more power. LoRa covers kilometres at very low power but carries very little data. On top of the radio, application protocols such as **MQTT** (publish/subscribe, lightweight) and **HTTP** (request/response, web standard) carry the actual messages.

## 2. Raspberry Pi

### What it is

The Raspberry Pi is a **single-board computer (SBC)**: a complete computer built on one small circuit board. It is **not a microcontroller**. The kit uses a **Raspberry Pi 3 Model B**, which has:

| Part | Raspberry Pi 3 Model B |
|---|---|
| SoC (system on chip) | Broadcom **BCM2837**, quad-core **ARM Cortex-A53**, 64-bit, **1.2 GHz** |
| RAM | **1 GB** LPDDR2 |
| Storage | **microSD card** (holds the operating system) |
| Wireless | **Wi-Fi 802.11n (2.4 GHz)** and **Bluetooth 4.1 + BLE**, on the same chip |
| Wired | 10/100 Ethernet, **4 × USB 2.0**, full-size HDMI, 3.5 mm audio/video |
| Expansion | **40-pin GPIO header**, CSI camera connector, DSI display connector |
| Power | 5 V, 2.5 A via micro-USB |

### Single-board computer vs microcontroller

A **microcontroller** (MCU), such as the ATmega328P in an Arduino Uno or the RP2040 in the Raspberry Pi **Pico**, is a single chip holding a small CPU (tens of MHz), a few KB of RAM, flash memory for one program, and peripherals like ADCs and timers. It runs **one program directly on the hardware, with no operating system**. It starts in milliseconds, uses very little power, and gives precise real-time timing.

An **SBC** like the Raspberry Pi 3 has a **microprocessor** (a much faster multi-core CPU) with external RAM measured in GB. It runs a **full operating system** (Linux), so it can multitask, run Python, host a web server, use Wi-Fi, and drive a desktop on HDMI. In exchange, it takes tens of seconds to boot, uses more power, can be corrupted if the power is pulled suddenly, and is **not hard real-time**, because Linux may pause your program at any moment. It also has **no built-in ADC**, which is why the soil sensor needs the MCP3008. In IoT, MCUs usually sit at the sensor end and SBCs act as **gateways/edge computers**, which is the role the Pi plays in this lab.

### Operating systems for the Raspberry Pi

The Pi boots whatever OS is written on the microSD card, normally with the **Raspberry Pi Imager** tool (older kits used **NOOBS**). Options include:

- **Raspberry Pi OS** (formerly **Raspbian**). The official Debian-based Linux. The kit runs an older release (Raspbian Stretch, 2018), which is why it has Python 2.7 and 3.5.
- **Ubuntu** (Server, Desktop and Ubuntu Core for IoT).
- **Windows 10 IoT Core**, a cut-down Windows for Pi 2/3 that runs one app and has no desktop.
- **LibreELEC / OSMC** (Kodi media centres), **RetroPie / Recalbox** (retro gaming).
- **Kali Linux** (security testing), **DietPi** (very lightweight), **Manjaro ARM**, **Arch Linux ARM**, **FreeBSD**, **RISC OS** (the original ARM desktop OS).
- **Android-based builds** (e.g. LineageOS, unofficial) and **Chromium OS** variants (FydeOS).

### GPIO

The 40-pin header carries **26 general-purpose input/output (GPIO)** pins plus 3.3 V, 5 V and ground pins. GPIO pins work at **3.3 V logic and are not 5 V tolerant**. Feeding 5 V into one can damage the Pi, which is why a 5 V signal such as the HC-SR04 ECHO needs a voltage divider. Some pins have special functions: I2C (GPIO 2/3), SPI (GPIO 9/10/11 + CE0/CE1), UART (GPIO 14/15) and hardware PWM (GPIO 12/13/18/19). In Python, `RPi.GPIO` can number pins two ways. `GPIO.BOARD` uses physical header positions (this lab: TRIG 16, ECHO 18, servo 22). `GPIO.BCM` uses the chip's GPIO numbers.

## 3. Communication buses: I2C, SPI, UART, PWM

**I2C (Inter-Integrated Circuit)** is a two-wire bus. **SDA** carries data and **SCL** carries the clock. Many devices share the same two wires, and each has a 7-bit **address**. The master (the Pi) starts every transfer by sending the address of the device it wants. On this kit, the OLED (0x3C), BME280 (0x76/0x77) and both MCP23017 expanders (0x20, 0x21) all share I2C bus 1. `i2cdetect -y 1` lists every address that answers. I2C is slow (100–400 kHz typically) but needs only two pins for many devices.

**SPI (Serial Peripheral Interface)** uses four wires: **MOSI** (master out, slave in), **MISO** (master in, slave out), **SCLK** (clock) and **CS/CE** (chip select, one per device). It is **full-duplex** (data flows both ways at once), much faster than I2C (MHz range) and has no addressing. A device is selected by pulling its chip-select line low. The MCP3008 ADC uses SPI.

**UART (serial port)** sends data on **TX** and receives on **RX**, with no shared clock. Both sides agree on a **baud rate** (9600 for the XBee), plus data bits, parity and stop bits ("9600 8N1"). A USB-to-UART chip (FTDI) on the XBee adapter makes the XBee appear as `/dev/ttyUSB0` on Linux or `COMx` on Windows.

**PWM (Pulse Width Modulation)** produces a square wave whose **duty cycle**, the percentage of each period spent high, can be changed. It is used to dim LEDs, control motor speed, and set a servo's angle.

## 4. OLED display (SSD1306)

**OLED** stands for **Organic Light-Emitting Diode**. Each pixel is a tiny organic LED that **makes its own light**, so the display needs **no backlight**. That gives true blacks, high contrast, a wide viewing angle, readability in the dark, and low power when most pixels are off. The kit's module is a **0.96-inch, 128 × 64 pixel, monochrome** display driven by the **SSD1306** controller chip. It talks to the Pi over **I2C at address 0x3C** (the module can also be wired for SPI).

The SSD1306 holds a **1 KB display RAM** (128 × 64 bits = 8192 bits = 1024 bytes). That RAM is organised as **8 "pages" of 8 pixel rows**. Each byte sets one 8-pixel vertical column within a page. The program never draws pixels on the display directly. It uses the **Python Imaging Library (PIL)**:

1. `Image.new('1', (128, 64))` creates a blank **1-bit** (black/white) image in the Pi's memory.
2. `ImageDraw.Draw(image)` gives a drawing object. `draw.rectangle(...)` clears it and `draw.text((x, y), 'Hello...', font=font, fill=255)` writes text using `ImageFont.load_default()`.
3. `disp.image(image)` converts the picture into the SSD1306's page format, and `disp.display()` sends all 1024 bytes over I2C.
4. `disp.begin()` initialises the controller (turns on its internal charge pump and the panel). `disp.clear()` + `disp.display()` blank the screen. `RST = 24` is a GPIO used to hardware-reset the controller at start-up.

OLEDs are used in IoT nodes to show local readings (temperature, IP address, status) without needing a monitor.

## 5. ZigBee

**ZigBee** is a low-power, low-data-rate wireless **mesh** networking standard from the Connectivity Standards Alliance. It is built on **IEEE 802.15.4**, which defines the radio (PHY) and MAC layers. It runs in the **2.4 GHz** band worldwide at **250 kbps** (also 868 MHz in Europe and 915 MHz in the USA). Range is roughly **10–100 m per hop**, and the mesh lets messages hop across many nodes. Up to about **65,000 nodes** can be in one network, all secured with **AES-128**. Battery-powered end devices can sleep for long periods and last months or years.

A ZigBee network has three device types:
- The **Coordinator** (exactly one) starts the network, chooses the channel and **PAN ID**, and acts as the security Trust Center.
- **Routers** relay messages and let new devices join.
- **End devices** only talk to their parent and can sleep.

Supported topologies are star, tree and mesh.

In the lab, **Digi XBee** modules carry the whole ZigBee stack. You configure them once with **XCTU**, setting the PAN ID, CE (coordinator enable) and DH/DL (destination address). After that they behave like a **wireless serial cable** in transparent mode. The Python code only writes and reads text on the serial port (`/dev/ttyUSB0` at 9600 baud), and the XBee radios handle joining, routing and delivery.

Full details, including the protocol stack, the join process, AT vs API mode, comparison tables and viva questions, are in [`02_zigbee/THEORY.md`](02_zigbee/THEORY.md).

## 6. MCP23017 I/O expander, LEDs, push buttons and buzzer

### MCP230xx vs MCP23017: which name is right?

Both are right, because they name different things. **MCP230xx** is a **chip family** from Microchip, and the name of the Python **library** (`Adafruit_MCP230xx`, class `Adafruit_MCP230XX`). The "xx" stands for its members: the **MCP23008** (8 I/O pins) and the **MCP23017** (16 I/O pins). One library drives both, and you tell it which chip you have with `num_gpios`: 8 for the MCP23008, 16 for the MCP23017. The kit's programs use **`num_gpios=16`**, and the kit manual labels the chip **"MCP23017 (I2C ADDRESS=20)"**, so the **chip on the board is the MCP23017**. If asked: "The library is Adafruit_MCP230xx, which supports the MCP23008 and MCP23017. Our kit uses the 16-pin MCP23017."

### Why an expander?

The Pi has a limited number of GPIO pins. The **MCP23017** (by Microchip) adds **16 more digital I/O pins** using only the two I2C wires. The pins are split into **Port A (GPA0–GPA7)** and **Port B (GPB0–GPB7)**, numbered 0–15 in the Adafruit library (GPB0 = 8, GPB1 = 9, GPB2 = 10, GPB3 = 11). Three address pins (A2, A1, A0) set its I2C address anywhere from **0x20 to 0x27**, so up to **8 expanders (128 pins)** can share one bus. The kit has two: **0x20** for the on-board LEDs, buttons and buzzer, and **0x21** for external sensors such as the PIR.

Each pin can be an input or an output. Each input has an optional **internal ~100 kΩ pull-up** resistor, and pins can raise interrupts (INTA/INTB) on change. Inside, it is controlled by registers:

| Register | Meaning |
|---|---|
| `IODIRA/B` | Direction: 1 = input, 0 = output (power-up default: all inputs) |
| `GPPUA/B` | Pull-up enable for inputs |
| `GPIOA/B` | Read the pin levels (or write outputs) |
| `OLATA/B` | Output latch: the value being driven on output pins |

The legacy `Adafruit_MCP230XX` library hides these registers. `mcp.config(pin, mcp.OUTPUT/INPUT)` writes IODIR, `mcp.pullup(pin, 1)` writes GPPU, `mcp.output(pin, 1/0)` writes the output latch, and `mcp.input(pin)` reads GPIO. It returns the masked bit, so pin 10 reads `1024` when high and `0` when low.

### LEDs (programs 4, 5, 6, 7)

An **LED** (light-emitting diode) lights when current flows from anode (+, longer leg) to cathode (−). It always needs a **series resistor** (typically 220–330 Ω) to limit the current, otherwise it burns out. On the kit, these resistors are already on the board. Writing `1` to an expander pin drives it to 3.3 V and the LED turns on. Writing `0` turns it off. Program 4 blinks pins 0, 4 and 8 together four times with one-second delays.

### Push buttons and pull-up resistors (programs 5, 6, 8)

A push button connects its pin to ground when pressed. When released, the pin would be "floating" and read random values, so a **pull-up resistor** holds it at logic 1. Pressing the button pulls it to 0. This is **active-low** logic: **pressed = 0, released = 1**. That is why the programs check `if b == 0`. Real buttons also **bounce** (the contacts chatter for a few milliseconds), and the `time.sleep(0.2)` between reads acts as a crude debounce.

### Buzzer (programs 7, 8)

An **active buzzer** contains its own oscillator and sounds a fixed tone as soon as DC voltage is applied, so a simple on/off output (`mcp.output(11, 1)`) is enough. A **passive buzzer** is just a small speaker element. It needs a square wave (PWM at the desired frequency) to make sound, and can play different notes. The kit's on-board buzzer on pin 11 is driven on/off like an LED. Program 7 sounds it together with the LED five times. Program 8 sounds it while the button is held.

## 7. BME280 temperature, pressure and humidity sensor

The **BME280** from **Bosch Sensortec** is a tiny (2.5 × 2.5 mm) **combined environmental sensor** that measures three things:

| Quantity | Range | Typical accuracy |
|---|---|---|
| Temperature | −40 to +85 °C | ±1 °C |
| Relative humidity | 0 – 100 % RH | ±3 % RH |
| Barometric pressure | 300 – 1100 hPa | ±1 hPa (≈ ±8 m of altitude) |

It talks over **I2C (address 0x76, or 0x77 if SDO is high)** or SPI, and runs at 1.8–3.6 V with very low current (a few µA in normal use). Inside, a piezo-resistive membrane senses pressure, a capacitive element senses humidity, and a diode-based sensor measures temperature. Each chip is factory-calibrated, and **calibration coefficients are stored in its memory**. A driver (here the kit's `BME280lib.readBME280All()`) reads the raw values plus these coefficients and applies Bosch's compensation formulas to produce °C, hPa and %RH. The **BMP280** is the same family without humidity. Because air pressure drops with height, pressure readings can also estimate **altitude**. In IoT, BME280s are used in weather stations, HVAC control, greenhouse monitoring and indoor air-quality nodes.

## 8. ThingSpeak cloud platform and HTTP

**ThingSpeak** is an **IoT analytics cloud platform from MathWorks** (the makers of MATLAB). Devices send sensor data to it over the Internet. It **stores, graphs and analyses** the data, and can trigger actions. The key ideas are:

- **Channel:** the container for one device's data. Each channel has up to **8 data fields** (field1–field8) plus latitude/longitude/elevation and a status message. In program 10: field1 = temperature, field2 = pressure, field3 = humidity.
- **API keys:** each channel has a **Write API Key** (needed to upload data) and a **Read API Key** (needed to read data from a private channel). Channels can be private or public.
- **Uploading (write)** uses a simple **HTTP GET or POST** to the REST API:
  `http://api.thingspeak.com/update?api_key=WRITE_KEY&field1=28.4&field2=945.3&field3=56.2`
  The server replies with the new **entry number** (1, 2, 3…), or **0 if the update was rejected** (wrong key, or sent too soon).
- **Reading** uses `GET /channels/<id>/feeds.json?api_key=READ_KEY&results=10` (also CSV/XML), or `/feeds/last.json` for the latest value.
- **Rate limit:** the **free** account accepts one update per channel every **15 seconds**, and about 3 million messages per year across up to 4 channels. This is why program 10 now waits 15 s between uploads.
- **MQTT:** ThingSpeak also has an MQTT broker (`mqtt3.thingspeak.com`) for publishing and subscribing to channel fields.
- **Apps:** **MATLAB Analysis** and **MATLAB Visualizations** (run your own MATLAB code on the data), **React** (trigger an action when a condition is met, e.g. temperature > 35), **ThingHTTP** (call other web services), **TimeControl** (schedule actions) and **TalkBack** (queue commands for a device).

In program 10, `urllib.request.urlopen(url)` sends the HTTP GET request with the three readings in the URL's query string. This is the **HTTP request–response** model: the device opens a connection, sends one request, receives one response, and the connection ends.

## 9. Ultrasonic sensor (HC-SR04)

The **HC-SR04** measures distance using **sound above human hearing (40 kHz)**, the way a bat or a ship's sonar does. It has a **transmitter** (one silver can), a **receiver** (the other), and four pins: VCC (5 V), TRIG, ECHO, GND. It measures roughly **2 cm to 400 cm** within a cone of about **15°**, with millimetre-level resolution.

How a measurement works (program 11):
1. The Pi sets **TRIG high for 10 µs** (`GPIO.output(16, True)`, `time.sleep(0.00001)`, then low).
2. The sensor sends a burst of **8 ultrasonic pulses at 40 kHz** and then sets **ECHO high**.
3. The sound travels to the object, bounces back, and reaches the receiver. The sensor then sets **ECHO low**.
4. The Pi records the time ECHO went high (`start`) and low (`stop`). The pulse width `elapsed = stop − start` is the **round-trip** travel time.
5. Distance = speed × time ÷ 2. Using the speed of sound in air, **343 m/s = 34,300 cm/s**: `distance = elapsed × 34300 / 2` (in cm). We divide by 2 because the sound goes there **and back**.

For example, an echo of 1.43 ms gives 0.00143 × 34300 / 2 ≈ **24.5 cm**. The speed of sound changes slightly with temperature (about 331 + 0.6 × T m/s), so accurate systems compensate using a temperature sensor. Soft, angled or very small objects may absorb or deflect the sound and give wrong readings. Uses include parking sensors, obstacle avoidance in robots, water-tank level monitoring and people counting.

## 10. PIR (passive infrared) motion sensor

A **PIR sensor** (commonly the **HC-SR501** module) detects **movement of warm bodies** such as people or animals. It is **passive**: it emits nothing and only senses the **infrared (heat) radiation** that every warm object gives off. Inside is a **pyroelectric sensor** with two halves wired against each other. When nothing moves, both halves see the same IR level and cancel out. When a person walks across, one half sees the body's heat before the other. This produces a changing signal that the module's circuit (BISS0001 chip) turns into a **digital high** on its OUT pin. The white dome is a **Fresnel lens** that divides the room into many zones and focuses IR onto the sensor, extending its range to about **3–7 m** over roughly a 110° cone.

The module has two potentiometers, one for **sensitivity (range)** and one for **time delay** (how long OUT stays high after detection, about 3 s to 5 min). A jumper selects **single trigger (L)** or **repeat trigger (H)** mode. The PIR needs **30–60 s to warm up** after power-on before its output is reliable. It runs on 5 V but outputs **3.3 V logic**, so it is safe for the Pi. On the kit, OUT is read through the MCP23017 at **0x21, pin GPA0**. The program prints "Person Available" when the input is **1** and "person not Available" when it is 0. PIRs are used in automatic lights, intruder alarms, energy-saving room control and smart doorbells. Because they sense **change** in heat, a person standing perfectly still may eventually stop being detected.

## 11. Servo motor

A **servo motor** (such as the hobby **SG90**) is a motor you can command to go to a **specific angle**, usually **0°–180°**, and hold it there. Inside are a small **DC motor**, a **gearbox** (which increases torque), a **potentiometer** attached to the output shaft that measures the current angle, and a **control circuit**. The control circuit compares the commanded angle with the potentiometer's reading and drives the motor until they match. This is a **closed-loop feedback** system, which is what separates a servo from a plain DC motor.

**Wires:** a servo has three wires.
- **Brown or black = GND**
- **Red = VCC** (+4.8 to 6 V, normally 5 V)
- **Orange, yellow or white = signal (PWM control input)**

The red and brown wires carry the motor's current. The signal wire carries only a low-current command, so the Pi's GPIO can drive it directly. The servo's ground must be connected to the Pi's ground.

**Control signal:** the angle is set by the **width of a pulse repeated every 20 ms (50 Hz)**. Typically **1 ms = 0°, 1.5 ms = 90°, 2 ms = 180°** (many SG90s use 0.5–2.5 ms for the full range). With `RPi.GPIO`, you create `pwm = GPIO.PWM(pin, frequency)` and set the **duty cycle**, which is pulse width ÷ period × 100. At 50 Hz, the standard formula is `duty = angle / 18 + 2.5` (0° → 2.5 % = 0.5 ms, 180° → 12.5 % = 2.5 ms).

The kit program uses **100 Hz** (10 ms period) with `duty = angle / 10 + 2.5`. That gives 3.5 % (0.35 ms) for "10°" and 18.5 % (1.85 ms) for "160°". These two pulse widths reliably swing the arm between two end positions. The numbers are the kit's formula rather than exact degrees, a useful point to raise if asked. The program alternates six times with 0.8 s pauses, then calls `GPIO.cleanup()` to release the pin. Servos are used in robot arms, camera pan/tilt, RC cars and planes, door locks and valve control.

## 12. Soil moisture sensor, analog vs digital output, and the MCP3008 ADC

### The sensor

A common soil moisture sensor (e.g. **FC-28 / YL-69**) has a two-pronged **probe** pushed into the soil and a small **comparator board** (LM393 chip). The probe measures the soil's **electrical resistance**. Water conducts, so **wet soil has low resistance** and **dry soil has high resistance**. The board turns this into a voltage. With these modules, **the output voltage is high when the soil is dry and low when it is wet**. Capacitive versions measure the soil's capacitance instead. They don't corrode, because the metal isn't exposed.

### Analog output (AO) vs digital output (DO)

The module provides **two outputs**:

| | **Analog output (AO)** | **Digital output (DO)** |
|---|---|---|
| What it gives | A **continuous voltage** (0 to VCC) proportional to moisture | Only **two states: HIGH or LOW** |
| How it is made | Straight from the probe's voltage divider | The **LM393 comparator** compares AO with a **threshold** set by the blue **potentiometer** |
| Information | **How wet** the soil is, e.g. 8 %, 35 %, 71 % | Only **wet or dry** relative to the threshold (typically **DO = LOW when wet**, and the module's LED lights) |
| Read with | An **ADC** (the Pi has none, so the kit uses the **MCP3008**) | Any **digital GPIO** pin directly |
| Use | Monitoring, graphs, proportional control, cloud logging | Simple on/off triggers, e.g. start the pump when dry |

Analog is used whenever you need the **actual level**. Digital is used for a simple **yes/no decision** with no ADC. In program 14, the kit uses the analog output for a percentage reading.

### MCP3008 analog-to-digital converter

The Raspberry Pi's GPIO pins are digital only. To read a voltage, the kit uses the **MCP3008**: a **10-bit, 8-channel ADC** connected over **SPI**. "10-bit" means it splits the reference voltage into **2¹⁰ = 1024 steps**, so readings are **0–1023**, where reading = Vin × 1023 ÷ Vref. `Adafruit_MCP3008.MCP3008(spi=SPI.SpiDev(0, 0))` opens SPI port 0, chip-select 0, and `mcp.read_adc(0)` returns the value on channel A0.

The program converts this to a percentage with **moisture % = 100 − (reading ÷ 1023) × 100**. The formula **inverts** the reading because a high reading means dry soil. For example, 937 in dry air gives ≈ 8.4 %, and 296 in wet soil gives ≈ 71 %. Real projects **calibrate** by noting the reading in completely dry soil and in water, then mapping between those two values. The probe also corrodes if it is powered all the time, so smart designs switch it on only when taking a reading.

## 13. Bluetooth Classic and Bluetooth Low Energy (BLE)

**Bluetooth** is a short-range wireless standard in the **2.4 GHz ISM band**, maintained by the Bluetooth SIG. It now comes in **two different radio technologies** that share a name and a band but are **not directly compatible**:

| | **Bluetooth Classic (BR/EDR)** | **Bluetooth Low Energy (BLE)** |
|---|---|---|
| Introduced | Bluetooth 1.0 (1999), EDR in 2.0 | Bluetooth **4.0** (2010), sold as "Bluetooth Smart" |
| Designed for | **Continuous streaming** of data | **Short bursts of small data**, mostly sleeping |
| Channels | **79 channels × 1 MHz**, frequency hopping **1600 hops/s** | **40 channels × 2 MHz**: **3 advertising** (37, 38, 39) + **37 data** |
| Data rate | 1 Mbps (BR), **2–3 Mbps** (EDR) | **1 Mbps** (BLE 4.x). BT 5 adds **2 Mbps** and **Coded PHY** (125/500 kbps for long range) |
| Power | Higher. Phone-sized batteries, hours to days | **Very low**. Coin cells can last **months to years** |
| Connection setup | Slow (seconds): inquiry, page, pair | Fast (milliseconds). Can send data in **advertising packets** with no connection |
| Range | ~10 m typical (class 2), up to 100 m (class 1) | ~10–50 m typical. BT 5 long-range mode reaches several hundred metres |
| Data model | **Profiles** over L2CAP/**RFCOMM** (serial port emulation, SPP), A2DP (audio), HFP (hands-free) | **GATT/ATT**: data organised as **services** containing **characteristics** that can be read, written or notified |
| Topology | **Piconet**: 1 master + up to **7 active slaves**. Scatternets | Star (central/peripheral), broadcast (beacons), **BLE Mesh** (2017) |
| Examples | Wireless headphones/speakers, car kits, file transfer, **this lab's RFCOMM chat** | Fitness bands, smartwatches, heart-rate monitors, beacons, smart locks, IoT sensors |

A device that supports both, such as the Raspberry Pi 3 (Bluetooth 4.1) or a modern phone, is called **dual-mode**. A BLE-only sensor is **single-mode**. For IoT sensors, BLE is usually the better choice because it saves so much power. Classic is better for streaming audio or a continuous serial data link.

**The lab (programs 15–17)** uses **Bluetooth Classic with RFCOMM**, which emulates a serial port over the radio:
1. `pair.sh` pipes commands into `bluetoothctl` on both Pis: `power on`, `agent on` (handles PIN/confirmation), `default-agent`, `discoverable on` (lets others find this Pi) and `scan on` (lists nearby devices with their **MAC addresses**).
2. The **server** (`LL.py`, pybluez) creates `BluetoothSocket(RFCOMM)`, `bind(("", 1))` to RFCOMM **channel 1**, `listen()`, and `accept()`, which waits for a client.
3. The **client** (`CLIENT.py`) connects to the server Pi's **Bluetooth MAC address** on channel 1 and sends five typed messages with `sock.send()`.
4. The server `recv(1024)`s each one and prints `received[...]`, then both sockets close.

This is the same **socket** model as TCP/IP networking, but the address is a Bluetooth MAC address and the "port" is an RFCOMM channel (1–30).

## 14. MQTT

**MQTT** (originally *MQ Telemetry Transport*) is a **lightweight publish/subscribe messaging protocol** built for IoT. Andy Stanford-Clark (IBM) and Arlen Nipper created it in 1999 to monitor oil pipelines over expensive satellite links. It is now an **OASIS standard** (v3.1.1, also ISO/IEC 20922, and v5.0). It runs over **TCP**, normally on **port 1883** (or **8883 with TLS**), and also over WebSockets.

How it works:

- **Broker:** the central server that receives every message and forwards it to whoever wants it. Examples include **Mosquitto** (used here: `test.mosquitto.org`), HiveMQ, EMQX and AWS IoT Core.
- **Clients:** **publishers** send messages and **subscribers** receive them. One device can be both. Clients **never talk to each other directly**; they only know the broker. This **decouples** them: the publisher doesn't need to know who listens, or even whether anyone does.
- **Topics:** messages are labelled with a hierarchical topic string, like a file path: `iot/topic26`, `home/kitchen/temperature`. Subscribers can use **wildcards**: `+` matches exactly one level (`home/+/temperature`), and `#` matches all remaining levels (`home/#`).
- **QoS (Quality of Service):**
  - **0** = at most once (fire and forget, may be lost)
  - **1** = at least once (acknowledged with PUBACK, may be duplicated)
  - **2** = exactly once (four-step handshake: PUBREC/PUBREL/PUBCOMP)
- **Retained messages:** the broker keeps the last message on a topic and gives it immediately to new subscribers.
- **Last Will and Testament (LWT):** a message the broker publishes for a client if it disconnects unexpectedly, e.g. "device offline".
- **Keep-alive:** clients send PINGREQ/PINGRESP so the broker knows they are alive.
- **Small overhead:** the fixed header can be just **2 bytes**, ideal for slow or unreliable links and small devices.

**In the lab:** `client1.py` (subscriber) connects to `test.mosquitto.org:1883`. Its `on_connect` callback runs when the broker accepts the connection (`rc = 0` means success) and subscribes to `iot/topic26`. `on_message` prints every message that arrives, and `loop_forever()` keeps the network loop running. `publisher.py` reads the BME280 and calls `publish.single("iot/topic26", "BME Sensor data(t,p,h) ...", hostname="test.mosquitto.org")`. That function connects, publishes one message and disconnects. The subscriber prints the payload as `b'...'` because MQTT payloads are **bytes**. Start the subscriber **first**, because a normal (non-retained) message is only delivered to clients subscribed at that moment.

## 15. MQTT vs HTTP

| | **MQTT** | **HTTP** |
|---|---|---|
| Model | **Publish / subscribe** via a broker (many-to-many) | **Request / response**, client to server (one-to-one) |
| Connection | **Persistent** TCP connection, kept open with keep-alive | Usually a **new request per message**. Stateless |
| Who starts data flow | Broker **pushes** data to subscribers as soon as it's published | Client must **ask (poll)**. The server cannot push in plain HTTP |
| Header overhead | Very small: **2-byte** fixed header, short topic | Large: **hundreds of bytes** of text headers per request |
| Bandwidth & power | Low. Suits batteries and poor networks | Higher. Repeated connections and headers cost energy |
| Latency | Low. Near real-time delivery | Higher. Depends on polling interval and connection setup |
| Reliability options | **QoS 0, 1, 2**, retained messages, Last Will | Relies on TCP. Retries are up to the application |
| Addressing | **Topics** (`iot/topic26`), with wildcards | **URLs** (`/update?api_key=...`) and methods (GET, POST, PUT, DELETE) |
| Ports | 1883 (8883 TLS) | 80 (443 HTTPS) |
| Best for | Telemetry from many sensors, live dashboards, sending commands to devices | Web pages, REST APIs, occasional uploads, request-reply services |
| In this lab | Programs 18–19 (Mosquitto broker) | Program 10 (ThingSpeak REST `/update`) |

In short: **HTTP** is the web's general-purpose **pull** protocol. It's simple and universal, but heavy for sending many small messages. **MQTT** is a purpose-built IoT **push** protocol that is lean, event-driven and many-to-many. Many systems use both: MQTT between devices and broker, and HTTP/REST for web dashboards and configuration.

## 16. LoRa and LoRaWAN

**LoRa** (short for **Long Range**) is a wireless **modulation technique** owned by **Semtech**, based on **Chirp Spread Spectrum (CSS)**. Each bit of data is spread over a "chirp", a signal whose frequency sweeps up or down across the channel. Chirps survive noise and interference extremely well, so the receiver can decode signals **far below the noise floor** (as low as about −137 dBm). That is what gives LoRa its very long range at very low power.

| Property | LoRa |
|---|---|
| Frequency | **Sub-GHz unlicensed ISM bands**: **865–867 MHz in India**, 868 MHz Europe, 915 MHz USA, 433 MHz in some regions |
| Range | About **2–5 km in cities**, **10–15+ km** in open countryside with line of sight |
| Data rate | Very low: about **0.3 – 27 kbps** (often a few hundred bits per second at long range) |
| Payload | Small: tens to about 240 bytes per message |
| Power | **Very low**. Sensor nodes can run **years on batteries** |
| Spreading Factor (SF7–SF12) | Higher SF = longer range and better reliability, but slower, longer on air and more energy. Lower SF = faster, shorter range |
| Common chips/modules | Semtech **SX1276/SX1278**, HopeRF **RFM95** |

**LoRa is the physical radio layer. LoRaWAN is the network protocol** on top of it, defined by the **LoRa Alliance**. A LoRaWAN network is a **star-of-stars**:

- **End devices** (sensors) broadcast messages over LoRa.
- **Gateways** pick up every message they hear (one gateway can serve thousands of devices over kilometres) and forward it over the Internet (Ethernet, Wi-Fi or 4G).
- The **network server** removes duplicates (several gateways may hear the same message), checks security and manages the network (e.g. **adaptive data rate**).
- The **application server** decrypts the data and passes it to the user's application.

**Security** uses two **AES-128** keys: the **NwkSKey** (network session key) and the **AppSKey** (application session key). Devices join a network by **OTAA** (Over-The-Air Activation, preferred) or **ABP** (Activation By Personalisation). There are three device classes:
- **Class A** (lowest power): the device sends, then listens briefly for a reply.
- **Class B:** adds scheduled receive windows, synchronised by gateway beacons.
- **Class C:** listens almost continuously. Lowest latency, highest power.

Unlicensed bands also impose **duty-cycle limits** (in Europe, often 1 %), so a device may only transmit for a small fraction of the time.

**Where LoRa fits:** smart agriculture (soil, weather and water sensors spread over large farms), smart cities (parking, street lights, waste bins), utility metering (water, gas), asset and livestock tracking, and environmental monitoring. It is **not suitable** for high data rates, voice, video, or frequent real-time control.

**LoRa vs ZigBee:** ZigBee (2.4 GHz, 250 kbps, ~10–100 m per hop) builds **local mesh networks** inside homes and buildings. LoRa (sub-GHz, ~kbps, kilometres) gives **wide-area coverage** with a simple star through gateways.

## 17. Comparing the wireless technologies

| | Bluetooth Classic | BLE | ZigBee | Wi-Fi (802.11n) | LoRa / LoRaWAN |
|---|---|---|---|---|---|
| Standard | IEEE 802.15.1 / BT SIG | BT SIG (4.0+) | IEEE 802.15.4 + ZigBee | IEEE 802.11 | Semtech + LoRa Alliance |
| Frequency | 2.4 GHz | 2.4 GHz | 2.4 GHz (868/915 MHz) | 2.4 / 5 GHz | Sub-GHz (865–867 MHz India) |
| Data rate | 1–3 Mbps | 1–2 Mbps | 250 kbps | up to hundreds of Mbps | 0.3–27 kbps |
| Range | ~10 m | ~10–50 m+ | 10–100 m per hop, mesh | ~50–100 m | 2–15+ km |
| Power | Medium | Very low | Very low | High | Very low |
| Topology | Piconet | Star, broadcast, mesh | **Mesh**, star, tree | Star (access point) | **Star of stars** (gateways) |
| Typical use | Audio, serial links | Wearables, beacons | Home/building automation | Internet access, video | Farms, cities, metering |
