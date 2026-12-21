# Testing

## Tiers

| Tier | Needs | Where it runs |
|---|---|---|
| `ci` | Python, and the network or a SoloStone clone | `python3 tests/run.py`, on any machine and on GitHub |
| `device` | A PC with SoloStone, an Android device with GameNative | By hand, with the checklist below |

`python3 tests/run.py --ci` is what GitHub runs: a skipped test fails it. Without the network, point
`SOLOSTONE_CHECKOUT` at a clone of KeyStarr/SoloStone with its tags.

## What the `ci` tier covers

A test here guards something that breaks without anyone noticing until a device refuses to start.

| Test | Guards |
|---|---|
| `test_patch.Releases` | The patch fits every release in `releases.json`, gives the same files as `git apply`, and the release's `sdk` matches upstream's `global.json` |
| `test_patch.Applier` | The tool's patch applier: exact context, the nearest position, nothing changed when one hunk does not fit |
| `test_build.DeviceFiles` | The device's `install.json` (paths and plugin hash only) and launch grant |
| `test_build.Pipeline` | `build` end to end with a stand-in `dotnet`: references copied, patch applied, output layout |
| `test_build.Assess` | The likely-to-run verdict and reading the device's GPU and RAM |
| `test_build.Arguments` | Options after the command, `doctor` by default |
| `test_build.Extract` | The source download cannot write outside its folder |
| `test_repository` | Docs, skills and the tool agree: launch arguments, release table, links, skill frontmatter |

Not tested here, on purpose: GameNative, the real .NET build (it needs a Hearthstone client) and adb (it needs a
device). SoloStone's own suites test SoloStone.

Change a test's expectation only when the thing it guards has changed on purpose, and say so in the commit.

## Device checklist

Run it for each new SoloStone release before adding a device to `tested_on` in `releases.json`, and for a change to
the patch or the tool's `build`, `install` or `push-client`.

1. `gamenative install` ends with "Installed on the device".
2. The first launch with internet quits with `NETWORK CANARY CONNECTED` in `LogOutput.log`.
3. Offline, SoloStone reaches its main menu, with the existing save.
4. A full match, through the lethal blow, without a freeze.
5. After the match, `saves` on the device has a newer profile and a new file in `saves/backups`.
6. Close and start again: the save loads, and UI mode and touch settings are kept.
7. After `push-client` over an existing client: UI mode and touch settings are kept.
