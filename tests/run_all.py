#!/usr/bin/env python3
"""
Simulation test for all 19 lab programs - runs each program UNCHANGED on the
same Python version the Pi uses (2.7 or 3.5) against:
  * the REAL kit libraries where they can be obtained:
      legacy Adafruit_MCP230xx + Adafruit_I2C, Adafruit_SSD1306, Adafruit_MCP3008,
      pyserial 3.2.1, paho-mqtt 1.5.1
  * fakes only for the hardware underneath (smbus registers, SPI, GPIO pins,
    Bluetooth radio, BME280 chip), see tests/fakes/
  * a virtual serial cable (socat) as /dev/ttyUSB0 for ZigBee
  * a real local Mosquitto broker and a local HTTP server standing in for
    test.mosquitto.org / api.thingspeak.com (via /etc/hosts)

Needs root (for /dev/ttyUSB0, /etc/hosts, port 80), socat, mosquitto, and
interpreters in PY27 / PY35 env vars. Usage:  sudo -E python3 tests/run_all.py
"""
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAKES = os.path.join(ROOT, 'tests', 'fakes')
PY27 = os.environ.get('PY27', '/tmp/py2.7.18/bin/python')
PY35 = os.environ.get('PY35', '/tmp/py3.5.10/bin/python3.5')
SITE35 = os.environ.get('SITE35', '/tmp/site35')
results = []


def env(extra=None, py=PY27):
    e = dict(os.environ)
    e['PYTHONPATH'] = FAKES + (os.pathsep + SITE35 if py == PY35 else '')
    e['PYTHONUNBUFFERED'] = '1'
    e.update(extra or {})
    return e


def run(py, rel, extra=None, stdin=None, timeout=60):
    p = subprocess.run([py, os.path.join(ROOT, rel)], input=stdin, cwd=os.path.dirname(os.path.join(ROOT, rel)),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env(extra, py),
                       timeout=timeout, universal_newlines=True)
    return p.returncode, p.stdout, p.stderr


def check(num, name, ok, detail):
    results.append((num, name, ok, detail))
    print('%s  #%-2s %-38s %s' % ('PASS' if ok else 'FAIL', num, name, detail if not ok else ''))
    if not ok:
        print('      ' + detail.replace('\n', '\n      ')[:1500])


# ---------------------------------------------------------------- MCP23017 group (Python 2)
def t_mcp():
    rc, out, err = run(PY27, '03_mcp23017/testpp.py')
    ons = err.count('pin 0 = 1'), err.count('pin 4 = 1'), err.count('pin 8 = 1')
    check(4, 'LED blink (testpp.py)', rc == 0 and ons == (4, 4, 4) and 'Error accessing' not in out,
          'rc=%s on-count pins 0/4/8=%s\n%s%s' % (rc, ons, out[-400:], err[-400:]))

    rc, out, err = run(PY27, '03_mcp23017/button_led.py', {'FAKE_PINS': '0x20:10=0@3-5', 'FAKE_MAX_SLEEPS': '8'})
    lines = out.split('\n')
    exp = ['Button Released - LED OFF'] * 3 + ['Button Pressed - LED ON'] * 3 + ['Button Released - LED OFF'] * 2
    check(5, 'Button -> LED (button_led.py)', lines[:8] == exp and 'pin 0 = 1' in err,
          'got %r\n%s' % (lines[:9], err[-400:]))

    rc, out, err = run(PY27, '03_mcp23017/switch_led.py', {'FAKE_PINS': '0x20:9=0@2-3;0x20:10=0@6-7', 'FAKE_MAX_SLEEPS': '10'})
    vals = re.findall(r'Pin (\d+) = (\d+)', out)
    ok = vals[:2] == [('9', '1'), ('10', '1')] and ('9', '0') in vals and ('10', '0') in vals \
        and 'pin 0 = 1' in err and 'pin 4 = 1' in err and set(v for _, v in vals) <= {'0', '1'}
    check(6, 'Two buttons -> two LEDs (switch_led.py)', ok, 'vals=%s\n%s' % (vals[:12], err[-500:]))

    rc, out, err = run(PY27, '03_mcp23017/led_buzzer.py')
    ok = rc == 0 and out.count('LED and Buzzer ON') == 5 and out.count('LED and Buzzer OFF') == 5 \
        and err.count('pin 11 = 1') == 5 and err.count('pin 0 = 1') == 5
    check(7, 'LED + buzzer (led_buzzer.py)', ok, 'rc=%s\n%s%s' % (rc, out, err[-400:]))

    rc, out, err = run(PY27, '03_mcp23017/buzzer.py', {'FAKE_PINS': '0x20:10=0@2-4', 'FAKE_MAX_SLEEPS': '7'})
    vals = re.findall(r'Pin 10 = (\d+)', out)
    ok = vals[:7] == ['1', '1', '0', '0', '0', '1', '1'] and 'pin 11 = 1' in err and 'pin 11 = 0' in err
    check(8, 'Button -> buzzer (buzzer.py)', ok, 'vals=%s\n%s' % (vals, err[-400:]))

    rc, out, err = run(PY27, '06_pir/pir.py', {'FAKE_PINS': '0x21:0=1@2-3;0x21:0=0@0-1;0x21:0=0@4-9', 'FAKE_MAX_SLEEPS': '6'})
    lines = out.split('\n')
    exp = ['person not Available'] * 2 + ['Person Available'] * 2 + ['person not Available'] * 2
    check(12, 'PIR via MCP23017 0x21 (pir.py)', lines[:6] == exp, 'got %r\n%s' % (lines[:7], err[-300:]))


