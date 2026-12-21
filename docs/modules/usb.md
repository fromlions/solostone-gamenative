# Module: copy over USB

Copies the client from the PC to the device with a cable. Saves stay on the device: back them up now and then by
copying `saves` to a new folder on the PC, never into SoloStone's own `saves` folder. The PC paths below are Windows'; on Linux, `gamenative doctor` shows where SoloStone is.

## With the tool

Needs adb ([requirements](../requirements.md#software-you-install-on-the-pc)) and USB debugging ([install step 4](../install.md#steps)).

1. Connect the device and run `gamenative push-client`. It copies the client into
   `/storage/emulated/0/SoloStone/SoloStone/client`. When the client is there already, it keeps the device's own
   settings, logs and cache, and removes plugins the PC no longer has. The first copy is about 13 GB and takes a
   while.
2. Run `gamenative install`.

After a SoloStone update on the PC, run both again: `push-client` copies only the files that changed.

`push-client` is new and not yet confirmed on a device; the [device checklist](../TESTING.md#device-checklist) covers it.

## By hand

No USB debugging needed. Connect the device, choose **File transfer** in its USB notification, and open it in the
file manager on the PC.

1. On the device, create the folders `SoloStone/SoloStone` in the main storage.
2. Copy the PC's client folder, `%LOCALAPPDATA%\SoloStone\client` (`gamenative doctor` shows where yours is), into
   `SoloStone/SoloStone`. The first time, copy the whole folder. After an update, skip `BepInEx\config`,
   `BepInEx\cache`, `BepInEx\LogOutput.log` and `Logs` inside it: the device keeps its own settings and logs.
3. Run `gamenative build` and copy the contents of `output\SoloStone` into the device's `SoloStone/SoloStone`,
   replacing the files that are there. This has to come after the client: the client brings SoloStone's own plugin,
   which does not run in GameNative. Any way of moving files works, such as a cloud drive, as long as the files land
   in the same folders.

## Your PC progress on the device

The device starts with a new save. To continue your PC progress, copy the PC's `%LOCALAPPDATA%\SoloStone\saves`
folder into the device's `SoloStone/SoloStone` once, before the first launch. To play on both and keep one
progress, use [Syncthing](syncthing.md) instead.
