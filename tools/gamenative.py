#!/usr/bin/env python3
"""Builds SoloStone's patched plugin for GameNative on a PC and installs it on an Android device.

    python tools/gamenative.py doctor        what this PC and the connected device have, and what is missing
    python tools/gamenative.py build         build the device files into output/SoloStone
    python tools/gamenative.py install       build, then copy the device files over USB (adb)
    python tools/gamenative.py push-client   copy the game client to the device over USB (adb)
    python tools/gamenative.py settings      print what to enter in GameNative
    python tools/gamenative.py check-patch   check that the patch fits a SoloStone release (maintainers)

Needs Python 3.9 or newer, the .NET SDK that SoloStone pins, and, to reach the device over USB, Android
platform-tools: docs/requirements.md. It installs none of them. It downloads SoloStone's source code from GitHub.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

REPO = pathlib.Path(__file__).resolve().parent.parent
PATCH = REPO / "patches" / "gamenative.patch"
RELEASES = REPO / "releases.json"
OUTPUT = REPO / "output"
UPSTREAM = "KeyStarr/SoloStone"

# Must match -hs-native-ui-run in the GameNative launch arguments; the launch grant carries it.
RUN_ID = "5f0c2a4e-7b1d-4c3e-9a26-1d8e4b7c9f01"
# The copy's root as the game sees it: GameNative maps the device folder that holds it to A:.
GAME_ROOT = "A:\\SoloStone"
DEVICE_ROOT = "/storage/emulated/0/SoloStone/SoloStone"
PLUGIN = "BepInEx/plugins/SoloStone.Plugin.dll"
GAME_REFERENCES = (
    "Assembly-CSharp", "Blizzard.T5.Core", "Blizzard.T5.JobQueue", "Blizzard.T5.MiniJSON", "Blizzard.T5.ServiceLocator",
    "UnityEngine.CoreModule", "UnityEngine.IMGUIModule", "UnityEngine.InputLegacyModule", "UnityEngine.PhysicsModule",
    "UnityEngine.ScreenCaptureModule", "UnityEngine", "blizzard.bgsclient", "blizzard.bgssdk",
)
BEPINEX_REFERENCES = ("0Harmony", "BepInEx")
# Upstream folders the plugin build never reads; skipping them keeps the download's paths short on Windows.
SKIPPED_SOURCE = ("tests/", "sim/", "github-pages/", ".github/")
# The device keeps its own copy of these when the client is copied again: its settings (UI mode, touch), logs and
# cache. The same list as syncthing/client.stignore, without the plugin, which `install` replaces.
DEVICE_OWNED = ("BepInEx/config", "BepInEx/cache", "BepInEx/LogOutput.log", "Logs")

WINDOWS = os.name == "nt"

# Whether a device is likely to run it, measured against the one device it is known to run well on. Below the reference
# everything is an estimate: docs/requirements.md ("Will my device run it?") states the same rules for people.
REFERENCE = "AYN Thor Max: Snapdragon 8 Gen 2 (SM8550), Adreno 740, 16 GB RAM; about 30 FPS at Low quality"
REFERENCE_SOC = 8550   # Snapdragon model number (ro.soc.model SMxxxx or QCSxxxx); newer flagships are higher
GOOD_RAM_GB = 8
MIN_RAM_GB = 6
MIN_FREE_GB = 15


class Failure(Exception):
    """A problem the person can act on; printed without a traceback."""


# ---------------------------------------------------------------------------------------------------------- releases


def releases() -> dict:
    return json.loads(RELEASES.read_text(encoding="utf-8"))["releases"]


def release_status(version: str) -> str:
    entry = releases().get(version)
    if entry is None:
        return ("unknown: this repository does not list it yet. It may not work, even when the patch fits. Back up "
                "your saves first.")
    if entry.get("tested_on"):
        return "tested on " + ", ".join(entry["tested_on"])
    return "the patch applies, but nobody has confirmed it on a device yet. Back up your saves before playing."


def launch_arguments(run_id: str = RUN_ID) -> str:
    return ("-launch -force-d3d11 -uid SoloStone -hs-native-ui-run " + run_id + " -hs-installer-root " + GAME_ROOT
            + " -logFile " + GAME_ROOT + "\\reports\\Unity.log")


# ------------------------------------------------------------------------------------------------------------- patch


class PatchError(Failure):
    pass


def parse_patch(patch: bytes) -> list:
    """Returns [(path, [(old_start, [(kind, line)])])] for a git diff that only modifies files."""
    files, lines, i = [], patch.split(b"\n"), 0
    if lines and lines[-1] == b"":
        lines.pop()
    while i < len(lines):
        line = lines[i]
        if line.startswith(b"diff --git "):
            files.append([None, []])
        elif line.startswith((b"new file", b"deleted file", b"rename ", b"copy ", b"Binary files", b"GIT binary patch",
                              b"\\")):
            raise PatchError("Unsupported patch content: " + line.decode(errors="replace"))
        elif line.startswith(b"+++ "):
            if not files or not line.startswith(b"+++ b/"):
                raise PatchError("Malformed patch header: " + line.decode(errors="replace"))
            files[-1][0] = line[6:].decode()
        elif line.startswith(b"@@ "):
            match = re.match(rb"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            if not match or not files or files[-1][0] is None:
                raise PatchError("Malformed hunk header: " + line.decode(errors="replace"))
            old_left = int(match.group(2) or b"1")
            new_left = int(match.group(4) or b"1")
            body = []
            while old_left or new_left:
                i += 1
                if i >= len(lines):
                    raise PatchError("Patch ends inside a hunk")
                text = lines[i]
                kind, content = (b" ", b"") if text == b"" else (text[:1], text[1:])
                if kind == b"\\":
                    raise PatchError("Unsupported patch content: " + text.decode(errors="replace"))
                if kind not in (b" ", b"-", b"+"):
                    raise PatchError("Malformed hunk line: " + text.decode(errors="replace"))
                body.append((kind, content))
                old_left -= kind in (b" ", b"-")
                new_left -= kind in (b" ", b"+")
                if old_left < 0 or new_left < 0:
                    raise PatchError("Hunk line counts do not match its header")
            files[-1][1].append((int(match.group(1)), body))
        i += 1
    if not files:
        raise PatchError("The patch is empty")
    return [(path, hunks) for path, hunks in files]


def patched(original: bytes, hunks: list, name: str = "file") -> bytes:
    """Applies hunks like `git apply`: exact context, no fuzz, nearest position to the stated line."""
    lines = original.split(b"\n")
    shift, floor = 0, 0
    for old_start, body in hunks:
        old = [content for kind, content in body if kind != b"+"]
        new = [content for kind, content in body if kind != b"-"]
        if not old:
            raise PatchError(name + ": a hunk without context is not supported")
        expected = old_start - 1 + shift
        # Like git: a hunk at line 1 must match the start, one without trailing context the end.
        end = len(lines) - 1 if lines and lines[-1] == b"" else len(lines)
        at_start, at_end = old_start == 1, body[-1][0] != b" "
        found = None
        for distance in range(len(lines) + 1):
            for at in (expected + distance, expected - distance):
                if (floor <= at <= len(lines) - len(old) and lines[at:at + len(old)] == old
                        and (not at_start or at == 0) and (not at_end or at + len(old) == end)):
                    found = at
                    break
            if found is not None:
                break
        if found is None:
            raise PatchError(name + ": the change at line " + str(old_start) + " no longer fits this release")
        lines[found:found + len(old)] = new
        floor = found + len(new)
        shift = floor - (old_start - 1 + len(old))
    return b"\n".join(lines)


def apply_patch(patch: bytes, root: pathlib.Path) -> list:
    """Patches files under root in place, or changes nothing when any hunk does not fit."""
    results = []
    for path, hunks in parse_patch(patch):
        target = root / path
        if not target.is_file():
            raise PatchError(path + ": not in this release")
        results.append((target, patched(target.read_bytes(), hunks, path)))
    for target, content in results:
        target.write_bytes(content)
    return [str(target.relative_to(root)) for target, _ in results]


# ------------------------------------------------------------------------------------------------------ device files


def _escaped(value: str) -> list:
    """How SoloStone's serializer (DataContractJsonSerializer) can write a string: raw UTF-8, escaped slashes. The
    ASCII-escaped form is accepted too, in case a release writes it that way."""
    raw = json.dumps(value, ensure_ascii=False)[1:-1].replace("/", "\\/")
    ascii_form = json.dumps(value)[1:-1].replace("/", "\\/")
    return [form.encode("utf-8") for form in dict.fromkeys((raw, ascii_form))]


def device_files(install_json: bytes, plugin: bytes, run_id: str = RUN_ID) -> dict:
    """The device's install.json and launch grant, derived from the PC's install.json.

    Byte-level edits keep the file's own formatting: only the paths and the plugin hash change."""
    record = json.loads(install_json.decode("utf-8-sig"))
    new_hash = hashlib.sha256(plugin).hexdigest().upper()
    old_hash = record["payload"]["files"][PLUGIN]
    edits = [
        ([b'"root":"' + form + b'"' for form in _escaped(record["root"])],
         b'"root":"' + _escaped(GAME_ROOT)[0] + b'"'),
        ([b'"clientPath":"' + form + b'"' for form in _escaped(record["clientPath"])],
         b'"clientPath":"' + _escaped(GAME_ROOT + "\\client")[0] + b'"'),
        ([b'"pluginSha256":"' + record["payload"]["pluginSha256"].encode() + b'"'],
         b'"pluginSha256":"' + new_hash.encode() + b'"'),
        # The payload entry's key is written with escaped slashes, so its value is matched instead.
        ([b'":"' + old_hash.encode() + b'"'], b'":"' + new_hash.encode() + b'"'),
    ]
    raw = install_json
    for forms, new in edits:
        old = next((form for form in forms if raw.count(form) == 1), None)
        if old is None:
            raise Failure("install.json has an unexpected shape (expected one " + forms[0][:40].decode(errors="replace")
                          + "). Please report this in an issue on this repository, with your SoloStone version.")
        raw = raw.replace(old, new)
    grant = "schema=1\nrunId=" + run_id + "\nverdict=allow\nclientVersion=" + record["clientVersion"] + "\n"
    return {
        "install.json": raw,
        "reports/launch-grant.txt": grant.encode(),
        "client/" + PLUGIN: plugin,
    }


