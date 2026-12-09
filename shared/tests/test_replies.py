import os
from pathlib import Path
import subprocess
import sys
import unicodedata
import unittest

from shared.engine.cli import parse
from shared.engine.replies import affirms, scope_of


ROOT = Path(__file__).resolve().parents[2]


class ReplyTests(unittest.TestCase):
    def check(self, kind, accepted, refused):
        for reply in accepted:
            with self.subTest(kind=kind, reply=reply):
                self.assertTrue(affirms(reply, kind))
        for reply in refused:
            with self.subTest(kind=kind, reply=reply):
                self.assertFalse(affirms(reply, kind))

    def test_everyday_confirmation_counts_but_conditions_and_questions_do_not(self):
        self.check("confirm",
                   ["đúng", "Đúng.", "Đúng rồi ạ", "vâng đúng", "ok đúng", "Chuẩn luôn!", "chính xác",
                    "Đúng rồi, lưu đi", "yes", "Correct", unicodedata.normalize("NFD", "Đúng rồi")],
                   ["ok", "để xem", "đúng không", "đúng?", "đúng à?", "đúng nhưng sửa phần phí", "chưa đúng",
                    "không đúng", "sai rồi", "đúng một nửa", "", "   ", None])

    def test_everyday_approval_counts_but_refusals_do_not(self):
        self.check("approve",
                   ["duyệt", "Duyệt nhé", "ok duyệt", "ok làm đi", "Duyệt bản này.", "đồng ý", "OK", "được rồi"],
                   ["chắc vậy", "có lẽ", "chưa duyệt", "không duyệt", "duyệt nhưng sửa tiêu đề", "duyệt?",
                    "làm lại", "chưa đạt", "đúng"])

    def test_scorecard_needs_confirm_or_lock_wording(self):
        self.check("scorecard",
                   ["Tôi xác nhận bảng tiêu chí này", "  Chị xác nhận bảng này.  ", "I confirm this scorecard",
                    "ok chốt bảng này nhé"],
                   ["ok", "duyệt", "đúng", "xác nhận nhưng bỏ tiêu chí 3", "chốt?"])

    def test_rule_reply_may_name_its_scope(self):
        self.check("rule",
                   ["đúng", "Đúng, áp dụng mọi client", "đúng, chỉ ca này thôi", "yes, for all clients"],
                   ["ok", "ok mọi client", "đúng nhưng trừ client A"])
        self.assertEqual(scope_of("Đúng, áp dụng mọi client"), "all")
        self.assertEqual(scope_of("đúng, chỉ ca này"), "job")
        self.assertEqual(scope_of("Correct, this job only"), "job")
        self.assertIsNone(scope_of("đúng"))
        self.assertEqual(scope_of("đúng cho tất cả, riêng ca này thì khác"), "unclear")


class StandardInputTests(unittest.TestCase):
    def test_refuses_text_whose_accents_became_question_marks(self):
        for text in ('{"text": "B?nh D??ng v? ??ng Nai"}', '{"reply": "??ng"}'):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "PowerShell"):
                parse(text)
        for text in ('{"text": "Bình Dương"}', '{"url": "https://example.com/search?q=kho"}',
                     '{"text": "\\u0110\\u00fang"}', '{"text": "Why?"}'):
            with self.subTest(text=text):
                self.assertIsInstance(parse(text), dict)

    def run_cli(self, data, *arguments):
        environment = {name: value for name, value in os.environ.items()
                       if name not in {"PYTHONIOENCODING", "PYTHONUTF8"}}
        return subprocess.run([sys.executable, "-B", "-m", *arguments], cwd=ROOT, input=data,
                              capture_output=True, env=environment, timeout=60)

    def test_command_line_errors_stay_readable_vietnamese(self):
        missing = self.run_cli(b"{}", "shared.engine.run_skill", "khong-co-skill")
        self.assertEqual(missing.returncode, 1)
        self.assertIn("Không tìm thấy skill.", missing.stderr.decode("utf-8"))
        lost = self.run_cli(b'{"action": "gaps", "note": "B?nh D??ng"}', "shared.engine.run_skill", "memory-interview")
        self.assertEqual(lost.returncode, 1)
        self.assertIn("Chữ có dấu", lost.stderr.decode("utf-8"))
