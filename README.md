# SoloStone on GameNative

Runs [SoloStone](https://github.com/KeyStarr/SoloStone) on the AYN Thor through GameNative, with a patched plugin.
The patch (`patches/gamenative.patch`) changes behaviour under Wine only:

- The network canary alone decides isolation; an Android app cannot hide its network interfaces.
- A canary connection refuses the launch only when it succeeds.
- Saves live in `<root>\saves`, on shared storage.
- Wine drive letters are accepted as local drives, and a drive root is not treated as a link.
- The link check visits each folder once (also faster on Windows).

Tested with SoloStone 0.7.0 (Hearthstone client 37.2.0). A newer release may not work: the patch can fail to apply, or
apply and still break. `update.sh` warns when the installed release is not the tested one (`TESTED` in the script).

## Requirements

**PC: Windows only.** SoloStone also exists for Linux and macOS, but this setup does not support those.

- [SoloStone](https://github.com/KeyStarr/SoloStone), installed in its default folder and working. It needs your own Hearthstone installation.
- [Syncthing](https://syncthing.net), running.
- Git Bash, Python 3 (as `python3`), adb, and the .NET SDK version that SoloStone pins in `global.json`
  (10.0.402 for 0.7.0; no other version works).

**AYN Thor**

- [GameNative](https://github.com/utkarshdalal/GameNative).
- A Syncthing app, such as Syncthing-Fork, running and connected to the PC.
- USB debugging on (in Android's developer options).

`update.sh` looks for `dotnet.exe` in `%LOCALAPPDATA%\solostone-build\dotnet` and for `adb.exe` in `%LOCALAPPDATA%\Android\Sdk\platform-tools`.
If yours are elsewhere, set `DOTNET` and `ADB` to their full paths.

## Install

This starts from a working SoloStone on the PC and no SoloStone folder on the Thor.

1. Start SoloStone on the PC once, so that it has a save, and close it.
2. On the Thor, create the folders `client` and `saves` in `/storage/emulated/0/SoloStone/SoloStone`.
3. Share both folders from the PC with [Syncthing](#syncthing) and wait until they are up to date on the Thor. The client is about 13 GB.
4. Clone this repository on the PC, connect the Thor over USB, allow USB debugging, and run `sh update.sh` from Git Bash.
5. Add the game in [GameNative](#gamenative) and launch it once with Wi-Fi on.
6. Block GameNative's network access: [Keeping the game offline](#keeping-the-game-offline).
7. Launch again and apply the [settings](#settings).

## Syncthing

| Folder | PC, in `%LOCALAPPDATA%\SoloStone` | Thor, in `/storage/emulated/0/SoloStone/SoloStone` |
|---|---|---|
| SoloStone - Client (`solostone-client`) | `client`, Send Only | `client`, Receive Only, ignore patterns from `thor/client.stignore` |
| SoloStone - Saves (`solostone-saves`) | `saves`, Send & Receive, trash can 30 days | `saves`, Send & Receive, ignore patterns from `thor/saves.stignore` |

Set the ignore patterns on the Thor before the first sync. They keep the Thor's own plugin, BepInEx config (UI mode, touch
controls), cache and logs. Play on one device at a time, and let the saves sync before switching.

## GameNative

Add a custom game: folder `/storage/emulated/0/SoloStone` (mapped to `A:`), executable `A:\SoloStone\client\Hearthstone.exe`.

Launch arguments:

    -launch -force-d3d11 -uid SoloStone -hs-native-ui-run 5f0c2a4e-7b1d-4c3e-9a26-1d8e4b7c9f01 -hs-installer-root A:\SoloStone -logFile A:\SoloStone\reports\Unity.log

Environment variable: `WINEDLLOVERRIDES=winhttp=n,b`

Graphics: DX wrapper DXVK, driver Turnip.

Icon: copy [`assets/solostone.png`](assets/solostone.png) to `/storage/emulated/0/SoloStone` twice, as `steamgriddb_logo.png` (the icon)
and as `cover.png` (the cover).

The first launch of a new container downloads Wine components, so it needs a network connection.
The plugin then refuses to start, which is the isolation check working. Block GameNative's network access (next section)
before launching again.

## Keeping the game offline

SoloStone only starts when it cannot reach the network. [NetGuard](https://github.com/M66B/NetGuard), a firewall that
needs no root, blocks GameNative alone, so Wi-Fi and Syncthing keep working while you play.

1. Finish everything in GameNative that needs the internet first: signing in, downloads, the first launch above.
2. Install NetGuard. Recommended: [Obtainium](https://github.com/ImranR98/Obtainium) with the source `https://github.com/M66B/NetGuard`, which also keeps it
   up to date. The [Play Store](https://play.google.com/store/apps/details?id=eu.faircode.netguard) version works too.
3. Find GameNative in its list and tap the Wi-Fi icon so that it is crossed out. Do the same for the mobile data icon. Leave other apps as they are.
4. Turn on the switch at the top left and accept the VPN request. NetGuard filters on the device; it does not use a VPN server.
5. Let it turn off battery optimization for itself, so that Android does not stop it.
6. Lock NetGuard and Syncthing in the recent apps screen: drag each app's card down until the padlock above it closes.
   Tapping the padlock does not work. On the Thor, swiping an unlocked app away or using Clear all stops it completely,
   including its background work: the block disappears, or saves stop syncing. Locked apps keep running.

<img src="assets/netguard.png" width="700" alt="NetGuard with GameNative blocked">

- The block covers every game in GameNative. Tap the Wi-Fi icon again when GameNative needs the internet, and block it again before playing SoloStone.
- If the block is off, SoloStone quits during startup with `NETWORK CANARY CONNECTED` in `LogOutput.log`. Open NetGuard, check that
  it is on and GameNative is blocked, and start the game again. SoloStone may then ask you to choose your save.
- Android allows one VPN at a time, so NetGuard cannot run together with Tailscale, Surfshark and the like. If you need
  one of those, turn Wi-Fi off by hand before starting SoloStone instead. The Thor has no mobile radio, so that takes it offline.

## Settings

Set these once, after the first successful start.

**GameNative**, Quick Menu (Back, or hold Start):

- **Touchscreen Mode on. Required: without it, touch does not work in the game.**
- Touch Gesture Settings → Hold mouse button while touching on.
- Performance HUD → FPS limiter on, Target FPS 30.

<img src="assets/fps-limiter.png" width="450" alt="GameNative FPS limiter at 30 FPS">

**Hearthstone**, gear icon → Options:

- Quality: Low.
- Frame Rate: Low.

<img src="assets/options.jpg" width="500" alt="Hearthstone options with Quality and Frame Rate on Low">

**SoloStone**, Options → SoloStone Options:

- UI Mode: Phone.
- Touch Controls on.

<img src="assets/solostone-options.jpg" width="500" alt="SoloStone options with UI Mode Phone and Touch Controls on">

**Thor**: do not underclock the CPU for GameNative with ClusterTune or a similar tuner; leave it on stock. A per-app
profile that caps the CPU halves the speed of the opponent's AI.

## Playing

Start SoloStone from GameNative. If GameNative reports that it has no connection to Steam, choose Continue Offline. If the buttons go to the bottom screen, tap the top screen.

Logs, in `/storage/emulated/0/SoloStone/SoloStone`: `reports/Unity.log` and `client/BepInEx/LogOutput.log`.

## Update

1. Close the game on the Thor and wait until Syncthing shows SoloStone - Saves up to date on both devices.
2. Back up your saves. A newer release can upgrade them to a format the older one cannot open.
3. Update SoloStone on Windows with its own launcher. Windows Firewall and AppContainer both work; the choice does not affect the Thor.
4. Wait until Syncthing shows SoloStone - Client up to date on the Thor.
5. Update this repository (`git pull`), connect the Thor over USB, and run `sh update.sh` from Git Bash.

The script builds the plugin for the installed release and installs it on the Thor with `install.json` and the launch
grant. Until it runs, the Thor refuses to start the new client. When the patch does not apply to a new release, it stops
before changing anything on the Thor.

## Licence

GNU AGPL version 3 or later ([LICENSE](LICENSE)). The patch modifies files from [SoloStone](https://github.com/KeyStarr/SoloStone),
Copyright (C) 2026 SoloStone contributors, and keeps SoloStone's
[additional permission](https://github.com/KeyStarr/SoloStone/blob/v0.7.0/LICENSE-ADDITIONAL-PERMISSION.md) for those files.
The SoloStone icon and the screenshots in `assets` show other people's work (SoloStone, GameNative, NetGuard, Hearthstone)
and are not covered by this licence grant.

Unofficial; not affiliated with SoloStone, GameNative, AYN or Blizzard Entertainment.
