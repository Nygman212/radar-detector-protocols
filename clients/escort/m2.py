"""Decoder for the Escort M2 dash cam's `AA 55` frames.

Pure Python, no Bluetooth. The test vectors use it. See escort/M2.md for the
layouts. Field meanings marked Inferred there are decoded the same way here.
The M2 is a dash cam, not a detector. It has no alerts.
"""

SERVICE_UUID = "c46b558b-8dbb-46a8-a991-d0b6ea0ddd60"
TX_UUID = "b5e22df7-31ee-42ab-be6a-9be0837aa344"  # write with response, client to camera
RX_UUID = "b5e22df8-31ee-42ab-be6a-9be0837aa344"  # read and notify, camera to client

HEAD, TAIL = b"\xaa\x55", b"\xbb\x66"


def frame(cmd, *data):
    """Build a client frame: AA 55, len16, cmd, data, sum16, BB 66."""
    body = bytes([cmd, *data])
    s = sum(body) & 0xFFFF
    return HEAD + len(body).to_bytes(2, "little") + body + s.to_bytes(2, "little") + TAIL


def frame_cmd(fr):
    """The command byte of a whole frame."""
    return fr[4]


class FrameBuffer:
    """Reassembles AA 55 frames from notifications. Replies over 20 bytes are split."""

    def __init__(self):
        self.buf = bytearray()

    def feed(self, chunk):
        self.buf += chunk
        out = []
        while True:
            start = self.buf.find(HEAD)
            if start < 0:
                del self.buf[:max(0, len(self.buf) - 1)]  # keep a trailing AA
                break
            del self.buf[:start]
            if len(self.buf) < 4:
                break
            n = int.from_bytes(self.buf[2:4], "little") + 8
            if len(self.buf) < n:
                break
            out.append(bytes(self.buf[:n]))
            del self.buf[:n]
        return out


def _words(b):
    return [int.from_bytes(b[i:i + 2], "little") for i in range(0, len(b) - 1, 2)]


def decode(fr):
    """Decode one complete camera-to-client frame into a dict."""
    fr = bytes(fr)
    if fr[:2] != HEAD or fr[-2:] != TAIL:
        raise ValueError("not an AA 55 frame: %s" % fr.hex(" "))
    n = int.from_bytes(fr[2:4], "little")
    if len(fr) != n + 8:
        raise ValueError("length mismatch: %s" % fr.hex(" "))
    body = fr[4:4 + n]
    if sum(body) & 0xFFFF != int.from_bytes(fr[4 + n:6 + n], "little"):
        raise ValueError("bad checksum: %s" % fr.hex(" "))
    cmd, d = body[0], body[1:]
    out = {"cmd": "%02X" % cmd}
    if cmd == 0x07:
        w = _words(d)
        out.update(type="settings", settings={"%02X" % w[i]: w[i + 1] for i in range(0, len(w) - 1, 2)})
    elif cmd == 0x08:
        w = _words(d)
        out.update(type="setting_info", setting="%02X" % w[0], kind=w[1], words=w[2:])
    elif cmd == 0x12:
        out.update(type="sd_info", status=d[0], word1=int.from_bytes(d[1:5], "little"),
                   byte=d[5], word2=int.from_bytes(d[6:10], "little"))
    elif cmd == 0x13:
        out.update(type="sd_format", result=d[0])
    elif cmd == 0x14:
        out.update(type="sd_status", value=d[0])
    elif cmd == 0x1F:
        parts = d[1:].split(b"\x00")
        out.update(type="firmware", version=".".join(p.decode("ascii") for p in parts if p))
    else:
        out.update(type="other", data=d.hex(" ").upper())
    return out
