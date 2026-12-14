"""Decoder for Uniden R4, R4W, R8, R8W, and R9W text messages.

Pure Python, no Bluetooth. The bleak client and the test vectors both use it.
The Radenso DS1 sends the same formats, so clients/radenso-ds1 reuses this file.
See uniden/PROTOCOL.md for the layouts. Field meanings marked Inferred there are
decoded the same way here, so check the page before you rely on one.
"""

DATA_SERVICE = "18424398-7cbc-11e9-8f9e-2a86e4085a59"
TELEMETRY_UUID = "6c290d2e-1c03-aca1-ab48-a9b908bae79e"  # read, notify (R8 and DS1: poll it)
ALERTS_UUID = "6eb675ab-8bd1-1b9a-7444-621e52ec6823"  # read, notify, full snapshot
SETTINGS1_UUID = "2d86686a-53dc-25b3-0c4a-f0e10c8dee20"  # read only. Never write
COMMAND_SERVICE = "1842467c-7cbc-11e9-8f9e-2a86e4085a59"
COMMAND_UUID = "2c86686a-53dc-25b3-0c4a-f0e10c8dee20"  # write without response
RESPONSE_UUID = "5987b4ef-3bfa-76a8-e642-92933c31434f"  # read, notify

MODELS = ("R4", "R4W", "R8", "R8W", "R9W")

# Field 7. 1 is the only audible value. 4 and 5 are Inferred.
MUTE_STATES = {1: "not muted", 2: "muted", 3: "mute memory", 4: "auto mute memory", 5: "open", 6: "Quiet Ride"}
DIRECTIONS = {"F": "front", "S": "side", "R": "rear", "0": None}


def frame(code, args=""):
    """Build a command: BTreq + four-letter code + ':' + arguments. No line ending."""
    return ("BTreq%s:%s" % (code, args)).encode()


def lockout_freq(field):
    """Alert field 5 to the BTreqMMEM argument: '24.1500' -> 24150."""
    return int(field.replace(".", "")[:-1])


def _text(data):
    return bytes(data).decode("utf-8", "replace").rstrip("\x00 ")


def decode_slot(i, slot):
    f = slot.split(",")
    rec = {"slot": i, "id": f[1], "band": f[2], "bars": int(f[3]), "raw": int(f[4])}
    if f[2].upper() == "LASER":
        rec["gun"] = f[5]  # a gun number on Uniden, 00.0000 on the DS1
    else:
        rec["mhz"] = round(float(f[5]) * 1000)
    rec["direction"] = DIRECTIONS.get(f[6], f[6])
    rec["mute"] = int(f[7])
    rec["muted"] = rec["mute"] != 1  # every value but 1 is some kind of mute
    if len(f) > 8 and f[8] != "":
        rec["jammer"] = int(f[8])  # 0 armed, -1 receive only. Only with jammers connected
    return rec


def decode_alerts(text):
    slots = text.split("&")
    alerts = [decode_slot(i, s) for i, s in enumerate(slots) if s != "0"]
    return {"type": "alerts", "slots": len(slots), "alerts": alerts}


def decode_telemetry(text):
    f = text.split("&")
    out = {"type": "telemetry", "fields": len(f), "voltage": float(f[0])}
    cam = f[1].split(",")
    out["camera"] = None if cam == ["0"] else {"kind": cam[0], "values": cam[1:]}
    heading, speed, alt, status = f[2].split(",")
    fix = status == "C"
    out["gps"] = {"fix": fix, "heading": heading if fix else None,
                  "speed": int(speed) if fix else None, "altitude": int(alt) if fix else None}
    if len(f) > 3:
        out["warning"] = f[3]
    if len(f) > 4:
        out["scan"] = int(f[4])
    if len(f) > 6:
        out["extra"] = f[5:]  # fields 5 and 6, meaning open
    return out


def decode_response(text):
    if text in ("RDrespACK", "RDrespNAK"):
        return {"type": "ack", "ok": text == "RDrespACK"}
    head, _, rest = text.partition(":")
    if head in ("BTdnGDEND", "BTdnSDEND"):
        left, _, arg = rest.partition(",")
        cmd, _, ok = left.partition("=")
        out = {"type": "done", "of": "mute" if head == "BTdnGDEND" else "lockout", "arg": cmd, "ok": ok == "1"}
        if arg:
            out["freq"] = int(arg)
        return out
    if head == "RDrptDURL":
        return {"type": "update_url", "url": rest}
    return {"type": "other", "text": text}


def decode_settings1(data):
    """Settings 1, 240 bytes. Only the two offsets mapped on the R8W are named. ff means no such setting."""
    b = bytes(data)
    return {"type": "settings1", "length": len(b), "sensitivity": b[1], "display_color": b[53]}


def decode(data, char=None):
    """Decode one characteristic value. char: 'alerts', 'telemetry', 'response', or 'settings1'.

    Without char, guess from the text. A client knows which characteristic it read.
    """
    if char == "settings1":
        return decode_settings1(data)
    text = _text(data)
    if char is None:
        if text.startswith(("RD", "BT")):
            char = "response"
        elif "," in text.split("&")[0] and text[0] in "01":
            char = "alerts"
        elif text.split("&")[0] == "0":
            char = "alerts"
        else:
            char = "telemetry"
    return {"alerts": decode_alerts, "telemetry": decode_telemetry, "response": decode_response}[char](text)