# ---------------------------------------------------------------- OLED (Python 2)
def t_oled():
    shot = '/tmp/oled_screen.txt'
    if os.path.exists(shot):
        os.remove(shot)
    rc, out, err = run(PY27, '01_oled/oled.py', {'FAKE_OLED_OUT': shot})
    screen = open(shot).read() if os.path.exists(shot) else ''
    lit = screen.count('#')
    # text rows: 'Hello...' at y=2..9, 'World...' at y=22..29 ; nothing else lit
    rows = screen.split('\n')
    hello_rows = sum(1 for y in range(2, 12) if '#' in rows[y]) if len(rows) > 30 else 0
    world_rows = sum(1 for y in range(22, 32) if '#' in rows[y]) if len(rows) > 30 else 0
    check(1, 'OLED Hello/World (oled.py)', rc == 0 and lit > 50 and hello_rows >= 6 and world_rows >= 6,
          'rc=%s lit=%s hello_rows=%s world_rows=%s\n%s' % (rc, lit, hello_rows, world_rows, err[-500:]))
    if screen:
        print('      OLED screen (top 32 rows, # = lit pixel):')
        for r in rows[:32]:
            print('      |' + r[:70] + '|')


# ---------------------------------------------------------------- ZigBee over a virtual serial cable
class SerialLink(object):
    """socat pair: /dev/ttyUSB0 (what the program opens) <-> /tmp/xbee_peer (the other XBee)."""
    def __enter__(self):
        for p in ('/dev/ttyUSB0', '/tmp/xbee_peer'):
            if os.path.lexists(p):
                os.remove(p)
        self.p = subprocess.Popen(['socat', 'pty,raw,echo=0,link=/dev/ttyUSB0', 'pty,raw,echo=0,link=/tmp/xbee_peer'],
                                  stderr=subprocess.DEVNULL)
        for _ in range(50):
            if os.path.exists('/dev/ttyUSB0') and os.path.exists('/tmp/xbee_peer'):
                break
            time.sleep(0.1)
        self.fd = os.open('/tmp/xbee_peer', os.O_RDWR | os.O_NOCTTY)
        return self

    def write(self, b, per_char_delay=0):
        if per_char_delay:
            for ch in b:
                os.write(self.fd, bytes([ch]))
                time.sleep(per_char_delay)
        else:
            os.write(self.fd, b)

    def read_for(self, secs):
        import select
        data, end = b'', time.time() + secs
        while time.time() < end:
            r, _, _ = select.select([self.fd], [], [], 0.1)
            if r:
                data += os.read(self.fd, 1024)
        return data

    def __exit__(self, *a):
        os.close(self.fd)
        self.p.terminate()
        self.p.wait()


