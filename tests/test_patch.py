"""The patch applier, and the patch against every SoloStone release in releases.json."""
import json
import re
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
import urllib.request

from tests import REPO
import gamenative as g


def diff(path: str, old_start: int, lines: list) -> bytes:
    old = sum(1 for l in lines if l[0] != "+")
    new = sum(1 for l in lines if l[0] != "-")
    head = "diff --git a/{0} b/{0}\n--- a/{0}\n+++ b/{0}\n@@ -{1},{2} +{1},{3} @@\n".format(path, old_start, old, new)
    return (head + "\n".join(lines) + "\n").encode()


class Applier(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        (self.root / "a.cs").write_bytes(b"one\ntwo\nthree\nfour\n")

    def test_applies_at_stated_line(self):
        g.apply_patch(diff("a.cs", 2, [" two", "-three", "+THREE", " four"]), self.root)
        self.assertEqual((self.root / "a.cs").read_bytes(), b"one\ntwo\nTHREE\nfour\n")

    def test_finds_moved_context_like_git(self):
        (self.root / "a.cs").write_bytes(b"new\nlines\none\ntwo\nthree\nfour\n")
        g.apply_patch(diff("a.cs", 2, [" two", "-three", "+THREE", " four"]), self.root)
        self.assertEqual((self.root / "a.cs").read_bytes(), b"new\nlines\none\ntwo\nTHREE\nfour\n")

    def test_anchors_like_git(self):
        # Without trailing context a hunk must end the file; at line 1 it must start it.
        with self.assertRaises(g.PatchError):
            g.apply_patch(diff("a.cs", 2, [" two", "-three", "+THREE"]), self.root)
        g.apply_patch(diff("a.cs", 3, [" three", "-four", "+FOUR"]), self.root)
        self.assertEqual((self.root / "a.cs").read_bytes(), b"one\ntwo\nthree\nFOUR\n")

    def test_changed_context_changes_nothing(self):
        (self.root / "b.cs").write_bytes(b"x\n")
        patch = diff("b.cs", 1, ["-x", "+y"]) + diff("a.cs", 2, [" TWO", "-three", "+3"])
        with self.assertRaises(g.PatchError):
            g.apply_patch(patch, self.root)
        self.assertEqual((self.root / "b.cs").read_bytes(), b"x\n")

    def test_missing_file(self):
        with self.assertRaises(g.PatchError):
            g.apply_patch(diff("gone.cs", 1, ["-x", "+y"]), self.root)

    def test_refuses_what_it_cannot_apply_exactly(self):
        for patch in (b"diff --git a/n b/n\nnew file mode 100644\n",
                      diff("a.cs", 1, ["-one", "+1"]).replace(b"+1\n", b"+1\n\\ No newline at end of file\n"),
                      diff("a.cs", 1, ["-one", "+1"]).replace(b"-1,1", b"-1,2"),
                      b""):
            with self.assertRaises(g.PatchError):
                g.parse_patch(patch)


PATCHED = sorted(path for path, _ in g.parse_patch(g.PATCH.read_bytes()))


def upstream_file(version: str, path: str) -> bytes:
    checkout = os.environ.get("SOLOSTONE_CHECKOUT")
    if checkout:
        return subprocess.run(["git", "-C", checkout, "show", "v" + version + ":" + path],
                              capture_output=True, check=True).stdout
    url = "https://raw.githubusercontent.com/" + g.UPSTREAM + "/v" + version + "/" + path
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "solostone-gamenative"})) as r:
        return r.read()


def upstream_reachable() -> bool:
    if os.environ.get("SOLOSTONE_CHECKOUT"):
        return True
    try:
        urllib.request.urlopen("https://raw.githubusercontent.com/" + g.UPSTREAM + "/main/global.json", timeout=10)
        return True
    except OSError:
        return False


@unittest.skipUnless(upstream_reachable(), "needs the network, or SOLOSTONE_CHECKOUT")
class Releases(unittest.TestCase):
    """Each release in releases.json: the patch fits, matches git apply, and the SDK pin is right."""

    def test_every_release(self):
        for version, entry in g.releases().items():
            with self.subTest(version=version):
                root = pathlib.Path(tempfile.mkdtemp())
                self.addCleanup(shutil.rmtree, root)
                for side in ("ours", "git"):
                    for path in PATCHED:
                        target = root / side / path
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(upstream_file(version, path))
                g.apply_patch(g.PATCH.read_bytes(), root / "ours")
                if shutil.which("git"):
                    # Windows runners convert to CRLF on apply unless told not to; the device files stay LF.
                    subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(g.PATCH)], cwd=root / "git",
                                   check=True)
                    for path in PATCHED:
                        self.assertEqual((root / "ours" / path).read_bytes(), (root / "git" / path).read_bytes(), path)
                sdk = json.loads(upstream_file(version, "global.json"))["sdk"]["version"]
                self.assertEqual(entry["sdk"], sdk, "releases.json's sdk for " + version)
                project = upstream_file(version, "plugin/OfflineProbe.csproj").decode("utf-8")
                for kind, names in (("GameReferences", g.GAME_REFERENCES), ("BepInExReferences", g.BEPINEX_REFERENCES)):
                    used = set(re.findall(r"\$\(" + kind + r"\)/([^<]+)\.dll", project))
                    self.assertEqual(used, set(names), kind + " in " + version + "'s plugin project")


if __name__ == "__main__":
    unittest.main()
