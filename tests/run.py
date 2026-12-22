#!/usr/bin/env python3
"""Runs every test: `python tests/run.py`. With --ci a skipped test fails the run, as it does on GitHub.

Tests that read SoloStone's source at its release tags need the network, or SOLOSTONE_CHECKOUT pointing at a clone
of KeyStarr/SoloStone with its tags. Nothing here needs a Hearthstone client, the .NET SDK, adb or a device:
docs/TESTING.md lists what only a device can show.
"""
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent


def main() -> int:
    ci = "--ci" in sys.argv[1:]
    suite = unittest.defaultTestLoader.discover(str(ROOT), top_level_dir=str(ROOT.parent))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    if not result.wasSuccessful():
        return 1
    if ci and result.skipped:
        print("--ci: a skipped test fails the run:", file=sys.stderr)
        for test, reason in result.skipped:
            print("  " + test.id() + ": " + reason, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
