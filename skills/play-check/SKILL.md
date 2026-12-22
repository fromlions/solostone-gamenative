---
name: play-check
description: "Confirms SoloStone runs offline in GameNative, applies the GameNative, Hearthstone and SoloStone settings, and closes the setup with the final card and, where useful, a device report. Use in the check phase of a SoloStone setup."
---

# Check and finish

1. Offline, start SoloStone from GameNative. "No connection to Steam": Continue Offline. Once the game is running,
   turn on **GameNative's Touchscreen Mode first**: without it they cannot tap anything, including the save chooser
   that may appear when they brought PC progress.
2. Settings from `docs/gamenative.md` ("Settings"): the rest of GameNative's, then Hearthstone's options, then
   SoloStone's.
3. A short match, close the game, start it again: the save loads and the settings stay.

Something fails: `troubleshoot`.

Done when it reaches the menu offline with the settings applied. Then:

- Tell them the daily routine for their offline module: go offline, play, go back online.
- Point to `solostone-update` for the next SoloStone release.
- If their device has no page in `docs/devices/`, or their release has an empty `tested_on` in `releases.json`, offer
  to write a device report with them from the card and `docs/devices/README.md`'s template, and to open it as an
  issue with the **Device report** template. The report says which items of `docs/TESTING.md`'s device checklist
  they ran: only the whole checklist puts a device in `tested_on`.
- Give the final card.
