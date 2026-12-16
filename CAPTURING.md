# How to capture

A short guide to logging what your detector sends over Bluetooth LE, and to cleaning the result before you share it. Use your own detector and your own phone, and test parked.

Pick one method:

- **Android HCI snoop log.** Records everything between the official app and the detector. Best for learning what the app sends.
- **nRF Connect.** Talks to the detector directly from your phone. Best for scanning, GATT dumps, and sending one command by hand.
- **iOS PacketLogger.** The iOS equivalent of the HCI snoop log, viewed on a Mac.

Whatever you use, write down the time of each action (mute pressed, laser fired, setting changed). A capture with no timeline is hard to read.

## Android: HCI snoop log through a bug report

1. Turn on Developer options: Settings, About phone, tap Build number seven times.
2. In Developer options, turn on **Enable Bluetooth HCI snoop log**. Some phones offer "Filtered" and "Full". Pick Full.
3. Turn Bluetooth off and on again so logging starts.
4. Connect the official app to your detector and do the test. Note the time of each step.
5. Pull the log right away, because it rolls over. With USB debugging on and `adb` installed on a computer:

   ```sh
   adb bugreport bugreport.zip
   ```

6. Unzip it and find `btsnoop_hci.log`. It's often under `FS/data/misc/bluetooth/logs/`, but the path varies by phone.
7. Open the log in Wireshark and filter on `btatt` to see GATT reads, writes, and notifications.
8. Turn the snoop log off again when you're done.

The bug report holds far more than Bluetooth, including accounts, app lists, and locations. **Never share the bug report or the full btsnoop file.** Copy out only the packets you need.

## nRF Connect (Android or iOS)

1. Install nRF Connect for Mobile from Nordic Semiconductor.
2. Close the official app and turn off Bluetooth on any other phone paired to the detector. Most detectors allow one connection at a time.
3. Scan, find your detector, and note its name and advertised services.
4. Connect, and bond if asked. Open each service and note characteristic UUIDs and properties.
5. Turn on notifications for the characteristics that carry data, and watch what arrives during an alert.
6. Writing commands is optional. Only send ones marked `read-only` or `reversible` in `opcodes.yaml`, and only on your own detector.
7. Export or copy the log from the app's log view.

Escort and Cobra detectors need a login before most commands work, and a Redline 360c refused one client for over ten minutes after a session with no login. For those, prefer the snoop log of the official app.

Pick a question from `OPEN-QUESTIONS.md` before you start, so your capture covers exactly what's missing.

## iOS: PacketLogger

1. On a Mac, install Xcode's **Additional Tools**, which include PacketLogger.
2. On the iOS device, install Apple's Bluetooth logging profile from Apple's developer "Profiles and Logs" page, and restart the device.
3. Connect the iOS device to the Mac with a cable, open PacketLogger, and start a new iOS trace.
4. Connect the official app to your detector and do the test. Note the time of each step.
5. Stop the trace and look at the ATT packets.
6. Remove the logging profile when you're done.

## Strip personal data before you share

Do every step, every time.

1. **Cut, don't export.** Copy only the packets that show the behavior, a few seconds around each event. Never attach a full log, a pcap, or a bug report.
2. **Bluetooth addresses.** Replace the whole address with `xx:xx:xx:xx:xx:xx`, including your phone's. A vendor prefix that the docs already discuss, such as `E0:00:01`, may stay. Name suffixes made from the address, such as the two hex digits after `@` in a DS1 or Uniden name, become `@xx`.
3. **Login traffic.** Leave out every login challenge and answer, any key, and any frame you can't explain that follows connection setup. On Escort and Cobra detectors that means `A1`, `A2`, `A3`, and `A4` frames with data.
4. **Account details.** Remove any frame that contains an email address, password, or token.
5. **Serial numbers and per-unit values.** Replace serial numbers with `<serial>`. Remove System ID and similar values.
6. **Wi-Fi names and passwords.** Replace with `<ssid>`.
7. **Locations.** Remove GPS coordinates, drive traces, and camera database records. Uniden's POI characteristic holds real locations. Never post its contents.
8. **You.** Remove your name, your phone's name and model, and anything else that ties the capture to you. Device names show up in logs.
9. Run this check on your excerpt and fix every hit:

   ```sh
   grep -nEi '([0-9a-f]{2}:){5}[0-9a-f]{2}|ssid|serial|@[0-9a-f]{2}\b|password|token|email' your-excerpt.txt
   ```

   The grep is a backstop, not a full check. It can't see account details, Wi-Fi names, or login bytes unless those words appear. Read the excerpt yourself too.

## Logging a session with marks

This is how we capture a bench session, with any snoop log or client log.

1. Give the session a name and note the detector, its firmware, and the settings that matter (Quiet Ride, auto mute, GPS fix).
2. Read the full settings table at the start.
3. Add a mark, a timed note, at each action: "mute pressed on the detector", "laser fired", "K Band Sensitivity to 70%". Short labels are fine.
4. For a setting sweep, change one row at a time and mark each change.
5. Read the full settings table again at the end, and diff it against the start.
6. When you stop, check that the log's last frame comes after your last mark. Logs can end early.
7. Android snoop times are UTC. Convert them before you match them with your marks.

Then match each mark to the frames around it, looking a few seconds before the mark too. See [CLIENT-GUIDE.md](CLIENT-GUIDE.md#test-method) for why each step matters.

## What a good excerpt looks like

```text
12:00:00.120  app -> detector  write 0x22  F5 02 9E 01
12:00:00.231  detector -> app  notify 0x24 F5 02 9E 01
```

Then say what you saw and heard: "Ka alert on screen, tone stopped" or "no change." Send it with the **Capture report** issue template. See `CONTRIBUTING.md` for the rest.
