"""Decoder for Cobra RAD 700i, RAD 490i, and RAD 480i `F5` frames.

The DualPro 360 sends the long `A9` form. Use clients/escort/decoder.py for it.
On the RAD 490i and RAD 480i the laser `pps` field is a fixed 128, not a pulse rate.

Pure Python, no Bluetooth. The bleak client and the test vectors both use it.
See cobra/PROTOCOL.md for the layouts. Field meanings marked Inferred there are
decoded the same way here, so check the page before you rely on one.
"""

SERVICE_UUID = "2a668fa4-2902-4468-8568-3ebe69a930a0"
TX_UUID = "b5e22dea-31ee-42ab-be6a-9be0837aa344"  # write, client to detector
RX_UUID = "b5e22deb-31ee-42ab-be6a-9be0837aa344"  # notify, detector to client

# Band byte r2: (r2 & 0x1F) >> 2. K, Ka, and laser are Verified. The rest are Inferred.
BANDS = {0: "X", 1: "Ku", 2: "K", 4: "Ka", 5: "POP", 6: "Laser", 7: "Strelka"}
# Bit 6 set: the same index picks a photo radar type. Inferred, never seen on a real signal.
PHOTO = {0: "MultaRadar CD", 1: "MultaRadar CT", 2: "Gatso", 3: "VG-2", 4: "Robot"}


def band_block_bits(block):
    """Cobra band block b0 to b4 as switches. X, K, Ka Super Wide, and laser are Verified on the RAD 700i, RAD 490i, and RAD 480i.

    b4 is one MultaRadar setting on the RAD 700i: 06 on, 00 off.
    """
    b = bytes(block)
    out = {"x": bool(b[0] & 0x01), "k": bool(b[0] & 0x02), "ka_superwide": bool(b[0] & 0x04), "laser": bool(b[0] & 0x20)}
    if len(b) >= 5:
        out["multaradar"] = b[4] != 0
    return out


def frame(cmd, *data):
    """Build a client frame: F5, len, cmd, data."""
    return bytes([0xF5, 1 + len(data), cmd, *data])


class FrameBuffer:
    """Reassembles F5 frames from notifications, which can split or join frames."""

    def __init__(self):
        self.buf = bytearray()

    def feed(self, chunk):
        """Add one notification. Returns the list of complete frames."""
        if not self.buf and chunk[:1] != b"\xf5":
            return []  # non-F5 notification with an empty buffer: drop it whole
        self.buf += chunk
        out = []
        while self.buf:
            if self.buf[0] != 0xF5:
                start = self.buf.find(b"\xf5")
                if start < 0:
                    self.buf.clear()
                    break
                del self.buf[:start]
            if len(self.buf) < 2 or len(self.buf) < self.buf[1] + 2:
                break
            n = self.buf[1] + 2
            out.append(bytes(self.buf[:n]))
            del self.buf[:n]
        return out


def decode_record(r):
    """Decode one four-byte short form alert record: r0, r1 frequency, r2 band, r3 strength."""
    r0, r1, r2, r3 = r
    idx = (r2 & 0x1F) >> 2
    photo = bool(r2 & 0x40)
    band = PHOTO.get(idx, "unknown") if photo else BANDS.get(idx, "unknown")
    rec = {
        "band": band,
        "strength": r3,
        # Cobra: bit 5 clear means the detector is suppressing the alert (lockout, Quiet Drive)
        "suppressed": not (r2 & 0x20),
    }
    if band == "Laser":
        rec["pps"] = ((r1 & 0x7F) << 7) | (r0 & 0x7F)
    else:
        rec["mhz"] = ((r2 & 0x03) << 14) | ((r1 & 0x7F) << 7) | (r0 & 0x7F)
    return rec


def _ascii(b):
    return bytes(b).split(b"\x00", 1)[0].decode("ascii", "replace")


def _pairs(b):
    return {"%02X" % b[i]: b[i + 1] for i in range(0, len(b) - 1, 2)}


def decode(fr):
    """Decode one complete detector-to-client frame into a dict."""
    if len(fr) < 3 or fr[0] != 0xF5 or len(fr) != fr[1] + 2:
        raise ValueError("not a complete F5 frame: %s" % bytes(fr).hex(" "))
    cmd, d = fr[2], bytes(fr[3:])
    out = {"cmd": "%02X" % cmd}
    if cmd == 0x82:
        if len(d) % 4:
            raise ValueError("82 data is not a multiple of 4 bytes")
        out.update(type="alerts", alerts=[decode_record(d[i:i + 4]) for i in range(0, len(d), 4)])
    elif cmd == 0x99:
        out.update(type="status", status=d[0], muted=bool(d[0] & 0x04))
        if len(d) > 1:
            out["alert_frame"] = "%02X" % d[1]
    elif cmd == 0x95:
        out.update(type="model", family=d[0], name=_ascii(d[1:]))
    elif cmd == 0x92:
        out.update(type="version", version=_ascii(d[1:]))
    elif cmd == 0x9E:
        out.update(type="mute_echo", muted=d[0] == 0x01)
    elif cmd == 0x80:
        out.update(type="button", value=d[0])
    elif cmd == 0x84:
        out.update(type="lockout_ack", value=d[0])
    elif cmd == 0x86:
        out.update(type="unlock_ack", value=d[0])
    elif cmd == 0x81:
        out.update(type="gps_fitted", gps=d[0] == 0x01)
    elif cmd == 0xA8:
        out.update(type="display_caps", value=d[0])
    elif cmd == 0x8A:
        out.update(type="settings", settings=_pairs(d))
    elif cmd == 0x8B:
        out.update(type="setting_info", setting="%02X" % d[0], allowed=list(d[1:]))
    elif cmd == 0x8C:
        out.update(type="band_block", block=d.hex(" ").upper(), bits=band_block_bits(d))
    elif cmd == 0x8F:
        out.update(type="band_mask", block=d.hex(" ").upper())
    elif cmd == 0x97:
        out.update(type="markers", m1=d[0], m2=d[1])
    elif cmd == 0x9B:
        out.update(type="marker_mask", m1=d[0], m2=d[1])
    elif cmd == 0xA3:
        out.update(type="login_state", accepted=d == b"\x00")
    elif cmd in (0xA1, 0xA2):
        out.update(type="login_challenge" if cmd == 0xA1 else "login_answer", length=len(d))
    else:
        out.update(type="other", data=d.hex(" ").upper())
    return out
