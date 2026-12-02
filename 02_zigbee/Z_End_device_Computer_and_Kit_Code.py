# Program 3 - ZigBee End Device (Sender)
# Run with: python3 Z_End_device_Computer_and_Kit_Code.py   (Python 3 - input() misbehaves on Python 2)
# On the Pi the XBee is on USB -> /dev/ttyUSB0 ; on Windows use the COM block below
import time
import serial

ser=serial.Serial(port='/dev/ttyUSB0',
                          baudrate=9600,
                          parity=serial.PARITY_NONE,
                          stopbits=serial.STOPBITS_ONE,
                          bytesize=serial.EIGHTBITS,
                          timeout=1)

'''
ser=serial.Serial(port='COM12',
                           baudrate=9600,
                           timeout=1)
'''
while True:
           msg=input('Enter text to send to coordinator')
           ser.write((msg+'\n').encode())   # FIX: '\n' ends the line so the receiver's readline() returns at once
           time.sleep(1)
