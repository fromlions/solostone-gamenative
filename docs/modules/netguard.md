# Module: NetGuard

[NetGuard](https://github.com/M66B/NetGuard), a firewall that needs no root, blocks GameNative alone, so the rest of
the device stays online while you play.

1. Finish everything in GameNative that needs the internet first: signing in, downloads, the [first launch](../gamenative.md#first-launch).
2. Install NetGuard. Recommended: [Obtainium](https://github.com/ImranR98/Obtainium) with the source
   `https://github.com/M66B/NetGuard`, which also keeps it up to date. The
   [Play Store](https://play.google.com/store/apps/details?id=eu.faircode.netguard) version works too.
3. Find GameNative in its list and tap the Wi-Fi icon so that it is crossed out. Do the same for the mobile data
   icon. Leave other apps as they are.
4. Turn on the switch at the top left and accept the VPN request. NetGuard filters on the device; it does not use a
   VPN server.
5. Let it turn off battery optimization for itself, so that Android does not stop it.
6. If your device lets you lock apps in the recent apps screen, lock NetGuard: on many devices, swiping it away or
   Clear all stops it, and the block with it. How to lock differs per device ([device notes](../devices/README.md)).

<img src="../../assets/netguard.png" width="700" alt="NetGuard with GameNative blocked">

- The block covers every game in GameNative. Tap the Wi-Fi icon again when GameNative needs the internet, and block
  it again before playing SoloStone.
- Android allows one VPN app at a time, so NetGuard cannot run together with Tailscale, Surfshark and the like. With
  one of those, go offline [by hand](offline-by-hand.md) instead.
