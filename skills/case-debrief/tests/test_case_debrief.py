from unittest.mock import patch
from zipfile import ZipFile

from shared.engine.community_pack import import_pack
from shared.tests.skill_fixture import SkillFixture


class DebriefTests(SkillFixture):
    def test_exact_preview_approval_then_importable_zip_and_mock_email_draft(self):
        payload = {
            "manifest": {"format_version": 1, "name": "fake-pack", "date": "2026-12-07", "language": "vi",
                         "niche": "logistics", "content_types": ["lesson"]},
            "notes": {"lesson.md": "Fake Person cân nhắc phí. fake@example.test"},
            "remove": ["Fake Person"],
        }
        preview = self.invoke("case-debrief", action="preview", **payload)
        self.assertNotIn("Fake Person", preview["notes"]["lesson.md"])
        with self.assertRaises(ValueError):
            self.invoke("case-debrief", action="share", approved=True, preview_id="other", **payload)
        self.assertFalse((self.root / "memory/share").exists())
        self.configure(share={"email_to": "draft@example.test"})
        with patch("webbrowser.open", return_value=True) as mail:
            result = self.invoke("case-debrief", action="share", approved=True, preview_id=preview["preview_id"],
                                 open_draft=True, **payload)
        mail.assert_called_once_with(result["mailto"])
        archive_path = self.root / result["zip"]
        with ZipFile(archive_path) as archive:
            self.assertNotIn(b"fake@example.test", archive.read("lesson.md"))
        self.assertTrue(import_pack(archive_path, self.root / "memory").is_dir())
        repeated = self.invoke("case-debrief", action="share", approved=True, preview_id=preview["preview_id"], **payload)
        self.assertEqual(repeated["zip"], result["zip"])

