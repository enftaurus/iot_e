# Program 16 - Bluetooth Server (RFCOMM port 1) - run on the receiving Pi FIRST
# Run with: python LL.py      (Python 2, pybluez)
import bluetooth
import time
server_sock=bluetooth.BluetoothSocket(bluetooth.RFCOMM)
port=1
server_sock.bind(("",port))
server_sock.listen(5)
print "waiting for the clients"
client_sock,address = server_sock.accept()
print "accepted connection from", address
for i in range(5):
          data = client_sock.recv(1024)
          print "received[%s]" % data
client_sock.close()
server_sock.close()
