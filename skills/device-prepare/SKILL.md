---
name: device-prepare
description: "Gets a person's Android device ready for SoloStone: GameNative installed and opened once, enough storage, and USB debugging when the plan uses it, confirmed with the tool's doctor command. Use in the device phase of a SoloStone setup."
---

# Prepare the device

`docs/install.md`, steps 3 and 4.

1. **GameNative.** On the device, open GameNative's releases page in the browser and download the APK
   `docs/install.md` names (step 3). Android asks to allow installs from the browser: allow it, then install. Open
   GameNative with internet, finish its first-run setup, and allow file access when it asks.
2. **Storage.** At least what `docs/requirements.md` asks, free.
3. **USB debugging**, only when the plan copies over USB with the tool. Menu names differ per brand: name a path
   only when you know it for their brand; otherwise have them search the settings for "Build number". Connect the
   cable; on the device, tick **Always allow from this computer** and tap **Allow**.
4. **Check**, with USB debugging: run `doctor` again and read the device lines.

Done when GameNative has opened once and, with USB debugging, `doctor` shows the device as `[ok]`. Replace the card's
device facts with what `doctor` reports, including its "Likely to run" line; if that is worse than the plan assumed,
go back to `setup-plan`. No device found: `troubleshoot`.
