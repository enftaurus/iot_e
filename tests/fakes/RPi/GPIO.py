# Fake RPi.GPIO. Simulates an HC-SR04 echo on the configured ECHO pin and logs PWM duty cycles.
# Env: FAKE_DISTANCE_CM (default 24.6), FAKE_ECHO_PIN (default 18), FAKE_TRIG_PIN (default 16)
import os
import sys
import time

BOARD, BCM = 10, 11
OUT, IN = 0, 1
HIGH, LOW = 1, 0
PUD_UP, PUD_DOWN, PUD_OFF = 22, 21, 20

_mode = [None]
_setup = {}
_level = {}
_echo = {'t0': None}


def setwarnings(flag):
    pass


def setmode(mode):
    _mode[0] = mode


def _check(pin):
    if _mode[0] is None:
        raise RuntimeError("Please set pin numbering mode using GPIO.setmode(GPIO.BOARD) or GPIO.setmode(GPIO.BCM)")
    if pin not in _setup:
        raise RuntimeError("The GPIO channel has not been set up as an OUTPUT or INPUT")


def setup(pin, direction, pull_up_down=PUD_OFF, initial=None):
    if _mode[0] is None:
        raise RuntimeError("Please set pin numbering mode using GPIO.setmode(GPIO.BOARD) or GPIO.setmode(GPIO.BCM)")
    _setup[pin] = direction


def output(pin, value):
    _check(pin)
    if _setup[pin] != OUT:
        raise RuntimeError("The GPIO channel has not been set up as an OUTPUT")
    value = int(bool(value))
    trig = int(os.environ.get('FAKE_TRIG_PIN', '16'))
    if pin == trig and _level.get(pin) == 1 and value == 0:
        _echo['t0'] = time.time()          # falling edge of trigger -> ultrasonic burst
    _level[pin] = value


def input(pin):
    _check(pin)
    if pin == int(os.environ.get('FAKE_ECHO_PIN', '18')):
        t0 = _echo['t0']
        if t0 is None:
            return 0
        width = 2 * float(os.environ.get('FAKE_DISTANCE_CM', '24.6')) / 34300.0
        dt = time.time() - t0
        if dt < 0.0002:
            return 0
        if dt < 0.0002 + width:
            return 1
        _echo['t0'] = None
        return 0
    return _level.get(pin, 0)


def cleanup(*args):
    sys.stderr.write("GPIO cleanup\n")
    _setup.clear()


class PWM(object):
    def __init__(self, pin, freq):
        _check(pin)
        self.pin, self.freq = pin, freq
        sys.stderr.write("PWM pin %d freq %s\n" % (pin, freq))

    def start(self, duty):
        sys.stderr.write("PWM start duty %.1f\n" % duty)

    def ChangeDutyCycle(self, duty):
        if not 0.0 <= duty <= 100.0:
            raise ValueError("dutycycle must have a value from 0.0 to 100.0")
        sys.stderr.write("PWM duty %.1f\n" % duty)

    def ChangeFrequency(self, f):
        self.freq = f

    def stop(self):
        sys.stderr.write("PWM stop\n")
