# Devices

One page per device that someone has run SoloStone on: what was tested, and what differs from the
[install guide](../install.md). A device without a page may still work; the guide is written for any Android device
that meets the [requirements](../requirements.md).

| Device | Chip, RAM | Last tested |
|---|---|---|
| [AYN Thor Max](ayn-thor.md) | Snapdragon 8 Gen 2, 16 GB | SoloStone 0.7.0, client 37.2.0 |

## Adding a device

Copy this into `docs/devices/<device>.md` and add a row above. After running the whole
[device checklist](../TESTING.md#device-checklist), also put the device's name in `tested_on` in
[`releases.json`](../../releases.json) for that release. Or open an issue with the **Device report**
template, and a maintainer adds it.

```markdown
# <Brand Model>

| | |
|---|---|
| Chip, graphics | <chip (model number)>, <Adreno/Mali/...> |
| RAM | <GB> |
| Performance | <FPS at which quality, how smooth> |
| Android | <version> |
| GameNative | <version>, driver <Turnip/...> |
| Tested | SoloStone <version>, client <version>, <date> |
| Modules | <USB/Syncthing>, <NetGuard/by hand> |

## Differences from the guide

- <only what someone with this device has to do differently>
```
