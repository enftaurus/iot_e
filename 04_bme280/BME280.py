# Program 9 - BME280 Temperature, Pressure, Humidity (on-board, I2C)
# Run with: python3 BME280.py
path= '/home/pi/ETS_IoT KIT demo/DemoCode/BME280'
import time
import sys
sys.path.append(path)
import BME280lib as bme
c=0

while True:
          t,p,h = bme.readBME280All()
          print ('temparature: ',t)
          print( 'pressure: ',p)
          print ('humidity: ',h)
          time.sleep(2)
          c=c+1
          if c==3:

                  break
