from shared.tests.skill_fixture import SkillFixture, intake_approval


class IntakeTests(SkillFixture):
    def test_proposes_ascii_job_key_without_saving(self):
        result = self.invoke("jd-intake", jd="Điều phối Kho Lạnh / Hà Nội", **intake_approval())
        self.assertEqual(result["suggested_job"], "dieu-phoi-kho-lanh-ha-noi")
        self.assertTrue(result["needs_confirmation"])
        self.assertFalse((self.root / "memory").exists())

    def test_jd_proposes_and_saves_only_confirmed_scorecard(self):
        jd = "Điều phối kho\nYêu cầu:\n- Warehouse\nƯu tiên:\n- Forklift"
        draft = self.invoke("jd-intake", job="fake-role", jd=jd)
        self.assertEqual([row["required"] for row in draft["criteria"]], [True, False])
        self.assertEqual(draft["note"], "Nháp từ JD, chưa đối chiếu bối cảnh.")
        self.assertFalse((self.root / "memory").exists())
        file = self.root / "fake-jd.txt"
        file.write_text(jd, encoding="utf-8")
        approval = intake_approval()
        approval["confirmation"]["by"] = "client qua user"
        result = self.invoke("jd-intake", job="fake-role", jd_path=file.name, **approval)
        self.assertEqual(result["state"], "confirmed")
        self.assertEqual(result["business_context"], approval["business_context"])
        self.assertEqual(result["confirmation"], approval["confirmation"])
        self.assertTrue((self.root / "memory/jobs/fake-role/scorecard.json").is_file())

    def test_requires_business_context_and_explicit_attributed_confirmation(self):
        jd = "Quản lý vận hành kho\nYêu cầu:\n- Điều phối ca kho"
        for field in ("business_context", "confirmation"):
            approval = intake_approval()
            del approval[field]
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.invoke("jd-intake", job="fake-role", jd=jd, **approval)
        for field, wrong in (("by", "agent"), ("reply", ""), ("reply", "ok làm đi"),
                             ("at", "2026-12-07T15:00:00")):
            approval = intake_approval()
            approval["confirmation"][field] = wrong
            with self.subTest(field=field, wrong=wrong), self.assertRaises(ValueError):
                self.invoke("jd-intake", job="fake-role", jd=jd, **approval)
        approval = intake_approval()
        del approval["business_context"]["assumptions"]
        with self.assertRaises(ValueError):
            self.invoke("jd-intake", job="fake-role", jd=jd, **approval)
        self.assertFalse((self.root / "memory/jobs/fake-role/scorecard.json").exists())

    def test_reminds_about_fee_and_submission_rights_before_expanding_sourcing(self):
        jd = "Warehouse\nRequirements:\n- Shift scheduling"
        draft = self.invoke("jd-intake", job="fake-role", jd=jd)
        self.assertIn("phí và quyền giới thiệu", draft["engagement_reminder"])
        partial = self.invoke("jd-intake", job="fake-role", jd=jd, **intake_approval(),
                              engagement={"fee_confirmed": True})
        self.assertEqual(partial["engagement"], {"fee_confirmed": True, "submission_rights_confirmed": False})
        self.assertIn("quyền giới thiệu", partial["engagement_reminder"])
        complete = self.invoke("jd-intake", job="fake-role", jd=jd, **intake_approval(),
                               engagement={"submission_rights_confirmed": True})
        self.assertNotIn("engagement_reminder", complete)
        retry = self.invoke("jd-intake", job="fake-role", jd=jd)
        self.assertNotIn("engagement_reminder", retry)

