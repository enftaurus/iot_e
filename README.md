# IoT Internal: All 19 Programs (ETS-IoT Kit, Raspberry Pi 3)

These are the programs from the "IoT Internal — All 19 Programs" sheet, for the kit's old Raspberry Pi, which has **Python 2.7 and Python 3.5** and the **legacy Adafruit libraries**.

The code matches the sheet. Every change is marked with a `# FIX:` comment and listed at the bottom of this file. **Study files:** [`THEORY.md`](THEORY.md) (theory for every experiment plus BLE, LoRa, MQTT vs HTTP, ThingSpeak, Pi OS), [`VIVA_QUESTIONS.md`](VIVA_QUESTIONS.md) (expected questions with full answers), [`CONNECTIONS.md`](CONNECTIONS.md) (sensor wiring to the ETS kit), and [`02_zigbee/THEORY.md`](02_zigbee/THEORY.md) (ZigBee in depth).

## Before the exam, on the Pi

```bash
git clone https://github.com/enftaurus/iot_e && cd iot_e
bash check_pi.sh        # checks pythons, libraries, I2C/SPI devices, XBee port, Bluetooth, Internet
```

Fix anything that shows **FAIL**. Each FAIL line tells you what to do.

## Programs

**Use the right Python for each program.** The `python` (2.7) programs use `print "..."` / `raw_input`, which are errors in Python 3. The `python3` programs use `input()` / `urllib.request` / `.decode()`, which fail in Python 2.

| # | Program | File | Run with |
|---|---|---|---|
| 1 | OLED Hello / World | `01_oled/oled.py` | `python` |
| 2 | ZigBee coordinator (receiver) | `02_zigbee/Z_COORD_Computer_and_Kit_Code.py` | `python3` |
| 3 | ZigBee end device (sender) | `02_zigbee/Z_End_device_Computer_and_Kit_Code.py` | `python3` |
| – | **Pi receiver when the coordinator is XCTU on Windows** | `02_zigbee/pi_receiver_xctu.py` | `python3` |
| – | Set the Pi's XBee PAN ID without XCTU | `02_zigbee/setup_xbee.py` | `python3` |
| 4 | LED blink (MCP23017) | `03_mcp23017/testpp.py` | `python` |
| 5 | Button → LED | `03_mcp23017/button_led.py` | `python` |
| 6 | Two buttons → two LEDs | `03_mcp23017/switch_led.py` | `python` |
| 7 | LED + buzzer | `03_mcp23017/led_buzzer.py` | `python` |
| 8 | Button → buzzer | `03_mcp23017/buzzer.py` | `python` |
| 9 | BME280 read | `04_bme280/BME280.py` | `python3` |
| 10 | BME280 → ThingSpeak | `04_bme280/BME280_thingspeak.py` | `python3` |
| 11 | Ultrasonic HC-SR04 | `05_ultrasonic/ultra.py` | `python` |
| 12 | PIR (MCP23017 @ 0x21) | `06_pir/pir.py` | `python` |
| 13 | Servo | `07_servo/motor.py` | `python3` |
| 14 | Soil moisture (MCP3008) | `08_soil/soil.py` | `python3` |
| 15 | Bluetooth pairing | `09_bluetooth/pair.sh` | `bash` (both Pis) |
| 16 | Bluetooth server | `09_bluetooth/LL.py` | `python` (run first) |
| 17 | Bluetooth client | `09_bluetooth/CLIENT.py` | `python` (set `bd_addr`) |
| 18 | MQTT publisher | `10_mqtt/publisher.py` | `python` or `python3` |
| 19 | MQTT subscriber | `10_mqtt/client1.py` | `python3` (run first) |

Run order: ZigBee receiver before sender, MQTT subscriber before publisher, Bluetooth server before client.

## ZigBee: 2 XBees, 1 Windows PC (XCTU), 1 Pi

The PAN ID and addresses are **not in the Python code**. They are saved inside each XBee using XCTU. The code only reads and writes text on the USB serial port.

**1. Configure both modules in XCTU on Windows** (one at a time: Add device → COM port → 9600 → Configuration tab → set → **Write**):

| Setting | Coordinator (stays on Windows) | Router (goes to the Pi) |
|---|---|---|
| ID (PAN ID) | your group's own, e.g. `1A01` | **same** as coordinator |
| CE | `1` | `0` |
| JV | – | `1` |
| DH / DL | Pi XBee's **SH / SL** (printed on its back) | `0` / `0` |
| BD | 9600 | 9600 |

