"""Provide an isolated private workspace for offline skill tests."""

import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from shared.engine.memory_io import append_note
from shared.engine.run_skill import run_skill


def intake_approval():
    return {
        "confirmed": True,
        "business_context": {
            "offering": "Dịch vụ kho thuê", "customers": "Nhà bán lẻ",
            "actual_work": "Điều phối ca kho và kiểm soát tồn kho",
            "jd_differences": ["Trực tiếp điều phối ca"], "source": "user kể",
            "assumptions": ["Sản lượng theo mùa"],
        },
        "confirmation": {"by": "user", "reply": "  Chị xác nhận bảng này.  ",
                         "at": "2026-12-07T15:00:00+07:00"},
    }


class SkillFixture(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        directory = self.root / "config"
        directory.mkdir()
        example = Path(__file__).resolve().parents[2] / "config" / "settings.example.json"
        shutil.copyfile(example, directory / "settings.example.json")

    def invoke(self, skill, **payload):
        return run_skill(self.root, skill, payload)

    def configure(self, **settings):
        (self.root / "config/settings.json").write_text(json.dumps(settings), encoding="utf-8")

    def allow_site(self, url):
        append_note(self.root / "memory", "me/profile.md", json.dumps({"site_url": url}), source="user-xác-nhận")

