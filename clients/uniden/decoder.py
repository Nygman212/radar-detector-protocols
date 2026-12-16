"""Decoder for Uniden R4, R4W, R8, R8W, and R9W text messages.

Pure Python, no Bluetooth. The bleak client and the test vectors both use it.
The Radenso DS1 sends the same formats, so clients/radenso-ds1 reuses this file.
See uniden/PROTOCOL.md for the layouts. Field meanings marked Inferred there are
decoded the same way here, so check the page before you rely on one.
"""

DATA_SERVICE = "18424398-7cbc-11e9-8f9e-2a86e4085a59"
TELEMETRY_UUID = "6c290d2e-1c03-aca1-ab48-a9b908bae79e"  # read, notify (DS1: poll it. R8: poll to be safe)
ALERTS_UUID = "6eb675ab-8bd1-1b9a-7444-621e52ec6823"  # read, notify, full snapshot
SETTINGS1_UUID = "2d86686a-53dc-25b3-0c4a-f0e10c8dee20"  # read, notify after each setting change. Never write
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
    if head in ("RDrptMUTE", "RDrptMMEM"):  # R4, UI 143: sent where other models send BTdnGDEND, BTdnSDEND
        left, _, f = rest.partition(",")
        arg, eq, result = left.partition("=")
        out = {"type": "done", "of": "mute" if head == "RDrptMUTE" else "lockout", "command": head, "arg": arg,
               "result": result if eq else None,
               "accepted": result == "1" if eq else None,  # bare form carries no result
               "ok": result == "1" if eq else None}
        if f:
            out["freq"] = int(f)
        return out
    if head == "RDrptDURL":
        return {"type": "update_url", "url": rest}
    if head == "BTdnSDSTR":
        return {"type": "done", "of": "setting", "arg": rest, "ok": rest == "1"}
    if head == "RDrptSETC":  # the R4 sends this where the R8W sends BTdnSDSTR
        return {"type": "done", "of": "setting", "arg": rest, "ok": rest == "1", "via": "RDrptSETC"}
    return {"type": "other", "text": text}


ON_OFF = {0: "Off", 1: "On"}
ARROW_COLORS = {0: "Red", 1: "Blue", 2: "Green", 3: "Orange", 4: "Yellow", 5: "White", 6: "Violet"}
BAND_COLORS = {0: "Signal", 1: "Red", 2: "Blue", 3: "Green", 4: "Orange", 5: "Yellow", 6: "White", 7: "Violet", 8: "Arrow"}
TP_PORT = {0: "Front Rx", 1: "Front Tx", 2: "Rear Rx", 3: "Rear Tx", 4: "Off"}
FILTER_DIRECTION = {0: "Front", 1: "Rear", 2: "Side"}
BALANCE = {i: "%d%%" % (30 + 10 * i) for i in range(8)}  # 0 is 30%, 7 is 100%

