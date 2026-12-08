"""Derives the Thor's install.json and launch grant from the Windows install.

Usage: thor_install.py <windows install.json> <plugin dll> <out dir> <run id>
"""
import hashlib
import json
import pathlib
import sys

THOR_ROOT = r"A:\SoloStone"
PLUGIN = "BepInEx/plugins/SoloStone.Plugin.dll"


def escaped(value):
    return json.dumps(value)[1:-1].encode()


def main(source, plugin, out, run_id):
    raw = pathlib.Path(source).read_bytes()
    record = json.loads(raw.decode("utf-8-sig"))
    new_hash = hashlib.sha256(pathlib.Path(plugin).read_bytes()).hexdigest().upper()
    old_hash = record["payload"]["files"][PLUGIN]

    # Byte-level edits keep the file's own formatting; only paths and the plugin hash change.
    edits = [
        (b'"root":"' + escaped(record["root"]) + b'"', b'"root":"' + escaped(THOR_ROOT) + b'"'),
        (b'"clientPath":"' + escaped(record["clientPath"]) + b'"',
         b'"clientPath":"' + escaped(THOR_ROOT + "\\client") + b'"'),
        (b'"pluginSha256":"' + record["payload"]["pluginSha256"].encode() + b'"',
         b'"pluginSha256":"' + new_hash.encode() + b'"'),
        # The payload entry's key is written with escaped slashes, so its value is matched instead.
        (b'":"' + old_hash.encode() + b'"', b'":"' + new_hash.encode() + b'"'),
    ]
    for old, new in edits:
        if raw.count(old) != 1:
            sys.exit(f"install.json: expected one {old[:40]!r}")
        raw = raw.replace(old, new)

    out = pathlib.Path(out)
    (out / "reports").mkdir(parents=True, exist_ok=True)
    (out / "install.json").write_bytes(raw)
    grant = f"schema=1\nrunId={run_id}\nverdict=allow\nclientVersion={record['clientVersion']}\n"
    (out / "reports" / "launch-grant.txt").write_bytes(grant.encode())
    print(new_hash)


if __name__ == "__main__":
    main(*sys.argv[1:5])
