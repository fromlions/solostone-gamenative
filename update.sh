#!/bin/sh
# Rebuilds the patched plugin for the SoloStone release installed on this PC and installs it on the Thor.
# Run from Git Bash after updating SoloStone on Windows and once Syncthing has delivered the client to the Thor.
set -e
HERE=$(cd "$(dirname "$0")" && pwd -W)
WIN="${SOLOSTONE_HOME:-$LOCALAPPDATA/SoloStone}"
DOTNET="${DOTNET:-$LOCALAPPDATA/solostone-build/dotnet/dotnet.exe}"
ADB="${ADB:-$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe}"
THOR=/storage/emulated/0/SoloStone/SoloStone
# Must match -hs-native-ui-run in the GameNative launch arguments.
RUN_ID=5f0c2a4e-7b1d-4c3e-9a26-1d8e4b7c9f01
# Last SoloStone release confirmed to run on a Thor with this patch. Raise it only after testing a release there.
TESTED=0.7.0
WORK="$HERE/work"
export MSYS_NO_PATHCONV=1 DOTNET_CLI_TELEMETRY_OPTOUT=1

VERSION=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1],encoding='utf-8-sig'))['releaseVersion'])" "$WIN/install.json")
echo "SoloStone $VERSION"
untested() {
  [ "$VERSION" = "$TESTED" ] || echo "WARNING: SoloStone $VERSION has not been tested on the Thor (last tested: $TESTED). It may not work; back up your saves before playing." >&2
}
untested

[ -d "$WORK/SoloStone/.git" ] || git clone -q https://github.com/KeyStarr/SoloStone.git "$WORK/SoloStone"
cd "$WORK/SoloStone"
git fetch -q --tags
git checkout -q -f "v$VERSION"
git clean -qfd -e references
git apply "$HERE/patches/gamenative.patch" || { echo "Patch does not apply to v$VERSION (last tested: $TESTED). Nothing was changed on the Thor."; exit 1; }

mkdir -p references/game references/bepinex
for f in references/game/*.dll; do [ -e "$f" ] && rm "$f"; done
for f in Assembly-CSharp Blizzard.T5.Core Blizzard.T5.JobQueue Blizzard.T5.MiniJSON Blizzard.T5.ServiceLocator \
  UnityEngine.CoreModule UnityEngine.IMGUIModule UnityEngine.InputLegacyModule UnityEngine.PhysicsModule \
  UnityEngine.ScreenCaptureModule UnityEngine blizzard.bgsclient blizzard.bgssdk; do
  cp "$WIN/client/Hearthstone_Data/Managed/$f.dll" references/game/
done
cp "$WIN/client/BepInEx/core/0Harmony.dll" "$WIN/client/BepInEx/core/BepInEx.dll" references/bepinex/

"$DOTNET" build plugin/OfflineProbe.csproj -c Debug -p:EngineSource=true -p:Installer=true -p:NuGetAudit=false \
  --no-incremental --artifacts-path "$WORK/out" -p:DebugType=none -p:DebugSymbols=false -p:Deterministic=true \
  "-p:PathMap=$(pwd -W | tr / '\\')=/_/" > "$WORK/build.log" 2>&1 \
  || { grep -E " error " "$WORK/build.log" | head; exit 1; }
DLL="$WORK/out/bin/OfflineProbe/debug/SoloStone.Plugin.dll"
HASH=$(python3 "$HERE/tools/thor_install.py" "$WIN/install.json" "$DLL" "$WORK/thor" "$RUN_ID")

"$ADB" get-state >/dev/null 2>&1 || { echo "Thor not connected over adb"; exit 1; }
"$ADB" push "$DLL" "$THOR/client/BepInEx/plugins/SoloStone.Plugin.dll" >/dev/null
"$ADB" push "$WORK/thor/install.json" "$THOR/install.json" >/dev/null
"$ADB" push "$WORK/thor/reports/launch-grant.txt" "$THOR/reports/launch-grant.txt" >/dev/null

ON=$("$ADB" shell "sha256sum $THOR/client/BepInEx/plugins/SoloStone.Plugin.dll" | cut -c1-64 | tr a-f A-F)
[ "$ON" = "$HASH" ] || { echo "Plugin hash on the Thor does not match: $ON"; exit 1; }
echo "Installed SoloStone $VERSION on the Thor (plugin $HASH)"
untested
