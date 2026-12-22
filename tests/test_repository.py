"""Docs, skills, manifests and the tool agree with each other."""
import json
import re
import unittest

from tests import REPO
import gamenative as g

MARKDOWN = sorted(p for p in REPO.rglob("*.md") if not {".git", "output", "work"} & set(p.relative_to(REPO).parts))
SKILLS = sorted((REPO / "skills").glob("*/SKILL.md"))


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None, text
    fields = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields, text[match.end():]


class Docs(unittest.TestCase):
    def test_gamenative_values_match_the_tool(self):
        text = (REPO / "docs" / "gamenative.md").read_text(encoding="utf-8")
        for value in (g.launch_arguments(), g.GAME_ROOT + "\\client\\Hearthstone.exe", g.DEVICE_ROOT.rsplit("/", 1)[0]):
            self.assertIn(value, text)

    def test_device_rules_match_the_tool(self):
        text = (REPO / "docs" / "requirements.md").read_text(encoding="utf-8")
        self.assertIn(g.REFERENCE, text)
        self.assertIn("SM" + str(g.REFERENCE_SOC) + " or higher", text)
        self.assertIn("QCS" + str(g.REFERENCE_SOC) + " or higher", text)
        self.assertIn(str(g.GOOD_RAM_GB) + " GB or more", text)
        self.assertIn("Under " + str(g.MIN_RAM_GB) + " GB", text)
        self.assertIn("About " + str(g.MIN_FREE_GB) + " GB free", text)

    def test_readme_table_matches_releases_json(self):
        text = (REPO / "README.md").read_text(encoding="utf-8")
        rows = {cells[0]: cells[1:] for cells in
                (re.findall(r"\|\s*([^|]*?)\s*(?=\|)", line) for line in text.splitlines()
                 if re.match(r"\|\s*\d+\.\d+\.\d+\s*\|", line))}
        releases = g.releases()
        self.assertEqual(sorted(rows), sorted(releases))
        for version, entry in releases.items():
            tested = ", ".join(entry["tested_on"]) or "not yet"
            self.assertEqual(rows[version], [entry["sdk"], entry["client"], tested], version)

    def test_relative_links_resolve(self):
        for path in MARKDOWN:
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)|src=\"([^\"]+)\"", text):
                target = next(t for t in target if t)
                if re.match(r"[a-z]+:", target):
                    continue
                with self.subTest(file=str(path.relative_to(REPO)), link=target):
                    self.assertTrue((path.parent / target).exists())

    def test_no_file_named_like_claude_md_but_the_root_one(self):
        named = [p for p in MARKDOWN if p.name.lower() == "claude.md" and p.parent != REPO]
        self.assertEqual(named, [])
        self.assertEqual((REPO / "CLAUDE.md").read_text(encoding="utf-8").strip(), "@AGENTS.md")


class Skills(unittest.TestCase):
    def test_frontmatter(self):
        self.assertTrue(SKILLS)
        for path in SKILLS:
            with self.subTest(skill=path.parent.name):
                fields, body = frontmatter(path)
                self.assertIsNotNone(fields, "frontmatter")
                self.assertEqual(fields.get("name"), path.parent.name)
                self.assertLessEqual(len(fields["name"]), 64)
                description = fields.get("description", "")
                self.assertRegex(description, r'^".*"$', "quote the description")
                self.assertLessEqual(len(description) - 2, 1024)
                self.assertNotRegex(description, r'^"(I|We|You) ', "third person")
                self.assertIn("Use ", description, "say when to use it")
                self.assertNotIn("model", fields)
                self.assertLess(len(body.splitlines()), 500)

    def test_named_skills_exist(self):
        names = {path.parent.name for path in SKILLS}
        setup = (REPO / "skills" / "solostone-setup" / "SKILL.md").read_text(encoding="utf-8")
        named = re.findall(r"^\| \w+ \| `([^`]+)` \|", setup, re.M)
        self.assertTrue(named, "the phase table")
        for path in SKILLS + [REPO / "AGENTS.md"]:
            text = path.read_text(encoding="utf-8")
            named += re.findall(r"`([a-z-]+)` skill|[Uu]se `([a-z-]+)`|`([a-z-]+)` instead|^- `([a-z-]+)`:|\| `([a-z-]+)` \|$", text, re.M)
        for name in named:
            name = name if isinstance(name, str) else next(n for n in name if n)
            if name in ("install", "build", "push-client", "doctor", "settings", "check-patch", "--yes"):
                continue
            with self.subTest(name=name):
                self.assertIn(name, names)

    def test_paths_named_in_skills_exist(self):
        for path in SKILLS:
            for named in re.findall(r"`((?:docs|tools|skills|syncthing|patches)/[^`\s]+?)`", path.read_text("utf-8")):
                with self.subTest(skill=path.parent.name, path=named):
                    self.assertTrue((REPO / named).exists())


class Manifests(unittest.TestCase):
    def test_releases_json_shape(self):
        for version, entry in g.releases().items():
            self.assertRegex(version, r"^\d+\.\d+\.\d+$")
            self.assertEqual(sorted(entry), ["client", "sdk", "tested_on"], version)


if __name__ == "__main__":
    unittest.main()