# ---------------------------------------------------------------------------------------------------------- devices


def assess(abi: str, soc: str, gpu: str, ram_gb: int, free_gb: int | None = None, has_client: bool = False) -> tuple:
    """('likely' | 'possible' | 'no', reasons): whether a device is likely to run SoloStone in GameNative."""
    reasons, verdict = [], "likely"

    def worse(to, reason):
        nonlocal verdict
        reasons.append(reason)
        if ("likely", "possible", "no").index(to) > ("likely", "possible", "no").index(verdict):
            verdict = to

    if abi and not abi.startswith("arm64"):
        worse("no", "not 64-bit Android (" + abi + "): GameNative needs arm64")
    if ram_gb and ram_gb < MIN_RAM_GB:
        worse("no", str(ram_gb) + " GB RAM is too little (estimate: at least " + str(MIN_RAM_GB) + " GB)")
    elif ram_gb and ram_gb < GOOD_RAM_GB:
        worse("possible", str(ram_gb) + " GB RAM is tight (estimate: " + str(GOOD_RAM_GB) + " GB or more is comfortable)")
    elif not ram_gb:
        worse("possible", "RAM unknown")
    if "adreno" not in (gpu or "").lower():
        worse("possible", "graphics " + (gpu or "unknown") + ": only Adreno, with the Turnip driver, is tested")
    # Phones report SMxxxx; handhelds often use Qualcomm's IoT version of the same chip, QCSxxxx.
    match = re.match(r"(?:SM|QCS)(\d{4})", soc or "")
    if not match:
        worse("possible", "chip " + (soc or "unknown") + " is not compared with the tested one")
    elif int(match.group(1)) < REFERENCE_SOC:
        worse("possible", "chip " + soc + " is older or slower than the tested Snapdragon 8 Gen 2: expect lower FPS "
              "and slower opponent turns")
    if free_gb is not None and free_gb < MIN_FREE_GB and not has_client:
        reasons.append("only " + str(free_gb) + " GB free: make room for about " + str(MIN_FREE_GB) + " GB first")
    return verdict, reasons


