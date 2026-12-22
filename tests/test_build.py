"""The device files, the source download's extraction, and the build pipeline with a stand-in dotnet."""
import argparse
import contextlib
import io
import hashlib
import json
import os
import re
import pathlib
import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

from tests import REPO
import gamenative as g

FIXTURE = REPO / "tests" / "fixtures" / "install.json"
OLD_PLUGIN = "A1" * 32


class DeviceFiles(unittest.TestCase):
    def setUp(self):
        self.raw = FIXTURE.read_bytes()
        self.plugin = b"patched plugin"
        self.new = hashlib.sha256(self.plugin).hexdigest().upper()
        self.files = g.device_files(self.raw, self.plugin)

    def test_paths_and_plugin_hash_change_and_nothing_else(self):
        out = self.files["install.json"]
        record = json.loads(out.decode("utf-8-sig"))
        self.assertEqual(record["root"], g.GAME_ROOT)
        self.assertEqual(record["clientPath"], g.GAME_ROOT + "\\client")
        self.assertEqual(record["payload"]["pluginSha256"], self.new)
        self.assertEqual(record["payload"]["files"][g.PLUGIN], self.new)
        self.assertNotIn(OLD_PLUGIN.encode(), out)
        self.assertEqual(out[:1], self.raw[:1], "keeps the file's first bytes: SoloStone refuses a byte order mark")
        original = json.loads(self.raw.decode("utf-8-sig"))
        for key in ("root", "clientPath"):
            original[key] = record[key]
        original["payload"]["pluginSha256"] = self.new
        original["payload"]["files"][g.PLUGIN] = self.new
        self.assertEqual(record, original)
        self.assertIn(b"BepInEx\\/plugins\\/SoloStone.Plugin.dll", out, "keeps the launcher's escaped slashes")

    def test_non_ascii_user_name(self):
        # SoloStone's serializer writes such characters as raw UTF-8.
        raw = self.raw.replace(b"korst", "Jos\u00e9 \u5c0f\u6797".encode("utf-8"))
        record = json.loads(g.device_files(raw, self.plugin)["install.json"].decode("utf-8"))
        self.assertEqual(record["root"], g.GAME_ROOT)
        self.assertEqual(record["clientPath"], g.GAME_ROOT + "\\client")

    def test_launch_grant(self):
        self.assertEqual(self.files["reports/launch-grant.txt"],
                         ("schema=1\nrunId=" + g.RUN_ID + "\nverdict=allow\nclientVersion=37.2.0\n").encode())
        self.assertEqual(self.files["client/" + g.PLUGIN], self.plugin)

    def test_refuses_an_unexpected_shape(self):
        with self.assertRaises(g.Failure):
            g.device_files(self.raw.replace(b'"pluginSha256":"', b'"pluginSha256" : "'), self.plugin)


class Assess(unittest.TestCase):
    def test_reference_device_is_likely(self):
        self.assertEqual(g.assess("arm64-v8a", "SM8550", "Adreno (TM) 740", 16, 200), ("likely", []))

    def test_verdicts(self):
        for device, verdict in ((("armeabi-v7a", "SM8550", "Adreno (TM) 740", 16), "no"),
                                (("arm64-v8a", "SM8550", "Adreno (TM) 740", 4), "no"),
                                (("arm64-v8a", "SM8550", "Adreno (TM) 740", 6), "possible"),
                                (("arm64-v8a", "SM8350", "Adreno (TM) 660", 12), "possible"),
                                (("arm64-v8a", "MT6989", "Mali-G720-Immortalis MC12", 12), "possible"),
                                (("arm64-v8a", "SM8650", "Adreno (TM) 750", 12), "likely"),
                                (("arm64-v8a", "QCS8550", "Adreno (TM) 740", 16), "likely")):
            with self.subTest(device=device):
                self.assertEqual(g.assess(*device)[0], verdict)


    def test_free_space_matters_only_before_the_client_is_there(self):
        self.assertTrue(g.assess("arm64-v8a", "SM8550", "Adreno (TM) 740", 16, 4)[1])
        self.assertEqual(g.assess("arm64-v8a", "SM8550", "Adreno (TM) 740", 16, 4, has_client=True), ("likely", []))

    def test_reading_the_device(self):
        self.assertEqual(g.gpu_name("GLES: Qualcomm, Adreno (TM) 740, OpenGL ES 3.2 V@0676.32\n", "adreno"),
                         "Adreno (TM) 740")
        self.assertEqual(g.gpu_name("GLES: ARM, Mali-G720-Immortalis MC12, OpenGL ES 3.2 v1.r44p1\n", "mali"),
                         "Mali-G720-Immortalis MC12")
        self.assertEqual(g.gpu_name("", "adreno"), "adreno")
        self.assertEqual(g.ram_size("MemTotal:       15729048 kB\nMemFree: 1 kB\n"), 16)
        self.assertEqual(g.ram_size("MemTotal:        7650000 kB\n"), 8)
        self.assertEqual(g.ram_size("MemTotal:       15621188 kB\n"), 16)  # AYN Thor Max
        self.assertEqual(g.ram_size(""), 0)


class Extract(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)

    def zipped(self, names):
        path = self.root / "a.zip"
        with zipfile.ZipFile(path, "w") as z:
            for name in names:
                z.writestr(name, "x")
        return path

    def test_drops_top_folder_and_skipped_folders(self):
        g.extract(self.zipped(["SoloStone-0.8.0/plugin/a.cs", "SoloStone-0.8.0/tests/t.cs"]), self.root / "out",
                  g.SKIPPED_SOURCE)
        self.assertTrue((self.root / "out" / "plugin" / "a.cs").is_file())
        self.assertFalse((self.root / "out" / "tests").exists())

    def test_refuses_paths_outside_the_target(self):
        with self.assertRaises(g.Failure):
            g.extract(self.zipped(["top/../../escaped.txt"]), self.root / "out")


