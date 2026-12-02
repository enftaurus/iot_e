# Fake pybluez: RFCOMM sockets carried over local TCP (port 5000 + RFCOMM channel),
# so LL.py (server) and CLIENT.py (client) can talk to each other without Bluetooth hardware.
import socket as _s

RFCOMM, L2CAP = 3, 0
PORT_ANY = 0
SERVER_MAC = "B8:27:EB:D3:80:2E"
CLIENT_MAC = "5C:F3:70:11:A2:9B"


class BluetoothError(IOError):
    pass


class BluetoothSocket(object):
    def __init__(self, proto=RFCOMM, _sock=None):
        if proto != RFCOMM:
            raise BluetoothError("fake supports RFCOMM only")
        self._sock = _sock or _s.socket(_s.AF_INET, _s.SOCK_STREAM)
        self._sock.setsockopt(_s.SOL_SOCKET, _s.SO_REUSEADDR, 1)

    def bind(self, addr):
        mac, port = addr
        self._sock.bind(("127.0.0.1", 5000 + port))

    def listen(self, n):
        self._sock.listen(n)

    def accept(self):
        c, _ = self._sock.accept()
        return BluetoothSocket(RFCOMM, c), (CLIENT_MAC, 1)

    def connect(self, addr):
        mac, port = addr
        if mac != SERVER_MAC:
            raise BluetoothError("(112, 'Host is down')  - wrong server MAC %s" % mac)
        self._sock.connect(("127.0.0.1", 5000 + port))

    def send(self, data):
        if not isinstance(data, bytes):
            data = data.encode()
        return self._sock.send(data)

    def recv(self, n):
        return self._sock.recv(n)

    def close(self):
        self._sock.close()
