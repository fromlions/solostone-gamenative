#!/system/bin/sh
# Starts SoloStone with Wi-Fi off and restores Wi-Fi once the game has exited. Runs as the shell user (Shizuku).
LOG=/storage/emulated/0/SoloStone/SoloStone/reports/start.log
# GameNative writes the game's ID to this file in the custom game's folder.
APP_ID=$(grep -o '[0-9][0-9]*' /storage/emulated/0/SoloStone/.gamenative | head -n 1)
[ -n "$APP_ID" ] || { echo "No GameNative ID in /storage/emulated/0/SoloStone/.gamenative; add the game in GameNative first"; exit 1; }

running() { pgrep -f 'Hearthstone[.]exe' >/dev/null; }

if [ "$1" = watch ]; then
  # Up to three minutes for the game to appear, then until it is gone.
  i=0; while ! running && [ $i -lt 36 ]; do sleep 5; i=$((i+1)); done
  while running; do sleep 5; done
  cmd wifi set-wifi-enabled enabled
  echo "$(date +%T) game exited, Wi-Fi on" >> "$LOG"
  exit 0
fi

cmd wifi status | grep -q 'Wifi is enabled' && was_on=1
cmd wifi set-wifi-enabled disabled
am start -a android.intent.action.VIEW -d "gamenative://run?appid=$APP_ID&gamesource=CUSTOM_GAME" >/dev/null
echo "$(date +%T) started, Wi-Fi off (was on: ${was_on:-0})" >> "$LOG"
if [ -n "$was_on" ]; then setsid sh "$0" watch </dev/null >/dev/null 2>&1 & fi
exit 0
