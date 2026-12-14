"""Decoder for AntiLaser Priority (ALP) frames on the data characteristic.

Pure Python, no Bluetooth. The bleak client and the test vectors both use it.
See alp/PROTOCOL.md for the layouts. Fields marked open there are returned raw.
PIN bytes and the PIN reply are not decoded here, on purpose.
"""

SERVICE_UUID = "7fa87280-a560-45a1-ab47-d74b6517b8ee"
DATA_UUID = "7fa87381-a560-45a1-ab47-d74b6517b8ee"  # checksummed frames, both ways
PIN_UUID = "7fa87482-a560-45a1-ab47-d74b6517b8ee"  # PIN write and reply. Not decoded here
STATUS_UUID = "7fa88583-a560-45a1-ab47-d74b6517b8ee"  # one 3-byte frame at PIN accept
ADVERT_SERVICE_16 = 0x6570

# Frame length by header byte. There is no length byte. Verified on every frame captured.
LENGTHS = {0x90: 4, 0x91: 5, 0x92: 6, 0x97: 11, 0x9B: 15, 0x9E: 18, 0xE0: 4, 0x04: 4}

PROFILES = {0x00: "A", 0x01: "B", 0x02: "C"}
DIRECTIONS = {0x06: "front", 0x07: "rear"}

# Gun IDs seen on one ALP. "real" is a real gun. "tester" is a tester button, which imitates
# a gun family. Whether a real gun of that family gives the same ID is open.
GUNS = {
    0x0E: ("real", "LTI TruSpeed S"),
    0x0A: ("tester", "TruSpeed/TruCam"),
    0x04: ("tester", "PL3/PL4/ProLite+"),
    0x1F: ("tester", "PL2/Laser Atlanta"),
    0x12: ("tester", "Stalker/StalkerLR"),
    0x01: ("tester", "LRB/100/200/Compact/Marksman"),
}

# Phone frames seen working.
PROFILE_STEP = (0xE0, 0x0D, 0x00)
PERIODIC = (0xE0, 0x01, 0x00)


def checksum(body):
    """Sum of every byte, AND 7F."""
    return sum(body) & 0x7F


def frame(hdr, *data):
    """Build a data characteristic frame: hdr, data, checksum."""
    body = bytes([hdr, *data])
    return body + bytes([checksum(body)])


class FrameBuffer:
    """Cuts data characteristic frames out of notifications by header length.

    The capture had one frame per notification, so this is a safety net.
    An unknown header drops the buffer, since the length can't be known.
    """

    def __init__(self):
        self.buf = bytearray()

    def feed(self, chunk):
        self.buf += chunk
        out = []
        while self.buf:
            n = LENGTHS.get(self.buf[0])
            if n is None:
                self.buf.clear()
                break
            if len(self.buf) < n:
                break
            out.append(bytes(self.buf[:n]))
            del self.buf[:n]
        return out


def frame_cmd(fr):
    return fr[0]


def decode(fr, char="data"):
    """Decode one complete frame into a dict. char is "data" or "status"."""
    fr = bytes(fr)
    if char == "status":
        return {"type": "status_char", "value": fr.hex(" ").upper()}
    if char != "data":
        raise ValueError("PIN characteristic frames are not decoded here")
    hdr = fr[0] if fr else None
    if hdr not in LENGTHS or len(fr) != LENGTHS[hdr]:
        raise ValueError("not a complete ALP frame: %s" % fr.hex(" "))
    if checksum(fr[:-1]) != fr[-1]:
        raise ValueError("bad checksum: %s" % fr.hex(" "))
    kind, d = fr[1], fr[2:-1]
    out = {"hdr": "%02X" % hdr, "kind": "%02X" % kind}
    if hdr == 0x90 and kind in DIRECTIONS:
        source, name = GUNS.get(d[0], ("unknown", None))
        out.update(type="laser", direction=DIRECTIONS[kind], gun="%02X" % d[0], gun_source=source, gun_name=name)
    elif hdr == 0x90 and kind == 0x11:
        out.update(type="profile", profile=PROFILES.get(d[0], "unknown"), value=d[0])
    elif hdr == 0x90 and kind == 0x03:
        out.update(type="idle", value=d[0])
    elif hdr == 0x90:
        out.update(type="status_other", value=d[0])  # 02, 0D: meaning open
    elif hdr == 0x91:
        out.update(type="ready", data=d.hex(" ").upper())
    elif hdr == 0x92:
        out.update(type="profile_block", data=d.hex(" ").upper())
    elif hdr in (0x97, 0x9B, 0x9E):
        out.update(type="open", length=len(fr))  # content withheld in the docs until decoded
    elif hdr == 0xE0 and (kind, d[0]) == PROFILE_STEP[1:]:
        out.update(type="profile_step")
    elif hdr == 0xE0 and (kind, d[0]) == PERIODIC[1:]:
        out.update(type="periodic")
    else:
        out.update(type="other", data=d.hex(" ").upper())
    return out
