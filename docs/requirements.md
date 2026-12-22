# Requirements

## Before you start: SoloStone on a PC

This guide starts where SoloStone's own guide ends. **SoloStone has to work on your PC first**: Hearthstone installed
with Battle.net, SoloStone installed with its launcher in its default folder, and at least one match played. Follow
[SoloStone's install guide](https://github.com/KeyStarr/SoloStone/blob/main/docs/INSTALL.md), and come back when it
plays.

| PC | Status |
|---|---|
| Windows 10 or 11 | Supported and tested |
| Linux with SoloStone's Linux launcher | Untested. The tool finds the launcher's Wine prefix; report what happens |
| macOS | Not supported: SoloStone for macOS uses the Mac client, and the device needs the Windows client |

## Software you install on the PC

The tool installs nothing; install these yourself. Claude can help if you ask it to.

| Software | Needed for | Where to get it |
|---|---|---|
| Python 3.9 or newer | Running the tool | From [python.org](https://www.python.org/downloads/): the Python install manager, or an installer; if it offers **Add python.exe to PATH**, tick it. Not the Microsoft Store version: it can hide the tool's files from adb and .NET |
| .NET SDK, the exact version in the [compatibility table](../README.md#compatibility) | Building the plugin | [dotnet.microsoft.com](https://dotnet.microsoft.com/download/dotnet/10.0): the SDK with that version number, installer for your system. Other .NET versions can stay installed |
| Android SDK Platform-Tools (adb) | Reaching the device over USB; not needed to copy [by hand](modules/usb.md#by-hand) | [developer.android.com](https://developer.android.com/tools/releases/platform-tools): extract the ZIP into this repository's folder, so it holds a `platform-tools` folder |
| This repository | Everything | On GitHub, **Code → Download ZIP**, then extract it. Or `git clone` |

The tool downloads SoloStone's source code from GitHub when it builds. Leave about 1 GB free for that, plus the
client's size again if you copy it over USB.

## Device

| | Needed | Notes |
|---|---|---|
| Android | 64-bit (arm64) | What [GameNative](https://github.com/utkarshdalal/GameNative) needs |
| Power | See [below](#will-my-device-run-it) | |
| Storage | About 15 GB free in internal storage | The client is about 13 GB |
| Input | Touchscreen | SoloStone's touch controls; GameNative's touchscreen mode turns touches into mouse clicks |
| USB | A data cable to the PC | For the default way of copying. With [Syncthing](modules/syncthing.md) the client needs no cable, but the plugin files still go over once per release, by cable or any other file transfer |

Devices known to work are in [devices](devices/README.md).

## Will my device run it?

Known to run well on one device: **AYN Thor Max: Snapdragon 8 Gen 2 (SM8550), Adreno 740, 16 GB RAM; about 30 FPS at Low quality**.
The rest of this table is an estimate from that. Hearthstone runs through Wine and an x86 emulator, so the processor
matters most: it also sets how fast the opponent's AI plays.

| | Likely | Possible, untested | No |
|---|---|---|---|
| Android | 64-bit (arm64) | | 32-bit |
| Chip | Snapdragon 8 Gen 2 or newer (chip number SM8550 or higher, or QCS8550 or higher on handhelds) | Older Snapdragon flagships (SM8xxx below SM8550), other chips | |
| Graphics | Adreno (with Turnip) | Mali, Xclipse and others (GameNative's default driver) | |
| RAM | 8 GB or more | 6 or 7 GB | Under 6 GB |

`gamenative doctor` reads all of this from a device connected with USB debugging and says "likely", "possible" or
"no". Without it, look up the device's model number from Settings → About phone to find its chip (the model number
is not the chip number), and the RAM is usually on the same screen.

## Accounts

None beyond SoloStone's own requirements. GameNative may ask you to sign in to Steam, Epic or GOG; SoloStone does not
use those accounts.
