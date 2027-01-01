# Security Analysis

## Summary

This drone is controlled entirely over an open Wi-Fi network using an unauthenticated, unencrypted UDP protocol. Any device within range can join the network and send flight and camera commands without pairing, without a password, or any session. The protocol includes a checksum, but it provides data integrity only and its algorithm can be found from the companion app. The video channel is exposed on the same way. In practice this means an attacker in Wi-Fi range can take control of the aircraft or passively capture its video feed.

The full byte-level protocol — control packet, button bits, and camera commands — is documented in [`protocol.md`](protocol.md).

## Scope and method

All testing was performed on a single drone in a controlled setting. Findings were produced by combining dynamic analysis where I captured the app's UDP traffic, and static analysis where I decompiled the Android app and reverse-engineered the native camera library.

## Findings

### No authentication on the control channel

The drone exposes an open Wi-Fi access point. Once a device joins, control is accepted over UDP to `192.168.4.153:8090` with no pairing step, no credential, and no token tying commands to the official app or controller.

my Evidence is a laptop that had never been paired with the drone, running code written from the reversed protocol, commanded the real drone, where it follow the command sent from the laptop.

Why is it important? Any device within Wi-Fi range can assume full control of the drone. There is no mechanism to distinguish the owner's controller from someone else.

![Control stream on UDP 8090](img/wireshark-control-packets.png)

*The stick-control stream (`66 … 99` packets) on UDP 8090. Plain UDP, no encryption, no login — anyone on the drone's Wi-Fi can read or replay it.*

### checksum provides integrity, not authentication

Each 8-byte control packet carries a checksum (byte 6), an XOR over the payload bytes. The drone does validate it. When a take-off packet with a deliberately corrupted checksum byte was sent it did not do that command.

That defends against accidental corruption. The checksum algorithm lives in the app and is possible to reproduce, so any attacker can generate packets that pass.

Why is it important? The only gate on the control channel is a public and has a reproducible algorithm. Someone can find this algorithm and make command and send it to the drone.

![BaseCmd builds the packet](img/jadx-basecmd-fields.png)

*The app's `BaseCmd` class, which builds the control packet and holds the checksum routine. The field names (`rollData`, `pitchData`, `yawData`, `powerVal`) match the stick bytes I decoded from traffic.*

### A Open unencrypted video and camera-command channel

The camera/video path is handled by the native library libCamera.so and runs over the same unauthenticated, unencrypted UDP transport as flight control. Camera commands observed and recovered statically form the family: 42 76 start, 42 78 flip, 42 79 switch. Video is transmitted as plaintext 240x320 JPEG frames.

Why is this important? Anyone on the access point can issue camera commands and passively capture the video stream.

![writeRotateCmd in libCamera.so](img/ghidra-writeRotateCmd.png)

*`Socket::writeRotateCmd` in the native library `libCamera.so`. It sends a 2-byte command (`rotateCmd` = `0x42`, `DAT_00171455` = `0x78`) straight over UDP with `sendto` — no auth, no encryption. That `42 78` matches the flip command I captured in traffic.*

![Camera start command in the binary](img/ghidra-startCmd-4276.png)

*The camera start command `42 76` sitting in `libCamera.so`'s command table, referenced by the UDP send code. Same `42 7x` family as flip (`42 78`) and camera-switch (`42 79`).*

## what could people do if they knew this?

Hijack. An attacker in Wi-Fi range joins the open AP, runs a client built from the documented protocol, and takes control including grounding the drone mid-flight via the STOP command.

Eavesdrop. An attacker passively captures the UDP video stream off the open network and reconstructs the JPEG frames.

![Button packets on UDP 8090](img/wireshark-button-packets.png)

*Button-press packets isolated on UDP 8090. With no authentication, the same packets can be crafted and replayed by any device on the network.*

## Root cause

The design trusts the network perimeter control is secured only by being on the drone's Wi-Fi but that perimeter is a single, open, with no cryptographic identity and no confidentiality. It physical location and whether you can connect to the drone is the only safeguard it has.

