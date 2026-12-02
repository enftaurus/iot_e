# IoT Lab External: Viva Questions with Full Answers

Part A is the 9 questions expected for the external. Part B covers every experiment. Part C has general IoT questions. Each answer is written so you can say it in full. The deeper theory is in [`THEORY.md`](THEORY.md), ZigBee in [`02_zigbee/THEORY.md`](02_zigbee/THEORY.md), and wiring in [`CONNECTIONS.md`](CONNECTIONS.md).

---

# Part A: Expected questions

### 1. What is the difference between Bluetooth (Classic) and BLE?

Bluetooth Classic and Bluetooth Low Energy (BLE) both use the 2.4 GHz ISM band and share the Bluetooth name, but they are **two different radio technologies built for different jobs**, and they cannot talk to each other directly.

**Bluetooth Classic** (also called BR/EDR) is designed for **continuous data streaming**. It uses **79 channels of 1 MHz** and frequency hopping at **1600 hops per second**. It gives data rates of **1 Mbps (Basic Rate) up to 2–3 Mbps (Enhanced Data Rate)**. Devices first discover and pair, which takes seconds, and then hold a connection open. The radio stays busy, so **power consumption is relatively high**, meaning hours to days on a phone-sized battery. Devices form a **piconet** of **one master and up to seven active slaves**. Data is carried by **profiles** such as **A2DP** for stereo audio, **HFP** for hands-free calls, and **SPP/RFCOMM**, which emulates a serial cable. That last one is exactly what our lab uses: `LL.py` and `CLIENT.py` open an RFCOMM socket on channel 1 and exchange text.

**BLE** was introduced in **Bluetooth 4.0 (2010)** for devices that send **small amounts of data occasionally** and must run for **months or years on a coin cell**. It uses **40 channels of 2 MHz**: **3 advertising channels (37, 38, 39)** and **37 data channels**. Its data rate is **1 Mbps** (Bluetooth 5 adds **2 Mbps**, and a **Coded PHY** for about 4× longer range). A BLE device **sleeps most of the time**, wakes up, sends a short packet and sleeps again. Connections are set up in **milliseconds**, and data can even be sent inside **advertising packets** without connecting at all, which is how beacons work. Data is organised by **GATT**: a device exposes **services** (e.g. Heart Rate) that contain **characteristics** (e.g. heart-rate measurement) which can be read, written or **notified**. BLE supports star topologies, broadcasting, and **BLE Mesh** for large networks.

| | Bluetooth Classic | BLE |
|---|---|---|
| Purpose | Continuous streaming | Short, infrequent bursts |
| Channels | 79 × 1 MHz | 40 × 2 MHz (3 advertising) |
| Data rate | 1–3 Mbps | 1 Mbps (2 Mbps in BT 5) |
| Power | Higher | Very low (coin cell for years) |
| Connection time | Seconds | Milliseconds |
| Data model | Profiles (SPP/RFCOMM, A2DP, HFP) | GATT services and characteristics |
| Examples | Headphones, car audio, file transfer, our RFCOMM lab | Fitness bands, smartwatches, beacons, IoT sensors |

A device supporting both, like the **Raspberry Pi 3 (Bluetooth 4.1)** or a smartphone, is called **dual-mode**. For battery-powered IoT sensors BLE is usually preferred. For audio or a continuous serial link, Classic is used.

### 2. Is the Raspberry Pi a microcontroller or a single-board computer?

The Raspberry Pi (Pi 3, 4, 5) is a **single-board computer (SBC)**, **not a microcontroller**. A single-board computer is a complete computer on one board: a **microprocessor**, RAM, storage, input/output ports and networking, running a **full operating system**. Our Raspberry Pi 3 Model B has a **Broadcom BCM2837 quad-core 64-bit ARM Cortex-A53 at 1.2 GHz**, **1 GB of RAM**, a **microSD card** that holds the OS, **Wi-Fi and Bluetooth**, **4 USB ports, Ethernet, HDMI**, and a **40-pin GPIO header**. It boots **Linux (Raspberry Pi OS)**, so it can multitask, run Python and a desktop, browse the web and act as a server, just like a small PC.

A **microcontroller** such as the **ATmega328P on an Arduino Uno** or the **RP2040 on the Raspberry Pi Pico** is a **single chip** containing a small CPU (tens of MHz), a few kilobytes of RAM and flash memory, and built-in peripherals like **ADCs**, timers and PWM. It runs **one program directly on the hardware with no operating system**, starts instantly, uses very little power and gives precise **real-time** control.

