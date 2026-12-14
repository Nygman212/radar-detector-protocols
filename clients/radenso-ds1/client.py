"""Minimal Radenso DS1 client: connect, subscribe, poll, print alerts.

    pip install bleak
    python client.py [--mute]

No login. Bond first: turn on Bluetooth pairing in the DS1 menu (it shows
"Pairing DS1@XX" for about 30 seconds) and pair with your OS.

The DS1 never notifies telemetry and often doesn't notify alerts, so this
client reads both about once a second, one GATT operation at a time, each with
a timeout. It never writes settings: some DS1 setting numbers are one-shot
actions that can't be undone.
"""
import argparse
import asyncio
import sys
from pathlib import Path

from bleak import BleakClient, BleakScanner

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decoder as dec  # noqa: E402


async def main(mute):
    dev = await BleakScanner.find_device_by_filter(lambda d, adv: (adv.local_name or d.name or "").startswith("DS1@"), timeout=15)
    if not dev:
        sys.exit("no DS1 found. Is it bonded and not connected to a phone?")
    print("connecting to", dev.name, dev.address)
    last = None
    muted_once = False

    async with BleakClient(dev) as client:
        async def read(uuid):
            return await asyncio.wait_for(client.read_gatt_char(uuid), 5)

        # Response first, as Radenso's app does.
        await client.start_notify(dec.RESPONSE_UUID, lambda _, data: print("reply", dec.decode(data, "response")))
        print("settings", dec.decode(await read(dec.SETTINGS1_UUID), "settings1")["values"])
        while True:
            text = bytes(await read(dec.ALERTS_UUID))
            if text != last:  # print changes only
                last = text
                msg = dec.decode(text, "alerts")
                if not msg["alerts"]:
                    print("all clear")
                for a in msg["alerts"]:
                    value = "%d MHz" % a["mhz"] if "mhz" in a else "laser"
                    print("%-6s %-10s bars %d %s" % (a["band"], value, a["bars"], "muted" if a["muted"] else ""))
                if mute and not muted_once and any(not a["muted"] for a in msg["alerts"]):
                    muted_once = True
                    await client.write_gatt_char(dec.COMMAND_UUID, dec.frame("MUTE", "1"), response=False)
            t = dec.decode(await read(dec.TELEMETRY_UUID), "telemetry")
            if t["gps"]["fix"]:
                print("speed", t["gps"]["speed"], t["gps"]["heading"])
            await asyncio.sleep(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mute", action="store_true", help="mute the first audible alert, once")
    asyncio.run(main(ap.parse_args().mute))
