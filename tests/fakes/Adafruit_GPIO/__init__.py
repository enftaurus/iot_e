# Fake Adafruit_GPIO used underneath the REAL Adafruit_SSD1306 and Adafruit_MCP3008 libraries.
import sys

OUT, IN = 0, 1


class _FakePlatformGPIO(object):
    def setup(self, pin, mode, pull_up_down=None):
        pass

    def set_high(self, pin):
        pass

    def set_low(self, pin):
        pass

    def output(self, pin, value):
        pass


def get_platform_gpio(**kwargs):
    return _FakePlatformGPIO()
