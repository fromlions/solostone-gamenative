# Open checks

What has not been verified yet. The branch was merged with these still open. Tick items here as they pass; when a
check fails, fix it and say what changed. Delete this file, and its section in AGENTS.md, once everything that is not
under "Later" has passed.

Test setup: a Windows PC with SoloStone 0.8.1 working, and the maintainer's AYN Thor Max (with Syncthing and
NetGuard). For Claude helping with this: run the tool yourself in Claude Code (on Windows `py tools/gamenative.py`, or `python`),
ask before `install` and `push-client`, and record what the person sees.

## Windows PC

- [ ] Download the branch as a ZIP once, as a newcomer would. Double-click `gamenative.cmd`: is there a security
      warning or Smart App Control block (then `docs/install.md` and `pc-prepare` need a line)? Does it run `doctor`
      and wait for a key?
- [ ] Extract All of the repo ZIP gives `solostone-gamenative-main\solostone-gamenative-main`: is `gamenative.cmd`
      easy to find? Is Platform-Tools in the outer folder missed by `doctor`? (Then the docs need a line.)
- [ ] `doctor`: SoloStone 0.8.1, the Client line (from `install.json`'s `clientPath`), .NET SDK 10.0.402, adb. Can
      the output be selected and copied from the console window (otherwise skills should ask for a screenshot)?
- [ ] `doctor` with the Thor connected: device line (model, Android, chip, graphics, RAM, free space),
      GameNative/NetGuard/Syncthing, SoloStone version on the device. Also unplugged, and before the USB debugging
      prompt is allowed.
- [x] The Thor's "Likely to run" line says **likely**: chip `SM8550` or `QCS8550`, graphics `Adreno (TM) 740`, RAM 16
      GB. If the chip is empty or another form, or the RAM shows 15, fix `assess`/`ram_size` and
      `docs/devices/ayn-thor.md`.
- [ ] The very first `doctor` after a reboot, while adb's server is not running yet: does it answer within seconds,
      or hit "adb did not answer"?
- [ ] `gamenative install` from a `cmd` window: source ZIP downloads, patch applied, build succeeds, "Installed on
      the device" (also proves `sha256sum` exists on the Thor).
- [ ] `%LOCALAPPDATA%\solostone-build\build.log` names SDK 10.0.402, also with a newer SDK installed.
- [x] `gamenative build` twice in a row (0.7.0): no "access denied" when it clears the old source. If it fails, add
      `--disable-build-servers` to the dotnet command.
- [x] `gamenative build` alone (0.7.0): `output\SoloStone` holds `install.json` (no byte order mark),
      `reports\launch-grant.txt` and `client\BepInEx\plugins\SoloStone.Plugin.dll`.
- [ ] Optional: the plugin hash matches what main's `update.sh` built for 0.8.0.
- [ ] Platform-Tools extracted with Extract All into the repo folder is found, also nested as
      `platform-tools-latest-windows\platform-tools`.
- [ ] A missing tool gives a clear message: rename the adb folder for a moment and run `gamenative install`.
- [ ] SDK 10.0.402 is on https://dotnet.microsoft.com/download/dotnet/10.0, and the x64 choice is clear.
- [ ] What python.org serves for Windows today: the classic installer ("Add python.exe to PATH") or the Python
      install manager? Does `gamenative.cmd`'s `py -3` work with it? Adjust `docs/requirements.md` if needed.

## Thor Max: device checklist ([TESTING.md](TESTING.md#device-checklist)) on SoloStone 0.8.1

- [ ] (quit seen on 0.8.1; an existing save was left untouched; a device without a save not tried) The first launch with internet quits with `NETWORK CANARY CONNECTED`. Does it create a save before quitting?
      (Decides whether "copy PC saves before the first launch" in `docs/modules/usb.md` is strict.)
- [x] Offline (NetGuard), SoloStone reaches the menu with the existing save (upgraded to V29).
- [x] A full match through the lethal blow, without a freeze.
- [x] After the match: a newer profile in `saves`, a new file in `saves/backups`; Syncthing syncs both to the PC.
- [x] Restart: the save loads; UI mode Phone and touch controls kept.
- [ ] (passed on 0.8.1 except the pulled cable) `gamenative push-client` over the existing client: completes, keeps UI mode, touch settings and the Thor's own
      `LogOutput.log`; the settings come back as `client/BepInEx/config`, not `config/config`. A second run takes
      seconds (`--sync` timestamps on Android storage). Pull the cable mid-copy once, rerun: it continues, settings
      kept.

## GameNative 1.4.2 (write what you see into `docs/gamenative.md`)

- [x] The menu path to add a custom game, and where the launch arguments, environment variable, DX wrapper and driver
      are. Is the executable typed, or picked from a list?
- [x] Does a custom game need a Steam sign-in? No (1.4.2): Skip login.
- [ ] (`A:` mapping and DXVK with Turnip confirmed on 1.4.2; "known configs" not checked) Does the folder still map to `A:`? Do GameNative's "known configs" override DXVK or the driver for a custom game?
- [x] Quick Menu names: Touchscreen Mode, Touch Gesture Settings → Hold mouse button, Performance HUD → FPS limiter.
- [ ] Which file access permission GameNative asks for.

## Claude

- [ ] claude.ai: + → Add from GitHub → this repository (whole repository). Is it listed, or does the URL have to be
      pasted? With the starter prompt from `docs/with-claude.md`, does Claude find the skills, start with the identify
      questions, and keep the setup card?
- [ ] Claude Code in a clone (CLI or desktop app): "help me set up SoloStone on my phone" with no file names. Does it
      follow AGENTS.md to `skills/solostone-setup`, run `doctor` itself, and ask before `install` and `push-client`?

## When it passes

- [x] Add "AYN Thor Max" to `tested_on` for 0.8.1 in `releases.json` and the README table.
- [x] Add the Thor's Android version and its reported chip name to `docs/devices/ayn-thor.md`.
- [ ] Put the real GameNative menu paths in `docs/gamenative.md`.
- [ ] Open the pull request. Both workflows green: if `setup-python` cannot install 3.9 on `ubuntu-slim`, switch that
      job to `ubuntu-24.04`. Run the `upstream` workflow once by hand.

## Later (needs other devices)

- Samsung, reported from a read-through and not checked on a device: Auto Blocker may block the APK and USB
  debugging; About phone and Developer options sit elsewhere than the docs say.
- The Python install manager is an app package: does its file virtualisation hide the build folder, as the Store
  version can?
- Mali or Xclipse devices with GameNative's default driver; a phone with 6 GB RAM; the recent-apps lock for NetGuard
  on Samsung and Pixel; Syncthing-Fork's file access on Android 11 and newer.
