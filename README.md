# SoloStone on GameNative

Runs [SoloStone](https://github.com/KeyStarr/SoloStone) on the AYN Thor through GameNative, with a patched plugin.
The patch (`patches/gamenative.patch`) changes behaviour under Wine only:

- The network canary alone decides isolation; an Android app cannot hide its network interfaces.
- A canary connection refuses the launch only when it succeeds.
- Saves live in `<root>\saves`, on shared storage.
- Wine drive letters are accepted as local drives, and a drive root is not treated as a link.
- The link check visits each folder once (also faster on Windows).

## Update

1. Update SoloStone on Windows with its own installer.
2. Connect the Thor over USB, close the game on it, and run `sh update.sh` from Git Bash.

The script builds the plugin for the installed release, copies changed client files to
`/storage/emulated/0/SoloStone/SoloStone`, and installs the plugin, `install.json` and launch grant. Saves are never touched.
When the patch no longer applies to a new release, it stops and names the version.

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
Wi-Fi back on once the game has exited (only if it was on). The Thor has no mobile radio, so Wi-Fi off means offline.

MacroDroid macro `SoloStone`: trigger Shortcut Launched; action Shell Script (Shizuku) `sh /storage/emulated/0/SoloStone/start.sh`.
Home screen: Widgets → MacroDroid Shortcut → SoloStone. Shizuku must be running; it is started again after a reboot.
Log: `SoloStone/SoloStone/reports/start.log`.
