# Protocol

The drone is controlled over its open Wi-Fi network using plaintext UDP — no
encryption, no authentication. This documents the control protocol and the
camera-command family, recovered from packet captures and confirmed against the
Android app (`WiFi_CAM`) and the native library `libCamera.so`.

## Control packet (8 bytes, UDP to port 8090)

Every control packet is 8 bytes. It opens and closes with fixed markers, and the
bytes in between carry the stick movements and any button press.

| Byte | Resting value | What it does |
|------|---------------|-------------|
| 0 | `0x66` | Start marker (always `66`) |
| 1 | `0x80` | Move left / right (roll) |
| 2 | `0x80` | Move forward / back (pitch) |
| 3 | `0x80` | Go up / down (throttle) |
| 4 | `0x80` | Turn left / right (yaw) |
| 5 | `0x00` | Which button is pressed |
| 6 | — | Error-check value (checksum) |
| 7 | `0x99` | End marker (always `99`) |

The four movement bytes rest at `0x80` (center, no input). A value above or below
`0x80` pushes that stick one way or the other — the further from `0x80`, the
stronger the input. With everything centered, a packet looks like
`66 80 80 80 80 00 00 99`.

The checksum (byte 6) is an XOR of bytes 1–5, with 1 added if the result lands on
`0x66` or `0x99` (so it can't be mistaken for the start or end marker). With the
sticks centered, bytes 5 and 6 match — the four `0x80` bytes XOR-cancel, leaving
only the button value.

### Example command packets

| Command | Packet |
|---------|--------|
| Neutral (nothing pressed) | `66 80 80 80 80 00 00 99` |
| Take off | `66 80 80 80 80 01 01 99` |
| Land | `66 80 80 80 80 02 02 99` |
| STOP | `66 80 80 80 80 04 04 99` |

## Button bits (byte 5)

| Bit | Button |
|-----|--------|
| `01` | Take off |
| `02` | Land |
| `04` | STOP |
| `08` | Rotate (per app code; effect not confirmed in traffic) |
| `10` | Headless mode |
| `80` | Checkout (likely calibration) |

Buttons are bit flags. One button press is sent as a burst of ~21 identical
packets (UDP has no delivery guarantee); control packets go out ~25 times a
second.

## Camera commands (2 bytes, video channel)

Handled by the native library `libCamera.so` over the same open UDP transport.
Each command is a 2-byte datagram sent by a `Socket::write…Cmd()` function.

| Command | Meaning | Source |
|---------|---------|--------|
| `42 76` | Start video | Traffic + code |
| `42 77` | Unknown | Code only (never seen in traffic) |
| `42 78` | Flip | Traffic + code (`writeRotateCmd`) |
| `42 79` | Camera switch | Code (`writeCameraSwitch`) |

Video frames are plaintext JPEG, 240×320.

## Other traffic

A separate idle/heartbeat packet, `aa 80 80 00 80 00 80 55` (`snapData`), is
sent roughly every 0.8 seconds.

## Further work

- Identify what `42 77` does — it's referenced in the code but never appeared in capture.
- Determine whether the `08` "rotate" button bit and the `42 78` camera flip are the same feature or two different one.
