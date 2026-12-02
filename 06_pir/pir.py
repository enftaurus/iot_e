# Program 12 - PIR Sensor - Person detection (second MCP23017 at 0x21, PIR OUT -> GPA0 = pin 0)
# Wiring: 5V -> VCC, GPA0 -> OUT, GND -> GND
# Run with: python pir.py      (Python 2)
import sys
sys.path.append('/home/pi/Adafruit-Raspberry-Pi-Python-Code-legacy/Adafruit_MCP230xx')
from Adafruit_MCP230xx import Adafruit_MCP230XX
import time
mcp=Adafruit_MCP230XX(busnum=1,address=0x21,num_gpios=16)
mcp.config(0,mcp.INPUT)
mcp.pullup(0,1)
while(True):
                  i=mcp.input(0)
                  if i==1:
                          print "Person Available"
                  else:
                          print "person not Available"
                  time.sleep(1)
