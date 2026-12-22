---
name: Device report
about: SoloStone ran (or did not run) on your device
title: "Device report: <brand model>, SoloStone <version>"
---

| | |
|---|---|
| Device | <brand model> |
| Chip, graphics | <chip (model number)>, <Adreno/Mali/...> |
| RAM | <GB> |
| Performance | <FPS at which quality, how smooth> |
| `doctor` said | <likely / possible / no> |
| Android | <version> |
| GameNative | <version>, driver <Turnip/...> |
| SoloStone | <version>, client <version> |
| Modules | <USB tool / USB by hand / Syncthing>, <NetGuard / by hand> |
| Result | <works / does not start / problems below> |

## Device checklist (docs/TESTING.md)

- [ ] `gamenative install` ended with "Installed on the device" (or the files were copied by hand)
- [ ] The first launch with internet quit with `NETWORK CANARY CONNECTED`
- [ ] Offline, SoloStone reached its main menu with the save
- [ ] A full match through the lethal blow, without a freeze
- [ ] After the match: a newer profile in `saves` and a new file in `saves/backups`
- [ ] Restarted: the save loads, UI mode and touch settings kept
- [ ] `gamenative push-client` over an existing client kept UI mode and touch settings (USB with the tool only)

## What differed from the guide

-

## Setup card

```text

```
