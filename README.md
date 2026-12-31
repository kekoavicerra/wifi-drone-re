# drone-re

Reverse engineering a cheap Wi-Fi FPV toy drone to find and document the security weaknesses in it.

## Overview

The drone is flown from an Android app over its own open Wi-Fi network. I reverse-engineered that app, its control and video protocol, and its native camera code to see how secure the design is, then wrote a Python client that flies the real drone from my own packets, proving the control channel is wide open. The main weaknesses: no authentication, no encryption, and a checksum that catches errors but doesn't check who's sending.

## What I did

1. Recon. Found the drone's open Wi-Fi network and its IP, and identified the Android app.
2. Captured traffic. Used PCAPdroid on the phone to record the app's packets while flying, then read them in Wireshark.
3. Decoded the control protocol. Worked out the 8-byte control packet the app sends: a start marker, the stick axes, buttons, a checksum, and an end marker. Full spec in [writeup/protocol.md](writeup/protocol.md).
4. Confirmed it in the app. Decompiled the APK in JADX and found the code that builds the same packet, which matched what I saw on the wire.
5. Reversed the camera library. The video path lives in native code, so I loaded libCamera.so into Ghidra and pulled out the camera command set.
6. Built a client. Wrote a Python client from the reversed protocol. With the propellers off, my own packets spun the motors, which proved the decode was right.
7. Security analysis. Wrote up how the drone trusts whoever is on its network. See writeup/security.md.

## Key findings

- No authentication. The Wi-Fi is open and nothing pairs the controller to the drone, so any device in range can fly it.
- The checksum is integrity, not authentication. The drone checks a checksum, but the algorithm is in the app and easy to reproduce, so it stops noise, not an attacker.
- The video channel is open. No authentication and no encryption, same as flight control.

Full detail is in writeup/security.md.

Full detail is in writeup/security.md.

## The client

I use AI to write these two files from the reversed protocol to test it against the real drone:

- `packet.py` builds the 8-byte control packet the stick values, the button byte, and the XOR checksum the same format the app produces.
- `client.py` sends those packets over UDP to the drone at `192.168.4.153:8090`, the same way the app does, repeating each command so it gets through.

To test it, I connected a laptop that had never been paired with the drone to the drone's open Wi-Fi, took the propellers off for safety, and sent my own packets. The motors spun from my crafted take-off packet which proved two things: my protocol decode was correct, and nothing stops an unknown device from controlling the drone. I also sent a take-off packet with a deliberately broken checksum, and the drone ignored it so it does validate the checksum (catching errors) even though it never checks who's sending (no authentication).


## Responsible use

This analysis was done only on my own device, in a controlled setting, for educational purposes. It documents weaknesses to understand them, not to attack anyone else's device.

## Tools

PCAPdroid, Wireshark, JADX, Ghidra, ADB, Python.

## Repo layout

- client/ — the Python control client
- writeup/ — the security findings and screenshots

