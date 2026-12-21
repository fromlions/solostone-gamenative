# solostone-gamenative

A guide, a tool and Claude skills that get [SoloStone](https://github.com/KeyStarr/SoloStone) running on any Android
device through GameNative. The people it serves are mostly not technical and often have only a claude.ai chat with
this repository added from GitHub. [README.md](README.md) says what is where; [docs/decisions.md](docs/decisions.md)
holds every decision and what it was chosen over. This file holds the rules.

## Open: verification before merge

`feature/general-android-guide` has not run on Windows, with adb or on a device yet. When the maintainer is testing,
work through [docs/open-checks.md](docs/open-checks.md): tick what passes, fix what fails on the branch. That file,
and this section, go away when the branch is merged.

## Helping someone install, update or fix SoloStone

Start with [`skills/solostone-setup/SKILL.md`](skills/solostone-setup/SKILL.md) (an update: `solostone-update`; a
problem: `troubleshoot`). It says how to work in a chat versus Claude Code, and which skill each phase uses. Read a
skill before its phase. Skills hold procedure; the facts they use are in `docs/`.

## Commands

```bash
python3 tests/run.py                              # every test; --ci makes a skip a failure, as on GitHub
SOLOSTONE_CHECKOUT=../SoloStone python3 tests/run.py   # without the network, from a clone of KeyStarr/SoloStone with tags
python3 tools/gamenative.py check-patch [version] # does the patch fit a release (default: the latest)
python3 tools/gamenative.py --help                # doctor, build, install, push-client, settings
```

Building the plugin needs a Hearthstone client and installing it needs a device: neither runs in CI or on a
maintainer's Mac. [docs/TESTING.md](docs/TESTING.md) says what CI covers and holds the device checklist. Say which
checks you ran and which you could not.

## Never

- **Never add a release to `tested_on` in `releases.json`** unless a person ran the device checklist on it. A passing
  CI or a fitting patch is not a device test.
- Never make a module required. Syncthing, NetGuard and the ways of copying are optional, each on its own page in
  `docs/modules/`, with the default named in `docs/install.md`.
- Never put one device's quirks in the general guide. They go on its page in `docs/devices/`.
- Never commit a Blizzard file: client libraries, `references/`, game art, extracted data. `output/` and `work/` stay
  ignored.
- Never tell a person to edit `install.json`, the launch grant, saves or SoloStone's files by hand. The tool writes them.
- Never give a person a command that needs software `docs/requirements.md` does not list.
- Never make the tool or a skill install software. The person installs Python, the .NET SDK and Platform-Tools from
  the official sources `docs/requirements.md` links; Claude helps only when asked.
- Never cover installing Hearthstone or SoloStone on the PC: SoloStone playing on the PC is the prerequisite, and
  SoloStone's own guide covers it.
- Never merge or force-push. Branch first; commit and push only when asked.
- Never make this repository a Claude Code plugin or rely on one: a clone is all anyone needs.
- Never add content to `CLAUDE.md`: it is a single `@AGENTS.md` import. Never name a file `claude.md` anywhere: on a
  case-insensitive disk Claude Code loads it as a `CLAUDE.md`.

## Ask first

- Changing `RUN_ID`, `GAME_ROOT` or `DEVICE_ROOT` in `tools/gamenative.py`: every existing GameNative setup has them
  in its launch arguments or folders.
- Changing the patch's behaviour, beyond refitting it to a new release.
- Changing a module's default.
- Renaming or removing a skill, doc or anchor that another file links to.

## Where each thing is said

Say it once; before adding a sentence, check no other file says it, and link to that file instead.

| What | The one place |
|---|---|
| Steps and values for people | `docs/` |
| What Claude does in a phase, what it asks, when a phase is done | `skills/<name>/SKILL.md` |
| Supported releases, their SDK, devices tested | `releases.json` (README's table follows it; a test checks) |
| Launch arguments, run ID, device paths | `tools/gamenative.py` (`docs/gamenative.md` shows them; a test checks) |
| Why something is the way it is | `docs/decisions.md`: dated, one sentence, with the alternative |

## Skills

Conventions from DatapuntNL/ai-toolkit-generator, adopted here:

- One action per skill; only the entry point, `solostone-setup`, holds the order of phases and the setup card.
- `description` quoted, third person, saying what the skill does and when to use it. No `model:`.
- Each skill names its done condition and what clears the bar for its own output, and nothing general.
- Name a default where there is a choice. Refer to `docs/` for values; do not restate them.
- Every skill works in a claude.ai chat, where the person runs every command and Claude can only read the files, and
  in Claude Code (command line, desktop app, editor) in a clone. Repository-relative paths.
- Skills are plain files in `skills/`, reached through this file's routing, not through Claude Code's skill
  discovery: the same files then work everywhere.
- Under 500 lines each.

## The tool

- `tools/gamenative.py`: Python 3.9+, standard library only, one file. It finds the .NET SDK and adb, and when one is
  missing says where to get it; the only thing it downloads is SoloStone's source code.
- Windows is the tested PC; Linux is supported and untested; macOS cannot build.
- `install.json` is edited byte by byte: SoloStone writes it with DataContractJsonSerializer (alphabetical members,
  escaped slashes, raw UTF-8, never a byte order mark), and the plugin verifies it.
- The patch is applied by the tool's own applier, which must keep matching `git apply`; the patch stays LF.
- `push-client` keeps the device's `BepInEx/config` (UI mode, touch settings).

## Writing

- Bullets and tables over paragraphs. No hedging, no recap. English.
- Never write a count ("every skill", not "the 13 skills"). Versions, sizes, dates and paths are not counts.
- Mark what is untested as untested. Never present a guess about a device, GameNative's menus or a release as fact.
- Keep the repository's text small: a claude.ai chat loads the whole repository.
- Commit title: the outcome, in a sentence. Body: the reason.

## New SoloStone releases

The `upstream` workflow opens an issue when KeyStarr/SoloStone publishes a release that `releases.json` does not list.
Answer it with the `release-support` skill.
