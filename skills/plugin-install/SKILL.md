---
name: plugin-install
description: "Builds SoloStone's patched GameNative plugin on the PC and puts it, with install.json and the launch grant, on the device, over USB with the tool or by hand. Use in the plugin phase of a SoloStone setup, and after every SoloStone update."
---

# Install the plugin

- **With USB debugging:** `install`.
- **Without:** `build`, then copy the contents of `output/SoloStone` into the device's `SoloStone/SoloStone`,
  replacing what is there (`docs/modules/usb.md`, "By hand"). Any way of moving files works: a cable, a cloud drive.

The first run downloads SoloStone's source code from GitHub. A missing .NET SDK or adb stops it with where to get
them: back to `pc-prepare`.

Read the output with them:

| Output | Meaning |
|---|---|
| `Patch applied.` then `Building the plugin` | Normal; the first build takes a few minutes |
| `WARNING: ... nobody has confirmed it on a device yet` | Allowed; make sure their saves are backed up |
| `The patch does not fit` | Stop: this release is not supported yet, and nothing changed on the device |
| `The build failed` | `troubleshoot` |
| `Installed on the device in ...` | Done |

Done when `install` ends with "Installed on the device", or the copied files are on the device:
`install.json`, `reports/launch-grant.txt` and `client/BepInEx/plugins/SoloStone.Plugin.dll`.
