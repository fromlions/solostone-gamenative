---
name: setup-identify
description: "Finds out what PC and Android device a person has and what they want from SoloStone on GameNative, and records it on the setup card. Use at the start of a SoloStone setup, or when the card has gaps."
---

# Identify the setup

Facts and wishes only; `setup-plan` decides what to do with them.

In Claude Code, run `doctor` first (connect the device with USB debugging if it already is) and ask only what it
did not answer. In a chat, ask; the `pc-prepare` and `device-prepare` phases run `doctor` later and correct the card.

Ask one or two at a time, in this order:

1. **PC:** Windows, Linux, Mac, or none?
2. **SoloStone on the PC:** does it play there (Hearthstone and SoloStone installed, a match played)? Which version
   (its launcher shows it)?
3. **Device:** brand and model; Android version and RAM (Settings → About phone); free storage.
4. **Chip and graphics:** ask for the model number (Settings → About phone → Model); many phones do not show the
   chip. The model number is not the chip number: look the chip up from it. Name the chip only when you know that model number's chip for certain (Snapdragon means
   Adreno; Exynos means Mali or Xclipse). Otherwise leave `?` for `doctor`.
5. **Playing:** only on the device, or also on the PC with the same progress?
6. **Network:** a VPN app on the device (Tailscale, a VPN service, a private DNS app)? Mobile data?
7. **USB:** a data cable that fits the PC and the device? Willing to turn on developer options?
8. **Already installed:** GameNative, NetGuard, Syncthing?

What clears the bar: every card line filled in or `?`. Hand over to `setup-plan`.