def gpu_name(surfaceflinger: str, fallback: str) -> str:
    """The GPU from `dumpsys SurfaceFlinger`'s line 'GLES: <vendor>, <GPU>, <OpenGL version>'."""
    gles = re.search(r"GLES: *([^\n]*)", surfaceflinger)
    return gles.group(1).split(",")[1].strip() if gles and gles.group(1).count(",") >= 2 else fallback


def ram_size(meminfo: str) -> int:
    """RAM in GB as on the box: the kernel reports a little less than the installed size."""
    memory = re.search(r"MemTotal:\s*(\d+)", meminfo)
    if not memory:
        return 0
    gb = -(-int(memory.group(1)) // (1 << 20))
    return next((size for size in (2, 3, 4, 6, 8, 12, 16, 18, 24) if size >= gb), gb)


# ------------------------------------------------------------------------------------------------------------ places


def build_home() -> pathlib.Path:
    if os.environ.get("SOLOSTONE_BUILD_HOME"):
        return pathlib.Path(os.environ["SOLOSTONE_BUILD_HOME"])
    if WINDOWS:
        return pathlib.Path(os.environ["LOCALAPPDATA"]) / "solostone-build"
    data = os.environ.get("XDG_DATA_HOME") or str(pathlib.Path.home() / ".local" / "share")
    return pathlib.Path(data) / "solostone-build"


def solostone_candidates() -> list:
    """Where SoloStone's own launcher installs it: Windows, and the Linux launcher's Wine prefix."""
    found = []
    if os.environ.get("SOLOSTONE_HOME"):
        found.append(pathlib.Path(os.environ["SOLOSTONE_HOME"]))
    if WINDOWS and os.environ.get("LOCALAPPDATA"):
        found.append(pathlib.Path(os.environ["LOCALAPPDATA"]) / "SoloStone")
    if not WINDOWS:
        data = os.environ.get("XDG_DATA_HOME") or str(pathlib.Path.home() / ".local" / "share")
        users = pathlib.Path(data) / "SoloStone" / "prefix" / "drive_c" / "users"
        if users.is_dir():
            found.extend(sorted(users.glob("*/AppData/Local/SoloStone")))
    return found


def find_solostone(given: str | None) -> pathlib.Path:
    candidates = [pathlib.Path(given)] if given else solostone_candidates()
    for candidate in candidates:
        if (candidate / "install.json").is_file():
            return candidate
    where = ", ".join(str(c) for c in candidates) or "nowhere to look on this system"
    raise Failure("SoloStone is not installed here (looked in " + where + "). Install SoloStone with its own launcher "
                  "and start it once, or pass --solostone-home <folder that holds install.json>.")


def installed_version(home: pathlib.Path) -> dict:
    record = json.loads((home / "install.json").read_text(encoding="utf-8-sig"))
    return {"release": record["releaseVersion"], "client": record.get("clientVersion", "?")}


def client_folder(home: pathlib.Path) -> pathlib.Path:
    """The client SoloStone set up, which need not be in its own folder: install.json records where it is."""
    recorded = json.loads((home / "install.json").read_text(encoding="utf-8-sig")).get("clientPath") or ""
    if WINDOWS and recorded:
        return pathlib.Path(recorded)
    # The Linux launcher records the path as the game sees it, on the Wine prefix's C: drive.
    drive_c = next((p for p in home.parents if p.name == "drive_c"), None)
    if drive_c and recorded[:3].upper() == "C:\\":
        return drive_c.joinpath(*recorded[3:].split("\\"))
    return home / "client"


# --------------------------------------------------------------------------------------------------------- downloads


def download(url: str, target: pathlib.Path) -> pathlib.Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "solostone-gamenative"})
    print("Downloading " + url)
    with urllib.request.urlopen(request) as response, open(partial, "wb") as out:
        total, done, shown = int(response.headers.get("Content-Length") or 0), 0, -1
        while True:
            chunk = response.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)
            done += len(chunk)
            step = done * 10 // total if total else done >> 26
            if step != shown:
                shown = step
                print("  " + (str(step * 10) + "%" if total else str(done >> 20) + " MB"), flush=True)
    if total and done != total:
        raise Failure("The download of " + url + " stopped early. Run it again.")
    partial.replace(target)
    return target


