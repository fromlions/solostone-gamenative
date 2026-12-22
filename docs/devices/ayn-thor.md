# AYN Thor

| | |
|---|---|
| Model | Thor Max |
| Chip, graphics | Snapdragon 8 Gen 2 (SM8550, reported as QCS8550), Adreno 740 |
| Android | 13 |
| RAM | 16 GB |
| Performance | About 30 FPS at Low quality, reasonably smooth |
| GameNative | driver Turnip, DX wrapper DXVK |
| Tested | SoloStone 0.8.1, client 37.2.0 |
| Modules | Syncthing (client and saves), NetGuard |

## Differences from the guide

- **Two screens.** If the buttons go to the bottom screen, tap the top screen.
- **No mobile radio.** Offline [by hand](../modules/offline-by-hand.md) is Wi-Fi off.
- **Recent apps.** Swiping an app away or Clear all stops it completely, including its background work: the NetGuard
  block disappears, or saves stop syncing. Lock NetGuard and Syncthing: drag each app's card down until the padlock
  above it closes. Tapping the padlock does not work.
- **Other Thor models** have other chips or less RAM: check them against the [requirements](../requirements.md#will-my-device-run-it).
- **CPU tuners.** Do not underclock the CPU for GameNative with ClusterTune or a similar tuner.
