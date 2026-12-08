import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from shared.engine.trial import create_trial


REPO = Path(__file__).resolve().parents[2]


class TrialTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        for filename in ("AGENTS.md", "CLAUDE.md", "HARNESS.md", ".gitignore",
                         "config/settings.example.json", "memory/README.md", "run/README.md"):
            path = self.root / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / filename, path)
        shutil.copytree(REPO / "shared/engine", self.root / "shared/engine",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(REPO / "skills", self.root / "skills",
                        ignore=shutil.ignore_patterns("__pycache__"))
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.private = ("memory/me/profile.md", "memory/inbox/current-cv.txt", "run/old/trace.md", ".local/cache/file.txt",
                        "config/settings.json", ".git/inventory.txt", "shared/engine/__pycache__/marker.txt",
                        "skills/jd-intake/memory/lesson.md", "skills/jd-intake/tests/marker.txt")
        for name in self.private:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Synthetic private marker", encoding="utf-8")

    def test_copies_only_the_allowlisted_tree_without_private_files(self):
        trial = create_trial(self.root, "sample")
        self.assertEqual(trial, self.root / "handoff/archive/chay-thu/sample")
        self.assertEqual({p.name for p in trial.iterdir()},
                         {"AGENTS.md", "CLAUDE.md", "HARNESS.md", "config", "memory", "run", "shared", "skills"})
        self.assertEqual({p.name for p in (trial / "run").iterdir()}, {"README.md"})
        self.assertEqual({p.name for p in (trial / "config").iterdir()}, {"settings.example.json"})
        self.assertEqual({p.name for p in (trial / "memory").iterdir()}, {"README.md"})
        self.assertEqual({p.name for p in (trial / "shared").iterdir()}, {"engine"})
        for name in self.private:
            with self.subTest(name=name):
                self.assertFalse((trial / name).exists())
                self.assertEqual((self.root / name).read_text(encoding="utf-8"), "Synthetic private marker")
        self.assertTrue((trial / "skills/jd-intake/engine/run.py").is_file())

    def test_duplicate_preserves_existing_folder_and_rejects_unsafe_names(self):
        trial = create_trial(self.root, "sample")
        existing = trial / "sample-note.md"
        existing.write_text("Keep this", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            create_trial(self.root, "sample")
        self.assertEqual(existing.read_text(encoding="utf-8"), "Keep this")
        for name in ("../outside", "one/two", "nul", "C:\\Windows"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                create_trial(self.root, name)
        self.assertFalse((trial.parent / "outside").exists())

    def test_cli_default_name_and_generated_outputs_stay_ignored(self):
        result = subprocess.run([sys.executable, "-B", "-m", "shared.engine.trial", "new"], cwd=self.root,
                                capture_output=True, check=True)
        trial = Path(result.stdout.decode("utf-8").strip())
        self.assertTrue(trial.is_absolute())
        self.assertEqual(trial.parent, self.root / "handoff/archive/chay-thu")
        self.assertRegex(trial.name, r"^\d{8}-\d{6}(?:-\d+)?$")

        def invoke(skill, payload):
            command = [sys.executable, "-B", "-m", "shared.engine.run_skill", skill]
            response = subprocess.run(command, cwd=trial, capture_output=True, check=True,
                                      input=json.dumps(payload, ensure_ascii=False).encode("utf-8"))
            return json.loads(response.stdout)

        invoke("memory-interview", {"action": "confirm", "category": "fee", "scope": "all",
                                    "reply": "đúng", "rule": "Luật thử giả"})
        pack = {"manifest": {"format_version": 1, "name": "trial-pack", "date": "2026-12-07",
                             "language": "vi", "niche": "logistics", "content_types": ["lesson"]},
                "notes": {"lesson.md": "Bài học giả"}, "remove": []}
        preview = invoke("case-debrief", {"action": "preview", **pack})
        result = invoke("case-debrief", {"action": "share", "approved": True,
                                        "preview_id": preview["preview_id"], **pack})
        artifacts = [trial / "memory/me/hard-rules.md", trial / result["zip"], trial / ".local/workspace-lock.sqlite3"]
        self.assertTrue(all(path.is_file() and path.resolve().is_relative_to(trial) for path in artifacts))
        with ZipFile(artifacts[1]) as archive:
            self.assertEqual(set(archive.namelist()), {"manifest.json", "lesson.md"})
        self.assertFalse((self.root / "memory/me/hard-rules.md").exists())
        relatives = [path.relative_to(self.root).as_posix() for path in artifacts]
        git = subprocess.check_output(["git", "check-ignore", "--no-index", "--", *relatives], cwd=self.root)
        self.assertEqual(git.decode("utf-8").splitlines(), relatives)
        self.assertEqual(subprocess.check_output(
            ["git", "ls-files", "--others", "--exclude-standard", "--", "handoff/archive/chay-thu"], cwd=self.root), b"")

    def test_incomplete_source_does_not_publish_a_partial_trial(self):
        (self.root / "CLAUDE.md").unlink()
        with self.assertRaises(OSError):
            create_trial(self.root, "sample")
        self.assertFalse((self.root / "handoff/archive/chay-thu/sample").exists())
