# Decisions

Each line: the date, what was decided, and the alternative it was chosen over. Newest first.

- 2026-12-22: SoloStone 0.8.1 needs no patch change: the patch applies, and the launch grant, install.json, save
  location and reference DLLs are as in 0.7.0. The AYN Thor Max passed the
  [checklist](TESTING.md#device-checklist).
- 2026-12-21: SoloStone 0.8.0 needs no patch change: the patch applies unchanged and nothing it touches, nor the
  build inputs, install.json or launch grant, changed since 0.7.0. It stays out of `tested_on` until a device passes
  the [checklist](TESTING.md#device-checklist).
- 2026-12-21: The repository is a guide for any Android device; the AYN Thor is one page in `docs/devices/`, over a
  Thor-only guide.
- 2026-12-21: Syncthing and NetGuard are modules. Defaults: client over USB with the tool, saves on the device,
  NetGuard; over Syncthing and NetGuard as requirements.
- 2026-12-21: One Python tool, `tools/gamenative.py`, replaces `update.sh` and `thor_install.py`;
  over a Git Bash script (Windows only, Git Bash, Python, adb and .NET to install by hand) and a PowerShell port (a
  second implementation, untestable on Linux CI).
- 2026-12-21: The person installs the .NET SDK and Platform-Tools themselves, and Claude helps only when asked; the
  tool finds them and says where to get a missing one. Over the tool downloading them: installing software for people
  felt too intrusive.
- 2026-12-21: SoloStone playing on the PC (Hearthstone, SoloStone, a match played) is a prerequisite, not a step of
  this guide; SoloStone's own guide covers it.
- 2026-12-21: The tool applies the patch itself, matching `git apply`, and downloads upstream as a tag ZIP without
  `tests/`, `sim/` and `github-pages/`; over requiring Git. CI compares it with `git apply` on every listed release.
- 2026-12-21: `releases.json` is the one record of supported releases, their SDK and the devices tested; the README
  table and the tool's warnings follow it.
- 2026-12-21: Linux PCs are supported by the tool but untested; macOS is not supported, because SoloStone for macOS
  has no Windows client to build from.
- 2026-12-21: Skills work in a claude.ai chat with the repository added from GitHub, where the person runs every
  command, as well as in Claude Code; a setup card carries the state between chats, over relying on Claude Code.
- 2026-12-21: Claude starts the setup on its own when someone asks for it, through AGENTS.md's routing to the entry
  skill, unlike the Datapunt convention that an entry point is invoked explicitly (confirmed by the maintainer).
- 2026-12-21: CI runs the `ci` tier only and a skip fails it; the build, adb and GameNative are checked by hand on a
  device, following KeyStarr/SoloStone's split between `ci` and `client` tiers.
- 2026-12-21: Whether a device is likely to run it is judged against the AYN Thor Max (Snapdragon 8 Gen 2, 16 GB,
  about 30 FPS at Low), the one device known to run it; everything below it is an estimate and says so. `doctor`
  and `docs/requirements.md` hold the same rules.
- 2026-12-21: Not a Claude Code plugin: a clone is all anyone needs, in claude.ai and in every form of Claude Code.
  Skills stay plain files in `skills/`, routed by AGENTS.md (which `CLAUDE.md` imports), over `.claude/skills/`,
  which claude.ai's GitHub picker may not show.
- 2026-12-21: Python from python.org only, over also the Microsoft Store version, whose file virtualisation can hide
  the build folder and the device settings backup from adb and .NET.
- 2026-12-21: `push-client` keeps the same device-owned paths as `client.stignore` (settings, cache, logs) and removes
  plugins the PC no longer has, because `adb push` never deletes.
- 2026-12-21: `saves.stignore` ignores `backups/restore-staging-*`, the folders SoloStone uses while restoring a backup.
