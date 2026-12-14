"""Minimal Uniden R4, R4W, R8, R8W, and R9W client: connect, subscribe, print alerts.

    pip install bleak
    python client.py [--mute]

No login. The link must be bonded first: put the detector in BT Pairing
(MENU, BT Pairing, MENU) and pair with your OS. Close phone apps first, because
the detector holds one connection at a time.

--mute sends BTreqMUTE:1 once, on the first audible alert.
"""
import argparse
import asyncio
import re
import sys
from pathlib import Path

from bleak import BleakClient, BleakScanner

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decoder as dec  # noqa: E402

NAME = re.compile(r"^(%s)@[0-9A-Fa-f]{2}$" % "|".join(dec.MODELS))


async def main(mute):
    dev = await BleakScanner.find_device_by_filter(lambda d, adv: bool(NAME.match(adv.local_name or d.name or "")), timeout=15)
    if not dev:
        sys.exit("no Uniden detector found. Is it bonded and not connected to a phone?")
    model = dev.name.split("@")[0]
    print("connecting to", dev.name, dev.address)
    muted_once = False

    async with BleakClient(dev) as client:
        async def send(code, args=""):
            await client.write_gatt_char(dec.COMMAND_UUID, dec.frame(code, args), response=False)

        def on_response(_, data):
            print("reply", dec.decode(data, "response"))

        def on_alerts(_, data):
            nonlocal muted_once
            msg = dec.decode(data, "alerts")
            if not msg["alerts"]:
                print("all clear")
            for a in msg["alerts"]:
                value = "%d MHz" % a["mhz"] if "mhz" in a else "gun %s" % a["gun"]
                print("%-6s %-10s bars %d %-6s %s" % (a["band"], value, a["bars"], a["direction"] or "",
                                                      dec.MUTE_STATES.get(a["mute"], a["mute"])))
            if mute and not muted_once and any(not a["muted"] for a in msg["alerts"]):
                muted_once = True
                asyncio.get_running_loop().create_task(send("MUTE", "1"))

        def on_telemetry(_, data):
            t = dec.decode(data, "telemetry")
            gps = t["gps"]
            print("%.1f V, %s" % (t["voltage"], "%s %s" % (gps["heading"], gps["speed"]) if gps["fix"] else "no GPS fix"))

        # Subscribe to Response before sending any command.
        await client.start_notify(dec.RESPONSE_UUID, on_response)
        await client.start_notify(dec.ALERTS_UUID, on_alerts)
        on_alerts(None, await asyncio.wait_for(client.read_gatt_char(dec.ALERTS_UUID), 5))
        if model == "R8":
            while True:  # the R8 never notifies telemetry. Poll it, with a timeout on every read
                on_telemetry(None, await asyncio.wait_for(client.read_gatt_char(dec.TELEMETRY_UUID), 5))
                await asyncio.sleep(1)
        await client.start_notify(dec.TELEMETRY_UUID, on_telemetry)
        await asyncio.Event().wait()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mute", action="store_true", help="mute the first audible alert")
    asyncio.run(main(ap.parse_args().mute))
