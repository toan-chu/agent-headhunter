import json

from shared.engine.memory_io import append_note
from shared.engine.workspace import write_json
from shared.tests.skill_fixture import SkillFixture, intake_approval


class MatchingTests(SkillFixture):
    def test_matches_confirmed_memory_synonyms_and_explains_missing_evidence(self):
        self.invoke("jd-intake", job="fake", jd="Warehouse", **intake_approval(), criteria=[
            {"label": "Điều phối kho", "required": True, "terms": ["distribution operations"]},
            {"label": "An toàn", "required": True, "terms": ["safety"]},
        ])
        memory = self.root / "memory"
        value = json.dumps({"criterion": "Điều phối kho", "terms": ["logistics"]})
        append_note(memory, "me/screening.md", value, source="user-xác-nhận")
        append_note(memory, "me/screening.md", json.dumps({"criterion": "An toàn", "terms": ["logistics"]}), source="agent-suy-ra")
        result = self.invoke("candidate-match", job="fake",
                             text="Operations lead at Sample Company 2022-2024 / Coordinated logistics for a sample team")
        self.assertEqual(result["score"], 50)
        self.assertIn("logistics", result["criteria"][0]["evidence"])
        self.assertEqual(result["needs_review"], ["An toàn"])

    def test_ranks_claude_warehouse_case_by_direct_evidence(self):
        jd = ("Quản lý vận hành kho\nYêu cầu:\n- Điều phối ca kho\n- Kiểm soát tồn kho\n"
              "- Kinh nghiệm WMS\nƯu tiên:\n- Kho lạnh")
        self.invoke("jd-intake", job="warehouse", jd=jd, **intake_approval())
        candidates = [
            {"candidate": "C", "text": "Kỹ năng: điều phối ca kho, kiểm soát tồn kho, WMS, kho lạnh"},
            {"candidate": "A", "text": "Tư vấn triển khai WMS tại công ty phần mềm kho 2019-2025 / "
                                       "Đào tạo nhân viên khách hàng về điều phối ca kho trên phần mềm / "
                                       "Cấu hình module kiểm soát tồn kho"},
            {"candidate": "B", "text": "Trưởng ca kho lạnh tại công ty kho thuê 2018-2025 / "
                                       "Trực tiếp phân ca 40 nhân viên, xử lý chênh lệch tồn kho hằng tuần, "
                                       "độ chính xác tồn kho 99,8% / Dùng WMS hằng ngày"},
        ]
        ranking = self.invoke("candidate-match", job="warehouse", candidates=candidates)["ranking"]
        self.assertEqual([row["candidate"] for row in ranking], ["B", "A", "C"])
        sentences = [{**item, "text": item["text"].replace(" / ", ". ")} for item in candidates]
        self.assertEqual([row["candidate"] for row in self.invoke(
            "candidate-match", job="warehouse", candidates=sentences)["ranking"]], ["B", "A", "C"])
        b, a, c = (row["criteria"] for row in ranking)
        self.assertEqual(a[0]["status"], "Chưa đủ bằng chứng")
        self.assertIn("Đào tạo", a[0]["evidence"])
        self.assertIsNone(a[0]["direct_work"])
        self.assertEqual(a[2]["status"], "Đạt")
        self.assertIn("WMS", a[2]["experience_context"])
        self.assertEqual([item["status"] for item in c], ["Chưa đủ bằng chứng"] * 4)
        self.assertEqual([item["status"] for item in b], ["Đạt"] * 4)
        self.assertIn("phân ca 40 nhân viên", b[0]["direct_work"])
        self.assertIn("99,8%", b[1]["result"])
        self.assertTrue(all(item["question"] for item in b + a + c))

    def test_skill_sections_and_unrelated_actions_do_not_count_as_evidence(self):
        self.invoke("jd-intake", job="fake", jd="Warehouse", **intake_approval(), criteria=[
            {"label": "Kinh nghiệm WMS", "required": True},
        ])
        for text in ("Skills:\n- Managed WMS at Sample Company in 2020", "WMS, managed projects, forklift",
                     "Managed projects at Sample Company 2020 but was only familiar with WMS",
                     "WMS training materials for 10 clients"):
            with self.subTest(text=text):
                result = self.invoke("candidate-match", job="fake", text=text)
                self.assertEqual(result["criteria"][0]["status"], "Chưa đủ bằng chứng")
        result = self.invoke("candidate-match", job="fake", text="I have never used WMS.")
        self.assertEqual(result["criteria"][0]["status"], "Không đạt")

    def test_required_evidence_ranks_before_optional_weight(self):
        self.invoke("jd-intake", job="fake", jd="Warehouse", **intake_approval(), criteria=[
            {"label": "Điều phối ca kho", "required": True, "weight": 1},
            {"label": "Kinh nghiệm WMS", "required": False, "weight": 10},
        ])
        report = self.invoke("candidate-match", job="fake", candidates=[
            {"candidate": "optional", "text": "Analyst at Sample Company 2019-2025 / Used WMS daily"},
            {"candidate": "required", "text": "Trưởng nhóm tại Công ty Mẫu 2019-2025 / Trực tiếp phân ca 20 nhân viên"},
        ])
        self.assertEqual([row["candidate"] for row in report["ranking"]], ["required", "optional"])

    def test_knowledge_claim_and_its_comma_list_only_count_as_related(self):
        jd = "Quản lý vận hành kho\nYêu cầu:\n- Điều phối ca kho\n- Kiểm soát tồn kho\n- Kinh nghiệm WMS"
        self.invoke("jd-intake", job="warehouse", jd=jd, **intake_approval())
        for text in (
            "Nhân viên văn phòng 2020-2024 / Có hiểu biết về điều phối ca kho, kiểm soát tồn kho và WMS",
            "Nhân viên văn phòng 2020-2024 / Nắm được điều phối ca kho, kiểm soát tồn kho, dùng WMS",
            "Office assistant 2020-2024 / Knowledge of shift scheduling, inventory control, used WMS",
            "Office assistant 2020-2024 / Understanding of shift scheduling, inventory control, used WMS",
            "Office assistant 2020-2024 / Exposure to shift scheduling, inventory control, used WMS",
        ):
            with self.subTest(text=text):
                rows = self.invoke("candidate-match", job="warehouse", text=text)["criteria"]
                self.assertEqual([row["status"] for row in rows], ["Chưa đủ bằng chứng"] * 3)
                self.assertTrue(all(row["evidence"] and row["question"] for row in rows))
        mixed = "Nhân viên kho 2020-2024 / Biết về WMS, trực tiếp phân ca 35 nhân viên"
        rows = self.invoke("candidate-match", job="warehouse", text=mixed)["criteria"]
        self.assertEqual([row["status"] for row in rows], ["Đạt", "Chưa đủ bằng chứng", "Chưa đủ bằng chứng"])

    def test_direct_warehouse_variants_keep_their_evidence(self):
        jd = ("Quản lý vận hành kho\nYêu cầu:\n- Điều phối ca kho\n- Kiểm soát tồn kho\n"
              "- Kinh nghiệm WMS\nƯu tiên:\n- Kho lạnh")
        self.invoke("jd-intake", job="warehouse", jd=jd, **intake_approval())
        vietnamese = ("Giám sát kho lạnh tại doanh nghiệp giả 2017-2024 / "
                      "Phân ca cho 35 công nhân bốc xếp ba ca / Kiểm kê định kỳ, đối soát và xử lý "
                      "chênh lệch tồn kho; sai lệch giảm còn 0,3% / Vận hành trên phần mềm WMS")
        english = ("Warehouse Shift Supervisor at Sample Company 2018-2024 / Scheduled shifts for 40 staff / "
                   "Owned inventory accuracy, resolved stock discrepancies weekly, 99.8% accuracy / Used WMS daily")
        for text, cold in ((vietnamese, "Đạt"), (english, "Chưa đủ bằng chứng")):
            with self.subTest(cold=cold):
                rows = self.invoke("candidate-match", job="warehouse", text=text)["criteria"]
                self.assertEqual([row["status"] for row in rows], ["Đạt"] * 3 + [cold])

    def test_english_work_history_after_skill_list_counts_by_role_and_result(self):
        self.invoke("jd-intake", job="fake", jd="Warehouse", **intake_approval(), criteria=[
            {"label": "Inventory control", "required": True},
            {"label": "Shift scheduling", "required": True},
        ])
        text = ("Technical skills: WMS\n- Scheduled shifts\nWork experience:\n"
                "Warehouse supervisor at Sample Company 2020-2025\n"
                "Scheduled 40 warehouse workers, reconciled inventory discrepancies weekly, inventory accuracy 99.8%")
        rows = self.invoke("candidate-match", job="fake", text=text)["criteria"]
        self.assertEqual([row["status"] for row in rows], ["Đạt", "Đạt"])
        self.assertIn("99.8%", rows[0]["result"])
        self.assertIn("40 warehouse workers", rows[1]["direct_work"])

    def test_legacy_scorecard_stays_intact_until_user_confirms_business_context(self):
        path = self.root / "memory/jobs/fake/scorecard.json"
        legacy = {"job": "fake", "state": "confirmed",
                  "criteria": [{"label": "WMS", "terms": ["WMS"], "required": True, "weight": 3}]}
        write_json(path, legacy)
        with self.assertRaisesRegex(ValueError, "cần bổ sung bối cảnh và xác nhận lại"):
            self.invoke("candidate-match", job="fake", text="WMS")
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), legacy)

