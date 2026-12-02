# Configure the Pi's XBee as ROUTER from the Pi itself (same as XCTU -> Write).
# Use only if you cannot plug this XBee into the Windows PC / XCTU.
# Close every other program using /dev/ttyUSB0 first.
# Run with: python3 setup_xbee.py
import serial, time

PAN_ID = '1A01'     # <- your group's own PAN ID, same on BOTH modules (never 0)

s = serial.Serial('/dev/ttyUSB0', 9600, timeout=2)
time.sleep(1.2)
s.write(b'+++')                 # enter command mode (no Enter key, 1 s silence before/after)
time.sleep(1.2)
print("+++ -> %r" % s.read_until(b'\r'))  # should print 'OK\r'

for cmd in ['ATID' + PAN_ID, 'ATCE0', 'ATJV1', 'ATDH0', 'ATDL0', 'ATWR', 'ATAI', 'ATCN']:
    s.write((cmd + '\r').encode())
    time.sleep(0.5)
    print("%s -> %r" % (cmd, s.read_until(b'\r')))   # reply ends with \r
s.close()
# ATAI -> '0' means joined to the coordinator. ATCE0 -> ERROR on old router-only firmware is fine.