# Settings 1 byte offset -> (name, value labels). R8W, UI firmware 144. Every entry was
# written by the official app with BTreqSETC and seen to change this byte in the Settings 1
# notification that followed. None as labels means the byte is the number itself
# (mph, volume level). Tones are stored as the tone number minus one.
SETTINGS1_R8W = {
    1: ("sensitivity", {0: "Highway", 1: "City", 2: "Auto", 3: "Advanced"}),
    7: ("gps", ON_OFF),
    8: ("speed_camera_alarm", ON_OFF),
    9: ("speed_camera_alarm_range", {0: "1000ft/300m", 1: "2000ft/600m", 2: "2500ft/760m", 3: "3000ft/900m", 4: "Auto"}),
    10: ("red_light_camera", ON_OFF),
    11: ("red_light_camera_quiet_ride_mph", None),  # 0 Off
    12: ("poi_passchime", ON_OFF),
    13: ("voice", ON_OFF),
    14: ("ka_frequency_voice", ON_OFF),
    20: ("laser_tp", ON_OFF),
    21: ("laser_tp_mode", {0: "Constant", 1: "Pulse", 2: "Receive"}),
    22: ("laser_tp1", TP_PORT), 23: ("laser_tp2", TP_PORT), 24: ("laser_tp3", TP_PORT),
    25: ("laser_tp4", TP_PORT), 26: ("laser_tp5", TP_PORT), 27: ("laser_tp6", TP_PORT),
    37: ("k_scan_range", {0: "Wide", 1: "Narrow", 2: "Extended"}),
    38: ("ka_scan_range", {0: "Wide", 1: "Narrow", 2: "Segmentation"}),
    39: ("ka_seg1", ON_OFF), 40: ("ka_seg2", ON_OFF), 41: ("ka_seg3", ON_OFF),
    42: ("ka_seg4", ON_OFF), 43: ("ka_seg5", ON_OFF), 44: ("ka_seg6", ON_OFF),
    45: ("ka_seg7", ON_OFF), 46: ("ka_seg8", ON_OFF), 47: ("ka_seg9", ON_OFF),
    48: ("priority", {0: "Signal", 1: "Ka/MRCD", 2: "MRCD/Ka"}),
    49: ("mute_memory_option", {0: "X & K", 1: "X & K & Ka"}),
    51: ("auto_mute_memory_option", {0: "X & K", 1: "X & K & Ka"}),
    52: ("all_threat_display", ON_OFF),
    53: ("display_color", {0: "Blue", 1: "Amber", 2: "Green", 3: "Pink", 4: "Gray", 5: "Red", 6: "White", 7: "Violet"}),
    54: ("x_arrow_color", ARROW_COLORS), 55: ("k_arrow_color", ARROW_COLORS),
    56: ("mrcd_arrow_color", ARROW_COLORS), 57: ("gatso_arrow_color", ARROW_COLORS),
    58: ("ka_arrow_color", ARROW_COLORS),
    59: ("x_band_color", BAND_COLORS), 60: ("k_band_color", BAND_COLORS),
    61: ("mrcd_band_color", BAND_COLORS), 62: ("gatso_band_color", BAND_COLORS),
    63: ("ka_band_color", BAND_COLORS),
    64: ("display_mode", {0: "Scan", 1: "Mode", 2: "Time"}),
    65: ("scan_icon", ON_OFF),
    66: ("left_display", {0: "Speed", 1: "Speed + Compass", 2: "Compass", 3: "Voltage", 4: "Altitude"}),
    67: ("alert_display_mode", {0: "#1", 1: "#2", 2: "#3"}),
    69: ("x_band_tone", "tone"), 70: ("k_band_tone", "tone"),
    71: ("k_bogey_tone", "bogey"), 72: ("mrcd_band_tone", "tone"),
    73: ("gatso_band_tone", "tone"), 74: ("ka_band_tone", "tone"),
    75: ("ka_bogey_tone", "bogey"), 76: ("laser_tone", "tone"),
    78: ("auto_mute_volume", None),
    79: ("rear_k_mute_mode", {0: "Mute Off", 1: "Mute On"}),
    80: ("dark_mode", {0: "Dimmer", 1: "Dim", 2: "Bright"}),
    87: ("quiet_ride_mph", None),
    88: ("quiet_ride_mrcd", ON_OFF),
    89: ("quiet_ride_beep_volume", None),
    101: ("volume", None),
    102: ("dim", {0: "Off", 1: "Dark", 2: "Dimmer", 3: "Dim", 4: "Bright", 5: "Auto"}),
    139: ("laser_pulse_on_time_s", {i: i + 3 for i in range(8)}),
    140: ("laser_pulse_off_time_s", {0: 30, 1: 40, 2: 50, 3: 60}),
    190: ("power_button_rx_mode", {0: "Toggle", 1: "10sec", 2: "15sec", 3: "20sec", 4: "25sec", 5: "30sec"}),
    191: ("any_button_rx_mode", ON_OFF),
    192: ("laser_rx_mode_tone", "tone"),
    196: ("auto_mute_alert_level", None),  # 0 Off
    197: ("alert_temporary_volume", ON_OFF),
    # Written on the R8W in the 2026-12-15 re-sweep (question 105).
    5: ("auto_city_mode_speed", None),  # in the current speed unit
    15: ("x_band", ON_OFF), 16: ("k_band", ON_OFF), 17: ("ka_band", ON_OFF),
    28: ("k_pop", ON_OFF), 29: ("mrcd", ON_OFF), 30: ("gatso", ON_OFF), 31: ("ka_pop", ON_OFF),
    32: ("k_band_filter", ON_OFF), 33: ("ka_band_filter", ON_OFF), 34: ("tsf", ON_OFF),
    68: ("speed_unit", {0: "mph", 1: "km/h"}),
    193: ("rear_k_band_balance", BALANCE), 194: ("rear_ka_band_balance", BALANCE),
    195: ("rear_x_band_balance", BALANCE),
}


