from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
import json

from shared.engine.community_pack import import_pack


class CommunityTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.manifest = {
            "format_version": 1, "name": "practice", "date": "2026-12-07",
            "language": "vi", "niche": "logistics", "content_types": ["lesson"],
        }

    def test_import_directory_and_zip_as_community(self):
        source = self.root / "source"
        source.mkdir()
        manifest = json.dumps(self.manifest)
        (source / "manifest.json").write_text(manifest, encoding="utf-8")
        (source / "lesson.md").write_text("Bài học", encoding="utf-8")
        archive = self.root / "practice.zip"
        with ZipFile(archive, "w") as bundle:
            bundle.writestr("manifest.json", manifest)
            bundle.writestr("lesson.md", "Bài học")
        for index, package in enumerate((source, archive)):
            root = self.root / f"memory-{index}"
            imported = import_pack(package, root)
            self.assertEqual(imported, (root / "community" / "practice").resolve())
            self.assertEqual(json.loads((imported / "manifest.json").read_text(encoding="utf-8"))["source"], "community")
            note = (imported / "lesson.md").read_text(encoding="utf-8")
            self.assertIn("- 2026-12-07 | community | ", note)
            self.assertIn("Bài học", note)
            with self.assertRaises(FileExistsError):
                import_pack(package, root)

    def test_rejects_zip_entries_outside_pack(self):
        archive = self.root / "practice.zip"
        with ZipFile(archive, "w") as bundle:
            bundle.writestr("manifest.json", json.dumps(self.manifest))
            bundle.writestr("lesson.md", "Self-contained note")
            bundle.writestr("../escape.md", "Outside")
        memory = self.root / "memory"
        with self.assertRaises(ValueError):
            import_pack(archive, memory)
        self.assertFalse(memory.exists())

