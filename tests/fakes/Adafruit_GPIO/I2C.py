# Fake Adafruit_GPIO.I2C: captures the SSD1306 frame buffer the real library sends,
# and writes it as ASCII art to FAKE_OLED_OUT so the test can check what is on the screen.
import os


class _Device(object):
    def __init__(self, address, busnum):
        if address != 0x3C:
            raise IOError(121, "Remote I/O error (no device at 0x%02X)" % address)
        self.buf = []

    def write8(self, register, value):
        if register == 0x00:          # command byte -> a new frame transfer is starting
            if len(self.buf) >= 1024:
                self._dump()
            self.buf = [] if len(self.buf) >= 1024 else self.buf

    def writeList(self, register, data):
        if register == 0x40:          # display data
            self.buf.extend(data)
            if len(self.buf) == 1024:
                self._dump()

    def _dump(self):
        path = os.environ.get('FAKE_OLED_OUT')
        if not path:
            return
        rows = []
        for y in range(64):
            page, bit = y // 8, y % 8
            rows.append(''.join('#' if (self.buf[page * 128 + x] >> bit) & 1 else '.' for x in range(128)))
        with open(path, 'w') as f:
            f.write('\n'.join(rows) + '\n')


def get_i2c_device(address, busnum=None, i2c_interface=None, **kwargs):
    return _Device(address, busnum)
