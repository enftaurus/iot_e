# Stand-in for the kit's /home/pi/ETS_IoT KIT demo/DemoCode/BME280/BME280lib.py
# Same function name and return order the lab programs use: (temperature, pressure, humidity)
_readings = [(28.45, 945.31, 56.27), (28.47, 945.28, 56.19), (28.44, 945.33, 56.31)]
_i = [0]


def readBME280All(addr=0x76):
    r = _readings[_i[0] % len(_readings)]
    _i[0] += 1
    return r
