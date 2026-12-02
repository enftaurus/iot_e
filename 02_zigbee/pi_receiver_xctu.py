# Pi receiver when the COORDINATOR is on a Windows PC, typed in the XCTU console.
# XCTU sends '\r' when you press Enter, so read until '\r' (readline() would wait for '\n').
# Run with: python3 pi_receiver_xctu.py     (also works with: python pi_receiver_xctu.py)
import serial

s = serial.Serial('/dev/ttyUSB0', baudrate=9600)   # no timeout: waits for Enter
print("Zigbee Receiver ready on /dev/ttyUSB0...")

while True:
    msg = s.read_until(b'\r').strip()
    if msg:
        print("MSG " + msg.decode('utf-8', 'ignore'))
