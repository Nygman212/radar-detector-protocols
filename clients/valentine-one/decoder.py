"""Decoder for Valentine One Gen2 ESP packets.

Pure Python, no Bluetooth. The bleak client and the test vectors both use it.
See valentine-one/PROTOCOL.md, and Valentine's ESP Specification for the full
packet set. Field meanings marked Inferred on the page are decoded the same way here.
"""

SERVICE_UUID = "92a0aff4-9e05-11e2-aa59-f23c91aec05e"
V1OUT_SHORT_UUID = "92a0b2ce-9e05-11e2-aa59-f23c91aec05e"  # notify, V1 to client
CLIENTOUT_SHORT_UUID = "92a0b6d4-9e05-11e2-aa59-f23c91aec05e"  # write without response

V1_ID = 0x0A
MY_ID = 0x04  # a third-party device ID. Frames from us start AA DA E4

REQ_VERSION, RESP_VERSION = 0x01, 0x02
INF_DISPLAY_DATA = 0x31
REQ_MUTE_ON, REQ_MUTE_OFF = 0x34, 0x35
REQ_START_ALERT_DATA, RESP_ALERT_DATA = 0x41, 0x43

# Band and arrow bits, the same in the display image and the alert row.
BAND_BITS = {0x01: "Laser", 0x02: "Ka", 0x04: "K", 0x08: "X"}
ARROW_BITS = {0x20: "front", 0x40: "side", 0x80: "rear"}
SWEEP = {1: "All Bogeys", 2: "Logic", 3: "Advanced Logic"}


def frame(packet_id, *payload, dest=V1_ID, origin=MY_ID):
    """Build a client packet: AA, dest, origin, id, len, payload, checksum, AB."""
    body = bytes([0xAA, 0xD0 + dest, 0xE0 + origin, packet_id, len(payload) + 1, *payload])
    return body + bytes([sum(body) & 0xFF, 0xAB])


def frame_cmd(fr):
    """The packet id of a whole frame."""
    return fr[3]


def _valid(b):
    if len(b) < 7 or b[0] != 0xAA:
        return False
    n = b[4] + 6
    return len(b) == n and b[-1] == 0xAB and sum(b[:-2]) & 0xFF == b[-2]


class FrameBuffer:
    """Cuts ESP frames out of notifications. Payload bytes can be AA, so check
    length, checksum, and AB together, and drop one byte to resync when they disagree."""

    def __init__(self):
        self.buf = bytearray()

    def feed(self, chunk):
        self.buf += chunk
        out = []
        while self.buf:
            if self.buf[0] != 0xAA:
                start = self.buf.find(b"\xaa")
                if start < 0:
                    self.buf.clear()
                    break
                del self.buf[:start]
            if len(self.buf) < 5:
                break
            n = self.buf[4] + 6
            if len(self.buf) < n:
                break
            if _valid(self.buf[:n]):
                out.append(bytes(self.buf[:n]))
                del self.buf[:n]
            else:
                del self.buf[:1]
        return out


def _bands(b):
    return [name for bit, name in BAND_BITS.items() if b & bit]


def _arrows(b):
    return [name for bit, name in ARROW_BITS.items() if b & bit]


def decode_display(p):
    """infDisplayData, 8 payload bytes."""
    return {
        "type": "display",
        "bogey": [p[0], p[1]],  # 7-segment images. Different images mean that part blinks
        "bar": p[2],
        "bands": _bands(p[3]),
        "arrows": _arrows(p[3]),
        "blink": p[3] != p[4],
        "mute_led": bool(p[3] & 0x10),  # automatic mutes light only this
        "soft_mute": bool(p[5] & 0x01),
        "sweep": SWEEP.get((p[6] >> 2) & 0x03),
        "aux": [p[5], p[6], p[7]],
    }


def decode_alert(p):
    """respAlertData, one 7-byte row of the alert table."""
    row = {"type": "alert", "index": p[0] >> 4, "count": p[0] & 0x0F}
    if row["count"] == 0:
        row["alert"] = None  # no alerts
        return row
    a = {
        "mhz": (p[1] << 8) | p[2],  # nonzero on laser too (3012 seen). Don't show it for laser
        "front": p[3],
        "rear": p[4],
        "bands": _bands(p[5]),
        "arrows": _arrows(p[5]),
        "priority": bool(p[6] & 0x80),
        "junk": bool(p[6] & 0x40),
        "photo": p[6] & 0x0F,  # photo radar type, Inferred
    }
    if p[5] & 0x10:
        a["bands"].append("Ku")  # 0x10 is Ku in the alert row, the MUTE LED in the display image
    row["alert"] = a
    return row


def decode(fr):
    """Decode one whole, valid ESP frame into a dict."""
    fr = bytes(fr)
    if not _valid(fr):
        raise ValueError("not a valid ESP frame: %s" % fr.hex(" "))
    pid, p = fr[3], fr[5:-2]
    out = {"id": "%02X" % pid, "dest": fr[1] - 0xD0, "origin": fr[2] - 0xE0}
    if pid == INF_DISPLAY_DATA:
        out.update(decode_display(p))
    elif pid == RESP_ALERT_DATA:
        out.update(decode_alert(p))
    elif pid == RESP_VERSION:
        out.update(type="version", version=p.decode("ascii", "replace"))
    else:
        out.update(type="other", payload=p.hex(" ").upper())
    return out