def start(py, rel, extra=None):
    return subprocess.Popen([py, '-u', os.path.join(ROOT, rel)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env=env(dict({'FAKE_SLEEP': '0'}, **(extra or {})), py),
                            universal_newlines=True)


def stop(p):
    p.kill()
    return p.communicate()[0]


def t_zigbee():
    # Program 2 on the Pi receiving lines from the other XBee
    with SerialLink() as link:
        p = start(PY35, '02_zigbee/Z_COORD_Computer_and_Kit_Code.py')
        time.sleep(1.5)
        for m in (b'hello\n', b'iot lab\n', b'vce\n'):
            link.write(m)
            time.sleep(1.2)
        time.sleep(1.5)
        out = stop(p)
    got = [l for l in out.split('\n') if l.startswith('MSG')]
    check(2, 'ZigBee coordinator receive (Py3.5)', got == ['MSG hello', 'MSG iot lab', 'MSG vce'],
          'got %r\n%s' % (got, out[-600:]))

    # Program 3 on the Pi sending what is typed
    with SerialLink() as link:
        p = start(PY35, '02_zigbee/Z_End_device_Computer_and_Kit_Code.py')
        p.stdin.write('hello\niot lab\n')
        p.stdin.flush()
        data = link.read_for(4)
        stop(p)
    check(3, 'ZigBee end device send (Py3.5)', data == b'hello\niot lab\n', 'peer received %r' % data)

    # Windows XCTU coordinator -> Pi receiver. XCTU console sends each key as typed and '\r' on Enter.
    for py, tag in ((PY35, 'Py3.5'), (PY27, 'Py2.7')):
        with SerialLink() as link:
            p = start(py, '02_zigbee/pi_receiver_xctu.py')
            time.sleep(1.5)
            link.write(b'hello\r', per_char_delay=0.25)      # slow human typing
            link.write(b'iot lab\r', per_char_delay=0.05)
            time.sleep(1.5)
            out = stop(p)
        got = [l for l in out.split('\n') if l.startswith('MSG')]
        check('2x', 'XCTU -> Pi receiver (%s)' % tag, got == ['MSG hello', 'MSG iot lab'], 'got %r\n%s' % (got, out[-600:]))

    # setup_xbee.py against an emulated XBee answering AT commands
    with SerialLink() as link:
        p = start(PY35, '02_zigbee/setup_xbee.py')
        sent, buf, end = [], b'', time.time() + 30
        import select
        while time.time() < end and p.poll() is None:
            r, _, _ = select.select([link.fd], [], [], 0.1)
            if not r:
                continue
            buf += os.read(link.fd, 256)
            if buf.endswith(b'+++'):
                sent.append('+++'); link.write(b'OK\r'); buf = b''
            while b'\r' in buf:
                cmd, buf = buf.split(b'\r', 1)
                cmd = cmd.decode()
                sent.append(cmd)
                link.write(b'0\r' if cmd == 'ATAI' else b'OK\r')
        out = p.communicate()[0] if p.poll() is not None else stop(p)
    exp = ['+++', 'ATID1A01', 'ATCE0', 'ATJV1', 'ATDH0', 'ATDL0', 'ATWR', 'ATAI', 'ATCN']
    check('2s', 'setup_xbee AT commands (Py3.5)', sent == exp and "ATAI -> b'0\\r'" in out,
          'xbee saw %r\n%s' % (sent, out[-600:]))


# ---------------------------------------------------------------- BME280 + ThingSpeak (Python 3)
class TS(BaseHTTPRequestHandler):
    hits = []

    def do_GET(self):
        TS.hits.append(self.path)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(str(len(TS.hits)).encode())

    def log_message(self, *a):
        pass


def t_bme():
    rc, out, err = run(PY35, '04_bme280/BME280.py')
    ok = rc == 0 and out.count('temparature:  ') == 3 and 'pressure:  945.31' in out and 'humidity:  56.27' in out
    check(9, 'BME280 read x3 (BME280.py)', ok, 'rc=%s\n%s%s' % (rc, out, err[-400:]))

    srv = HTTPServer(('127.0.0.1', 80), TS)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    rc, out, err = run(PY35, '04_bme280/BME280_thingspeak.py', {'FAKE_MAX_SLEEPS': '2'})
    srv.shutdown()
    srv.server_close()
    hit = TS.hits[0] if TS.hits else ''
    ok = len(TS.hits) == 3 and hit == '/update?api_key=PG8CFDAJH212PO0X&field1=28.45&field2=945.31&field3=56.27' \
        and 'ThingSpeak entry id:  1' in out
    check(10, 'BME280 -> ThingSpeak HTTP (Py3.5)', ok, 'requests=%r\n%s%s' % (TS.hits, out, err[-600:]))


# ---------------------------------------------------------------- GPIO direct (ultrasonic Py2, servo Py3)
def t_gpio():
    rc, out, err = run(PY27, '05_ultrasonic/ultra.py', {'FAKE_DISTANCE_CM': '24.6', 'FAKE_MAX_SLEEPS': '10', 'FAKE_SPEED': '1'})
    d = [float(x) for x in re.findall(r'Distance:([\d.]+)', out)]
    ok = len(d) >= 5 and all(abs(x - 24.6) < 3 for x in d)
    check(11, 'Ultrasonic distance (ultra.py)', ok, 'readings=%s\n%s' % (d, err[-400:]))

    rc, out, err = run(PY35, '07_servo/motor.py')
    duties = re.findall(r'PWM duty ([\d.]+)', err)
    ok = rc == 0 and duties == ['3.5', '18.5'] * 6 and 'PWM pin 22 freq 100' in err and 'GPIO cleanup' in err
    check(13, 'Servo 10<->160 deg x6 (motor.py)', ok, 'rc=%s duties=%s\n%s' % (rc, duties, err[-400:]))


# ---------------------------------------------------------------- soil (Python 3, real Adafruit_MCP3008)
def t_soil():
    rc, out, err = run(PY35, '08_soil/soil.py', {'FAKE_ADC': '937,928,385,296', 'FAKE_MAX_SLEEPS': '4'})
    vals = [float(x) for x in re.findall(r'moisture content is ([\d.]+)', out)]
    exp = [100 - (v / 1023.0) * 100 for v in (937, 928, 385, 296)]
    ok = len(vals) >= 4 and all(abs(a - b) < 0.01 for a, b in zip(vals[:4], exp))
    check(14, 'Soil moisture via MCP3008 (soil.py)', ok, 'vals=%s exp=%s\n%s' % (vals, exp, err[-400:]))


# ---------------------------------------------------------------- Bluetooth (pair script + Py2 server/client)
def t_bt():
    fakebin = '/tmp/fakebin'
    os.makedirs(fakebin, exist_ok=True)
    with open(fakebin + '/bluetoothctl', 'w') as f:
        f.write('#!/bin/bash\nwhile read l; do echo "[bluetooth]# $l"; done\n')
    os.chmod(fakebin + '/bluetoothctl', 0o755)
    e = dict(os.environ, PATH=fakebin + ':' + os.environ['PATH'])
    t0 = time.time()
    p = subprocess.run(['bash', os.path.join(ROOT, '09_bluetooth/pair.sh')], stdout=subprocess.PIPE, env=e,
                       universal_newlines=True, timeout=60)
    cmds = re.findall(r'# (.*)', p.stdout)
    check(15, 'Bluetooth pairing script (pair.sh)',
          cmds == ['power on', 'agent on', 'default-agent', 'discoverable on', 'scan on'],
          'bluetoothctl got %r' % cmds)

    srv = start(PY27, '09_bluetooth/LL.py')
    time.sleep(1)
    msgs = 'hello\niot lab\nvce\nbluetooth test\nbye\n'
    cli = subprocess.Popen([PY27, os.path.join(ROOT, '09_bluetooth/CLIENT.py')], stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env({'FAKE_SLEEP': '0'}), universal_newlines=True)
    for m in msgs.split('\n')[:5]:          # type one line at a time, like a person
        cli.stdin.write(m + '\n')
        cli.stdin.flush()
        time.sleep(0.3)
    cout = cli.communicate(timeout=10)[0]
    try:
        sout = srv.communicate(timeout=10)[0]
    except subprocess.TimeoutExpired:
        sout = stop(srv)
    got = re.findall(r'received\[(.*)\]', sout)
    ok = 'waiting for the clients' in sout and 'accepted connection from' in sout and \
        got == ['hello', 'iot lab', 'vce', 'bluetooth test', 'bye'] and cout.count('Enter a message:') == 5
    check('16/17', 'Bluetooth server + client (Py2.7)', ok, 'server:\n%s\nclient:\n%s' % (sout, cout))


# ---------------------------------------------------------------- MQTT (real Mosquitto + paho 1.5.1)
def t_mqtt():
    broker = subprocess.Popen(['mosquitto', '-p', '1883'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        sub = start(PY35, '10_mqtt/client1.py')
        time.sleep(2)
        rc1, out1, err1 = run(PY27, '10_mqtt/publisher.py')
        rc2, out2, err2 = run(PY35, '10_mqtt/publisher.py')
        time.sleep(2)
        sout = stop(sub)
    finally:
        broker.terminate()
        broker.wait()
    got = [l for l in sout.split('\n') if l.startswith('iot/topic26')]
    check(18, 'MQTT publisher (Py2.7 and Py3.5)', rc1 == 0 and rc2 == 0 and out1.strip() == 'done' and out2.strip() == 'done',
          'py2: %s %s %s\npy3: %s %s %s' % (rc1, out1, err1[-300:], rc2, out2, err2[-300:]))
    ok = 'connected with mqtt server0' in sout and \
        got == ["iot/topic26 b'BME Sensor data(t,p,h) 28.45 945.31 56.27'"] * 2
    check(19, 'MQTT subscriber (client1.py, Py3.5)', ok, 'subscriber output:\n%s' % sout)


def main():
    if os.geteuid() != 0:
        sys.exit('run as root: sudo -E python3 tests/run_all.py')
    for tool in ('socat', 'mosquitto'):
        if not shutil.which(tool):
            sys.exit('missing tool: ' + tool)
    hosts = open('/etc/hosts').read()
    with open('/etc/hosts', 'a') as f:
        f.write('\n127.0.0.1 test.mosquitto.org api.thingspeak.com\n')
    try:
        print('Python 2.7: %s\nPython 3.5: %s\n' % (PY27, PY35))
        t_oled(); t_zigbee(); t_mcp(); t_bme(); t_gpio(); t_soil(); t_bt(); t_mqtt()
    finally:
        with open('/etc/hosts', 'w') as f:
            f.write(hosts)
    passed = sum(1 for r in results if r[2])
    print('\n%d / %d checks passed' % (passed, len(results)))
    sys.exit(0 if passed == len(results) else 1)


if __name__ == '__main__':
    main()
