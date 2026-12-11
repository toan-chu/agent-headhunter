from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from engine import build_arsenal
from engine.skill_catalog import discover_skills


ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "memory-interview", "jd-intake", "cv-reader", "candidate-match",
    "web-sourcing", "portal-sourcing", "client-research", "blind-profile",
    "outreach", "pipeline", "case-debrief",
}


class ScaffoldTests(unittest.TestCase):
    def test_private_paths_are_excluded_from_git(self):
        def git(*arguments, stdin=None):
            return subprocess.run(
                ["git", *arguments], cwd=ROOT, input=stdin, capture_output=True, check=True,
            ).stdout.decode("utf-8")

        for option in ("--cached", "--others"):
            paths = git("ls-files", "-z", option, "--exclude-standard").split("\0")
            for path in paths:
                with self.subTest(path=path):
                    if path in {"memory/README.md", "run/README.md"}:
                        continue
                    self.assertFalse(path.startswith(("memory/", "run/", "runs/", ".local/", "handoff/archive/chay-thu/")), path)
                    self.assertNotEqual(path, "config/settings.json")

        private = [
            "memory/MEMORY.md", "memory/me/hard-rules.md", "memory/inbox/example.pdf",
            "memory/recipes/example.md", "memory/skills/outreach/status.md",
            "memory/nested/.gitkeep", "memory/nested/README.md",
            ".local/browser-actions.json", ".local/chrome-profile/Preferences",
            "config/settings.json",
            "run/old-run/input/jd.md", "runs/example-run/input/jd.md",
            "runs/_trials/sample/memory/share/trial-pack.zip",
            "handoff/archive/chay-thu/session-one/memory/share/trial-pack.zip",
            "handoff/archive/chay-thu/readme-test.png",
        ]
        stdin = ("\0".join(private) + "\0").encode("utf-8")
        actual = git("check-ignore", "--no-index", "-z", "--stdin", stdin=stdin)
        self.assertEqual(actual.split("\0"), [*private, ""])
        rejected = subprocess.run(
            ["git", "check-ignore", "--no-index", "--", "memory/README.md", "run/README.md",
             "config/settings.example.json"],
            cwd=ROOT, capture_output=True, check=False,
        )
        self.assertEqual(rejected.returncode, 1, rejected.stderr.decode(errors="replace"))

    def test_all_skill_contracts_present(self):
        catalog = {skill["name"]: skill["description"] for skill in discover_skills(ROOT)}
        self.assertTrue(SKILLS <= catalog.keys())
        for name, description in catalog.items():
            with self.subTest(skill=name):
                skill = ROOT / "skills" / name
                body = (skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(description.strip())
                self.assertLessEqual(len(body.splitlines()), 500)
                if name in SKILLS:
                    self.assertIn(f"python -B -m engine.run_skill {name}", body)
                    self.assertTrue((skill / "scripts/run.py").is_file())
                    self.assertTrue((skill / "tests").is_dir())
                self.assertFalse((skill / "manifest.json").exists())

    def test_discovery_rejects_invalid_skill_metadata(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            skill = root / "skills" / "first-skill" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            for invalid in (
                "---\nname: wrong-name\ndescription: Collect references.\n---\n",
                "---\nname: first-skill\ndescription: \n---\n",
                "---\nname: first-skill\ndescription: Collect references.\n",
            ):
                with self.subTest(invalid=invalid):
                    skill.write_text(invalid, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        discover_skills(root)

    def test_arsenals_match_the_docstrings(self):
        engines = build_arsenal.engine_directories(ROOT)
        self.assertTrue({ROOT / "skills" / name / "scripts" for name in SKILLS} <= set(engines))
        for directory in engines:
            with self.subTest(directory=directory):
                catalog = directory / "ARSENAL.md"
                self.assertEqual(catalog.read_bytes(), build_arsenal.render_index(directory).encode("utf-8"))

    def test_arsenal_reads_docstrings_without_importing_modules(self):
        with TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "example.py").write_text(
                '"""Example capability."""\nraise RuntimeError("No import allowed")\n',
                encoding="utf-8",
            )
            self.assertIn("`example.py` — Example capability.", build_arsenal.render_index(directory))
            (directory / "example.py").write_text("value = 1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_arsenal.render_index(directory)


if __name__ == "__main__":
    unittest.main()
