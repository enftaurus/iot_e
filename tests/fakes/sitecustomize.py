# Loaded automatically by Python when tests/fakes is on PYTHONPATH.
# Speeds up time.sleep() and stops endless "while True" programs after N sleeps,
# so every lab program can run unattended. Works on Python 2.7 and 3.5.
import os
import sys
import time

_real_sleep = time.sleep
_state = {'n': 0}
_speed = float(os.environ.get('FAKE_SPEED', '0.01'))
_max = int(os.environ.get('FAKE_MAX_SLEEPS', '0'))


def step():
    """Number of time.sleep() calls made so far (used by the fakes as a clock)."""
    return _state['n']


def _fast_sleep(sec):
    _state['n'] += 1
    if _max and _state['n'] > _max:
        sys.stdout.flush()
        os._exit(0)          # clean stop of an endless loop, like pressing Ctrl+C
    _real_sleep(sec * _speed)


if os.environ.get('FAKE_SLEEP', '1') == '1':
    time.sleep = _fast_sleep
time.fake_step = step
