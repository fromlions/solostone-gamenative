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
The plugin then refuses to start, which is the isolation check working. Block GameNative's network access (next section)
and launch again.

## Keeping the game offline

SoloStone only starts when it cannot reach the network. [NetGuard](https://github.com/M66B/NetGuard), a firewall that
needs no root, blocks GameNative alone, so Wi-Fi and Syncthing keep working while you play.

1. Finish everything in GameNative that needs the internet first: signing in, downloads, the first launch above.
2. Install NetGuard from its [GitHub releases](https://github.com/M66B/NetGuard/releases) (for example with Obtainium) or Google Play.
3. Find GameNative in its list and tap the Wi-Fi icon so that it is crossed out. Do the same for the mobile data icon. Leave other apps as they are.
4. Turn on the switch at the top left and accept the VPN request. NetGuard filters on the device; it does not use a VPN server.
5. Let it turn off battery optimization for itself, so that Android does not stop it.

<img src="assets/netguard.png" width="700" alt="NetGuard with GameNative blocked">

- The block covers every game in GameNative. Tap the Wi-Fi icon again when GameNative needs the internet, and block it again before playing SoloStone.
- If the block is off, SoloStone quits during startup with `NETWORK CANARY CONNECTED` in `client/BepInEx/LogOutput.log`.
- Android allows one VPN at a time, so NetGuard cannot run together with Tailscale, Surfshark and the like. If you need
  one of those, use [Wi-Fi off](#alternative-wi-fi-off) instead.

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

Start SoloStone from GameNative. If the buttons go to the bottom screen, tap the top screen.

Logs: `SoloStone/SoloStone/reports/Unity.log`.

## Alternative: Wi-Fi off

Without NetGuard, `thor/start.sh` can take the whole Thor offline while you play. Copied to
`/storage/emulated/0/SoloStone/start.sh`, it turns Wi-Fi off, starts the game, and turns Wi-Fi back on once the game has
exited (only if it was on). It reads the game's ID from the `.gamenative` file that GameNative writes in the custom
game's folder. The Thor has no mobile radio, so Wi-Fi off means offline.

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
The icon and the screenshots in `assets` show other people's work (SoloStone, GameNative, NetGuard, Hearthstone) and are
not covered by this licence grant.

Unofficial; not affiliated with SoloStone, GameNative, AYN or Blizzard Entertainment.