# Settings 1 byte offset -> (name, value labels) on the R4 (UI firmware 143). Every entry was
# written by the official app with BTreqSETC and seen to change this byte in the Settings 1
# notification that followed (2026-12-14). Labels are the app's, so Priority differs from the R8W.
SETTINGS1_R4 = {
    off: SETTINGS1_R8W[off] for off in (
        1, 7, 8, 9, 11, 12, 13, 14, 20, 21, 22, 23, 24, 25, 26, 27, 37, 38, 39, 40, 41, 42, 43, 44,
        45, 46, 47, 49, 51, 52, 53, 59, 60, 63, 64, 65, 66, 67, 69, 70, 71, 74, 75, 76, 78, 80, 87,
        89, 101, 102, 139, 140, 190, 191, 192, 196, 197)
}
SETTINGS1_R4.update({
    5: ("auto_city_mode_speed", None),  # in the current speed unit
    15: ("x_band", ON_OFF), 16: ("k_band", ON_OFF), 17: ("ka_band", ON_OFF),
    28: ("k_pop", ON_OFF), 29: ("mrcd", ON_OFF), 30: ("gatso", ON_OFF), 31: ("ka_pop", ON_OFF),
    32: ("k_band_filter", ON_OFF), 33: ("ka_band_filter", ON_OFF), 34: ("tsf", ON_OFF),
    48: ("priority", {0: "Signal", 1: "Ka"}),
    50: ("auto_mute_memory", ON_OFF),
    68: ("speed_unit", {0: "mph", 1: "km/h"}),
    81: ("auto_dim_mode", {0: "Sensor", 1: "Time"}),
    83: ("bright_brightness_set", {0: "Dimmer", 1: "Dim", 2: "Bright"}),
    85: ("dim_brightness_set", {0: "Off", 1: "Dark", 2: "Dimmer", 3: "Dim", 4: "Bright"}),
    86: ("backlight", ON_OFF),
    90: ("limit_speed_mph", None),  # 0 Off
    91: ("gmt_code", None),  # 4 was GMT -8 and 5 was GMT -7 on screen
    92: ("dst", ON_OFF), 93: ("low_battery_voltage_warning", ON_OFF),
    94: ("vehicle_battery_saver", ON_OFF), 95: ("self_test", ON_OFF),
    138: ("laser_gun_id_voice", ON_OFF),
})

# Filter operate mode codes (byte 0 of a filter record). R4, every value written.
K_FILTER_MODES = {0: "Off", 1: "Weak", 2: "Max", 3: "Mute", **{3 + i: "Level %.1f" % (i / 2) for i in range(1, 11)}}
KA_FILTER_MODES = {0: "Off", 1: "Weak", 2: "Mute", **{2 + i: "Level %.1f" % (i / 2) for i in range(1, 8)}}


