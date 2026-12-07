import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from shared.engine import build_arsenal


ROOT = Path(__file__).resolve().parents[2]
SKILLS = {
    "memory-interview", "jd-intake", "cv-reader", "candidate-match",
    "web-sourcing", "portal-sourcing", "client-research", "blind-profile",
    "outreach", "pipeline", "case-debrief",
}
CONTRACT_FIELDS = ("TÔI ĂN GÌ", "TÔI NHẢ GÌ", "TÔI CẦN AI", "TÔI DỪNG KHI")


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
                    if path in {"memory/README.md", "memory/.gitkeep"}:
                        continue
                    self.assertFalse(path.startswith(("memory/", ".local/", "handoff/archive/chay-thu/")), path)
                    self.assertNotEqual(path, "config/settings.json")

        private = [
            "memory/MEMORY.md", "memory/me/hard-rules.md", "memory/inbox/example.pdf",
            "memory/recipes/example.md", "memory/skills/outreach/status.md",
            "memory/nested/.gitkeep", "memory/nested/README.md",
            ".local/browser-actions.json", ".local/chrome-profile/Preferences",
            "config/settings.json",
            "handoff/archive/chay-thu/session-one/memory/share/trial-pack.zip",
            "handoff/archive/chay-thu/readme-test.png",
        ]
        stdin = ("\0".join(private) + "\0").encode("utf-8")
        actual = git("check-ignore", "--no-index", "-z", "--stdin", stdin=stdin)
        self.assertEqual(actual.split("\0"), [*private, ""])
        rejected = subprocess.run(
            ["git", "check-ignore", "--no-index", "--", "memory/README.md", "memory/.gitkeep",
             "config/settings.example.json"],
            cwd=ROOT, capture_output=True, check=False,
        )
        self.assertEqual(rejected.returncode, 1, rejected.stderr.decode(errors="replace"))

    def test_all_skill_contracts_present(self):
        paths = list((ROOT / "skills").glob("*/manifest.json"))
        self.assertEqual({path.parent.name for path in paths}, SKILLS)
        for path in paths:
            with self.subTest(skill=path.parent.name):
                contract = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(contract["name"], path.parent.name)
                self.assertEqual(contract["status"], "learning")
                for key in CONTRACT_FIELDS:
                    self.assertIsInstance(contract[key], str)
                    self.assertTrue(contract[key].strip())
                self.assertTrue((path.parent / "skill.md").is_file())
                self.assertTrue((path.parent / "tests").is_dir())

    def test_arsenals_match_the_docstrings(self):
        engines = build_arsenal.engine_directories(ROOT)
        self.assertEqual(len(engines), len(SKILLS) + 1)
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

