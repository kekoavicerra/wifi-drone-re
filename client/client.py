import socket
import sys
import time
from packet import build_packet

DRONE = ("192.168.4.153", 8090)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def send(name, packet, count):
    print("sending", name, "|", packet.hex(" "), "| x", count)
    for i in range(count):
        sock.sendto(packet, DRONE)
        time.sleep(0.04)

neutral = build_packet()
takeoff = build_packet(buttons=0x01)
stop = build_packet(buttons=0x04)

try:
    send("neutral", neutral, 50)
    if "takeoff" in sys.argv:
        send("TAKE OFF", takeoff, 21)
        send("neutral", neutral, 50)
  
    if "badsum" in sys.argv:
        good = build_packet(buttons=0x01)
        bad = bytes([good[0], good[1], good[2], good[3], good[4], good[5], 0x00, good[7]])
        send("BAD CHECKSUM take off", bad, 21)
        send("neutral", neutral, 50)
finally:
    send("STOP", stop, 21)