So the differences are:
- The Pi has far more processing power and memory, runs an OS, and has networking and a display.
- It **has no built-in ADC**, which is why our soil sensor goes through the MCP3008.
- It is **not real-time**, because Linux can pause a program.
- It takes time to boot and must be shut down properly to avoid corrupting the SD card.

The Pi is ideal as an **IoT gateway or edge computer**: it collects data from sensors, processes it, and sends it to the cloud. Microcontrollers are ideal as **low-power sensor nodes**. The only "Raspberry Pi" that is a microcontroller board is the **Raspberry Pi Pico**.

### 3. How are the wires in a servo motor connected? How does a servo work?

A hobby servo such as the **SG90** has **three wires**:

| Wire colour | Function | Connected to (ETS kit) |
|---|---|---|
| **Brown** (or black) | **Ground (GND)** | Kit GND |
| **Red** | **Power, VCC, +5 V** (4.8–6 V) | Kit 5 V |
| **Orange** (or yellow/white) | **Signal / PWM control** | Raspberry Pi **physical pin 22** (GPIO 25) |

The **red and brown wires power the motor**, which can draw a few hundred milliamps, so they go to the 5 V supply, never to a GPIO pin. The **orange wire only carries a control signal** at very low current, so a GPIO pin can drive it directly. The servo's **ground must be shared with the Pi's ground** so both agree on what "0 volts" is.

Inside the servo are a **small DC motor**, a **gearbox** that increases torque, a **potentiometer** connected to the output shaft, and a **control board**. The potentiometer tells the control board the shaft's **current angle**. The board compares this with the **angle requested by the signal** and turns the motor until they match, then holds that position. This **closed-loop feedback** is what makes it a servo.

The angle is set by **PWM**. A pulse is sent every **20 ms (50 Hz)**, and its **width** sets the angle: about **1 ms = 0°, 1.5 ms = 90°, 2 ms = 180°** (many SG90s use 0.5–2.5 ms). In Python, `pwm = GPIO.PWM(22, frequency)` creates the signal and `pwm.ChangeDutyCycle(duty)` sets the pulse width as a percentage of the period. The standard 50 Hz formula is `duty = angle/18 + 2.5`. Our kit program uses 100 Hz with `duty = angle/10 + 2.5`, alternating between 3.5 % and 18.5 % to swing the arm between two positions six times, then `GPIO.cleanup()` frees the pin.

### 4. What is LoRa?

**LoRa (Long Range)** is a **wireless modulation technique developed by Semtech** for sending **small amounts of data over very long distances using very little power**. It uses **Chirp Spread Spectrum (CSS)**: each symbol is transmitted as a "chirp", a signal whose frequency sweeps across the channel. Chirps are extremely resistant to noise and interference, and the receiver can decode them even when they are **weaker than the background noise**. That gives LoRa a range of about **2–5 km in cities and 10–15 km or more in open areas**, while a battery-powered node can last **several years**.

LoRa works in **unlicensed sub-GHz ISM bands**: **865–867 MHz in India**, 868 MHz in Europe, 915 MHz in the USA. The price of the long range is a **very low data rate**, about **0.3 to 27 kbps**, with small payloads of tens to a couple of hundred bytes. The **Spreading Factor (SF7 to SF12)** sets the trade-off. A higher SF gives longer range and better reliability but slower data and more time on air.

**LoRa is only the radio (physical) layer.** The network protocol on top is **LoRaWAN**, defined by the **LoRa Alliance**. LoRaWAN uses a **star-of-stars** topology:
- **End devices** (sensors) transmit.
- **Gateways** receive every message within kilometres and forward it over the Internet.
- A **network server** removes duplicates and manages the network.
- An **application server** delivers the data to the user's application.

Security uses **AES-128** with two keys: the network session key and the application session key. Devices join by **OTAA** or **ABP**, and operate in **Class A** (lowest power), **Class B** (scheduled listening) or **Class C** (always listening).

LoRa is used in **smart agriculture** (soil and weather sensors across large farms), **smart cities** (parking, street lights, waste bins), **water and gas metering**, and **asset or livestock tracking**. It is **not** suitable for audio, video or frequent real-time control because of its low data rate and duty-cycle limits. Compared with ZigBee (local mesh, 250 kbps, ~100 m), LoRa covers **kilometres** but carries far less data.

### 5. What is ZigBee? Explain its architecture and how we used it.

**ZigBee** is a **low-power, low-data-rate, short-range wireless mesh networking standard** maintained by the Connectivity Standards Alliance (formerly the ZigBee Alliance). It is built on **IEEE 802.15.4**, which defines the physical radio and MAC layers. ZigBee adds the **network layer** (addressing, routing, mesh) and the **application layer** (APS, ZDO, the application framework and the ZigBee Cluster Library) on top.

