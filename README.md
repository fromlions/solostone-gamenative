# SoloStone on GameNative

Runs [SoloStone](https://github.com/KeyStarr/SoloStone) on the AYN Thor through GameNative, with a patched plugin.
The patch (`patches/gamenative.patch`) changes behaviour under Wine only:

- The network canary alone decides isolation; an Android app cannot hide its network interfaces.
- A canary connection refuses the launch only when it succeeds.
- Saves live in `<root>\saves`, on shared storage.
- Wine drive letters are accepted as local drives, and a drive root is not treated as a link.
- The link check visits each folder once (also faster on Windows).

## Supported version

`TESTED` in `update.sh` names the last SoloStone release confirmed to run on a Thor with this patch. A newer release may
not work: the patch can fail to apply, or apply and still break. `update.sh` warns when the installed release is a
different one. Back up your saves first; a newer release can upgrade them to a format the older one cannot open.

## Update

1. Close the game on the Thor and wait until Syncthing shows SoloStone - Saves up to date on both devices.
2. Update SoloStone on Windows with its own launcher. Windows Firewall and AppContainer both work; the choice does not affect the Thor.
3. Wait until Syncthing shows SoloStone - Client up to date on the Thor.
4. Connect the Thor over USB, close the game on it, and run `sh update.sh` from Git Bash.

The script builds the plugin for the installed release and installs it with `install.json` and the launch grant
in `/storage/emulated/0/SoloStone/SoloStone`. Until it runs, the Thor refuses to start the new client.
When the patch does not apply to a new release, it stops before changing anything on the Thor.

Requirements on the PC: Git Bash, Python 3, the .NET SDK (`DOTNET`), adb (`ADB`).

## GameNative

Custom game, folder `/storage/emulated/0/SoloStone` (mapped to `A:`), executable `A:\SoloStone\client\Hearthstone.exe`.

Launch arguments:

    -launch -force-d3d11 -uid SoloStone -hs-native-ui-run 5f0c2a4e-7b1d-4c3e-9a26-1d8e4b7c9f01 -hs-installer-root A:\SoloStone -logFile A:\SoloStone\reports\Unity.log

Environment variable: `WINEDLLOVERRIDES=winhttp=n,b`

Graphics: DX wrapper DXVK, driver Turnip.

The first launch of a new container downloads Wine components, so it needs a network connection.
The plugin then refuses to start, which is the isolation check working; launch again offline.

## Playing

- Quick Menu (Back, or hold Start) → Touchscreen Mode on.
- Touch Gesture Settings → Hold mouse button while touching on.
- SoloStone Options → UI mode Phone, Touch Controls on.
- Buttons going to the bottom screen: tap the top screen.
- CPU tuners (ClusterTune) on stock for GameNative; a per-app profile caps the CPU and halves opponent AI speed.

Logs: `SoloStone/SoloStone/reports/Unity.log`.

## Home-screen shortcut

`thor/start.sh`, copied to `/storage/emulated/0/SoloStone/start.sh`, turns Wi-Fi off, starts the game, and turns
Wi-Fi back on once the game has exited (only if it was on). It reads the game's ID from the `.gamenative` file that
GameNative writes in the custom game's folder. The Thor has no mobile radio, so Wi-Fi off means offline.

MacroDroid macro `SoloStone`: trigger Shortcut Launched; action Shell Script (Shizuku) `sh /storage/emulated/0/SoloStone/start.sh`.
Home screen: Widgets → MacroDroid Shortcut → SoloStone. Shizuku must be running; after a reboot, start it in the Shizuku app (wireless debugging, Wi-Fi on). Its start-on-boot needs root.
Log: `SoloStone/SoloStone/reports/start.log`.

## Syncthing

| Folder | PC, under `%LOCALAPPDATA%\SoloStone` | Thor, under `SoloStone/SoloStone` |
|---|---|---|
| SoloStone - Client (`solostone-client`) | `client`, Send Only | `client`, Receive Only, `.stignore` from `thor/client.stignore` |
| SoloStone - Saves (`solostone-saves`) | `saves`, Send & Receive, trash can 30 days | `saves`, Send & Receive, `.stignore` from `thor/saves.stignore` |

The Thor keeps its own plugin, BepInEx config (UI mode, touch controls), cache and logs. Play on one device at a time.

## Licence

GNU AGPL version 3 or later ([LICENSE](LICENSE)). The patch modifies files from [SoloStone](https://github.com/KeyStarr/SoloStone),
Copyright (C) 2026 SoloStone contributors, and keeps SoloStone's
[additional permission](https://github.com/KeyStarr/SoloStone/blob/v0.7.0/LICENSE-ADDITIONAL-PERMISSION.md) for those files.
The icon in `assets` is SoloStone's and is not covered by this licence grant.

Unofficial; not affiliated with SoloStone, GameNative, AYN or Blizzard Entertainment.
