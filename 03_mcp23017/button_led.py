# Program 5 - Push Button turns LED ON / OFF (MCP23017 0x20: LED = pin 0, button = pin 10)
# Run with: python button_led.py      (Python 2)
import time
import sys
sys.path.append('/home/pi/Adafruit-Raspberry-Pi-Python-Code-legacy/Adafruit_MCP230xx')
from Adafruit_MCP230xx import Adafruit_MCP230XX

LED_PIN=0
BUTTON_PIN=10

mcp=Adafruit_MCP230XX(busnum=1,address=0x20,num_gpios=16)

mcp.config(LED_PIN,mcp.OUTPUT)
mcp.output(LED_PIN,0)
mcp.config(BUTTON_PIN,mcp.INPUT)
mcp.pullup(BUTTON_PIN,1)

while True:
           b=mcp.input(BUTTON_PIN)
           if b==0:
                   mcp.output(LED_PIN,1)
                   print "Button Pressed - LED ON"
           else:
                   mcp.output(LED_PIN,0)
                   print "Button Released - LED OFF"
           time.sleep(0.2)
