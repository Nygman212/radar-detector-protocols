"""Minimal Valentine One Gen2 client: connect, subscribe, print alerts.

    pip install bleak
    python client.py [--mute]

No pairing and no login. Close phone apps first: the V1 holds one connection
and stops advertising while it has one. --mute sends reqMuteOn once, on the
first alert table with an alert in it.
"""
import argparse
import asyncio
import sys
from pathlib import Path

from bleak import BleakClient, BleakScanner

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decoder as dec  # noqa: E402


async def main(mute):
    dev = await BleakScanner.find_device_by_filter(lambda d, adv: dec.SERVICE_UUID in adv.service_uuids, timeout=15)
    if not dev:
        sys.exit("no Valentine One found. Is a phone app connected to it?")
    print("connecting to", dev.name, dev.address)
    frames = asyncio.Queue()
    buf = dec.FrameBuffer()

    async with BleakClient(dev) as client:
        # start_notify writes 01 00 to the CCCD with a write response, which the V1 needs.
        await client.start_notify(dec.V1OUT_SHORT_UUID, lambda _, data: [frames.put_nowait(f) for f in buf.feed(bytes(data))])

        async def send(pid, *payload):
            await client.write_gatt_char(dec.CLIENTOUT_SHORT_UUID, dec.frame(pid, *payload), response=False)

        await send(dec.REQ_VERSION)
        await send(dec.REQ_START_ALERT_DATA)
        rows, table, soft_mute, muted_once = {}, None, None, False
        while True:
            msg = dec.decode(await frames.get())
            if msg["origin"] == dec.MY_ID:
                continue  # our own request, echoed
            if msg["type"] == "version":
                print("version", msg["version"])
            elif msg["type"] == "display":
                muted = msg["soft_mute"] or msg["mute_led"]  # read both bits
                if muted != soft_mute:
                    soft_mute = muted
                    print("muted" if muted else "not muted", msg["sweep"] or "")
            elif msg["type"] == "alert":
                if msg["count"] == 0:
                    rows = {}
                    if table != []:
                        table = []
                        print("all clear")
                    continue
                rows[msg["index"]] = msg["alert"]
                if msg["index"] != msg["count"]:
                    continue  # replace the table only when its last row arrives
                table = [rows[i] for i in sorted(rows) if i <= msg["count"]]
                rows = {}
                for a in sorted(table, key=lambda a: not a["priority"]):
                    value = "" if "Laser" in a["bands"] else "%d MHz" % a["mhz"]
                    print("%-6s %-10s front %3d rear %3d %s" % ("/".join(a["bands"]), value, a["front"], a["rear"],
                                                               "/".join(a["arrows"])))
                if mute and not muted_once:
                    muted_once = True
                    await send(dec.REQ_MUTE_ON)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mute", action="store_true", help="send reqMuteOn on the first alert")
    asyncio.run(main(ap.parse_args().mute))