STAND_IN_DOTNET = """import os, sys
if sys.argv[1:] == ["--list-sdks"]:
    print("10.0.402 [/stand-in]")
    sys.exit(0)
args = sys.argv[1:]
source = os.path.dirname(os.path.dirname(args[1]))
assert os.path.isfile("global.json"), "dotnet must run in the source folder, where global.json pins the SDK"
for flag in ("-p:EngineSource=true", "-p:Installer=true", "-p:Deterministic=true"):
    assert flag in args, flag
assert args[args.index("-c") + 1] == "Debug"
refs = sorted(os.listdir(os.path.join(source, "references", "game")))
patched = "the network canary alone decides" in open(os.path.join(source, "plugin", "InstallerRuntime.cs")).read()
out = os.path.join(args[args.index("--artifacts-path") + 1], "bin", "OfflineProbe", "debug")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "SoloStone.Plugin.dll"), "w").write("built with %d references, patched=%s" % (len(refs), patched))
"""


class Pipeline(unittest.TestCase):
    """`build` from a fake SoloStone install, with a source zip holding only the patched files."""

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        home, self.solostone = self.root / "build", self.root / "SoloStone"
        shutil.copy(FIXTURE, self.root / "install.json")
        self.solostone.mkdir()
        record = FIXTURE.read_bytes()
        for key, path in (("root", self.solostone), ("clientPath", self.solostone / "client")):
            old = re.search(rb'"' + key.encode() + rb'":"([^"]*)"', record).group(1)
            new = json.dumps(str(path), ensure_ascii=False)[1:-1].replace("/", "\\/").encode("utf-8")
            record = record.replace(b'"' + key.encode() + b'":"' + old + b'"', b'"' + key.encode() + b'":"' + new + b'"')
        (self.solostone / "install.json").write_bytes(record)
        for folder, names in (("Hearthstone_Data/Managed", g.GAME_REFERENCES), ("BepInEx/core", g.BEPINEX_REFERENCES)):
            (self.solostone / "client" / folder).mkdir(parents=True)
            for name in names:
                (self.solostone / "client" / folder / (name + ".dll")).write_bytes(b"reference")
        (home / "downloads").mkdir(parents=True)
        with zipfile.ZipFile(home / "downloads" / "SoloStone-0.8.0.zip", "w") as z:
            z.writestr("SoloStone-0.8.0/global.json", '{"sdk":{"version":"10.0.402"}}')
            for path in sorted(p for p, _ in g.parse_patch(g.PATCH.read_bytes())):
                z.writestr("SoloStone-0.8.0/" + path, self.original(path))
        dotnet = self.root / "dotnet"
        dotnet.write_text(STAND_IN_DOTNET)
        patcher = mock.patch.dict(os.environ, {"SOLOSTONE_BUILD_HOME": str(home), "DOTNET": str(dotnet)})
        patcher.start()
        self.addCleanup(patcher.stop)
        # The stand-in is a Python script; run it with this Python, on Windows too.
        run = g.subprocess.run
        stand_in = mock.patch.object(g.subprocess, "run", lambda command, *a, **k: run(
            [sys.executable] + list(command) if command[0] == str(dotnet) else command, *a, **k))
        stand_in.start()
        self.addCleanup(stand_in.stop)
        quiet = contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)
        output = mock.patch.object(g, "OUTPUT", self.root / "output")
        output.start()
        self.addCleanup(output.stop)

    @staticmethod
    def original(path):
        """The file as the patch expects it before patching: its context and removed lines, at the right lines."""
        lines = []
        for name, hunks in g.parse_patch(g.PATCH.read_bytes()):
            if name == path:
                for start, body in hunks:
                    lines += [b"filler"] * (start - 1 - len(lines))
                    lines += [content for kind, content in body if kind != b"+"]
        return b"\n".join(lines) + b"\n"

    def args(self, **extra):
        return argparse.Namespace(solostone_home=str(self.solostone), device_root=g.DEVICE_ROOT, **extra)

    def test_builds_the_device_files(self):
        target, plugin_hash, release = g.build(self.args())
        self.assertEqual(release, "0.8.0")
        self.assertEqual(sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()),
                         sorted(["install.json", "reports/launch-grant.txt", "client/" + g.PLUGIN]))
        plugin = (target / "client" / g.PLUGIN).read_bytes()
        self.assertEqual(plugin, b"built with %d references, patched=True" % len(g.GAME_REFERENCES))
        self.assertEqual(json.loads((target / "install.json").read_text("utf-8-sig"))["payload"]["pluginSha256"],
                         plugin_hash)

    def test_missing_sdk_is_explained_not_installed(self):
        with mock.patch.object(g, "dotnet_candidates", lambda home: []):
            with self.assertRaisesRegex(g.Failure, "dotnet.microsoft.com/download/dotnet/10.0"):
                g.build(self.args())

    def test_missing_reference_is_explained(self):
        (self.solostone / "client" / "BepInEx" / "core" / "BepInEx.dll").unlink()
        with self.assertRaisesRegex(g.Failure, "start SoloStone once"):
            g.build(self.args())


class Arguments(unittest.TestCase):
    def test_options_after_the_command_and_doctor_by_default(self):
        with mock.patch.object(g, "cmd_install") as install, mock.patch.object(g, "cmd_doctor") as doctor:
            g.main(["install", "--serial", "korst-1"])
            g.main([])
        self.assertEqual(install.call_args[0][0].serial, "korst-1")
        doctor.assert_called_once()


if __name__ == "__main__":
    unittest.main()