def _long(path: pathlib.Path) -> str:
    # Windows refuses paths over 260 characters unless they are written in their extended form.
    text = str(path.resolve())
    return "\\\\?\\" + text if WINDOWS and not text.startswith("\\\\?\\") else text


def extract(archive: pathlib.Path, target: pathlib.Path, skip: tuple = (), strip_top: bool = True) -> None:
    """Extracts a zip, dropping its top folder, refusing paths that leave the target."""
    if target.exists():
        shutil.rmtree(_long(target))
    target.mkdir(parents=True)
    root = target.resolve()
    with zipfile.ZipFile(archive) as zipped:
        for member in zipped.infolist():
            name = member.filename.split("/", 1)[1] if strip_top and "/" in member.filename else member.filename
            if not name or name.startswith(skip):
                continue
            destination = (root / name).resolve()
            if root not in destination.parents and destination != root:
                raise Failure("Unsafe path in " + archive.name + ": " + member.filename)
            if member.is_dir():
                os.makedirs(_long(destination), exist_ok=True)
                continue
            os.makedirs(_long(destination.parent), exist_ok=True)
            with zipped.open(member) as source, open(_long(destination), "wb") as out:
                shutil.copyfileobj(source, out)
            mode = member.external_attr >> 16
            if mode & 0o111 and not WINDOWS:
                os.chmod(destination, 0o755)


def fetch_source(version: str, home: pathlib.Path) -> pathlib.Path:
    """A fresh, unpatched copy of SoloStone's source at the release tag."""
    archive = home / "downloads" / ("SoloStone-" + version + ".zip")
    if not archive.is_file():
        download("https://codeload.github.com/" + UPSTREAM + "/zip/refs/tags/v" + version, archive)
    source = home / "src" / version
    try:
        extract(archive, source, SKIPPED_SOURCE)
    except zipfile.BadZipFile:
        archive.unlink()
        raise Failure("The downloaded SoloStone source was damaged and has been removed. Run it again.") from None
    return source


# ------------------------------------------------------------------------------------------------------------- .NET


def sdk_version(source: pathlib.Path) -> str:
    return json.loads((source / "global.json").read_text(encoding="utf-8"))["sdk"]["version"]


def _has_sdk(dotnet: str, version: str) -> bool:
    try:
        listed = subprocess.run([dotnet, "--list-sdks"], capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return any(line.split(" ", 1)[0] == version for line in listed.splitlines())


def dotnet_candidates(home: pathlib.Path) -> list:
    exe = "dotnet.exe" if WINDOWS else "dotnet"
    found = [os.environ.get("DOTNET"), shutil.which("dotnet"), str(home / "dotnet" / exe)]
    if WINDOWS:
        found.append(os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "dotnet", exe))
    else:
        found += [str(pathlib.Path.home() / ".dotnet" / exe), "/usr/share/dotnet/" + exe, "/usr/lib/dotnet/" + exe]
    return [c for c in found if c and os.path.isfile(c)]


