# Program 17 - Bluetooth Client - sends 5 typed messages to the server Pi
# Run with: python CLIENT.py      (Python 2, pybluez)
import bluetooth
bd_addr="B8:27:EB:D3:80:2E"     # <- change to YOUR server Pi's Bluetooth MAC (from pair.sh scan)
port=1
sock=bluetooth.BluetoothSocket(bluetooth.RFCOMM)
sock.connect((bd_addr,port))

for i in range(5):
          text=raw_input('Enter a message:')
          sock.send(text)
sock.close()
