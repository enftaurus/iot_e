# Fake python-smbus emulating MCP23017 I/O expanders (IOCON.BANK = 0) at 0x20 and 0x21.
# Driven by the REAL legacy Adafruit_MCP230xx / Adafruit_I2C library.
#
# External pin levels come from env FAKE_PINS, e.g. "0x20:10=0@3-5;0x21:0=1@2-4"
#   -> on chip 0x20, pin 10 is pulled LOW during sleep-steps 3..5 (button pressed)
# Default level of an input pin: 1 if its pull-up is on, else FAKE_FLOAT (default 0).
# Every output change is logged to stderr as "MCP 0x20 OUT pin 0 = 1".
import os
import sys
import time

IODIRA, IODIRB, GPPUA, GPPUB, GPIOA, GPIOB, OLATA, OLATB = 0x00, 0x01, 0x0C, 0x0D, 0x12, 0x13, 0x14, 0x15

_chips = {}


def _step():
    f = getattr(time, 'fake_step', None)
    return f() if f else 0


def _rules():
    out = []
    for part in filter(None, os.environ.get('FAKE_PINS', '').split(';')):
        chip, rest = part.split(':')
        pinval, rng = rest.split('@')
        pin, val = pinval.split('=')
        lo, hi = rng.split('-')
        out.append((int(chip, 16), int(pin), int(val), int(lo), int(hi)))
    return out


class _Chip(object):
    def __init__(self, addr):
        self.addr = addr
        self.reg = dict((r, 0) for r in range(0x16))
        self.reg[IODIRA] = self.reg[IODIRB] = 0xFF
        self.out_seen = {}

    def ext_level(self, pin):
        for chip, p, val, lo, hi in _rules():
            if chip == self.addr and p == pin and lo <= _step() <= hi:
                return val
        pullups = self.reg[GPPUA] | (self.reg[GPPUB] << 8)
        if pullups & (1 << pin):
            return 1
        return int(os.environ.get('FAKE_FLOAT', '0'))

    def read(self, reg):
        if reg in (GPIOA, GPIOB):
            base = 0 if reg == GPIOA else 8
            iodir = self.reg[IODIRA if reg == GPIOA else IODIRB]
            olat = self.reg[OLATA if reg == GPIOA else OLATB]
            v = 0
            for b in range(8):
                if iodir & (1 << b):
                    v |= self.ext_level(base + b) << b
                else:
                    v |= olat & (1 << b)
            return v
        return self.reg[reg]

    def write(self, reg, val):
        if reg in (GPIOA, GPIOB):
            reg = OLATA if reg == GPIOA else OLATB
        self.reg[reg] = val
        if reg in (OLATA, OLATB):
            base = 0 if reg == OLATA else 8
            iodir = self.reg[IODIRA if reg == OLATA else IODIRB]
            for b in range(8):
                if not iodir & (1 << b):
                    pin, lvl = base + b, (val >> b) & 1
                    if self.out_seen.get(pin) != lvl:
                        self.out_seen[pin] = lvl
                        sys.stderr.write("MCP 0x%02X OUT pin %d = %d\n" % (self.addr, pin, lvl))


class SMBus(object):
    def __init__(self, bus=1):
        if bus != 1:
            raise IOError("fake smbus: only bus 1 exists on a Pi 3")

    def _chip(self, addr):
        if addr not in (0x20, 0x21):
            raise IOError(121, "Remote I/O error (no device at 0x%02X)" % addr)
        return _chips.setdefault(addr, _Chip(addr))

    def write_byte_data(self, addr, reg, val):
        # real python-smbus casts val to an unsigned 8-bit value in C
        self._chip(addr).write(reg & 0xFF, val & 0xFF)

    def read_byte_data(self, addr, reg):
        return self._chip(addr).read(reg & 0xFF)
