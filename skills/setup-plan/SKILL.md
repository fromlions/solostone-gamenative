---
name: setup-plan
description: "Chooses the SoloStone on GameNative modules that fit a person's setup card, names any blocker, and gets the person's agreement to the plan. Use after the setup is identified, or when a fact on the card changes."
---

# Plan the setup

The modules and their defaults are in `docs/install.md` ("Choose your modules"); requirements in
`docs/requirements.md`; supported releases in `releases.json`.

## Blockers: stop and explain

- SoloStone does not play on the PC yet: they follow SoloStone's own install guide (linked in
  `docs/requirements.md`) and come back when it does. This guide does not cover installing Hearthstone or SoloStone.
- No PC, or only a Mac: nothing to build from. The Windows client cannot come from anywhere else.
- A device that `docs/requirements.md` ("Will my device run it?") puts in the **No** column, or that `doctor`
  rates "no". Say why plainly; there is no workaround.
- Less free storage than `docs/requirements.md` asks: they can free space first.
- A SoloStone release missing from `releases.json`: it may not work. Offer to try (`build` stops safely when the
  patch does not fit) or to wait; the person decides.

## Warnings: say once, record on the card, carry on

- Linux PC: untested.
- A device in the **Possible** column, or rated "possible" by `doctor`: say which line and what it means for them
  (it may not start, or play slower than the tested device), and let them decide whether to go on. Graphics other
  than Adreno means GameNative's default driver instead of Turnip.
- A release whose `tested_on` is empty: back up saves first.
- A device with a page in `docs/devices/`: its differences apply to later phases.

## Choices

Apply the Pick column of `docs/install.md`'s module table to the card; where it names no reason to choose otherwise,
take the default.

Present the plan in plain words: what they will install, what they will do, and that the client copy is about 13 GB.
Ask for their agreement or changes, then record it on the card.
