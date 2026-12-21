---
name: client-copy
description: "Copies the Hearthstone client with SoloStone from the PC to the Android device with the module the plan chose: USB with the tool, USB by hand, or Syncthing. Use in the client phase of a SoloStone setup, and again after a SoloStone update."
---

# Copy the client

The module's page holds the steps: `docs/modules/usb.md` or `docs/modules/syncthing.md`. Warn that the first copy is
about 13 GB.

- **USB with the tool:** `push-client`. It writes to the device: in Claude Code, ask first. An interrupted copy is
  resumed by running it again.
- **USB by hand:** `doctor` shows where the PC's client is (by default `%LOCALAPPDATA%\SoloStone\client`, reached
  with Win+R and pasting `%LOCALAPPDATA%\SoloStone`). On the device it goes into `SoloStone/SoloStone` in the main
  storage; after an update, without the folders `docs/modules/usb.md` says to skip.
- **Syncthing:** install it on both sides, pair them, then create the folders exactly as the table says. The ignore
  patterns go on the device **before** the first sync; check that with them before they press share.

With saves on the device only, ask whether they want to bring their PC progress; `docs/modules/usb.md` ("Your PC
progress on the device") says how, and it has to happen before the first launch.

Done when `client/Hearthstone.exe` is in the device's `SoloStone/SoloStone` folder: `push-client` says so, they see
it in the device's file manager, or Syncthing shows the client folder up to date.
