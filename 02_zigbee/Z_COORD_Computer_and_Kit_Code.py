# Program 2 - ZigBee Coordinator (Receiver)
# Run with: python3 Z_COORD_Computer_and_Kit_Code.py      (run this FIRST)
# On the Pi the XBee is on USB -> /dev/ttyUSB0 (check: ls /dev/ttyUSB*)
# On a Windows PC use the COM block below instead (Device Manager -> Ports)
import time
import serial

s=serial.Serial( port='/dev/ttyUSB0',
                        baudrate=9600,
                        parity=serial.PARITY_NONE,
                        stopbits=serial.STOPBITS_ONE,
                        bytesize=serial.EIGHTBITS,
                        timeout=1 )

'''
s=serial.Serial( port='COM4',
                         baudrate=9600,
                         timeout=1 )
'''

while True:
           msg=s.readline().strip()
           if msg:                          # FIX: skip the empty "MSG" line printed every second when nothing arrives
                   print("MSG",msg.decode())
           time.sleep(1)
