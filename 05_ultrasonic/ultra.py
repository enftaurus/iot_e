# Program 11 - Ultrasonic Sensor (HC-SR04) - Distance
# Wiring (BOARD numbers): 5V -> VCC, pin 16 -> TRIG, pin 18 -> ECHO, GND -> GND
# Run with: python ultra.py      (Python 2)
import sys
import time
import RPi.GPIO as GPIO
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BOARD)
GPIO_TRIGGER = 16
GPIO_ECHO = 18
GPIO.setup(GPIO_TRIGGER,GPIO.OUT)
GPIO.setup(GPIO_ECHO,GPIO.IN)
GPIO.output(GPIO_TRIGGER,False)
time.sleep(0.5)
while True:
          GPIO.output(GPIO_TRIGGER,True)
          time.sleep(0.00001)
          GPIO.output(GPIO_TRIGGER,False)
          start = time.time()               # FIX: start/stop always defined
          stop = start
          while GPIO.input(GPIO_ECHO)== 0:
                  start = time.time()
          while GPIO.input(GPIO_ECHO)== 1:
                  stop = time.time()
          elapsed = stop-start
          distance = elapsed*34300
          distance= distance/2
          print "Distance:%.1f" %distance
          time.sleep(0.2)                   # FIX: let echoes die out between pings, stops the window flooding
