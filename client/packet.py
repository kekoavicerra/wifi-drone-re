def build_packet(roll=0x80, pitch=0x80, throttle=0x80, yaw=0x80, buttons=0x00):
    checksum = roll ^ pitch ^ throttle ^ yaw ^ buttons
    if checksum == 0x66 or checksum == 0x99:
        checksum = checksum + 1
    return bytes([0x66, roll, pitch, throttle, yaw, buttons, checksum, 0x99])

print("nothing: ", build_packet().hex(" "))
print("take off:", build_packet(buttons=0x01).hex(" "))
print("land:    ", build_packet(buttons=0x02).hex(" "))
print("stop:    ", build_packet(buttons=0x04).hex(" "))

print()
print("STOP match:       ", build_packet(0x82, 0x80, 0x80, 0x82, 0x04).hex(" ") == "66 82 80 80 82 04 04 99")
print("right stick match:", build_packet(0x91, 0xFE, 0x80, 0x82, 0x00).hex(" ") == "66 91 fe 80 82 00 6d 99")
print("+1 rule match:    ", build_packet(throttle=0xE6).hex(" ") == "66 80 80 e6 80 00 67 99")