def find_dotnet(version: str, home: pathlib.Path) -> str | None:
    return next((c for c in dotnet_candidates(home) if _has_sdk(c, version)), None)


def require_dotnet(version: str, home: pathlib.Path) -> str:
    found = find_dotnet(version, home)
    if not found:
        raise Failure("The .NET SDK " + version + " is not installed. SoloStone builds only with exactly this version; "
                      "other .NET versions can stay. Install it from https://dotnet.microsoft.com/download/dotnet/"
                      + ".".join(version.split(".")[:2]) + " (SDK " + version + ", the installer for your system), "
                      "then run this again. See docs/requirements.md.")
    return found


# -------------------------------------------------------------------------------------------------------------- adb


def adb_candidates(home: pathlib.Path) -> list:
    exe = "adb.exe" if WINDOWS else "adb"
    # Extract All puts the ZIP in a folder of its own name, so one folder deeper counts too.
    found = [os.environ.get("ADB"), str(REPO / "platform-tools" / exe)]
    found += [str(p) for p in sorted(REPO.glob("*/platform-tools/" + exe))]
    found.append(str(home / "platform-tools" / exe))
    if WINDOWS and os.environ.get("LOCALAPPDATA"):
        found.append(str(pathlib.Path(os.environ["LOCALAPPDATA"]) / "Android" / "Sdk" / "platform-tools" / exe))
    found += [str(pathlib.Path.home() / "Android" / "Sdk" / "platform-tools" / exe), shutil.which("adb")]
    return [c for c in found if c and os.path.isfile(c)]


def find_adb(home: pathlib.Path) -> str | None:
    found = adb_candidates(home)
    return found[0] if found else None


def require_adb(home: pathlib.Path) -> str:
    found = find_adb(home)
    if not found:
        raise Failure("adb is not installed. Download SDK Platform-Tools from "
                      "https://developer.android.com/tools/releases/platform-tools and extract it into this "
                      "repository's folder, so that it holds a platform-tools folder. See docs/requirements.md.")
    return found


def adb_devices(adb: str) -> list:
    try:
        out = subprocess.run([adb, "devices", "-l"], capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=60).stdout
    except subprocess.SubprocessError:
        raise Failure("adb did not answer. Unplug the device, plug it in again, and run this again.") from None
    devices = []
    for line in out.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2:
            devices.append({"serial": parts[0], "state": parts[1],
                            "model": next((p[6:] for p in parts if p.startswith("model:")), "")})
    return devices


def pick_device(adb: str, serial: str | None) -> str:
    devices = adb_devices(adb)
    if serial:
        devices = [d for d in devices if d["serial"] == serial]
    if not devices:
        raise Failure("No device found over USB. Connect it with a data cable, turn on USB debugging in Android's "
                      "developer options, and allow this PC when the device asks.")
    if len(devices) > 1:
        raise Failure("More than one device is connected: " + ", ".join(d["serial"] for d in devices)
                      + ". Pass --serial <one of them>.")
    if devices[0]["state"] == "unauthorized":
        raise Failure("The device has not allowed this PC yet. Unlock it and tap Allow on the USB debugging question.")
    if devices[0]["state"] != "device":
        raise Failure("The device is " + devices[0]["state"] + ". Reconnect the cable and try again.")
    return devices[0]["serial"]


