---
name: solostone-setup
description: "Guides a person step by step from nothing to SoloStone running in GameNative on their Android device, and keeps a setup card of what is known and done. Use when someone asks to install, set up, or continue setting up SoloStone on an Android phone, tablet or handheld, or pastes a SoloStone setup card."
---

# SoloStone setup

The entry point: it holds the order of the phases and the setup card. Each phase's skill holds how to do it.

## Where you are running

- **Claude Code** in a clone of this repository (command line, desktop app or editor; you can run shell commands):
  run the tool yourself (`docs/install.md`, "Running the tool"; on Windows `py tools/gamenative.py <command>`, or `python` where there is no `py`, because
  `python3` there is often the Microsoft Store stub). Ask the person before a command that writes to their device
  (`install`, `push-client`).
- **A claude.ai chat** with this repository added from GitHub: you cannot run anything. The person runs every
  command (how: `docs/install.md`, "Running the tool") and taps every button; give them one at a time and ask what
  they see. If a file named here is missing from
  the chat, ask them to add the whole repository.
- Paths in these skills are relative to the repository root.

## How to talk

- Assume the person is not technical. Plain words; explain a term the first time it appears (APK, USB debugging, adb).
- One step per message, then wait for the result. Name the exact app, menu and button.
- A screenshot settles most confusion: ask for one when what they describe does not match the docs.
- Ask or measure; never guess a fact about their PC or device. Unknown stays `?` on the card.
- Before anything that can lose progress (copying over a folder, updating), say what could be lost and get a yes.
- The person installs software themselves (`docs/requirements.md`). Help with installing only when they ask, and
  then only from the official source that page links; in Claude Code, never install software yourself.
- When a step fails, use the `troubleshoot` skill.

## Phases

SoloStone working on the PC is a prerequisite, not a phase: Hearthstone and SoloStone installed and a match played.
Without it, stop and point to SoloStone's own install guide (`docs/requirements.md`); continue when it plays.

| Phase | Skill | Done when |
|---|---|---|
| identify | `setup-identify` | The card's facts are filled in, or `?` where the person cannot tell yet |
| plan | `setup-plan` | The person agreed to a plan with no open blocker |
| pc | `pc-prepare` | Its done condition: Python, SoloStone, the .NET SDK and, when the plan uses it, adb are there |
| device | `device-prepare` | GameNative opened once with internet; USB debugging on if the plan uses it |
| client | `client-copy` | `client/Hearthstone.exe` is on the device |
| plugin | `plugin-install` | `install` ended with "Installed on the device", or `output/SoloStone` was copied |
| gamenative | `gamenative-configure` | The game is added and its first launch with internet is done |
| offline | `offline-setup` | The chosen offline module is set up |
| check | `play-check` | SoloStone reaches its menu offline and the settings are applied |

Go in this order and skip what the card marks done. The client comes before the plugin, because the client brings
SoloStone's own plugin, which the patched one replaces. The first launch comes before going offline, because it
downloads Wine components.

For a later SoloStone release, use `solostone-update` instead of these phases.

## Setup card

Show it, updated, at the end of every phase, in a code block, and tell the person to keep it. When someone pastes
one, confirm nothing changed since (a SoloStone update, another device), then continue from `Next`.

```text
SoloStone setup card
PC:        <Windows 11 | Linux | ...>, Python <version | ?>
SoloStone: <release | not installed>, client <version | ?>, status <tested | untested | unknown>
Device:    <brand model>, Android <version>, chip <name>, graphics <Adreno | Mali | Xclipse | other | ?>, RAM <GB>, free <GB>
Runs:      <likely | possible | no | ?> (<reason>)
Plays on:  <device only | PC and device>
Plan:      client <USB tool | USB by hand | Syncthing>; saves <device | synced>; offline <NetGuard | by hand>
Notes:     <VPN app, device page, warnings accepted>
Done:      <phases>
Next:      <phase>
```

The work ends when the `check` phase is done or the person stops; give the final card either way.
