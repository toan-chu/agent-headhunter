from engine.memory_io import confirmed_notes
from tests.skill_fixture import SkillFixture


class InterviewTests(SkillFixture):
    def test_repeats_user_rule_then_requires_clear_confirmation(self):
        draft = self.invoke("memory-interview", action="propose", category="guarantee", rule="Quy tắc giả")
        self.assertIn(draft["rule"], draft["question"])
        with self.assertRaises(ValueError):
            self.invoke("memory-interview", action="confirm", category="guarantee", rule=draft["rule"], reply="ok")
        self.assertFalse((self.root / "memory").exists())
        with self.assertRaises(ValueError):
            self.invoke("memory-interview", action="confirm", category="guarantee", rule=draft["rule"], reply="đúng")
        self.invoke("memory-interview", action="confirm", category="guarantee", rule=draft["rule"],
                    scope="all", reply="đúng")
        self.assertIn(" | user-xác-nhận | ", (self.root / "memory/me/hard-rules.md").read_text(encoding="utf-8"))

    def test_reports_readiness_and_gaps_from_confirmed_teaching(self):
        empty = self.invoke("memory-interview", action="gaps")
        self.assertFalse(empty["has_memory"])
        self.assertFalse(empty["ready"])
        self.assertEqual(empty["missing_steps"], list(range(1, 13)))
        self.assertEqual(len(empty["questions"]), 2)
        self.invoke("memory-interview", action="inference", text="Quy tắc suy ra")
        self.assertFalse(self.invoke("memory-interview", action="gaps")["has_memory"])
        for step in (1, 6):
            self.invoke("memory-interview", action="teach", step=step, text="Cách làm giả", reply="đúng")
        gap = self.invoke("memory-interview", action="gaps")
        self.assertTrue(gap["has_memory"])
        self.assertEqual(gap["missing_steps"], [2, 3, 4, 5, 7, 8, 9, 10, 11, 12])
        self.assertFalse(gap["ready"])
        for field in gap["missing_profile"]:
            extra = {"folder": None} if field == "cv_folder" else {}
            self.invoke("memory-interview", action="teach", field=field, text="Thông tin giả", reply="đúng", **extra)
        for category in gap["missing_rules"]:
            self.invoke("memory-interview", action="confirm", category=category, rule="Quy tắc giả",
                        scope="all", reply="đúng")
        self.assertTrue(self.invoke("memory-interview", action="gaps")["ready"])
        self.assertIn("user-xác-nhận", (self.root / "memory/me/screening.md").read_text(encoding="utf-8"))

    def test_everyday_confirmation_is_kept_verbatim_and_scope_must_match(self):
        self.invoke("memory-interview", action="teach", field="niche", text="Kho vận", reply="Đúng rồi ạ.")
        profile = (self.root / "memory/me/profile.md").read_text(encoding="utf-8")
        self.assertIn('"user_reply": "Đúng rồi ạ."', profile)
        with self.assertRaises(ValueError):
            self.invoke("memory-interview", action="teach", field="roles", text="Trưởng ca",
                        reply="đúng nhưng thêm giám sát")
        with self.assertRaises(ValueError):
            self.invoke("memory-interview", action="confirm", category="fee", rule="Phí giả",
                        scope="all", reply="đúng, chỉ ca này")
        self.assertFalse((self.root / "memory/me/hard-rules.md").exists())
        self.invoke("memory-interview", action="confirm", category="fee", rule="Phí giả",
                    scope="all", reply="Đúng, áp dụng mọi client")
        rules = (self.root / "memory/me/hard-rules.md").read_text(encoding="utf-8")
        self.assertIn("Đúng, áp dụng mọi client", rules)

    def test_case_rule_stays_with_its_job(self):
        self.invoke("memory-interview", action="confirm", category="fee", rule="Chỉ ca này",
                    scope="job", job="fake-job", reply="đúng")
        self.assertFalse((self.root / "memory/me/hard-rules.md").exists())
        self.assertIn("Chỉ ca này", (self.root / "memory/jobs/fake-job/hard-rules.md").read_text(encoding="utf-8"))
        self.assertIn("fee", self.invoke("memory-interview", action="gaps")["missing_rules"])


    def test_reteaching_replaces_the_current_fact_and_indexes_its_topic_once(self):
        memory = self.root / "memory"
        profile = memory / "me/profile.md"
        for topic in ("Kho vận", "Sản xuất", "Sản xuất"):
            self.invoke("memory-interview", action="teach", field="niche", text=topic, reply="đúng")
        records = list(confirmed_notes(profile))
        self.assertEqual([record["text"] for record in records], ["Sản xuất"])
        content = profile.read_text(encoding="utf-8")
        self.assertIn('name: "Hồ sơ làm việc"', content)
        self.assertIn('"text": "Kho vận", "user_reply": "đúng", "superseded": true', content)
        index = (memory / "MEMORY.md").read_text(encoding="utf-8")
        self.assertEqual(index.count("(me/profile.md)"), 1)
