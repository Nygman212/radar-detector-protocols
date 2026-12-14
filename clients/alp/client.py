"""Minimal AntiLaser Priority (ALP) client: connect, PIN, print profile and laser events.

    pip install bleak
    python client.py --pin my_pin.py [--step-profile]

The ALP sends nothing until it gets a correct PIN. This repo doesn't publish how
a PIN is encoded, so you supply a module, like the Escort and Cobra login module:

    # my_pin.py
    def pin_bytes():            # the bytes to write to the PIN characteristic
        ...
    def accepted(reply):        # True if the 2-byte PIN reply means accepted
        ...

Close phone apps first. Test parked. --step-profile sends E0 0D 00 6D once, which
moves the ALP to its next profile.
"""
import argparse
import asyncio
import importlib.util
import sys
from pathlib import Path

from bleak import BleakClient, BleakScanner

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decoder as dec  # noqa: E402

ADVERT_UUID = "00006570-0000-1000-8000-00805f9b34fb"


def load(path):
    spec = importlib.util.spec_from_file_location("alp_pin", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


async def main(pin_path, step_profile):
    pin = load(pin_path)
    dev = await BleakScanner.find_device_by_filter(
        lambda d, adv: ADVERT_UUID in adv.service_uuids or (d.name or "").startswith("ALPriority"), timeout=15)
    if not dev:
        sys.exit("no ALP found")
    print("connecting")
    frames, pin_reply = asyncio.Queue(), asyncio.Queue()
    buf = dec.FrameBuffer()

    async with BleakClient(dev) as client:
        # The order the capture used: PIN, data, status.
        await client.start_notify(dec.PIN_UUID, lambda _, data: pin_reply.put_nowait(bytes(data)))
        await client.start_notify(dec.DATA_UUID, lambda _, data: [frames.put_nowait(f) for f in buf.feed(bytes(data))])
        await client.start_notify(dec.STATUS_UUID, lambda _, data: None)

        await client.write_gatt_char(dec.PIN_UUID, pin.pin_bytes(), response=True)
        if not pin.accepted(await asyncio.wait_for(pin_reply.get(), 5)):
            sys.exit("PIN rejected. The link stays up, but this client stops here")
        print("PIN accepted")

        async def periodic():
            # Seen every 2 s in the capture. Whether the ALP needs it is open.
            while True:
                await asyncio.sleep(2)
                await client.write_gatt_char(dec.DATA_UUID, dec.frame(*dec.PERIODIC), response=True)

        task = asyncio.create_task(periodic())
        last, stepped = None, False
        try:
            while True:
                fr = await frames.get()
                try:
                    msg = dec.decode(fr)
                except ValueError as e:
                    print("dropped:", e)
                    continue
                if msg["type"] == "ready":
                    await client.write_gatt_char(dec.DATA_UUID, bytes.fromhex("04050912"), response=True)
                if msg["type"] == "profile" and fr != last:
                    print("profile", msg["profile"])
                    if step_profile and not stepped:
                        stepped = True
                        await client.write_gatt_char(dec.DATA_UUID, dec.frame(*dec.PROFILE_STEP), response=True)
                elif msg["type"] == "laser" and fr != last:
                    who = msg["gun_name"] or "unknown gun"
                    print("LASER %s, gun %s (%s, %s)" % (msg["direction"], msg["gun"], who, msg["gun_source"]))
                elif msg["type"] == "idle" and last and last[1] in dec.DIRECTIONS:
                    print("laser over")
                last = fr
        finally:
            task.cancel()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pin", required=True, help="path to your PIN module")
    ap.add_argument("--step-profile", action="store_true", help="send the next profile frame once")
    a = ap.parse_args()
    asyncio.run(main(a.pin, a.step_profile))
