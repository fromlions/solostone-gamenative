---
name: release-support
description: "Assesses a new KeyStarr/SoloStone release for this repository: whether the GameNative patch still fits and is still right, and what in the patch, tool, releases.json and docs has to change. Use when a maintainer asks about a new SoloStone release, or for the upstream workflow's new-release issue."
---

# Support a new SoloStone release

For maintainers, in Claude Code. Needs Python and Git; no .NET, Hearthstone or device.

## Assess

1. `python3 tools/gamenative.py check-patch <version>`: does the patch fit, and which SDK does the release pin.
2. In a clone of KeyStarr/SoloStone with tags, diff the last release in `tested_on` against the new tag, for:

   | Area | Where | What would need a change |
   |---|---|---|
   | Patched code | the files `patches/gamenative.patch` touches | A hunk that fits but no longer does what README.md's "What the patch changes" says |
   | Wine and isolation | `NetworkIsolation`, `UnderWine`, `RunningUnderWine`, `InstallerRuntime.Protection` | A new check that refuses an Android app's network or a Wine drive |
   | Save location | `PublicNames.SaveRoot`, `SavesFolder`, `LocalProfileBackups` | Saves or backups written outside the copy's `saves` |
   | install.json | `InstallRecord`, `Payload`, `Fs.cs` serializer | A new or renamed member that `device_files` edits |
   | Launch grant | `LaunchGate.cs` | Another grant format than the one `device_files` writes |
   | Build inputs | `plugin/OfflineProbe.csproj`, `global.json`, release notes' reference hashes | A reference DLL missing from `GAME_REFERENCES`, a new SDK |
   | Release notes | the GitHub release | Save upgrades, Wine or Linux changes, tested clients |

   `git diff --stat v<old> v<new> -- <paths>` first, then the diffs that matter.

What clears the bar: a change in one of those areas that alters what the device runs. Report per area: unchanged, or
the change and its effect, with file and line.

## Change

- Patch no longer fits or no longer does its job: rebuild each hunk's intent on the new tag in the SoloStone clone,
  then, from this repository, `git -C <clone> diff > patches/gamenative.patch`. Keep it Wine-only and minimal.
- `releases.json`: the version, `sdk`, `client` (from the release notes' tested clients), `tested_on: []`.
- README.md's compatibility table, and a line in `docs/decisions.md` when something was decided.
- A new .NET major version: the .NET download link in `docs/requirements.md`.
- `python3 tests/run.py --ci` must pass.

A release goes into `tested_on` only after someone ran `docs/TESTING.md`'s device checklist on it. Ask the
maintainer; do not add it yourself.
