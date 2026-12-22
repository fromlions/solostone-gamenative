# Troubleshooting

Logs, in `/storage/emulated/0/SoloStone/SoloStone`: `client/BepInEx/LogOutput.log` (SoloStone) and
`reports/Unity.log` (the game). `gamenative doctor` shows the state of the PC and a connected device.

## On the device

| What you see | Cause | Fix |
|---|---|---|
| SoloStone quits during startup; `NETWORK CANARY CONNECTED` in `LogOutput.log` | The device was online | Check your [offline module](install.md#choose-your-modules): NetGuard on with GameNative blocked, or airplane mode / Wi-Fi off. Start again; SoloStone may ask you to choose your save |
| The first launch quits like that | Expected: the first launch needs internet | Go offline, then launch again |
| SoloStone refuses to start after you updated it or copied the client again | The device files belong to the previous release | Run `gamenative install` ([update](update.md)) |
| Nothing starts, and `LogOutput.log` was not written at the time of the launch (check its date) | GameNative cannot run the client | Check the [GameNative settings](gamenative.md#add-the-game), that `client/Hearthstone.exe` exists on the device, and that the first launch had internet. On a GPU other than Adreno, try another graphics driver |
| Touch does nothing | Touchscreen mode is off | GameNative Quick Menu → Touchscreen Mode on ([settings](gamenative.md#settings)) |
| The opponent thinks slowly | A CPU limit for GameNative | Remove per-app CPU profiles and underclocking |
| UI mode and touch settings reset after copying the client | The PC's `BepInEx\config` replaced the device's | Set them again; copy without `client\BepInEx\config` next time ([USB](modules/usb.md#by-hand)) |
| A brief freeze at the lethal blow | Fixed in SoloStone 0.8.0 | Update |

## On the PC

| What you see | Fix |
|---|---|
| `python` or `py` is not recognized, or the Microsoft Store opens | Install Python from python.org ([requirements](requirements.md#software-you-install-on-the-pc)), then open a new window |
| `SoloStone is not installed here` | Install SoloStone with its launcher and play a match ([requirements](requirements.md#before-you-start-solostone-on-a-pc)) |
| `The .NET SDK <version> is not installed` | Install that exact SDK version ([requirements](requirements.md#software-you-install-on-the-pc)); a newer one does not count |
| `adb is not installed` | Extract Platform-Tools into the repository's folder ([requirements](requirements.md#software-you-install-on-the-pc)) |
| `No device found over USB` | Use a data cable (some cables only charge), turn on USB debugging, allow this PC on the device, try another USB port. On Windows, some brands need their own USB driver |
| `The patch does not fit SoloStone <version>` | That release is not supported yet. If the device still has the previous client, keep playing that; don't copy the new client over (see [update](update.md)) |
| `The build failed` | Share the errors it prints and `build.log` in an issue. It is in `%LOCALAPPDATA%\solostone-build` (Linux: `~/.local/share/solostone-build`) |
| `Missing ...dll` | The client is incomplete or not where `install.json` says: start SoloStone once on the PC, then run `doctor` |
| A warning that the release has not been tested on a device | It may work. Back up your saves, try it, and report back ([devices](devices/README.md#adding-a-device)) |
