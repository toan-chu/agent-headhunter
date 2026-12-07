import importlib.util
from zipfile import ZipFile

from shared.tests.skill_fixture import SkillFixture


class ResearchTests(SkillFixture):
    def test_writes_html_with_escaped_text_and_source(self):
        result = self.invoke("client-research", client="fake", title="<Company>",
                             facts=[{"text": "<script>", "source": "https://example.test/report"}])
        html = (self.root / result["file"]).read_text(encoding="utf-8")
        self.assertIn("&lt;Company&gt;", html)
        self.assertIn("https://example.test/report", html)
        self.assertNotIn("<script>", html)

    def test_pptx_or_install_guidance(self):
        data = {"client": "fake", "title": "Test", "format": "pptx",
                "facts": [{"text": "Fake fact", "source": "https://example.test/report"}]}
        if importlib.util.find_spec("pptx") is None:
            with self.assertRaisesRegex(ValueError, "pip install python-pptx"):
                self.invoke("client-research", **data)
        else:
            result = self.invoke("client-research", **data)
            with ZipFile(self.root / result["file"]) as archive:
                self.assertIn(b"Fake fact", archive.read("ppt/slides/slide2.xml"))

