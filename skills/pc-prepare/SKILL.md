---
name: pc-prepare
description: "Checks that a person's PC is ready to build SoloStone's GameNative plugin: SoloStone playing, and Python, the .NET SDK, this repository and, when needed, adb installed by the person, confirmed with the tool's doctor command. Use in the pc phase of a SoloStone setup."
---

# Prepare the PC

`docs/requirements.md` lists the software, with where to get each.

1. **This repository.** Claude Code: the clone is there. Otherwise: on GitHub, **Code → Download ZIP**, then
   right-click → **Extract All** into a folder they can find again, such as Documents. The tool does not run from
   inside the ZIP.
2. **Check.** Windows: double-click `gamenative.cmd` in the extracted folder. Linux:
   `python3 tools/gamenative.py`. Ask them to paste the output, or send a screenshot. Nothing happens, or the
   Microsoft Store opens: Python is missing.
3. **What is missing**, from the `[!!]` and `[--]` lines: point to its row in `docs/requirements.md` and let them
   install it. adb matters only when the plan copies over USB with the tool.
4. If they ask for help installing something, guide them through that page's official source one screen at a time.
   The .NET SDK must be the exact version `doctor` names. For a release `releases.json` does not list, `doctor`
   cannot name it: run `build`, whose message names the version.
5. Run the check again after each install.

Done when `doctor` shows `[ok]` for Python, SoloStone and the .NET SDK (for a release `releases.json` does not list:
`build` gets past the SDK check), and for adb when the plan uses it. Copy the
SoloStone release, client and status to the card. A status that is not "tested" goes back to `setup-plan`'s
blockers and warnings.