If there's no CE setting, the module has older firmware. Use **Update firmware**: the coordinator gets "ZigBee Coordinator AT" and the Pi's module gets "ZigBee Router AT".

**2. Connect.** Power the coordinator first, then plug the router into the Pi. When the **Associate LED** blinks on both, they have joined. A solid light means they haven't.

**3. Run.** On the Pi: `python3 02_zigbee/pi_receiver_xctu.py`. In XCTU: Consoles tab → **Open** → type `hello` → **Enter**. The Pi prints `MSG hello`.

### Several groups in the same lab

If every group uses the same PAN ID and DL = `FFFF` (broadcast), everyone receives everyone's messages. To prevent that:

- **Use a different PAN ID for each group** (e.g. `1A` + group number). A router only joins a coordinator with its own PAN ID. Never use ID `0`, because that means "join any network".
- **Send directly to your own receiver.** Set the coordinator's DH/DL to your Pi XBee's SH/SL instead of `FFFF`.
- **Check it:** read **OP** on both of your modules (they must match each other and differ from other groups), and read **AI** on the router (`0` = joined). XCTU's Network view should show only your two modules.

If you can't take the Pi's XBee to the Windows PC, set the `PAN_ID` in `setup_xbee.py` and run it on the Pi. It sends the same settings as AT commands.

## How these were tested

`tests/run_all.py` runs **every program unchanged** on real **Python 2.7.18 and 3.5.10** interpreters, built from source to match the Pi. Result: **21 / 21 checks pass**.

| What's real in the test | What's simulated |
|---|---|
| Legacy `Adafruit_MCP230xx` + `Adafruit_I2C` (from Adafruit's `legacy` branch), `Adafruit_SSD1306` 1.6.2, `Adafruit_MCP3008` 1.0.2, Pillow 6.2.2, pyserial 3.2.1, paho-mqtt 1.5.1 | The chips underneath: MCP23017 registers (`smbus`), SPI ADC, GPIO pins + ultrasonic echo timing, Bluetooth radio, BME280 readings |
| A real Mosquitto broker and an HTTP server, standing in for test.mosquitto.org / ThingSpeak | The XBee radio link (a virtual serial cable via `socat`, plus an emulated XBee answering AT commands) |

What the test checks:

- the OLED frame buffer actually shows "Hello..." / "World..."
- the right LED, buzzer and output pins switch at the right times when buttons and the PIR are simulated
- the ultrasonic reading is ≈ 24.6 cm for a simulated 24.6 cm echo
- the servo duty cycles are 3.5 / 18.5 % six times
- the soil percentages match the formula
- ThingSpeak receives the right URL
- MQTT messages arrive at the subscriber
- XCTU-style typing (character by character, ending in `\r`) arrives as whole lines

**What simulation can't prove:** real wiring, the kit's own `BME280lib.py` (only its name and return order are copied), that the Pi actually has these library versions, or the radio link itself. `check_pi.sh` covers the first three on the real Pi. The radio link is covered by the XCTU steps above.

To rerun: `sudo -E PY27=<python2.7> PY35=<python3.5> SITE35=<libs for 3.5> python3 tests/run_all.py`. It needs root, `socat` and `mosquitto`.

## Changes from the sheet (all marked `# FIX:`)

| Program | Change | Why |
|---|---|---|
| 2, 3 | Port `/dev/ttyUSB0` is active and the Windows `COM` block is commented | The sheet had the Pi block commented out |
| 2 | Only print when a message arrived | Otherwise it prints an empty `MSG` every second |
| 3 | Sends `msg + '\n'` | So the receiver's `readline()` returns at once instead of waiting for its timeout |
| 4–8, 12 | `sys.path.append('...')` is on **one line** | The PDF split the string, which is a SyntaxError |
| 6, 8 | Print `mcp.input(pin) >> pin` and add `time.sleep(0.2)` | The legacy library returns the bit value (pin 10 → `1024`), not 1. Without the sleep the IDLE window floods |
| 10 | One-line URL, `http://`, `time.sleep(15)`, key in `API_KEY`, prints entry id | The PDF split the string. Old Pi certificates can break https. ThingSpeak free rejects updates < 15 s apart. **Put your own Write key in** |
| 11 | `start`/`stop` set before the loops, `time.sleep(0.2)` | Avoids a crash if the echo is missed, and lets echoes die out |
| 17 | (no change) | Put **your server Pi's** Bluetooth MAC in `bd_addr` |
