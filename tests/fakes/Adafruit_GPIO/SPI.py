# Fake Adafruit_GPIO.SPI: an MCP3008 on SPI0.0 answering with ADC values from FAKE_ADC
# (comma list, one per read; the last value repeats). The REAL Adafruit_MCP3008 decodes them.
import os

MSBFIRST, LSBFIRST = 0, 1


class SpiDev(object):
    def __init__(self, port, device, max_speed_hz=500000):
        if (port, device) != (0, 0):
            raise IOError(2, "No such file or directory: /dev/spidev%d.%d" % (port, device))
        self.values = [int(v) for v in os.environ.get('FAKE_ADC', '512').split(',')]
        self.i = 0

    def set_clock_hz(self, hz):
        pass

    def set_mode(self, mode):
        pass

    def set_bit_order(self, order):
        pass

    def transfer(self, data):
        channel = (data[0] >> 3) & 0x07       # MCP3008 single-ended command byte: 0b11ccc000
        val = self.values[min(self.i, len(self.values) - 1)]
        self.i += 1
        assert channel == 0, "test expects channel 0 (A0)"
        return [(val >> 9) & 0x01, (val >> 1) & 0xFF, (val & 0x01) << 7]

    def close(self):
        pass


class BitBang(object):
    def __init__(self, *a, **k):
        raise RuntimeError("fake: software SPI not emulated")
