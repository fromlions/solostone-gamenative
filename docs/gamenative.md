# GameNative

## Add the game

Add a custom game in GameNative. `gamenative settings` prints the same values.

| Setting | Value |
|---|---|
| Folder | `/storage/emulated/0/SoloStone` (GameNative maps it to `A:`) |
| Executable | `A:\SoloStone\client\Hearthstone.exe` |
| Launch arguments | `-launch -force-d3d11 -uid SoloStone -hs-native-ui-run 5f0c2a4e-7b1d-4c3e-9a26-1d8e4b7c9f01 -hs-installer-root A:\SoloStone -logFile A:\SoloStone\reports\Unity.log` |
| Environment variable | `WINEDLLOVERRIDES=winhttp=n,b` |
| DX wrapper | DXVK |
| Graphics driver | Turnip on Snapdragon (Adreno). Other GPUs: GameNative's default for your device (untested) |

Icon, optional: copy [`assets/solostone.png`](../assets/solostone.png) to `/storage/emulated/0/SoloStone` twice, as
`steamgriddb_logo.png` (the icon) and as `cover.png` (the cover).

## First launch

Launch it once **with internet**: a new container downloads Wine components. SoloStone then refuses to start, with
`NETWORK CANARY CONNECTED` in `client/BepInEx/LogOutput.log`. That is the offline check working. Set up your
[offline module](install.md#choose-your-modules) before the next launch.

## Settings

Set these once, after the first start that reaches SoloStone's menu.

**GameNative**, Quick Menu (Back, or hold Start):

- **Touchscreen Mode on. Required: without it, touch does not work in the game.**
- Touch Gesture Settings → Hold mouse button while touching on.
- Performance HUD → FPS limiter on, Target FPS 30.

<img src="../assets/fps-limiter.png" width="450" alt="GameNative FPS limiter at 30 FPS">

**Hearthstone**, gear icon → Options: Quality Low, Frame Rate Low.

<img src="../assets/options.jpg" width="500" alt="Hearthstone options with Quality and Frame Rate on Low">

**SoloStone**, Options → SoloStone Options: UI Mode Phone, Touch Controls on.

<img src="../assets/solostone-options.jpg" width="500" alt="SoloStone options with UI Mode Phone and Touch Controls on">

Leave the CPU on its stock settings for GameNative: a per-app profile that caps the CPU halves the speed of the
opponent's AI.

## Playing

Go offline, then start SoloStone from GameNative. If GameNative says it has no connection to Steam, choose
Continue Offline.

Logs, in `/storage/emulated/0/SoloStone/SoloStone`: `reports/Unity.log` and `client/BepInEx/LogOutput.log`.
Problems: [troubleshooting](troubleshooting.md).
