---
name: gamenative-configure
description: "Adds SoloStone to GameNative as a custom game with the right folder, executable, launch arguments, environment and graphics, and runs its first launch with internet. Use in the gamenative phase of a SoloStone setup."
---

# Configure GameNative

The values are in `docs/gamenative.md` ("Add the game"); `settings` prints them too.

- GameNative's screens change between versions. If what they see does not match, ask for a screenshot and map the
  values onto what is there.
- The launch arguments are long and must be exact. Let them copy rather than type: open this chat, or
  `docs/gamenative.md` on GitHub, on the device, and long-press to copy.
- The icon is optional.

Then the first launch, **with internet**. The game closing by itself during startup is expected: that is the
offline check (`docs/gamenative.md`, "First launch").

Done when the game is added and its first launch has run with internet. If it never got as far as starting
(`client/BepInEx/LogOutput.log` not written at the time of the launch: check its date), use `troubleshoot` before
going on.
