# Program 8 - Push Button + Buzzer using MCP23017 (0x20: button = pin 10, buzzer = pin 11)
# Run with: python buzzer.py      (Python 2)
import sys
sys.path.append('/home/pi/Adafruit-Raspberry-Pi-Python-Code-legacy/Adafruit_MCP230xx')

# FIX: the manual prints 'from Adafruit_MCP230XX import ...' but the library
#      file is Adafruit_MCP230xx.py (small xx) - Linux is case-sensitive.
from Adafruit_MCP230xx import Adafruit_MCP230XX
import time

mcp = Adafruit_MCP230XX(busnum = 1, address = 0x20, num_gpios = 16) # MCP23017

# Set pin 10 to input with the pullup resistor enabled
mcp.config(10, mcp.INPUT)
mcp.pullup(10, 1)
mcp.config(11, mcp.OUTPUT)


while (True):
       # FIX: input(10) returns 1024 when released, so shift to print 0 / 1
       print "Pin 10 = %d" % (mcp.input(10) >> 10)
       pin10=mcp.input(10)
       time.sleep(0.2)     # FIX: was commented out - without it the IDLE window floods and freezes
       if (pin10==0):
               mcp.output(11,1)
       else:
               mcp.output(11,0)
