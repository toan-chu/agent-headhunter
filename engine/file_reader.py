"""Read recruiting documents by format and report any missing local reader or OCR tool."""

from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from importlib import import_module
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZipFile


class ToolMissing(ValueError):
    pass


def _package(module, package, url):
    try:
        return import_module(module)
    except ImportError as error:
        raise ToolMissing(f"Mở cửa sổ dòng lệnh, chạy python -m pip install {package}, rồi thử lại. {url}") from error


def _program(command, url, locations=()):
    found = shutil.which(command) or next((str(path) for path in locations if path.is_file()), None)
    if found is None:
        raise ToolMissing(f"Mở trang này, cài {command}, mở lại agent rồi thử lại. {url}")
    return found


def _run(command):
    try:
        result = subprocess.run(command, capture_output=True, timeout=90, check=False)
    except subprocess.TimeoutExpired as error:
        raise ValueError("Công cụ đọc file quá 90 giây. Thử file nhỏ hơn.") from error
    if result.returncode:
        raise ValueError("Công cụ đọc file báo lỗi. Kiểm tra file và hướng dẫn cài công cụ.")
    return result.stdout.decode("utf-8", errors="replace")


def _ocr(path):
    program = _program("tesseract", "https://tesseract-ocr.github.io/tessdoc/Installation.html",
                       [Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Tesseract-OCR/tesseract.exe"])
    languages = "eng"
    if "vie" in _run([program, "--list-langs"]).splitlines():
        languages = "eng+vie"
    return _run([program, str(path), "stdout", "-l", languages])


def _pdf(path):
    pypdf = _package("pypdf", "pypdf", "https://pypdf.readthedocs.io/en/stable/user/installation.html")
    pages = pypdf.PdfReader(path).pages
    text = []
    for index, page in enumerate(pages, 1):
        content = page.extract_text() or ""
        if not content.strip():
            poppler = _program("pdftoppm", "https://poppler.freedesktop.org/")
            with TemporaryDirectory() as temporary:
                output = Path(temporary) / "page"
                _run([poppler, "-f", str(index), "-l", str(index), "-r", "200",
                      "-singlefile", "-png", str(path), str(output)])
                content = _ocr(output.with_suffix(".png"))
        text.append(content)
    return "\n".join(text)


def _docx(path):
    with ZipFile(path) as archive:
        body = ElementTree.fromstring(archive.read("word/document.xml"))
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    return "\n".join("".join(node.text or "" for node in para.findall(".//w:t", namespace))
                     for para in body.findall(".//w:p", namespace))


def _doc(path):
    windows = Path(os.environ.get("ProgramFiles", "C:/Program Files"))
    tool = _program("soffice", "https://www.libreoffice.org/download/",
                    [windows / "LibreOffice/program/soffice.exe", Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")])
    with TemporaryDirectory() as temporary:
        work = Path(temporary).resolve()
        _run([tool, f"-env:UserInstallation={(work / 'profile').as_uri()}", "--headless",
              "--convert-to", "txt:Text (encoded):UTF8", "--outdir", str(work), str(path)])
        return (work / (path.stem + ".txt")).read_text(encoding="utf-8-sig")


def _xlsx(path):
    loader = _package("openpyxl", "openpyxl", "https://openpyxl.readthedocs.io/en/stable/tutorial.html")
    workbook = loader.load_workbook(path, read_only=True, data_only=True)
    try:
        return "\n".join(" ".join(str(cell) for cell in row if cell is not None)
                         for sheet in workbook for row in sheet.iter_rows(values_only=True))
    finally:
        workbook.close()


class _HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, value):
        self.parts.append(value)


def _eml(path):
    message = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
    body = message.get_body(preferencelist=("plain", "html"))
    content = body.get_content() if body else ""
    if body and body.get_content_subtype() == "html":
        parser = _HTMLText()
        parser.feed(content)
        content = "\n".join(parser.parts)
    return "\n".join(filter(None, [str(message.get("Subject", "")), str(message.get("From", "")), content]))


def _msg(path):
    handler = _package("extract_msg", "extract-msg", "https://pypi.org/project/extract-msg/")
    with handler.openMsg(str(path)) as message:
        return "\n".join(str(item) for item in (message.subject, message.sender, message.body) if item)


def read_document(path):
    path = Path(path).resolve(strict=True)
    readers = {".pdf": _pdf, ".docx": _docx, ".doc": _doc, ".xlsx": _xlsx, ".eml": _eml, ".msg": _msg}
    suffix = path.suffix.lower()
    try:
        if suffix in readers:
            return readers[suffix](path)
        if suffix in {".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp"}:
            return _ocr(path)
        if suffix in {".txt", ".md", ".markdown"}:
            return path.read_text(encoding="utf-8-sig")
    except (ElementTree.ParseError, KeyError) as error:
        raise ValueError("File không đúng cấu trúc của định dạng đã chọn.") from error
    except (OSError, ValueError):
        raise
    except Exception as error:
        raise ValueError(f"Công cụ đọc {suffix} chưa mở được file ({type(error).__name__}).") from error
    raise ValueError(f"Chưa hỗ trợ định dạng {suffix}.")


