# Program 1 - OLED Display (SSD1306 128x64) - Hello / World
# Run with: python oled.py        (Python 2, kit library Adafruit_SSD1306)
# On-board OLED, I2C address 0x3C, reset pin RST = 24
import time
import Adafruit_SSD1306
from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont
RST=24
disp=Adafruit_SSD1306.SSD1306_128_64(rst=RST,i2c_address=0x3C)
disp.begin()
disp.clear()
disp.display()
width=disp.width
height=disp.height
image=Image.new('1',(width,height))
draw=ImageDraw.Draw(image)
draw.rectangle((0,0,width,height),outline=0,fill=0)
padding=2
top=padding
x=padding
font=ImageFont.load_default()
draw.text((x,top),'Hello...',font=font,fill=255)
draw.text((x,top+20),'World...',font=font,fill=255)
disp.image(image)
disp.display()
time.sleep(5)
