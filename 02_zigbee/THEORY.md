# Zigbee: Theory and How to Set It Up

**Platform:** 2 × Digi XBee (Zigbee) modules: the coordinator on a Windows PC with XCTU, and the router on the Raspberry Pi (`/dev/ttyUSB0`, Python `pyserial`).
**Programs:** `Z_COORD_Computer_and_Kit_Code.py`, `Z_End_device_Computer_and_Kit_Code.py`, `pi_receiver_xctu.py`.

---

## 1. Aim

To show wireless communication between two IoT nodes using the Zigbee protocol. The **Coordinator** sends a command and telemetry (`CMD:ON|TEMP:29.0`). The **Router/End Device** receives it and prints it.

## 2. What is Zigbee?

Zigbee is a **low-power, low-data-rate, short-range wireless mesh networking** standard maintained by the **Connectivity Standards Alliance (CSA)**, formerly the Zigbee Alliance. It is built on top of **IEEE 802.15.4**, which defines the physical (PHY) and MAC layers.

It's used in home and building automation, smart lighting (Philips Hue), smart meters, industrial sensor networks, and healthcare monitoring.

### Key specifications

| Parameter | Value |
|---|---|
| Base standard | IEEE 802.15.4 (PHY + MAC) |
| Frequency | **2.4 GHz** (worldwide, 16 channels: 11–26), 915 MHz (US), 868 MHz (EU) |
| Data rate | **250 kbps** at 2.4 GHz (40 kbps at 915 MHz, 20 kbps at 868 MHz) |
| Range | 10–100 m indoors per hop (XBee S2C: ~60 m indoor, ~1200 m line of sight). Mesh extends the range |
| Modulation | O-QPSK with DSSS at 2.4 GHz |
| Max nodes | Up to **65,000** per network (16-bit short address) |
| Addressing | 64-bit IEEE (MAC) address + 16-bit network address |
| Security | **AES-128** encryption, network and link keys |
| Power | Very low. Battery nodes can last for years thanks to sleep modes |
| Topologies | Star, Tree, **Mesh** |
| Channel access | CSMA-CA |

## 3. Zigbee protocol stack

```
+------------------------------------------+
|  Application Layer (APL)                 |
|   - Application Framework (endpoints)    |
|   - ZDO (Zigbee Device Object)           |  <- Zigbee Alliance / CSA
|   - APS (Application Support Sublayer)   |
+------------------------------------------+
|  Network Layer (NWK)                     |  <- routing, addressing, joining, security
+------------------------------------------+
|  MAC Layer                               |  <- IEEE 802.15.4: CSMA-CA, ACKs, beacons
+------------------------------------------+
|  Physical Layer (PHY)                    |  <- IEEE 802.15.4: radio, channel, modulation
+------------------------------------------+
```

- **PHY** handles the radio: transmitting and receiving, channel selection, energy detection, and the link quality indicator (LQI).
- **MAC** handles framing, CSMA-CA channel access, acknowledgements and beacons.
- **NWK** handles joining and leaving the network, address assignment, route discovery (AODV-based mesh routing) and network security.
- **APS** handles binding (linking devices), group addressing, fragmentation and end-to-end delivery.
- **ZDO** manages the device's role (coordinator/router/end device), discovery and security.
- **Application Framework** holds up to 240 endpoints that use **ZCL** (Zigbee Cluster Library) clusters such as On/Off, Level, and Temperature Measurement.

## 4. Device types

| Device | Role | Routes? | Can sleep? | Count |
|---|---|---|---|---|
| **Coordinator (ZC)** | Starts the network, picks the channel and PAN ID, acts as Trust Center (security keys) | Yes | No (mains powered) | **Exactly 1** per network |
| **Router (ZR)** | Relays packets, lets new nodes join, extends range | Yes | No | Many |
| **End Device (ZED)** | Sensor or actuator that talks only to its parent | No | **Yes** (battery) | Many |

By IEEE 802.15.4 terms, a **FFD** (Full Function Device) can act as coordinator or router, while a **RFD** (Reduced Function Device) can only be an end device.

## 5. Topologies

```
   STAR                TREE                     MESH
                        ZC                    ZC ---- ZR
    ZED                /  \                    | \   / |
     |               ZR    ZR                  |  ZR   |
ZED-ZC-ZED          / \     \                  | /   \ |
     |            ZED ZED   ZED               ZR ---- ZR --- ZED
    ZED
```

- **Star**: every node talks only to the coordinator. It's simple, but the coordinator is a single point of failure.
- **Tree**: routers forward packets up and down a hierarchy.
- **Mesh**: there are multiple paths, so the network is self-healing. If a router fails, traffic is rerouted. This is Zigbee's main strength.

