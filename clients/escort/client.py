"""Minimal Escort MaxCam 360c and Max 4 client: connect, log in, subscribe, print alerts.

    pip install bleak
    python client.py --auth my_auth.py

The login needs an answer only you can supply. This repo doesn't publish how the
answers are computed. Pass a module that defines:

    make_challenge() -> bytes   # 10 data bytes for your A3
    answer(challenge) -> bytes  # 10 data bytes for your A4, from the detector's A1

Without it the client stops before connecting, because a session that skips the
login can leave a detector refusing your client for minutes.

The Redline 360c, Max 360c, and Max 360c Mk II also need a pre-login step this repo withholds,
so the client skips them. The link must be bonded first: pair with your OS. On a
MaxCam 360c, delete the bond and pair again before each connect.
"""
import argparse
import asyncio
import importlib.util
import sys
from pathlib import Path

from bleak import BleakClient, BleakScanner

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decoder as dec  # noqa: E402

NEEDS_PRE_LOGIN = ("REDLINE", "MAX 360c MKII", "ESCORT MAX 360c")


def load_auth(path):
    spec = importlib.util.spec_from_file_location("escort_auth", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def find():
    def is_escort(d, adv):
        return dec.SERVICE_UUID in adv.service_uuids
    return await BleakScanner.find_device_by_filter(is_escort, timeout=15)


async def main(auth):
    dev = await find()
    if not dev:
        sys.exit("no Escort detector found")
    if (dev.name or "").startswith(NEEDS_PRE_LOGIN):
        sys.exit("%s needs the withheld pre-login step. Not supported here" % dev.name)
    print("connecting to", dev.name, dev.address)
    frames = asyncio.Queue()
    buf = dec.FrameBuffer()

    async with BleakClient(dev) as client:
        if not client.services.get_characteristic(dec.RX_UUID):
            sys.exit("no F5 characteristics. Not a detector")
        await client.start_notify(dec.RX_UUID, lambda _, data: [frames.put_nowait(f) for f in buf.feed(bytes(data))])

        async def send(fr):
            await client.write_gatt_char(dec.TX_UUID, fr, response=True)

        # Login: your A3, their A2, F5 02 A5 00, their A1, your A4, then F5 02 A3 00.
        # The Max 4 sends A1 before A5 and again about every 7.5 s, so answer every A1.
        await send(dec.frame(0xA3, *auth.make_challenge()))
        sent_a5 = False
        while True:
            fr = await asyncio.wait_for(frames.get(), 10)
            if fr[2] == 0xA2 and not sent_a5:
                await send(dec.frame(0xA5, 0x00))
                sent_a5 = True
            elif fr[2] == 0xA1:
                await send(dec.frame(0xA4, *auth.answer(fr[3:])))
            elif fr[2] == 0xA3 and dec.decode(fr)["accepted"]:
                break
        print("logged in")

        await send(dec.frame(0x91))  # model, reply 95

        async def poll():
            # Status about once a second. Speed data keeps a MaxCam 360c or Max 4 from dropping the link.
            while True:
                await send(dec.frame(0x94))
                await send(dec.frame(0xA9, 0x00, 0x00))
                await send(dec.frame(0xAB, 0x00))
                await asyncio.sleep(1)

        poller = asyncio.create_task(poll())
        try:
            while True:
                fr = await frames.get()
                if fr[2] == 0xA1:
                    await send(dec.frame(0xA4, *auth.answer(fr[3:])))
                    continue
                msg = dec.decode(fr)
                if msg["type"] == "model":
                    print("model", msg["name"])
                elif "alerts" in msg:
                    if not msg["alerts"] and msg["type"] == "alerts":
                        print("all clear")
                    for a in msg["alerts"]:
                        value = "%d MHz" % a["mhz"] if "mhz" in a else ""
                        level = a.get("strength", max(a.get("front", 0), a.get("rear", 0)))
                        print("%-6s %-10s strength %2d" % (a["band"], value, level))
                elif msg["type"] in ("mute_echo", "button"):
                    print(msg)
        finally:
            poller.cancel()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--auth", required=True, help="Python file with make_challenge() and answer()")
    asyncio.run(main(load_auth(ap.parse_args().auth)))
