"""Decoder for Escort Redline 360c, Redline Ci 360c, Max 360c, Max 360c Mk II, Max 360 Mk II, MaxCam 360c, Max 4, and Max 3 `F5` frames.
The Cobra DualPro 360 uses the long `A9` form too.

Pure Python, no Bluetooth. The bleak client and the test vectors both use it.
See escort/PROTOCOL.md for the layouts. Field meanings marked Inferred there are
decoded the same way here, so check the page before you rely on one.
"""

SERVICE_UUID = "b5e22de9-31ee-42ab-be6a-9be0837aa344"
TX_UUID = "b5e22dea-31ee-42ab-be6a-9be0837aa344"  # write, client to detector
RX_UUID = "b5e22deb-31ee-42ab-be6a-9be0837aa344"  # notify, detector to client

# Band byte r2: (r2 & 0x1F) >> 2. K, Ka, and laser are Verified. The rest are Inferred.
BANDS = {0: "X", 1: "Ku", 2: "K", 4: "Ka", 5: "POP", 6: "Laser", 7: "Strelka"}
# Bit 6 set: the same index picks a photo radar type. Inferred, never seen on a real signal.
PHOTO = {0: "MultaRadar CD", 1: "MultaRadar CT", 2: "Gatso", 3: "VG-2", 4: "Robot"}

# Redline Ci 360c laser record r1, by the source shot at it. Tester entries are
# named by shot order only, not yet checked against the Ci's own screen. Real LTI TruSpeed S and the
# tester's TruSpeed/TruCam button both gave 08.
CI_LASER_R1 = {
    0x08: "LTI TruSpeed S (real) or tester TruSpeed/TruCam",
    0x16: "tester PL3/PL4/ProLite+",
    0x18: "tester PL2/Laser Atlanta",
    0x1E: "tester Stalker/StalkerLR",
    0x20: "tester LRB/100/200/Compact/Marksman",
}


def band_block_bits(block):
    """Band block b0 to b5 as switches. Labels from the Max 4, Max 360c, Max 360c Mk II, Max 360 Mk II, and Max 3 maps.

    rdr is b1 bit 0, a switch only the Max 3 has. What it does is open.
    multaradar is the b4 mask (02 and 04). multaradar_cd is b4 02 and multaradar_ct is b4 04,
    Verified one at a time on the Max 360c Mk II. Which is which on the Ci is open.
    ka_narrow lists the Ka Narrow segments that are on: b2 bits 0 to 6 are 1 to 7, b3 bits 0 to 2 are 8 to 10.
    k_narrow lists the K-Band Narrow segments that are on: b3 bits 3 to 6 are 1 to 4 (Redline 360c labels).
    """
    b = bytes(block)
    out = {"x": bool(b[0] & 0x01), "k": bool(b[0] & 0x02), "ka_superwide": bool(b[0] & 0x04),
           "pop": bool(b[0] & 0x08), "laser": bool(b[0] & 0x20), "tsr": bool(b[1] & 0x02),
           "rdr": bool(b[1] & 0x01)}  # rdr: b1 bit 0, Max 3 only, Verified there
    if len(b) >= 4:
        out["ka_narrow"] = [i + 1 for i in range(7) if b[2] & (1 << i)] + [i + 8 for i in range(3) if b[3] & (1 << i)]
        out["k_narrow"] = [i + 1 for i in range(4) if b[3] & (0x08 << i)]
    if len(b) >= 6:
        out.update(multaradar=b[4] & 0x06, multaradar_cd=bool(b[4] & 0x02), multaradar_ct=bool(b[4] & 0x04),
                   mesta_fusion=bool(b[5] & 0x02))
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
            return []  # Max 4 sends non-F5 notifications. With an empty buffer, drop them whole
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


def _band(r2):
    idx = (r2 & 0x1F) >> 2
    if r2 & 0x40:
        return PHOTO.get(idx, "unknown")
    return BANDS.get(idx, "unknown")


def _radar(r0, r1, r2, rec):
    """Frequency for radar. For laser, r0 and r1 aren't a frequency, so keep r0 as sent."""
    if rec["band"] == "Laser":
        rec["laser_r0"] = r0  # Redline 360c: a type field, meaning open. Others send 00
        rec["laser_r1"] = r1  # Redline Ci 360c: gun ID, see CI_LASER_R1. Others send 00
    else:
        rec["mhz"] = ((r2 & 0x03) << 14) | ((r1 & 0x7F) << 7) | (r0 & 0x7F)
    return rec


def decode_short(r):
    """Short form, four bytes: r0, r1 frequency, r2 band, r3 strength. MaxCam 360c and Max 4."""
    r0, r1, r2, r3 = r
    return _radar(r0, r1, r2, {"band": _band(r2), "strength": r3})


def decode_long(r):
    """Long form, five bytes. Redline 360c, Max 360c, Max 360c Mk II, and Max 360 Mk II.

    r3 bits 5 and 6 are the arrow, r3 bits 0 to 4 front strength, r4 rear strength.
    All three are Inferred. bit5 is band byte bit 5. On the Redline Ci 360c it was
    clear on locked-out signals and set on live ones (Verified).
    """
    r0, r1, r2, r3, r4 = r
    rec = {"band": _band(r2), "arrow": (r3 >> 5) & 0x03, "front": r3 & 0x1F, "rear": r4, "bit5": bool(r2 & 0x20)}
    return _radar(r0, r1, r2, rec)


def _alerts(cmd, d):
    size, fn = (4, decode_short) if cmd == 0x82 else (5, decode_long)
    if len(d) % size:
        raise ValueError("%02X data is not a multiple of %d bytes" % (cmd, size))
    return [fn(d[i:i + size]) for i in range(0, len(d), size)]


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
    if cmd in (0x82, 0xA9):
        out.update(type="alerts", form="short" if cmd == 0x82 else "long", alerts=_alerts(cmd, d))
    elif cmd == 0x99:
        out.update(type="status", status=d[0], muted=bool(d[0] & 0x04))
        if len(d) > 1:  # combined status frame: an alert list frame without F5 and len
            out.update(form="short" if d[1] == 0x82 else "long", alerts=_alerts(d[1], d[2:]))
    elif cmd == 0x95:
        out.update(type="model", family=d[0], name=_ascii(d[1:]))
    elif cmd == 0x92:
        out.update(type="version", version=_ascii(d[1:]))
    elif cmd == 0x9E:
        out.update(type="mute_echo", muted=d[0] == 0x01)
    elif cmd == 0x80:
        out.update(type="button", value=d[0])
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
    elif cmd == 0xAC:
        out.update(type="k_filters", values=_pairs(d))
    elif cmd == 0xAE:
        out.update(type="k_filter_range", id="%02X" % d[0], range=list(d[1:]))
    elif cmd == 0xF0:
        out.update(type="unsupported", request="%02X" % d[0])
    elif cmd == 0xA3:
        out.update(type="login_state", accepted=d == b"\x00", value=d[0])
    elif cmd in (0xA1, 0xA2):
        out.update(type="login_challenge" if cmd == 0xA1 else "login_answer", length=len(d))
    elif cmd in (0xA6, 0xA7):
        out.update(type="speed_request", data=d.hex(" ").upper())
    else:
        out.update(type="other", data=d.hex(" ").upper())
    return out
