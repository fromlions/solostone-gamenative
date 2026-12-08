#!/system/bin/sh
# Starts SoloStone with Wi-Fi off and restores Wi-Fi once the game has exited. Runs as the shell user (Shizuku).
LOG=/storage/emulated/0/SoloStone/SoloStone/reports/start.log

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
am start -a android.intent.action.VIEW -d 'gamenative://run?appid=1950762139&gamesource=CUSTOM_GAME' >/dev/null
echo "$(date +%T) started, Wi-Fi off (was on: ${was_on:-0})" >> "$LOG"
if [ -n "$was_on" ]; then setsid sh "$0" watch </dev/null >/dev/null 2>&1 & fi
exit 0