In our lab, 2 nodes form a simple **point-to-point (star)** link: Coordinator → Router.

## 6. Zigbee vs other IoT protocols

| | Zigbee | Bluetooth (Classic/BLE) | Wi-Fi | LoRa |
|---|---|---|---|---|
| Standard | IEEE 802.15.4 | IEEE 802.15.1 / BT SIG | IEEE 802.11 | LoRa Alliance |
| Data rate | 250 kbps | 1–3 Mbps / 1–2 Mbps | 11 Mbps–Gbps | 0.3–50 kbps |
| Range | 10–100 m (mesh extends it) | ~10 m (BLE up to ~100 m) | ~50–100 m | 2–15 km |
| Power | Very low | Low (BLE very low) | High | Very low |
| Topology | Mesh/Star/Tree | Piconet / star | Star | Star-of-stars |
| Max nodes | 65,000 | 7 active (classic) | ~250 per AP | Thousands |
| Use | Home/industrial sensor mesh | Wearables, audio, phones | High-bandwidth, internet | Long-range agriculture/city |

---

## 7–13. Lab setup and running

The kit setup is **2 XBees, 1 Windows PC running XCTU (coordinator), and 1 Raspberry Pi (router/receiver on `/dev/ttyUSB0`)**. The step-by-step process is in the main [README](../README.md#zigbee-2-xbees-1-windows-pc-xctu-1-pi). It covers XCTU settings, join check, running `pi_receiver_xctu.py`, keeping several groups apart, and troubleshooting.

### How the router joins the coordinator (viva)

1. The coordinator scans the channels, picks one, forms the PAN with its PAN ID, and takes address 0x0000.
2. The router sends **beacon requests**. The coordinator replies with a **beacon** carrying its PAN ID.
3. The router sees that the PAN ID matches its own **ID**, so it sends an **association request**.
4. The coordinator answers with an **association response** and a 16-bit network address (MY). With security on, it also sends the network key (Trust Center).
5. The router's **AI** becomes `0` and its Associate LED blinks. Data now flows (DH/DL `0/0` = to the coordinator).

## 14. Alternative platforms (if asked "how else can Zigbee be done?")

- **Arduino/ESP32 + XBee**: same XCTU setup. Use `SoftwareSerial` or `Serial2` and `Serial.print("CMD:ON")`.
- **XBee API mode (AP=1/2) + `digi-xbee` Python library**: structured frames with source address, RSSI and checksum, plus remote AT commands. Code looks like `XBeeDevice("/dev/ttyUSB0", 9600).send_data_broadcast("hello")`.
- **Zigbee2MQTT / Home Assistant**: a USB Zigbee coordinator dongle (e.g. Sonoff ZBDongle, CC2652) on a PC or Pi bridges commercial Zigbee bulbs and sensors to MQTT topics. This ties Zigbee and MQTT together.
- **Simulation**: if no hardware is available, run the same code with a USB-to-serial loopback, or simulate 802.15.4 in Cooja/Contiki or NS-3.

## 15. Viva questions

1. **What standard is Zigbee based on?** IEEE 802.15.4 (PHY + MAC). Zigbee adds the network and application layers.
2. **What frequency and data rate?** 2.4 GHz at 250 kbps (also 868/915 MHz).
3. **What are the three device types?** Coordinator, Router and End Device. There is only one coordinator per network.
4. **Why mesh?** Self-healing, longer range through multi-hop, and no single point of failure.
5. **What is a PAN ID?** A 16-bit ID that separates Zigbee networks. All nodes in a network share it.
6. **AT vs API mode?** AT/transparent mode is a raw serial pipe to a fixed destination. API mode uses structured frames with addressing, ACKs and RSSI.
7. **How does Zigbee save power?** End devices sleep and poll their parent. There's a low duty cycle and short frames.
8. **Security?** AES-128, with a network key, link keys and a Trust Center (the coordinator).
9. **Zigbee vs Bluetooth?** Zigbee uses less power, supports more nodes (65k vs 7) and supports mesh, but has a lower data rate.
10. **Why are DH=0, DL=0 on the router?** Address 0x0000 is always the coordinator.
11. **What is ZCL?** The Zigbee Cluster Library: standard clusters such as On/Off and Temperature, so devices from different vendors can work together.
12. **What is a COM port?** A serial port. The USB Explorer's FTDI chip converts USB to UART, so the Pi sees the XBee as `/dev/ttyUSB0` and Windows sees it as `COMx`. `pyserial` opens it like a file.
13. **How does the router join the coordinator?** It sends beacon requests, finds a beacon with a matching PAN ID, sends an association request, and gets a 16-bit address from the coordinator. After that AI = 0 and the Associate LED blinks.
