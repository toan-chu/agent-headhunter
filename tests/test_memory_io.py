import json
from datetime import date, datetime
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from engine import memory_io


class MemoryTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.memory = Path(temporary.name) / "memory"

    def test_notes_preserve_provenance_and_existing_entries(self):
        for source in ("user-xác-nhận", "agent-suy-ra", "tự-học", "community"):
            memory_io.append_note(
                self.memory, "me/lessons.md", "Một dòng\nkèm ghi chú",
                source=source, on=date(2026, 12, 7),
            )
        rows = [row for row in memory_io.read_memory(self.memory, "me/lessons.md").splitlines()
                if row.startswith("- ")]
        self.assertEqual(len(rows), 4)
        for row, source in zip(rows, ("user-xác-nhận", "agent-suy-ra", "tự-học", "community")):
            prefix, recorded_source, data = row.split(" | ", 2)
            self.assertEqual(prefix, "- 2026-12-07")
            self.assertEqual(recorded_source, source)
            self.assertEqual(json.loads(data), {"text": "Một dòng\nkèm ghi chú"})

    def test_rejects_unknown_source(self):
        with self.assertRaises(ValueError):
            memory_io.append_note(self.memory, "me/lessons.md", "test", source="other")
        self.assertFalse(self.memory.exists())

    def test_generic_append_rejects_hard_rules_even_with_confirmed_source(self):
        for file in ("me/hard-rules.md", "jobs/fake-role/hard-rules.md"):
            for source in memory_io.SOURCES:
                with self.subTest(file=file, source=source), self.assertRaises(ValueError):
                    memory_io.append_note(self.memory, file, "Một quy tắc", source=source)
        self.assertFalse(self.memory.exists())

    def test_rejects_path_outside_memory_and_respects_source_files(self):
        for filename in ("../outside.md", "source/original.md", "README.md", "MEMORY.md"):
            with self.subTest(filename=filename), self.assertRaises(ValueError):
                memory_io.append_note(self.memory, filename, "test", source="tự-học")
        self.assertFalse(self.memory.exists())

    def test_rejects_graduation_without_user_reply(self):
        for missing_reply in (None, "   ", "ok", "làm đi", "ok làm đi", "Không Graduate", "A. Graduate hay B. Dạy thêm"):
            with self.subTest(reply=missing_reply), self.assertRaises(ValueError):
                memory_io.record_status(
                    self.memory, "recipes/example.md", "graduated",
                    user_reply=missing_reply, at=datetime.fromisoformat("2026-12-07T12:00:00+07:00"),
                )
        self.assertFalse(self.memory.exists())

    def test_rejects_graduation_without_time_or_timezone(self):
        for missing_time in (None, datetime(2026, 12, 7, 12, 0)):
            with self.subTest(at=missing_time), self.assertRaises(ValueError):
                memory_io.record_status(
                    self.memory, "recipes/example.md", "graduated",
                    user_reply="A. Graduate", at=missing_time,
                )
        self.assertFalse(self.memory.exists())

    def test_graduation_preserves_exact_reply_and_time(self):
        reply = "  A. Graduate\n"
        at = datetime.fromisoformat("2026-12-07T12:34:56+07:00")
        for target in ("recipes/example.md", "skills/outreach/status.md"):
            with self.subTest(target=target):
                memory_io.record_status(self.memory, target, "graduated", user_reply=reply, at=at)
                row = memory_io.read_memory(self.memory, target).splitlines()[-1]
                prefix, source, data = row.split(" | ", 2)
                self.assertEqual((prefix, source), ("- 2026-12-07", "user-xác-nhận"))
                self.assertEqual(
                    json.loads(data),
                    {"status": "graduated", "user_reply": reply, "at": "2026-12-07T12:34:56+07:00"},
                )

    def test_learning_reset_keeps_graduation_history(self):
        target = "recipes/example.md"
        at = datetime.fromisoformat("2026-12-07T13:00:00+07:00")
        memory_io.record_status(self.memory, target, "graduated", user_reply="Graduate", at=at)
        memory_io.record_status(self.memory, target, "learning", at=at)
        lines = [row for row in memory_io.read_memory(self.memory, target).splitlines() if row.startswith("- ")]
        self.assertEqual(len(lines), 2)
        self.assertIn('"status": "graduated"', lines[0])
        self.assertIn(" | tự-học | ", lines[1])
        self.assertEqual(json.loads(lines[1].split(" | ", 2)[2])["status"], "learning")

    def test_cli_writes_and_reads_utf8_in_a_temporary_repo(self):
        repo = self.memory.parent
        engine = repo / "engine"
        engine.mkdir(parents=True)
        for module in ("memory_io.py", "cli.py", "replies.py", "workspace.py"):
            shutil.copyfile(Path(memory_io.__file__).with_name(module), engine / module)
        command = [sys.executable, "-B", "-m", "engine.memory_io"]
        filename = "me/lessons.md"
        note = "Ghi chú có dấu"
        subprocess.run(
            [*command, "append", filename, "--source", "agent-suy-ra"],
            cwd=repo, input=json.dumps(note, ensure_ascii=False).encode("utf-8"),
            capture_output=True, check=True,
        )
        result = subprocess.run(
            [*command, "read", filename], cwd=repo, capture_output=True, check=True,
        )
        row = result.stdout.decode("utf-8").splitlines()[-1]
        self.assertIn(" | agent-suy-ra | ", row)
        self.assertEqual(json.loads(row.split(" | ", 2)[2]), {"text": note})


if __name__ == "__main__":
    unittest.main()