def _label(labels, v):
    if v == 0xFF:
        return None  # the detector hides this setting right now (no such setting, or Laser TP is Off)
    if labels == "tone":
        return v + 1
    if labels == "bogey":
        return "Off" if v == 5 else v + 1
    if labels is None:
        return v
    return labels.get(v, v)


def settings1_offset(index):
    """Settings 1 byte offset for a BTreqSETC index on the R8W, or None if not known.

    Indices up to 140 are the byte offset. Filter blocks take four indices (mode, direction,
    minimum, maximum) but six bytes (the two frequencies are 16-bit), so later offsets shift.
    Verified for the mode and direction indices and for 174 to 181. Frequency indices are Inferred.
    """
    if 0 <= index <= 140:
        return index
    if 141 <= index <= 172:  # K Block1 to 3, User K Block1 to 5
        k, j = divmod(index - 141, 4)
        return 141 + 6 * k + (j if j < 2 else 2 + 2 * (j - 2))
    if 173 <= index <= 181:
        return index + 16
    if 208 <= index <= 215:  # Ka Block1 and 2
        k, j = divmod(index - 208, 4)
        return 228 + 6 * k + (j if j < 2 else 2 + 2 * (j - 2))
    return None


def decode_filter_blocks(b):
    """The ten filter records in Settings 1: mode, direction, minimum and maximum MHz (16-bit big-endian)."""
    starts = [("k_block1", 141), ("k_block2", 147), ("k_block3", 153), ("user_k_block1", 159),
              ("user_k_block2", 165), ("user_k_block3", 171), ("user_k_block4", 177),
              ("user_k_block5", 183), ("ka_block1", 228), ("ka_block2", 234)]
    out = {}
    for name, s in starts:
        if b[s] == 0xFF:
            continue
        modes = KA_FILTER_MODES if name.startswith("ka") else K_FILTER_MODES
        out[name] = {"mode": b[s], "mode_label": modes.get(b[s]),
                     "direction": FILTER_DIRECTION.get(b[s + 1], b[s + 1]),
                     "min_mhz": int.from_bytes(b[s + 2:s + 4], "big"), "max_mhz": int.from_bytes(b[s + 4:s + 6], "big")}
    return out


def decode_settings1(data):
    """Settings 1, 240 bytes. ff means the setting is hidden or the model lacks it.

    sensitivity and display_color are the raw bytes. r8w and r4 hold every setting mapped on that model, as labels.
    """
    b = bytes(data)
    out = {"type": "settings1", "length": len(b), "sensitivity": b[1], "display_color": b[53]}
    if len(b) == 240:
        out["r8w"] = {name: _label(labels, b[off]) for off, (name, labels) in SETTINGS1_R8W.items()}
        out["r4"] = {name: _label(labels, b[off]) for off, (name, labels) in SETTINGS1_R4.items()}
        out["filters"] = decode_filter_blocks(b)
    return out


# Module names in the order the official app's Firmware Updates screen matched them on an R8W.
FIRMWARE_FIELDS = ("model", "ui", "dsp", "gps", "sound_db", "gps_db", "keypad", "laser_if", "bt_wifi")


def decode_firmware(text):
    """The Device Information string that starts with the model, such as R8W/144/113/.../124/126/999/999/999.

    laser_if is the laser jammer interface version. 999 is kept as is (meaning I don't know yet).
    """
    f = text.split("/")
    out = {"type": "firmware", "model": f[0], "fields": len(f)}
    for name, v in zip(FIRMWARE_FIELDS[1:], f[1:]):
        out[name] = v
    return out


def decode(data, char=None):
    """Decode one characteristic value. char: 'alerts', 'telemetry', 'response', 'settings1', or 'firmware'.

    Without char, guess from the text. A client knows which characteristic it read.
    """
    if char == "settings1":
        return decode_settings1(data)
    text = _text(data)
    if char == "firmware":
        return decode_firmware(text)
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
