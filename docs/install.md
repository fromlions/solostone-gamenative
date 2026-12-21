# Install

From a working SoloStone on the PC to SoloStone in GameNative on an Android device. **Start only when SoloStone plays
on your PC**, and install the software in the [requirements](requirements.md) first.

## Choose your modules

Every setup has the core steps below. The rest is optional; the default is in bold.

| Choice | Options | Pick |
|---|---|---|
| Copying the client to the device | **[USB, with the tool](modules/usb.md#with-the-tool)**, [USB by hand](modules/usb.md#by-hand), [Syncthing](modules/syncthing.md) | Syncthing if you also play on the PC, or want client updates without a cable. By hand if you don't want to turn on USB debugging |
| Saves | **On the device only**, synced with the PC through [Syncthing](modules/syncthing.md) | Synced if you use Syncthing and play on both |
| Keeping the game offline | **[NetGuard](modules/netguard.md)**, [by hand](modules/offline-by-hand.md) | By hand if you use a VPN app on the device, or want no extra app |

SoloStone refuses to start while it can reach the network, so one of the offline options is always needed.

## Running the tool

`tools/gamenative.py` builds and installs the device files. In the repository folder:

- **Windows:** double-click `gamenative.cmd` to check your setup. For a command, click the folder's address bar,
  type `cmd`, press Enter, and type `gamenative <command>`, such as `gamenative install`.
- **Linux:** `python3 tools/gamenative.py <command>`.

Commands: `doctor` (check this PC and the connected device), `push-client`, `build`, `install`, `settings`. Each one
says what is missing and where to get it; none installs software.

## Steps

1. **PC: check.** Close SoloStone, then run `gamenative doctor` (on Windows, double-click `gamenative.cmd`). Python,
   SoloStone and the .NET SDK should show `[ok]`; adb too for USB with the tool.
2. **PC: your release.** Find your SoloStone version in the [compatibility table](../README.md#compatibility).
3. **Device: GameNative.** Install the latest APK from [GameNative's releases](https://github.com/utkarshdalal/GameNative/releases/latest):
   `gamenative-v<version>.apk`, not the one ending in `legacy-xr` (or through [Obtainium](https://github.com/ImranR98/Obtainium), which keeps it up to date). Open it once with
   internet and finish its first-run setup. Allow access to files when it asks.
4. **Device: USB debugging**, only for USB with the tool. Settings → About phone → tap **Build number** until
   it says you are a developer; then Settings → System → Developer options → **USB debugging** on. The menu names
   differ per brand: search the settings for "build number". Connect the cable and allow this PC on the device.
5. **Copy the client** with your module: [USB](modules/usb.md) or [Syncthing](modules/syncthing.md). It lands in
   `/storage/emulated/0/SoloStone/SoloStone/client`.
6. **Install the device files:** `gamenative install`. Without USB debugging: `gamenative build`, then copy the
   contents of `output/SoloStone` into the device's `SoloStone/SoloStone` folder ([by hand](modules/usb.md#by-hand)).
7. **GameNative:** add the game and launch it once with internet: [GameNative](gamenative.md#add-the-game).
8. **Go offline** with your module: [NetGuard](modules/netguard.md) or [by hand](modules/offline-by-hand.md).
9. **Launch again** and apply the [settings](gamenative.md#settings).

Your device may have its own notes in [devices](devices/README.md).

## The device folder

```
/storage/emulated/0/SoloStone/          GameNative maps this folder to A:
└── SoloStone/                          the copy's root, A:\SoloStone
    ├── client/                         the Hearthstone client with SoloStone, from the PC
    ├── saves/                          your saves and their backups
    ├── reports/                        Unity.log and the launch grant
    └── install.json                    from `gamenative build`
```
