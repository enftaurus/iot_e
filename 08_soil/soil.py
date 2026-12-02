# Program 14 - Soil Moisture Sensor using MCP3008 (ADC), channel A0, SPI port 0 device 0
# Wiring: 5V -> VCC, GND -> GND, A0 -> A0
# Run with: python3 soil.py      (SPI must be enabled in raspi-config)
import time
import Adafruit_GPIO.SPI as SPI
import Adafruit_MCP3008

SPI_PORT=0
SPI_DEVICE=0

mcp=Adafruit_MCP3008.MCP3008(
          spi=SPI.SpiDev(SPI_PORT,SPI_DEVICE))

while True:
          t=mcp.read_adc(0)
          p=(100-(t/1023.0)*100)
          print('moisture content is',p)
          time.sleep(3)
