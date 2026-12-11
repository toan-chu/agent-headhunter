import json
from pathlib import Path
from unittest.mock import patch
import shutil
import subprocess

from engine.run_log import command
from tests.skill_fixture import SkillFixture


class RunTests(SkillFixture):
    def test_taught_later_two_review_rounds_publish_only_latest_and_confirm_lesson(self):
        started = command(self.root, "new", {"work": "nhap-jd", "awaiting_teaching": True,
                                            "files": [{"name": "jd.txt", "text": "Quản lý kho giả"}]})
        directory = Path(started["path"])
        context = {"run": started["run"]}

        def act(action, **details):
            return command(self.root, action, {**context, **details})

        self.assertIn("Quản lý kho giả", (directory / "input/jd.txt").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            self.invoke("jd-intake", job="fake", jd="Ca giả", **context)
        act("resume", reply="làm luôn")
        self.invoke("jd-intake", job="fake", jd="Ca giả", **context)
        act("draft", name="first.txt", text="Nháp sai ưu tiên")
        self.assertFalse((directory / "output").exists())
        with self.assertRaises(ValueError):
            act("approve", reply="ok làm đi")

        act("review")
        self.assertTrue(act("approve", reply="chắc vậy")["question"])
        correction = "Chưa đạt.\n  Ưu tiên kiểm kê trước nhé."
        self.assertTrue(act("reject", reply=correction)["question"])
        change = "Đặt phần kiểm kê lên trước."
        self.assertEqual(act("correct", reply=change, change=change)["round"], 2)
        draft = self.invoke("client-research", client="fake", title="Kho lạnh A",
                            facts=[{"text": "Có dịch vụ kho lạnh.", "source": "https://example.com"}], **context)
        self.assertIn("draft/lượt-2", draft["file"])
        self.assertFalse((directory / "output").exists())
        with self.assertRaisesRegex(ValueError, "lượt nháp hiện tại"):
            act("review", expected_round=1)
        act("review", expected_round=2)
        with self.assertRaisesRegex(ValueError, "lượt nháp hiện tại"):
            act("approve", expected_round=1, reply="ok làm đi")
        self.assertFalse((directory / "output").exists())
        approved = act("approve", expected_round=2, reply="ok làm đi")
        self.assertEqual(act("approve", expected_round=2, reply="ok làm đi"), approved)
        output = Path(approved["output"])
        self.assertFalse((output / "first.txt").exists())
        dossier = next(output.glob("client-research-*.json"))
        self.assertTrue((output / json.loads(dossier.read_text(encoding="utf-8"))["file"]).is_file())
        trace = (directory / "trace.md").read_text(encoding="utf-8")
        self.assertIn(correction, trace)
        self.assertIn("ok làm đi", trace)
        self.assertRegex(trace, r"T\d\d:\d\d:\d\d[+-]\d\d:\d\d")

        self.assertIn(change, [row["reply"] for row in act("lessons")["feedback"]])
        act("propose_lesson", text="Ưu tiên kiểm kê trước khi xếp ca.")
        lesson = self.root / "memory/me/lessons.md"
        with self.assertRaises(ValueError):
            act("confirm_lesson", reply="để xem")
        self.assertFalse(lesson.exists())
        act("confirm_lesson", reply="đúng")
        act("confirm_lesson", reply="đúng")
        records = [line for line in lesson.read_text(encoding="utf-8").splitlines() if line.startswith("- ")]
        self.assertEqual(len(records), 1)
        self.assertIn(f"runs/{context['run']}/trace.md", records[0])

    def test_pasted_markdown_jd_reaches_intake_and_everyday_approval_publishes(self):
        started = command(self.root, "new", {"work": "nhan-jd", "files": [
            {"name": "jd.md", "text": "Quản lý kho giả\n\nYêu cầu:\n- Kinh nghiệm WMS"}]})
        context = {"run": started["run"]}
        draft = self.invoke("jd-intake", job="fake", jd_path=str(Path(started["path"]) / "input/jd.md"), **context)
        self.assertEqual(draft["criteria"][0]["label"], "Kinh nghiệm WMS")
        command(self.root, "review", context)
        self.assertTrue(command(self.root, "approve", {**context, "reply": "chưa duyệt"})["question"])
        self.assertEqual(command(self.root, "approve", {**context, "reply": "Duyệt nhé chị"})["state"], "approved")

    def test_resumes_a_versionless_legacy_case_and_locates_its_data(self):
        started = command(self.root, "new", {"work": "older"})
        latest = Path(started["path"])
        self.assertEqual(latest.parent, self.root / "runs")
        older = self.root / "run" / started["run"]
        older.parent.mkdir()
        latest.rename(older)
        state = older / "state.json"
        prior = json.loads(state.read_text(encoding="utf-8"))
        prior.pop("schema_version")
        state.write_text(json.dumps(prior), encoding="utf-8")

        context = {"run": started["run"]}
        located = command(self.root, "data_paths", context)
        self.assertEqual(Path(located["path"]), older)
        self.assertEqual(Path(located["paths"]["state.json"]), state)
        self.assertEqual(command(self.root, "status", context)["round"], 1)

        draft = self.invoke("client-research", client="fake", title="Kho lạnh A",
                            facts=[{"text": "Có dịch vụ kho lạnh.", "source": "https://example.com"}],
                            **context)
        self.assertTrue((self.root / draft["file"]).is_relative_to(older))
        command(self.root, "review", {**context, "expected_round": 1})
        done = command(self.root, "approve", {**context, "expected_round": 1, "reply": "duyệt"})
        self.assertTrue(Path(done["output"]).is_relative_to(older))
        self.assertFalse(latest.exists())

    def test_new_case_does_not_publish_a_partially_read_input(self):
        with self.assertRaises(FileNotFoundError):
            command(self.root, "new", {"work": "bad-input", "files": [
                {"name": "real.txt", "text": "Hồ sơ giả"},
                {"name": "missing.txt", "path": "missing.txt"},
            ]})
        self.assertEqual(list((self.root / "runs").iterdir()), [])

    def test_repeating_a_successful_step_reuses_its_draft_and_artifact(self):
        started = command(self.root, "new", {"work": "research"})
        inputs = {"run": started["run"], "request_id": "demo-brief", "client": "fake", "title": "Kho lạnh A",
                  "facts": [{"text": "Có dịch vụ kho lạnh.", "source": "https://example.com"}]}
        result = self.invoke("client-research", **inputs)
        self.assertEqual(self.invoke("client-research", **inputs), result)
        self.assertTrue((self.root / result["file"]).is_file())
        with self.assertRaisesRegex(ValueError, "đầu vào khác"):
            self.invoke("client-research", **{**inputs, "title": "Kho mới"})
        draft_dir = Path(started["path"]) / "draft/lượt-1"
        self.assertEqual(len(list(draft_dir.glob("client-research-*.json"))), 1)

    def test_interrupted_approval_can_resume_its_confirmed_round(self):
        started = command(self.root, "new", {"work": "interrupted"})
        context = {"run": started["run"], "expected_round": 1}
        command(self.root, "draft", {**context, "name": "example.txt", "text": "Đầu ra giả"})
        command(self.root, "review", context)
        with patch("engine.run_log.shutil.copytree", side_effect=OSError):
            with self.assertRaises(OSError):
                command(self.root, "approve", {**context, "reply": "duyệt"})
        output = Path(started["path"]) / "output"
        self.assertFalse(output.exists())
        with self.assertRaisesRegex(ValueError, "đang xuất"):
            command(self.root, "correct", {**context, "reply": "đổi lượt"})
        command(self.root, "approve", {**context, "reply": "duyệt"})
        self.assertEqual((output / "example.txt").read_text(encoding="utf-8"), "Đầu ra giả")

    def test_run_privacy_rules_ignore_old_and_new_case_folders(self):
        repo = Path(__file__).resolve().parents[1]
        shutil.copyfile(repo / ".gitignore", self.root / ".gitignore")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        r = command(self.root, "new", {"work": "thu"})
        ignored = [f"runs/{r['run']}/trace.md", f"runs/{r['run']}/input/cv.pdf",
                   "run/older/trace.md"]
        result = subprocess.run(["git", "check-ignore", "--no-index", "--", *ignored], cwd=self.root,
                                check=True, capture_output=True)
        self.assertEqual(result.stdout.decode().splitlines(), ignored)
