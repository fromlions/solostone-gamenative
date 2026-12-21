# Module: Syncthing

[Syncthing](https://syncthing.net) keeps the client up to date on the device without a cable, and can keep one set of
saves for the PC and the device. Needs Syncthing on the PC and a Syncthing app on the device, such as
[Syncthing-Fork](https://github.com/Catfriend1/syncthing-android), connected to each other.

## Folders

On the device, create `client` and `saves` in `/storage/emulated/0/SoloStone/SoloStone` first.

| Folder | PC, in `%LOCALAPPDATA%\SoloStone` | Device, in `/storage/emulated/0/SoloStone/SoloStone` |
|---|---|---|
| SoloStone - Client (`solostone-client`) | `client`, Send Only | `client`, Receive Only, ignore patterns from [`syncthing/client.stignore`](../../syncthing/client.stignore) |
| SoloStone - Saves (`solostone-saves`), optional | `saves`, Send & Receive, trash can 30 days | `saves`, Send & Receive, ignore patterns from [`syncthing/saves.stignore`](../../syncthing/saves.stignore) |

Set the ignore patterns on the device **before the first sync**. They keep the device's own plugin, settings (UI
mode, touch controls), cache and logs. The first sync of the client is about 13 GB.

Without the saves folder, saves stay on each device separately.

## Playing on both

- Play on one device at a time, and let the saves sync before switching.
- Keep Syncthing running on the device: Android stops apps it thinks are idle. Let the app ignore battery
  optimization, and lock it in the recent apps screen if your device offers that ([device notes](../devices/README.md)).
- Syncthing needs the network, so [NetGuard](netguard.md) suits it: it blocks GameNative alone.
- Before updating SoloStone on the PC, pause SoloStone - Client on the device ([update](../update.md)).
- The plugin files still go to the device once per release, by cable or any other file transfer
  ([by hand](usb.md#by-hand), step 3).