def adb(adb_path: str, serial: str, *args: str, check: bool = True) -> str:
    done = subprocess.run([adb_path, "-s", serial, *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    if check and done.returncode != 0:
        raise Failure("adb " + " ".join(args[:2]) + " failed: " + (done.stderr or done.stdout).strip())
    return done.stdout


# ------------------------------------------------------------------------------------------------------------ build


def build(args) -> tuple:
    home = build_home()
    solostone = find_solostone(args.solostone_home)
    version = installed_version(solostone)
    print("SoloStone " + version["release"] + " (Hearthstone client " + version["client"] + ") at " + str(solostone))
    print("Release status: " + release_status(version["release"]))

    source = fetch_source(version["release"], home)
    try:
        apply_patch(PATCH.read_bytes(), source)
    except PatchError as error:
        raise Failure("The patch does not fit SoloStone " + version["release"] + " (" + str(error) + "). This "
                      "release needs an update of this repository. Nothing was changed on the device.") from None
    print("Patch applied.")

    client = client_folder(solostone)
    for folder, names, origin in (("game", GAME_REFERENCES, client / "Hearthstone_Data" / "Managed"),
                                  ("bepinex", BEPINEX_REFERENCES, client / "BepInEx" / "core")):
        target = source / "references" / folder
        target.mkdir(parents=True, exist_ok=True)
        for name in names:
            dll = origin / (name + ".dll")
            if not dll.is_file():
                raise Failure("Missing " + str(dll) + ". The client is incomplete or not where install.json says: "
                              "start SoloStone once on this PC, then run doctor.")
            shutil.copy2(dll, target)

    sdk = sdk_version(source)
    dotnet = require_dotnet(sdk, home)
    artifacts = home / "out"
    log = home / "build.log"
    env = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")
    print("Building the plugin (a few minutes the first time)...")
    with open(log, "w", encoding="utf-8") as out:
        used = subprocess.run([dotnet, "--version"], capture_output=True, text=True, env=env, cwd=str(source))
        out.write(".NET SDK " + used.stdout.strip() + " (" + dotnet + ")\n")
        out.flush()  # the build writes to the same file, after this line
        done = subprocess.run([
            dotnet, "build", str(source / "plugin" / "OfflineProbe.csproj"), "-c", "Debug", "-p:EngineSource=true",
            "-p:Installer=true", "-p:NuGetAudit=false", "--no-incremental", "--artifacts-path", str(artifacts),
            "-p:DebugType=none", "-p:DebugSymbols=false", "-p:Deterministic=true",
            "-p:PathMap=" + str(source) + "=/_/",
        ], stdout=out, stderr=subprocess.STDOUT, env=env, cwd=str(source))  # global.json pins the SDK from the cwd
    if done.returncode != 0:
        errors = [line for line in log.read_text(encoding="utf-8", errors="replace").splitlines() if " error " in line]
        raise Failure("The build failed. First errors:\n  " + "\n  ".join(errors[:10] or ["(see " + str(log) + ")"]))
    plugin = (artifacts / "bin" / "OfflineProbe" / "debug" / "SoloStone.Plugin.dll").read_bytes()

    files = device_files((solostone / "install.json").read_bytes(), plugin)
    target = OUTPUT / "SoloStone"
    if target.exists():
        shutil.rmtree(target)
    for relative, content in files.items():
        path = target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    plugin_hash = hashlib.sha256(plugin).hexdigest().upper()
    print("Built the device files for SoloStone " + version["release"] + " in " + str(target) + " (plugin "
          + plugin_hash + ").")
    return target, plugin_hash, version["release"]


def connect(args) -> tuple:
    tool = require_adb(build_home())
    return tool, pick_device(tool, args.serial)


def push_files(target: pathlib.Path, plugin_hash: str, tool: str, serial: str, args) -> None:
    for path in sorted(p for p in target.rglob("*") if p.is_file()):
        relative = path.relative_to(target).as_posix()
        adb(tool, serial, "push", str(path), args.device_root + "/" + relative)
    on_device = adb(tool, serial, "shell", "sha256sum " + args.device_root + "/client/" + PLUGIN, check=False)
    if on_device[:64].upper() != plugin_hash:
        raise Failure("The plugin on the device does not match what was built: " + (on_device.strip() or "missing"))
    print("Installed on the device in " + args.device_root + ".")


# --------------------------------------------------------------------------------------------------------- commands


def cmd_build(args) -> None:
    target, _, release = build(args)
    print("\nCopy what is in " + str(target) + " into the device's " + args.device_root + " folder, replacing the "
          "files that are there. Or run `install` to do it over USB.")
    warn_untested(release)


def cmd_install(args) -> None:
    tool, serial = connect(args)
    # The client brings SoloStone's own plugin, so it has to be there before the patched one.
    if not adb(tool, serial, "shell", "ls " + args.device_root + "/client/Hearthstone.exe", check=False).strip():
        raise Failure("The client is not on the device yet (" + args.device_root + "/client). Copy it first: "
                      "push-client, or your module in docs/install.md.")
    target, plugin_hash, release = build(args)
    push_files(target, plugin_hash, tool, serial, args)
    warn_untested(release)


def cmd_push_client(args) -> None:
    solostone = find_solostone(args.solostone_home)
    client = client_folder(solostone)
    # adb puts the folder on the device under its own name, so check before copying 13 GB.
    if client.name != "client" or not (client / "Hearthstone.exe").is_file():
        raise Failure("The PC's client is in " + str(client) + ", which push-client cannot copy: it needs a folder "
                      "named client with Hearthstone.exe in it. Copy it by hand instead (docs/modules/usb.md).")
    tool, serial = connect(args)
    remote = args.device_root + "/client"
    had_client = bool(adb(tool, serial, "shell", "ls " + remote + "/Hearthstone.exe", check=False).strip())
    with tempfile.TemporaryDirectory() as kept:
        for owned in DEVICE_OWNED:
            local = os.path.join(kept, owned)
            os.makedirs(os.path.dirname(local), exist_ok=True)
            if adb(tool, serial, "shell", "ls -d " + remote + "/" + owned, check=False).strip():
                adb(tool, serial, "pull", remote + "/" + owned, local)
        adb(tool, serial, "shell", "mkdir -p " + args.device_root + "/saves " + args.device_root + "/reports")
        print("Copying the client (about 13 GB the first time; later only what changed)...")
        try:
            # adb shows its own progress here.
            if subprocess.run([tool, "-s", serial, "push", "--sync", str(client), args.device_root]).returncode != 0:
                raise Failure("Copying the client stopped. Check the cable and run push-client again: it continues "
                              "where it stopped.")
        finally:
            # The device's own settings, logs and cache go back; the PC's copies of them go away.
            for owned in DEVICE_OWNED:
                local = os.path.join(kept, owned)
                adb(tool, serial, "shell", "rm -rf " + remote + "/" + owned, check=False)
                if os.path.exists(local):
                    adb(tool, serial, "push", local, remote + "/" + owned.rsplit("/", 1)[0] if "/" in owned else remote)
        # adb never deletes: a plugin the new release dropped would still load.
        plugins = client / "BepInEx" / "plugins"
        listed = adb(tool, serial, "shell", "cd " + remote + "/BepInEx/plugins && find . -type f", check=False)
        for name in listed.splitlines():
            name = name.strip()[2:]
            if name and name != "SoloStone.Plugin.dll" and not (plugins / name).is_file():
                adb(tool, serial, "shell", "rm -f '" + remote + "/BepInEx/plugins/" + name + "'")
    print("Client copied. Run `install` next: until then the device has SoloStone's own plugin, which refuses to "
          "start in GameNative." if not had_client else "Client copied. Run `install` next.")


def cmd_settings(args) -> None:
    print("Folder:       " + args.device_root.rsplit("/", 1)[0] + "  (GameNative maps it to A:)")
    print("Executable:   " + GAME_ROOT + "\\client\\Hearthstone.exe")
    print("Arguments:    " + launch_arguments())
    print("Environment:  WINEDLLOVERRIDES=winhttp=n,b")


def cmd_doctor(args) -> None:
    rows = []

    def row(ok, label, text):
        rows.append(("[ok]" if ok is True else "[!!]" if ok is False else "[--]") + " " + label + ": " + text)

    row(sys.version_info >= (3, 9), "Python", platform.python_version())
    if WINDOWS:
        row(True, "PC", platform.system() + " " + platform.release())
    elif sys.platform.startswith("linux"):
        row(None, "PC", platform.system() + " " + platform.release() + " (untested; Windows is the tested PC)")
    else:
        row(False, "PC", platform.system() + " (not supported: SoloStone for macOS has no Windows client to build from)")
    home = build_home()
    release = None
    try:
        solostone = find_solostone(args.solostone_home)
        version = installed_version(solostone)
        release = version["release"]
        row(True, "SoloStone", release + ", client " + version["client"] + ", in " + str(solostone))
        client = client_folder(solostone)
        row((client / "Hearthstone.exe").is_file(), "Client", str(client))
        row(bool(releases().get(release, {}).get("tested_on")) or None, "Release status", release_status(release))
    except Failure as error:
        row(False, "SoloStone", str(error))
    sdk = releases().get(release or "", {}).get("sdk")
    if not sdk:
        row(None, ".NET SDK", "unknown until SoloStone is found in a listed release; `build` names the version it needs")
    else:
        found = find_dotnet(sdk, home)
        row(True if found else False, ".NET SDK " + sdk, found or "not found; install it (docs/requirements.md)")
    tool = find_adb(home)
    row(True if tool else None, "adb", tool or "not found; needed only to reach the device over USB (docs/requirements.md)")
    if tool:
        devices = adb_devices(tool)
        if not devices:
            row(None, "Device", "none connected over USB (connect it with USB debugging on to check it too)")
        for device in devices:
            if device["state"] != "device":
                row(False, "Device " + device["serial"], device["state"] + " (unlock it and allow USB debugging)")
                continue
            props = {key: adb(tool, device["serial"], "shell", "getprop " + key, check=False).strip() for key in
                     ("ro.product.manufacturer", "ro.product.model", "ro.build.version.release", "ro.product.cpu.abi",
                      "ro.soc.model", "ro.hardware.egl")}
            gpu = gpu_name(adb(tool, device["serial"], "shell", "dumpsys SurfaceFlinger", check=False),
                           props["ro.hardware.egl"])
            ram_gb = ram_size(adb(tool, device["serial"], "shell", "cat /proc/meminfo", check=False))
            free = adb(tool, device["serial"], "shell", "df -k /storage/emulated/0", check=False).splitlines()
            free_gb = int(free[-1].split()[3]) // (1 << 20) if len(free) > 1 and len(free[-1].split()) > 3 else None
            row(True, "Device", " ".join(filter(None, (props["ro.product.manufacturer"], props["ro.product.model"])))
                + ", Android " + props["ro.build.version.release"] + ", " + props["ro.product.cpu.abi"]
                + ", chip " + (props["ro.soc.model"] or "?") + ", graphics " + (gpu or "?")
                + ", RAM " + (str(ram_gb) + " GB" if ram_gb else "?")
                + ", free " + (str(free_gb) + " GB" if free_gb is not None else "?"))
            has_client = bool(adb(tool, device["serial"], "shell", "ls " + args.device_root + "/client/Hearthstone.exe",
                                  check=False).strip())
            verdict, reasons = assess(props["ro.product.cpu.abi"], props["ro.soc.model"], gpu, ram_gb, free_gb,
                                      has_client)
            row({"likely": True, "possible": None, "no": False}[verdict], "Likely to run",
                verdict + (": " + "; ".join(reasons) if reasons else " (as fast as or faster than the tested device)"))
            packages = adb(tool, device["serial"], "shell", "pm list packages", check=False).lower()
            for label, needle in (("GameNative", "gamenative"), ("NetGuard", "netguard"), ("Syncthing", "syncthing")):
                row(True if needle in packages else None, label, "installed" if needle in packages else "not installed")
            on_device = adb(tool, device["serial"], "shell", "cat " + args.device_root + "/install.json", check=False)
            match = re.search(r'"releaseVersion":"([^"]+)"', on_device)
            row(True if match else None, "On the device", "SoloStone " + match.group(1) if match
                else "no SoloStone in " + args.device_root)
            expected = re.search(r'"pluginSha256"\s*:\s*"([0-9A-Fa-f]{64})"', on_device)
            if expected:
                found = adb(tool, device["serial"], "shell", "sha256sum " + args.device_root + "/client/" + PLUGIN,
                            check=False)
                same = found[:64].upper() == expected.group(1).upper()
                row(same, "Plugin", "matches install.json" if same
                    else "not the one install.json expects: run `install`")
    print("\n".join(rows))


def warn_untested(release: str) -> None:
    if not releases().get(release, {}).get("tested_on"):
        print("\nWARNING: SoloStone " + release + " " + release_status(release), file=sys.stderr)


def latest_release() -> str:
    request = urllib.request.Request("https://api.github.com/repos/" + UPSTREAM + "/releases/latest",
                                     headers={"User-Agent": "solostone-gamenative"})
    with urllib.request.urlopen(request) as response:
        return json.load(response)["tag_name"].lstrip("v")


def cmd_check_patch(args) -> None:
    version = args.version or latest_release()
    source = fetch_source(version, build_home())
    try:
        changed = apply_patch(PATCH.read_bytes(), source)
    except PatchError as error:
        raise Failure("The patch does not fit SoloStone " + version + ": " + str(error)) from None
    print("The patch fits SoloStone " + version + " (" + ", ".join(changed) + "); .NET SDK " + sdk_version(source)
          + ". Release status: " + release_status(version))


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or (argv[0].startswith("-") and argv[0] not in ("-h", "--help")):
        argv.insert(0, "doctor")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--solostone-home", help="the PC's SoloStone folder, which holds install.json (found by default)")
    common.add_argument("--device-root", default=DEVICE_ROOT, help="the copy's folder on the device (default: %(default)s)")
    common.add_argument("--serial", help="which device, when more than one is connected")
    parser = argparse.ArgumentParser(prog="gamenative.py", description=__doc__.split("\n\n")[0],
                                     epilog="The source and the build go to " + str(build_home()) + " (SOLOSTONE_BUILD_HOME).")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function, text in (
            ("doctor", cmd_doctor, "show what this PC and the connected device have, and what is missing (the default)"),
            ("build", cmd_build, "build the device files into output/SoloStone"),
            ("install", cmd_install, "build, then copy the device files over USB"),
            ("push-client", cmd_push_client, "copy the game client to the device over USB, keeping its settings"),
            ("settings", cmd_settings, "print what to enter in GameNative"),
            ("check-patch", cmd_check_patch, "check that the patch fits a SoloStone release (maintainers)")):
        sub = commands.add_parser(name, parents=[common], help=text)
        sub.set_defaults(run=function)
        if name == "check-patch":
            sub.add_argument("version", nargs="?", help="a release such as 0.8.0 (default: the latest)")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    try:
        if not args.device_root.rstrip("/").endswith("/SoloStone"):
            raise Failure("--device-root must end in /SoloStone: GameNative sees that folder as " + GAME_ROOT + ".")
        args.device_root = args.device_root.rstrip("/")
        args.run(args)
    except Failure as error:
        print("\n" + str(error), file=sys.stderr)
        return 1
    except urllib.error.HTTPError as error:
        print("\nDownloading failed: " + error.url + " answered " + str(error.code) + ".", file=sys.stderr)
        return 1
    except (urllib.error.URLError, OSError) as error:
        print("\nSomething could not be reached or written: " + str(error) + ". Check the internet connection and "
              "free disk space, and run it again.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
