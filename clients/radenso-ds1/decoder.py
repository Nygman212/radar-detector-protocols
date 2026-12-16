"""Decoder for the Radenso DS1.

The DS1 sends the same text as a Uniden R-series detector, so this module reuses
clients/uniden/decoder.py and adds the DS1's own 81-byte Settings 1 layout.
Pure Python, no Bluetooth. See radenso-ds1/PROTOCOL.md. Every Settings 1 name
below is Inferred there, from Radenso's GPL-3.0 app, except mode (0) and
lockout_bands (69), which are Verified.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "uniden_decoder_for_ds1", Path(__file__).resolve().parent.parent / "uniden" / "decoder.py")
uniden = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uniden)

# Same GATT and the same command format as Uniden.
TELEMETRY_UUID = uniden.TELEMETRY_UUID  # never notifies on the DS1. Poll it
ALERTS_UUID = uniden.ALERTS_UUID  # often not notified. Poll it too
SETTINGS1_UUID = uniden.SETTINGS1_UUID  # read only. Never write raw bytes here
COMMAND_UUID = uniden.COMMAND_UUID
RESPONSE_UUID = uniden.RESPONSE_UUID
frame = uniden.frame
lockout_freq = uniden.lockout_freq

# Settings 1 offsets with a name. Offsets 47, 53, and 54 are one-shot actions, not values.
SETTINGS1 = {
    0: "mode", 1: "voice", 2: "frequency_display", 3: "low_speed_mute", 4: "overspeed_warning",
    29: "brightness", 30: "display_color", 43: "gps", 45: "auto_lockout", 55: "region",
    59: "units", 61: "auto_mute", 65: "volume", 67: "k_notch", 69: "lockout_bands", 72: "mrcd_low_speed_mute",
    79: "ka_low_speed_mute", 80: "auto_mute_all_bands",
}


def decode_settings1(data):
    b = bytes(data)
    return {"type": "settings1", "length": len(b),
            "values": {name: b[i] for i, name in SETTINGS1.items() if i < len(b)}}


def decode(data, char=None):
    """Decode one characteristic value. char: 'alerts', 'telemetry', 'response', or 'settings1'."""
    if char == "settings1":
        return decode_settings1(data)
    return uniden.decode(data, char)
