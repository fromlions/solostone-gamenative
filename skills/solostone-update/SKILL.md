---
name: solostone-update
description: "Walks a person through moving their GameNative SoloStone to a new SoloStone release without losing saves. Use when a new SoloStone release is out, when SoloStone on the PC was updated, or when the device refuses to start after an update."
---

# Update SoloStone

`docs/update.md` holds the steps. Ask for their setup card first; without one, ask which modules they use.

- **Before anything:** look the new release up in `releases.json`. Not listed: tell them it may not work yet and let
  them choose to wait. The PC update cannot be undone without a save backup.
- **Saves:** confirm the backup before the PC update, and say why: a new release can upgrade saves so that the old
  one cannot open them. The backup goes into a new folder, never into SoloStone's own `saves`.
- **Build before copying:** `build` must succeed before the new client goes to the device. If the patch does not fit,
  stop; the device keeps its release as long as its client is not replaced.
- Then the client again (`client-copy`) and the plugin again (`plugin-install`), in that order.

Done when SoloStone reaches its menu offline on the new release. Update the card's release and status.
