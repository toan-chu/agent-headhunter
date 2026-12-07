from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from zipfile import ZipFile

from shared.engine.file_reader import ToolMissing, read_document
from shared.engine.workspace import read_json
from shared.tests.skill_fixture import SkillFixture


class CVTests(SkillFixture):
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

