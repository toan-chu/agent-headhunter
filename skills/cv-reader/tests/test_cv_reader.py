import io
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from zipfile import ZipFile

from shared.engine.file_reader import ToolMissing, read_document
from shared.engine.run_log import command
from shared.engine.workspace import read_json
from shared.tests.skill_fixture import SkillFixture, intake_approval
from shared.tests.test_rate_limit import FakeClock


class CVTests(SkillFixture):
    def test_external_cv_folder_is_read_only_and_sources_merge_by_profile(self):
        repo = Path(__file__).resolve().parents[3]
        shutil.copyfile(repo / ".gitignore", self.root / ".gitignore")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        folder = Path(self.enterContext(TemporaryDirectory()))
        (folder / "archive").mkdir()
        cv = folder / "archive" / "cv-local.txt"
        original = b"Warehouse Shift Supervisor 2017-2024\n- Scheduled shifts for 40 staff.\nhttps://www.linkedin.com/in/fake-op/"
        cv.write_bytes(original)
        self.invoke("memory-interview", action="teach", field="cv_folder", text="Kho CV da chon",
                    folder=str(folder), reply="correct")
        self.invoke("jd-intake", job="warehouse", jd="Warehouse Lead\nRequirements:\n- shifts", **intake_approval())
        started = command(self.root, "new", {"job": "warehouse", "work": "tim-nguon"})
        payload = {"run": started["run"], "job": "warehouse"}
        initial = self.invoke("cv-reader", action="source", **payload)
        self.assertEqual(len(initial["results"]), 1)
        candidate = initial["results"][0]["candidate"]
        self.assertEqual(initial["results"][0]["score"], 100)
        self.assertEqual(cv.read_bytes(), original)
        self.assertEqual(list(self.root.rglob(cv.name)), [])

        html = b'<a class="result__a" href="https://linkedin.com/in/fake-op/?trk=fake">Fake profile</a>'
        plan = self.invoke("web-sourcing", action="propose", triangle={"vendor": ["Sample supplier"]}, **payload)
        with FakeClock().patch(), patch("shared.engine.duckduckgo.urlopen", return_value=io.BytesIO(html)):
            matched = self.invoke("web-sourcing", action="search", approval_id=plan["queries"][0]["approval_id"],
                                  reply="duyệt", **payload)
        self.assertEqual(matched["results"][0]["candidate"], candidate)
        report = read_json(Path(started["path"]) / "draft/lượt-1/sourcing.json")
        self.assertEqual(list(report), [candidate])
        self.assertEqual({row["source"] for row in report[candidate]}, {"Kho CV", "DuckDuckGo"})
        visible = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"], cwd=self.root)
        self.assertEqual(visible.splitlines(), [b".gitignore", b"config/settings.example.json"])

    def test_formats_with_offline_documents_and_merge_by_contact(self):
        inbox = self.root / "memory/inbox"
        inbox.mkdir(parents=True)
        (inbox / "one.eml").write_text("Subject: Logistics CV\nFrom: fake@example.test\n\nWarehouse", encoding="utf-8")
        with ZipFile(inbox / "two.docx", "w") as archive:
            archive.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                             '<w:body><w:p><w:r><w:t>fake@example.test linkedin.com/in/fake-logistics</w:t></w:r></w:p></w:body></w:document>')
        (inbox / "three.txt").write_text("LinkedIn https://www.linkedin.com/in/fake-logistics/ \nShipping", encoding="utf-8")
        result = self.invoke("cv-reader")
        self.assertFalse(result["unread"])
        self.assertEqual(len(result["processed"]), 3)
        records = read_json(self.root / "memory/candidates/index.json")
        self.assertEqual(len(records), 1)
        self.assertIn("Shipping", records[0]["text"])
        self.assertIn("Warehouse", records[0]["text"])
        self.invoke("cv-reader")
        self.assertEqual(len(read_json(self.root / "memory/candidates/index.json")[0]["documents"]), 3)

    def test_optional_readers_run_offline_and_missing_tools_explain_how_to_install(self):
        readers = {
            "pypdf": SimpleNamespace(PdfReader=lambda path: SimpleNamespace(
                pages=[SimpleNamespace(extract_text=lambda: "PDF CV")])),
            "openpyxl": SimpleNamespace(load_workbook=lambda *a, **k: workbook),
            "extract_msg": SimpleNamespace(openMsg=lambda path: message),
        }
        workbook = MagicMock()
        workbook.__iter__.return_value = [SimpleNamespace(iter_rows=lambda **kwargs: [("Spreadsheet CV",)])]
        message = MagicMock()
        message.__enter__.return_value = SimpleNamespace(subject="Outlook CV", sender="", body="Applicant")
        for ext, expected in {"pdf": "PDF CV", "xlsx": "Spreadsheet CV", "msg": "Outlook CV"}.items():
            fixture = self.root / f"fake.{ext}"
            fixture.touch()
            with self.subTest(ext=ext), patch("shared.engine.file_reader.import_module", side_effect=readers.__getitem__):
                self.assertIn(expected, read_document(fixture))
        with patch("shared.engine.file_reader.import_module", side_effect=ImportError):
            with self.assertRaisesRegex(ToolMissing, r"pip install pypdf"):
                read_document(self.root / "fake.pdf")
        image = self.root / "fake.png"
        image.touch()
        with patch("shared.engine.file_reader._program", return_value="ocr"), patch(
            "shared.engine.file_reader._run", side_effect=["eng\nvie", "Scan CV"]
        ) as command:
            self.assertEqual(read_document(image), "Scan CV")
            self.assertIn("eng+vie", command.call_args.args[0])
        legacy = self.root / "fake.doc"
        legacy.touch()
        def convert(command):
            from pathlib import Path
            out = Path(command[command.index("--outdir") + 1])
            (out / "fake.txt").write_text("Legacy CV", encoding="utf-8")
            return ""
        with patch("shared.engine.file_reader._program", return_value="office"), patch(
            "shared.engine.file_reader._run", side_effect=convert
        ):
            self.assertEqual(read_document(legacy), "Legacy CV")

