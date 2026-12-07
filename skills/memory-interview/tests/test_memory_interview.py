from shared.tests.skill_fixture import SkillFixture


class InterviewTests(SkillFixture):
    def test_repeats_user_rule_then_requires_clear_confirmation(self):
        draft = self.invoke("memory-interview", action="propose", category="guarantee", rule="Quy tắc giả")
        self.assertIn(draft["rule"], draft["question"])
        with self.assertRaises(ValueError):
            self.invoke("memory-interview", action="confirm", category="guarantee", rule=draft["rule"], reply="ok")
        self.assertFalse((self.root / "memory").exists())
        self.invoke("memory-interview", action="confirm", category="guarantee", rule=draft["rule"], reply="đúng")
        self.assertIn(" | user-xác-nhận | ", (self.root / "memory/me/hard-rules.md").read_text(encoding="utf-8"))

