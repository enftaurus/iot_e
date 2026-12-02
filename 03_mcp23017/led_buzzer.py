# Program 7 - LED and Buzzer ON together (MCP23017 0x20: LED = pin 0, buzzer = pin 11)
# Run with: python led_buzzer.py      (Python 2)
import time
import sys
sys.path.append('/home/pi/Adafruit-Raspberry-Pi-Python-Code-legacy/Adafruit_MCP230xx')
from Adafruit_MCP230xx import Adafruit_MCP230XX

LED_PIN=0
BUZZER_PIN=11

mcp=Adafruit_MCP230XX(busnum=1,address=0x20,num_gpios=16)
mcp.config(LED_PIN,mcp.OUTPUT)
mcp.config(BUZZER_PIN,mcp.OUTPUT)
mcp.output(LED_PIN,0)
mcp.output(BUZZER_PIN,0)

c=0
while True:
           mcp.output(LED_PIN,1)
           mcp.output(BUZZER_PIN,1)
           print "LED and Buzzer ON"
           time.sleep(1)
           mcp.output(LED_PIN,0)
           mcp.output(BUZZER_PIN,0)
           print "LED and Buzzer OFF"
           time.sleep(1)
           c=c+1
           if c==5:
                   break
