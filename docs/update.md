# Update

When SoloStone has a new release. Build first: if the patch does not fit the new release, you stop there and the
device keeps playing the release it has.

**Already updated the PC?** Don't start SoloStone on the device yet: with Syncthing, the new client has probably
reached it. Back up the device's saves (step 3), then continue at step 6.

1. **Check the release** in the [compatibility table](../README.md#compatibility). A release that is not listed may not
   work yet.
2. **Close the game on the device.** With Syncthing saves, wait until SoloStone - Saves is up to date on both sides.
3. **Back up your saves.** A new release can upgrade a save to a format the older release cannot open. SoloStone's
   launcher backs up the PC's saves before it updates. When your saves live only on the device, copy the device's
   `saves` folder to a new folder on the PC, such as `Documents\SoloStone device saves`; never into SoloStone's own
   `saves` folder, which would replace your PC progress.
4. **Syncthing:** pause SoloStone - Client on the device, so the new client does not reach it before you know the
   build works.
5. **Update SoloStone on the PC** with its own launcher.
6. **Update this repository:** `git pull`, or download the ZIP again and choose Extract All with the folder that
   *holds* your `solostone-gamenative-main` folder (such as Documents) as the destination, and Replace the files.
   That updates the folder in place and keeps your `platform-tools` folder.
7. **Build:** `gamenative build`. If it says the patch does not fit, stop here: leave the client on the device as it
   is (with Syncthing, keep the folder paused) and wait for this repository to support the release. With synced
   saves, also pause SoloStone - Saves on the device before playing on the PC: the PC upgrades the save, and the
   device's older release cannot open it.
8. **Copy the client again** with your module: [USB](modules/usb.md), or resume SoloStone - Client in
   [Syncthing](modules/syncthing.md) and wait until it is up to date on the device.
9. **Install the device files:** `gamenative install`, or copy the contents of `output/SoloStone` by hand
   ([USB by hand](modules/usb.md#by-hand)).

Until the last step, the device refuses to start the new client.
