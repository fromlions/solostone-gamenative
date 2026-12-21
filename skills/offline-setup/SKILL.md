---
name: offline-setup
description: "Sets up how the device keeps GameNative offline while SoloStone runs, with NetGuard or by hand, following the plan. Use in the offline phase of a SoloStone setup, or when SoloStone quits because the device was online."
---

# Go offline

The module's page holds the steps: `docs/modules/netguard.md` or `docs/modules/offline-by-hand.md`.

- **NetGuard:** check GameNative's first launch is done before blocking it. Accepting the VPN request is safe: say why
  (it filters on the device). If they have a VPN app, NetGuard cannot run beside it: switch to by hand and update the
  card.
- **Keeping it running:** battery optimization off for NetGuard, and the lock in recent apps where their device has
  one. A device page in `docs/devices/` says how for that device; otherwise ask them to look for a padlock or
  "Lock" on the app's card.
- **By hand:** airplane mode, or Wi-Fi off on a device without mobile data. Check that Wi-Fi did not stay on.

Done when the module is set up. `play-check` confirms it works.
