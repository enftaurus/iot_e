# Program 10 - BME280 data uploaded to ThingSpeak (Cloud)
# ThingSpeak channel: field1 = temp, field2 = pressure, field3 = humidity
# Run with: python3 BME280_thingspeak.py      (Pi must be on the Internet)
import time
import sys
import urllib.request as url
path= '/home/pi/ETS_IoT KIT demo/DemoCode/BME280'

API_KEY='PG8CFDAJH212PO0X'      # <- replace with YOUR channel's Write API Key

sys.path.append(path)
import BME280lib as bme
c=0

while True:
          t,p,h = bme.readBME280All()
          print ('temparature: ',t)
          print( 'pressure: ',p)
          print ('humidity: ',h)
          # FIX: URL kept on ONE line; http (not https) so old Pi certificates can't break it
          req_url = url.urlopen('http://api.thingspeak.com/update?api_key=%s&field1=%s&field2=%s&field3=%s'%(API_KEY,t,p,h))
          print ('ThingSpeak entry id: ', req_url.read().decode())   # 0 = rejected (wrong key / too fast)
          req_url.close()
          time.sleep(15)   # FIX: free ThingSpeak accepts one update every 15 s