Key facts: it works in the **2.4 GHz band worldwide** (16 channels, 11–26), plus 868 MHz in Europe and 915 MHz in the USA. Its data rate is **250 kbps** at 2.4 GHz. Range is about **10–100 m per hop**, and messages can hop through many routers. A network supports up to about **65,000 nodes** using 16-bit network addresses, and is secured with **AES-128** encryption. Battery-powered end devices **sleep** most of the time and can last years.

A ZigBee network has three device types:
1. **Coordinator:** exactly one per network. It **starts the network**, picks the channel and the **PAN ID** (the network's identity), assigns addresses and acts as the **Trust Center** that hands out security keys. It is always powered.
2. **Router:** relays messages for other nodes, extends the range and lets new devices join.
3. **End device:** a simple sensor or actuator that only talks to its parent and can sleep to save power.

ZigBee supports **star**, **tree** and **mesh** topologies. **Mesh** is its strength: if a router fails, messages are automatically re-routed, so the network is **self-healing**.

**In our lab** we used **Digi XBee** modules. Each module is configured once in **XCTU**:
- the same **PAN ID** on both modules
- **CE = 1** on the coordinator and CE = 0 on the router
- the destination address **DH/DL** (router's DL = 0 means "send to the coordinator")
- **9600 baud**

When powered, the router finds the coordinator's beacon with a matching PAN ID, sends an **association request**, receives a network address, and the **Associate LED** starts blinking. In **transparent (AT) mode** the XBees then act like a wireless serial cable. The coordinator sits on a Windows PC with the XCTU console, and the router is on the Pi at `/dev/ttyUSB0`. Our Python program just reads the text with pyserial and prints `MSG hello`. To stop different groups receiving each other's messages, each group uses a **different PAN ID**, and the coordinator can send to the router's own 64-bit address (SH/SL) instead of broadcasting (FFFF).

ZigBee is used in **smart lighting (Philips Hue), home and building automation, smart meters, industrial monitoring and healthcare sensors**.

### 6. What is the difference between MQTT and HTTP?

**HTTP (HyperText Transfer Protocol)** is the protocol of the web. It follows a **request–response** model. A client (browser or device) opens a TCP connection to a server, sends a request with a **method** (GET, POST, PUT, DELETE), a **URL** and **text headers**, and the server sends back one response. HTTP is **stateless**: each request stands alone, and the **server cannot push data to the client**. The client must **poll** (ask repeatedly) to get updates. Every request carries **hundreds of bytes of headers**. That is fine for web pages, but wasteful when a sensor sends a few bytes every few seconds. In our lab, **program 10** uses HTTP: `urllib.request.urlopen("http://api.thingspeak.com/update?api_key=...&field1=...")` sends a GET request, and ThingSpeak replies with the entry number.

**MQTT (Message Queuing Telemetry Transport)** is a **lightweight publish–subscribe** protocol designed for IoT. All clients connect to a central **broker** (e.g. Mosquitto). A **publisher** sends a message to a **topic** such as `iot/topic26`. The broker **immediately pushes** it to every **subscriber** of that topic. Publishers and subscribers **never communicate directly** and don't need to know about each other. The TCP connection stays **open (persistent)**, the fixed header can be just **2 bytes**, and MQTT offers **QoS levels 0, 1 and 2**, **retained messages** and a **Last Will** message for detecting offline devices. In our lab, **programs 18 and 19** use MQTT: `publisher.py` publishes BME280 data to `iot/topic26` on `test.mosquitto.org`, and `client1.py` receives it instantly.

| | MQTT | HTTP |
|---|---|---|
| Pattern | Publish / subscribe via a broker | Request / response |
| Communication | One-to-many, many-to-many | One-to-one |
| Connection | Persistent (keep-alive) | New request each time, stateless |
| Data delivery | **Push**: broker sends instantly | **Pull**: client must poll |
| Overhead | 2-byte fixed header, very light | Large text headers |
| Power / bandwidth | Low | Higher |
| Reliability | QoS 0/1/2, retained, Last Will | Only TCP. App must retry |
| Port | 1883 (8883 TLS) | 80 (443 HTTPS) |
| Best for | Sensor telemetry, real-time dashboards, commands to devices | Web pages, REST APIs, occasional uploads |

So **MQTT** suits many small, frequent IoT messages, especially on battery power or weak networks. **HTTP** suits web interfaces and simple, occasional uploads.

### 7. What is the difference between the analog and digital output of a soil moisture sensor?

A typical soil moisture module (FC-28/YL-69 probe with an **LM393 comparator board**) has **two output pins**, **AO (analog output)** and **DO (digital output)**, plus VCC and GND.

The probe measures the **soil's resistance**. Water conducts electricity, so **wet soil has low resistance** and **dry soil has high resistance**. The module turns this into a voltage, with **higher voltage when the soil is dry and lower voltage when it is wet**.

**Analog output (AO):** a **continuous voltage**, anywhere from 0 V to VCC, that changes **smoothly with the amount of moisture**. It tells you **how wet** the soil is: 10 %, 40 %, 70 %. To read it, you need an **ADC**. The Raspberry Pi **has no ADC**, so the ETS kit connects AO to channel 0 of the **MCP3008**, a 10-bit ADC over SPI that returns **0 to 1023**. Our program converts it with **moisture % = 100 − (reading / 1023) × 100**, inverted because a high reading means dry. AO is used when you want to **monitor, log, graph or upload** the actual level, for example to ThingSpeak, or to water by different amounts.

**Digital output (DO):** only **two states, HIGH or LOW**. The comparator compares the analog voltage with a **threshold set by the blue potentiometer** on the module. If the soil is wetter than the threshold, DO goes **LOW** and the module's indicator LED lights. If drier, DO is **HIGH**. DO can be read by **any ordinary GPIO pin with no ADC**. However, it only says **wet or dry**, not how much, and changing the threshold means turning the screw. It is used for **simple on/off decisions**, such as switching on a pump when the soil becomes dry.

| | Analog (AO) | Digital (DO) |
|---|---|---|
| Signal | Continuous voltage | HIGH / LOW only |
| Information | Exact moisture level | Wet or dry vs threshold |
| Needs ADC? | Yes (MCP3008 on Pi) | No, any GPIO |
| Threshold | Set in software | Set by potentiometer |
| Use | Monitoring, graphs, cloud | Simple alarms, pump on/off |

### 8. What is ThingSpeak? How did we use it?

**ThingSpeak** is an **open IoT analytics cloud platform by MathWorks**, the company behind MATLAB. It lets devices **send sensor data to the cloud over the Internet**, where it is **stored, plotted live and analysed**, and it can trigger actions based on the data.

The main concepts are:
- **Channel:** a container for one device's data. Each channel has **up to 8 fields** (field1–field8), plus location fields and a status field. Channels can be **private or public**.
- **API keys:** every channel has a **Write API Key**, required to upload data, and a **Read API Key**, required to read a private channel's data. This acts as simple authentication.
- **Writing data:** a device sends an **HTTP GET or POST** request to `api.thingspeak.com/update` with the write key and field values. ThingSpeak returns the **entry ID** (1, 2, 3…), or **0 if the update failed** (wrong key, or sent too soon).
- **Reading data:** `GET /channels/<channel_id>/feeds.json` (or `.csv`/`.xml`) returns stored values. `/feeds/last.json` gives the latest.
- **Rate limit:** a free account allows **one update every 15 seconds** per channel and about **3 million messages per year**, across up to 4 channels.
- **MQTT** is also supported, through ThingSpeak's own broker.
- **Apps and analytics:** **MATLAB Analysis** and **Visualizations** (run MATLAB code on the data, e.g. averages or predictions), **React** (trigger when a condition is met, e.g. temperature above 35 °C), **ThingHTTP** (call other web services, e.g. send an alert), **TimeControl** (scheduled actions) and **TalkBack** (queue commands for devices).

**In our lab (program 10)** the Pi reads temperature, pressure and humidity from the **BME280** and uploads them with `urllib.request.urlopen('http://api.thingspeak.com/update?api_key=WRITE_KEY&field1=t&field2=p&field3=h')`. Field1 is temperature, field2 is pressure and field3 is humidity. The channel page shows three **live charts** that grow with every upload. Because of the 15-second limit, the program waits **15 seconds** between uploads, and it prints the entry ID so you can see each upload succeed.

### 9. Which operating systems can be installed on the Raspberry Pi?

The Raspberry Pi has no built-in storage for an OS. It boots from whatever operating system is written to its **microSD card** (or a USB drive on newer models). The OS image is written with the **Raspberry Pi Imager** tool (earlier, with **NOOBS**). Because the Pi uses an **ARM processor**, it needs ARM builds of operating systems. Normal Windows or macOS for PCs cannot run on it. Common choices:

1. **Raspberry Pi OS (formerly Raspbian):** the **official** OS from the Raspberry Pi Foundation, based on **Debian Linux**. It comes in Lite (no desktop), Desktop and Full versions, with Python, GPIO libraries and programming tools preinstalled. **Our lab kit runs an older version, Raspbian Stretch (2018)**, which is why it has Python 2.7 and Python 3.5.
2. **Ubuntu:** Ubuntu Server, Ubuntu Desktop (Pi 4 and later), and **Ubuntu Core** for IoT devices.
3. **Windows 10 IoT Core:** a stripped-down Windows for Raspberry Pi 2/3 that runs a single app and has **no desktop**. It is meant for IoT devices.
4. **LibreELEC / OSMC:** turn the Pi into a **Kodi media centre**.
5. **RetroPie / Recalbox / Lakka:** **retro-gaming** emulators.
6. **Kali Linux:** for security and penetration testing.
7. **DietPi:** a very lightweight Debian for small servers.
8. **Other Linux distributions:** **Arch Linux ARM**, **Manjaro ARM**, **Fedora**, **openSUSE**.
9. **Others:** **FreeBSD**, **RISC OS** (the original ARM desktop OS), and **Android-based** (LineageOS, unofficial) or **Chromium OS-based** (FydeOS) builds.

For IoT and lab work, **Raspberry Pi OS** is the standard choice because it has the best hardware support and libraries.

---

# Part B: Questions on each experiment

### OLED (program 1)

**What is an OLED and which one does the kit use?**
OLED stands for **Organic Light-Emitting Diode**. Every pixel is a tiny organic LED that **produces its own light**, so no backlight is needed. This gives deep blacks, high contrast, a wide viewing angle and low power when most pixels are dark. The kit uses a **0.96-inch, 128 × 64 pixel monochrome OLED** with the **SSD1306** driver chip. It is connected over **I2C at address 0x3C**, and GPIO 24 is used as its reset pin.

**How does the program draw text on the OLED?**
It never draws on the display directly. First, `Image.new('1', (128, 64))` makes a blank **1-bit image in memory** using the Python Imaging Library (PIL). `ImageDraw` writes "Hello..." and "World..." on it with the default font. Then `disp.image(image)` converts the picture into the SSD1306's memory format, and `disp.display()` sends all **1024 bytes** (128 × 64 bits) over I2C. The SSD1306 stores the screen as **8 pages of 8 rows**. `disp.begin()` initialises the controller and `disp.clear()` blanks it.

**What is I2C?**
I2C is a **two-wire serial bus**: **SDA** carries data and **SCL** carries the clock. Many devices share the same two wires, and each has its own **7-bit address**. On our kit, the OLED (0x3C), BME280 (0x76), and both MCP23017 expanders (0x20, 0x21) share I2C bus 1. The command `i2cdetect -y 1` shows every address present. I2C is enabled in `raspi-config`.

### MCP23017, LEDs, buttons, buzzer (programs 4–8, 12)

**Why is the library called MCP230xx when the chip is MCP23017?**
**MCP230xx is the chip family** and the name of the Adafruit library (`Adafruit_MCP230xx`), which supports both the **MCP23008 (8 pins)** and the **MCP23017 (16 pins)**. We pass `num_gpios=16` because our kit has the **MCP23017**, and the kit manual labels it "MCP23017 (I2C ADDRESS = 20)".

**What does the MCP23017 do and why is it needed?**
The MCP23017 is a **16-bit I/O expander**. It gives **16 extra digital pins** (Port A: GPA0–7 and Port B: GPB0–7) using only the **two I2C wires**, saving the Pi's own GPIO pins. Three address pins set its address between **0x20 and 0x27**, so up to 8 can share one bus. Our kit has two: **0x20** (LEDs on pins 0–8, push buttons on 9 and 10, buzzer on 11) and **0x21** (PIR on GPA0). Each pin can be set as input or output, inputs have optional **internal 100 kΩ pull-up resistors**, and pins can generate interrupts. In code: `mcp.config(pin, mcp.OUTPUT)` sets the direction, `mcp.pullup(pin, 1)` enables the pull-up, `mcp.output(pin, 1)` drives a pin high, and `mcp.input(pin)` reads it.

**Why does a pressed button read 0?**
The buttons connect the pin to **ground** when pressed. Without a resistor, a released button leaves the pin **floating**, and it would read random values. So we enable the **pull-up resistor**, which holds the pin at **1 (HIGH)** when released. Pressing the button pulls it down to **0 (LOW)**. This is **active-low** logic: **pressed = 0, released = 1**. Note that the legacy library returns the pin's bit value, so a released button on pin 10 reads **1024**, which is why our fixed programs print `mcp.input(10) >> 10`.

**What is the difference between an active and a passive buzzer?**
An **active buzzer** has a built-in oscillator. Applying DC voltage makes it sound a fixed tone, so it can be switched on and off like an LED, which is how the kit's buzzer on pin 11 is used. A **passive buzzer** has no oscillator and works like a small speaker. It must be driven with a **square wave (PWM)** at the desired frequency, and can therefore play different notes or melodies.

**Why does an LED need a resistor?**
An LED is a diode with a fixed forward voltage (about 2 V for red). Above that voltage its current rises very sharply, and without a limit it would draw too much current and burn out, possibly damaging the GPIO pin as well. A **series resistor** (typically 220–330 Ω) limits the current to a safe 5–15 mA. On the ETS kit, these resistors are already on the board.

### BME280 (programs 9, 10, 18)

**What does the BME280 measure, and how does it communicate?**
The **BME280** by **Bosch** is a combined environmental sensor that measures **temperature (−40 to +85 °C, ±1 °C)**, **relative humidity (0–100 %, ±3 %)** and **barometric pressure (300–1100 hPa, ±1 hPa)** in a 2.5 mm package. It communicates over **I2C (address 0x76 or 0x77)** or SPI, and uses very little power. Each sensor stores its own **factory calibration coefficients**. The driver (`BME280lib.readBME280All()` on our kit) reads the raw values plus those coefficients and applies Bosch's compensation formulas to give °C, hPa and %. Pressure can also be used to estimate **altitude**. The **BMP280** is the same sensor without humidity.

### Ultrasonic sensor HC-SR04 (program 11)

**How does the ultrasonic sensor measure distance?**
The HC-SR04 works like **sonar**. The Pi sends a **10 µs HIGH pulse on TRIG**. The sensor then transmits **8 pulses of 40 kHz ultrasound** and sets **ECHO HIGH**. When the sound reflects off an object and returns to the receiver, ECHO goes **LOW**. The program measures how long ECHO was high (`stop − start`). That is the **round-trip time**, so **distance = time × speed of sound ÷ 2 = time × 34300 cm/s ÷ 2**. We divide by 2 because the sound travels **to the object and back**. The range is about **2–400 cm** within a 15° cone.

**What are its connections, and why might ECHO need a voltage divider?**
VCC to **5 V**, TRIG to **physical pin 16**, ECHO to **physical pin 18**, and GND to ground (BOARD numbering). The sensor needs 5 V to work, and a bare HC-SR04 outputs **5 V on ECHO**. Pi GPIO pins accept only **3.3 V** and can be damaged by 5 V. So when connecting the bare sensor, a **voltage divider** (e.g. 1 kΩ and 2 kΩ) brings ECHO down to about 3.3 V.

**What affects its accuracy?**
The speed of sound changes with **temperature** (≈ 331 + 0.6 × T m/s). Soft materials (cloth, foam) absorb sound. Angled surfaces reflect it away. Very small objects may not reflect enough. There is also a minimum distance (≈ 2 cm) below which the echo returns too fast to measure.

### PIR sensor (program 12)

**How does a PIR sensor detect a person?**
**PIR = Passive InfraRed.** It **doesn't emit anything**. It senses the **infrared (heat) radiation** given off by warm bodies. Inside is a **pyroelectric sensor** split into two halves. When a person moves across its view, the two halves see a **change in IR** at different moments, and the circuit converts this difference into a **HIGH digital output**. A **Fresnel lens** (the white dome) focuses IR from a wide area (≈ 110°, up to about 7 m) onto the sensor. Two potentiometers adjust **sensitivity** and **time delay**, and a jumper selects **single** or **repeat** trigger. It needs **30–60 s to warm up** after power-on. On our kit, its output goes to **GPA0 of the MCP23017 at 0x21**, and the program prints "Person Available" when it reads **1**. Because it senses **change**, a person who stands perfectly still may stop being detected.

### Servo (program 13)

**Why don't we power the servo from a GPIO pin?**
A GPIO pin can only supply a few milliamps at 3.3 V, while a servo motor needs **5 V and up to several hundred milliamps** when moving. Powering it from GPIO would not work and could damage the Pi. So the **red wire goes to 5 V**, the **brown wire to GND**, and only the **orange signal wire** goes to GPIO pin 22.

**What is the duty cycle?**
The duty cycle is the **percentage of each PWM period during which the signal is high**. For a servo at 50 Hz (20 ms period), a 1.5 ms pulse is a 7.5 % duty cycle, which corresponds to about 90°. Changing the duty cycle changes the pulse width, and therefore the angle.

### Soil moisture and MCP3008 (program 14)

**Why do we need the MCP3008?**
The soil sensor gives an **analog voltage**, but the Raspberry Pi's GPIO pins can only read **digital** HIGH/LOW. The Pi has **no ADC**. The **MCP3008** is a **10-bit, 8-channel analog-to-digital converter** connected over **SPI** (MOSI, MISO, SCLK, CE0). It converts the voltage into a number from **0 to 1023** (2¹⁰ = 1024 levels). `mcp.read_adc(0)` reads channel A0, where the soil sensor is connected. SPI must be enabled in `raspi-config`.

**Explain the formula `p = 100 − (t / 1023.0) × 100`.**
`t / 1023.0` turns the reading into a fraction of full scale (0 to 1), and × 100 makes it a percentage. The result is subtracted from 100 because the sensor gives a **high reading when dry** and a **low reading when wet**, so the subtraction **inverts** it into "percentage of moisture". `1023.0` is written as a float so the division is not integer division in Python 2. For example, 937 → 8.4 % (dry) and 296 → 71 % (wet).

### Bluetooth (programs 15–17)

**What do the bluetoothctl commands in pair.sh do?**
`power on` switches on the Bluetooth adapter. `agent on` and `default-agent` register an agent that handles pairing requests and PIN confirmation. `discoverable on` makes the Pi visible to other devices. `scan on` searches for nearby devices and lists their **MAC addresses**. You note the **server Pi's MAC** and put it in `CLIENT.py`.

**Explain the server and client programs.**
Both use the **pybluez** library with **RFCOMM**, which emulates a serial port over Bluetooth Classic.
- The **server** (`LL.py`) creates `BluetoothSocket(RFCOMM)`, **binds** to RFCOMM **channel 1** (`bind(("", 1))`), **listens**, and **accepts** a connection, which returns a client socket and the client's address. It then calls `recv(1024)` five times, prints each message as `received[...]`, and closes the sockets.
- The **client** (`CLIENT.py`) creates an RFCOMM socket, **connects** to the server's **MAC address** on channel 1, sends five messages typed by the user with `send()`, and closes.

The server must be **started first**, because the client connects to it. This is the same socket model as TCP/IP, with a Bluetooth MAC address instead of an IP address and an RFCOMM channel instead of a port.

### MQTT (programs 18, 19)

**What are a broker, topic, publisher and subscriber?**
The **broker** is the central MQTT server that receives all messages and delivers them. We used the public **Mosquitto** broker `test.mosquitto.org` on port **1883**. A **topic** is a text label for messages, written like a path (`iot/topic26`, `home/room1/temp`). A **publisher** sends messages to a topic. A **subscriber** tells the broker which topics it wants and receives those messages. The publisher and subscriber never connect to each other directly.

**What are QoS levels?**
QoS (Quality of Service) sets the delivery guarantee between a client and the broker:
- **QoS 0 (at most once):** sent once with no acknowledgement. Fastest, but may be lost.
- **QoS 1 (at least once):** resent until a PUBACK arrives. Never lost, but may be duplicated.
- **QoS 2 (exactly once):** a four-step handshake (PUBLISH, PUBREC, PUBREL, PUBCOMP) guarantees exactly one delivery. Slowest.

**Why must the subscriber be started before the publisher?**
By default, the broker delivers a message only to clients **subscribed at that moment**, and doesn't store it. `publisher.py` sends just **one** message and exits, so if `client1.py` isn't already subscribed, the message is missed. (A **retained** message would be stored and delivered to later subscribers.)

**Why does the subscriber print `b'...'`?**
MQTT payloads are **raw bytes**. In Python 3, `str(msg.payload)` shows bytes as `b'...'`. Using `msg.payload.decode()` would print plain text.

**What do `on_connect`, `rc` and `loop_forever()` mean?**
`on_connect` is a **callback** that the paho library runs when the broker answers the connection request. **`rc` is the result code**, and **0 means success** (other values mean refused, e.g. bad protocol version or not authorised). We subscribe inside `on_connect` so the subscription is renewed after reconnects. `on_message` runs for every received message. `loop_forever()` runs the network loop: it keeps the connection alive, processes incoming packets and calls the callbacks, until the program is stopped.

---

# Part C: General IoT questions

### What is IoT? Give its architecture.
The Internet of Things is a network of physical objects with **sensors, actuators, processing and connectivity**. They collect data from the physical world, exchange it over the Internet, and act on it with little human involvement. A common model has four layers:
1. **Perception layer:** sensors and actuators, like our BME280, PIR, ultrasonic sensor, LEDs and servo.
2. **Network layer:** communication such as ZigBee, Bluetooth, Wi-Fi and LoRa.
3. **Processing (middleware) layer:** gateways, brokers and cloud platforms that store and analyse data, like the Raspberry Pi, Mosquitto and ThingSpeak.
4. **Application layer:** what users see, such as dashboards, apps and alerts.

Applications include smart homes, agriculture, healthcare, industry (IIoT), smart cities and wearables.

### What is the difference between a sensor and an actuator?
A **sensor** converts a **physical quantity into an electrical signal** that a computer can read. Examples: the BME280 (temperature), HC-SR04 (distance), PIR (motion), soil probe (moisture). An **actuator** does the reverse: it converts an **electrical signal into a physical action**. Examples: an LED (light), buzzer (sound), servo (movement), relay or pump. An IoT system **senses** with sensors, **decides** in software, and **acts** with actuators.

### What are I2C, SPI and UART? Compare them.

| | I2C | SPI | UART |
|---|---|---|---|
| Wires | 2 (SDA, SCL) | 4 (MOSI, MISO, SCLK, CS) | 2 (TX, RX) |
| Clock | Shared (synchronous) | Shared (synchronous) | None (asynchronous; agreed baud rate) |
| Devices | Many, selected by **address** | Many, selected by **chip-select line** | Point-to-point (2 devices) |
| Speed | 100 kHz – 3.4 MHz | Several MHz to tens of MHz | e.g. 9600 – 115200 baud |
| Duplex | Half | Full | Full |
| In our kit | OLED, BME280, MCP23017 | MCP3008 ADC | XBee (via USB-serial) |

### What is GPIO? BOARD vs BCM numbering?
GPIO (General Purpose Input/Output) pins can be set in software as **inputs** (to read buttons or sensors) or **outputs** (to drive LEDs or signals). The Pi 3 has **26 GPIO pins** on its 40-pin header, working at **3.3 V logic** (**not 5 V tolerant**). Some have special functions: I2C, SPI, UART, PWM. In `RPi.GPIO`, **`GPIO.BOARD`** numbers pins by their **physical position** on the header (1–40), while **`GPIO.BCM`** uses the **Broadcom chip's GPIO numbers**. For example, physical pin 16 is GPIO 23. Our ultrasonic and servo programs use BOARD mode.

### What is PWM?
**Pulse Width Modulation** generates a square wave at a fixed frequency and varies the **duty cycle**, the fraction of time the signal is high. The **average** power then varies, which can **dim an LED**, **change a DC motor's speed**, or, through the pulse width, **set a servo's angle**. In RPi.GPIO: `pwm = GPIO.PWM(pin, freq)`, `pwm.start(duty)`, `pwm.ChangeDutyCycle(duty)`, `pwm.stop()`.

### What is an ADC and what is its resolution?
An **Analog-to-Digital Converter** turns a continuous voltage into a number. Its **resolution** is the number of bits. An *n*-bit ADC divides the reference voltage into 2ⁿ steps: the **MCP3008 is 10-bit → 1024 steps (0–1023)**. With a 3.3 V reference, each step is about 3.2 mV. Reading = Vin × 1023 ÷ Vref.

### What is the difference between Python 2 and Python 3 on the kit?
The kit's Raspbian Stretch has both **Python 2.7** and **Python 3.5**. Python 2 uses `print "text"` and `raw_input()`, while Python 3 uses `print("text")` and `input()`. In Python 2, `input()` actually *evaluates* what you type as code. Some kit libraries (the legacy Adafruit MCP230xx and pybluez programs) are written for Python 2, while others (urllib.request, the ZigBee programs) need Python 3. So each program must be run with the right interpreter: `python file.py` for Python 2, and `python3 file.py` for Python 3.

### What is a pull-up and a pull-down resistor?
A pull-up resistor connects an input pin to the positive supply, so it reads **1** when nothing drives it. A pull-down connects it to ground, so it reads **0**. They prevent a **floating input**, which would pick up noise and read random values. With a pull-up, a button wired to ground reads 0 when pressed (active-low). With a pull-down, a button wired to VCC reads 1 when pressed (active-high). Both the Pi and the MCP23017 have **internal** pull-ups that can be enabled in software.

### What is edge computing / what role does the Raspberry Pi play in IoT?
Edge computing means **processing data near where it is produced**, on a local device, instead of sending everything raw to the cloud. It reduces delay, saves bandwidth, and keeps working when the Internet is down. The Raspberry Pi is a typical **edge device / IoT gateway**. It reads many sensors over I2C, SPI and GPIO, talks to local wireless nodes (ZigBee, Bluetooth), filters or averages the data, makes quick local decisions (e.g. switching on a buzzer), and forwards useful data to the cloud using MQTT or HTTP.
