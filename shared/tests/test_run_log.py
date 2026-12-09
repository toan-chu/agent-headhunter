import json
from pathlib import Path
import shutil
import subprocess

from shared.engine.run_log import command
from shared.tests.skill_fixture import SkillFixture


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
        act("review")
        approved = act("approve", reply="ok làm đi")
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
        records = lesson.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(records), 1)
        self.assertIn(f"run/{context['run']}/trace.md", records[0])

    def test_pasted_markdown_jd_reaches_intake_and_everyday_approval_publishes(self):
        started = command(self.root, "new", {"work": "nhan-jd", "files": [
            {"name": "jd.md", "text": "Quản lý kho giả\n\nYêu cầu:\n- Kinh nghiệm WMS"}]})
        context = {"run": started["run"]}
        draft = self.invoke("jd-intake", job="fake", jd_path=f"run/{started['run']}/input/jd.md", **context)
        self.assertEqual(draft["criteria"][0]["label"], "Kinh nghiệm WMS")
        command(self.root, "review", context)
        self.assertTrue(command(self.root, "approve", {**context, "reply": "chưa duyệt"})["question"])
        self.assertEqual(command(self.root, "approve", {**context, "reply": "Duyệt nhé chị"})["state"], "approved")

    def test_run_privacy_rules_allow_only_readme_and_placeholder(self):
        repo = Path(__file__).resolve().parents[2]
        shutil.copyfile(repo / ".gitignore", self.root / ".gitignore")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        r = command(self.root, "new", {"work": "thu"})
        ignored = [f"run/{r['run']}/trace.md", f"run/{r['run']}/input/cv.pdf"]
        result = subprocess.run(["git", "check-ignore", "--no-index", "--", *ignored,
                                 "run/README.md", "run/.gitkeep"], cwd=self.root,
                                check=True, capture_output=True)
        self.assertEqual(result.stdout.decode().splitlines(), ignored)
