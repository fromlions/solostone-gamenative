# SoloStone on GameNative

Play [SoloStone](https://github.com/KeyStarr/SoloStone), the offline single-player mod for Hearthstone, on an Android
phone, tablet or handheld through [GameNative](https://github.com/utkarshdalal/GameNative). A PC with SoloStone
builds a patched plugin for the device and copies the client over; the device then plays without a network.

## Get started

First, SoloStone has to play on your PC: Hearthstone and SoloStone installed, a match played. This guide takes it from
there ([requirements](docs/requirements.md)).

- **With Claude**, step by step: [Get help from Claude](docs/with-claude.md). A normal claude.ai chat is enough; Claude
  Code is not needed.
- **On your own:** the [install guide](docs/install.md).

Optional parts: [Syncthing](docs/modules/syncthing.md) to sync the client and saves with the PC,
[NetGuard](docs/modules/netguard.md) to keep only GameNative offline. After that: [update](docs/update.md),
[troubleshooting](docs/troubleshooting.md), [devices](docs/devices/README.md).

## Compatibility

| SoloStone | .NET SDK | Client | Tested on |
|---|---|---|---|
| 0.8.1 | 10.0.402 | 37.2.0 | AYN Thor Max |
| 0.8.0 | 10.0.402 | 37.2.0 | not yet |
| 0.7.0 | 10.0.402 | 37.2.0 | AYN Thor Max |

The patch fits every release listed; CI checks it. "Not yet" means nobody has confirmed that release on a device: it
should work, but back up your saves. A release that is not listed may not work: `gamenative build` stops before
changing anything when the patch does not fit.

## What the patch changes

The patch ([`patches/gamenative.patch`](patches/gamenative.patch)) changes SoloStone's behaviour under Wine only:

- The network canary alone decides isolation; an Android app cannot hide its network interfaces.
- A canary connection refuses the launch only when it succeeds.
- Saves live in `<root>\saves`, on shared storage.
- Wine drive letters are accepted as local drives, and a drive root is not treated as a link.
- The link check visits each folder once (also faster on Windows).

## This repository

| Path | Holds |
|---|---|
| `tools/gamenative.py`, `gamenative.cmd` | The tool that builds and installs the device files |
| `patches/` | The patch to SoloStone |
| `releases.json` | Supported SoloStone releases, their SDK and the devices they were tested on |
| `docs/` | The guide, its modules and device pages |
| `skills/` | Instructions that let Claude guide someone through the setup |
| `syncthing/` | Ignore patterns for the Syncthing module |
| `tests/` | The tests CI runs ([testing](docs/TESTING.md)) |

## Licence

GNU AGPL version 3 or later ([LICENSE](LICENSE)). The patch modifies files from [SoloStone](https://github.com/KeyStarr/SoloStone),
Copyright (C) 2026 SoloStone contributors, and keeps SoloStone's
[additional permission](https://github.com/KeyStarr/SoloStone/blob/main/LICENSE-ADDITIONAL-PERMISSION.md) for those files.
The SoloStone icon and the screenshots in `assets` show other people's work (SoloStone, GameNative, NetGuard,
Hearthstone) and are not covered by this licence grant.

Unofficial; not affiliated with SoloStone, GameNative, any device maker or Blizzard Entertainment.
