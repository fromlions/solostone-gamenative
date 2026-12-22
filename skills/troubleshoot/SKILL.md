---
name: troubleshoot
description: "Finds the cause of a SoloStone on GameNative problem from what the person sees, the tool's output and the logs, and gives one fix at a time. Use when any step of a SoloStone setup, update or daily play fails."
---

# Troubleshoot

`docs/troubleshooting.md` holds the known causes. Match against it before reasoning further.

1. Get the exact message: pasted text or a screenshot, not a summary.
2. When the game is involved, get the end of `client/BepInEx/LogOutput.log` (path in `docs/troubleshooting.md`).
   Claude Code with USB debugging: `adb shell tail -n 80 <path>`, using the adb that `doctor` names. In a chat: they
   open it with the device's file manager, or copy it to the PC, and paste the last lines.
3. Name one cause with the evidence for it, and one fix. Wait for the result before the next.

What clears the bar: a cause the evidence shows, not a list of possibilities. When nothing in the table or the log
explains it, say so plainly.

After two fixes that did not work, help them open an issue on this repository with the setup card, the exact
message, the log lines, and what they tried. A build failure goes there with the errors `build` printed.
