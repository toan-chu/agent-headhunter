"""Validate and import private community learning packs from directories or ZIP files."""

import argparse
from datetime import date
import json
from pathlib import Path
import re
import tempfile
from zipfile import BadZipFile, ZipFile

from .cli import setup
from .memory_io import append_note


MAX_BYTES = 10 * 1024**2
MAX_FILES = 64
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
RESERVED = {"con", "prn", "aux", "nul", *(f"{stem}{i}" for stem in ("com", "lpt") for i in range(10))}
MANIFEST_KEYS = {"format_version", "name", "date", "language", "niche", "content_types"}
ROOT = Path(__file__).resolve().parents[2]


def _slug(value):
    return isinstance(value, str) and SLUG.fullmatch(value) and value not in RESERVED


def validate_pack(manifest, notes):
    if not isinstance(manifest, dict) or set(manifest) != MANIFEST_KEYS:
        raise ValueError("Manifest gói thiếu trường hoặc có trường không hỗ trợ.")
    if type(manifest["format_version"]) is not int or manifest["format_version"] != 1:
        raise ValueError("Phiên bản gói phải là 1.")
    if not _slug(manifest["name"]):
        raise ValueError("Tên gói phải là mã chữ thường không dấu.")
    if not isinstance(manifest["date"], str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", manifest["date"]):
        raise ValueError("Ngày gói phải theo YYYY-MM-DD.")
    date.fromisoformat(manifest["date"])
    if manifest["language"] not in ("vi", "en"):
        raise ValueError("Ngôn ngữ gói phải là vi hoặc en.")
    types = manifest["content_types"]
    if not isinstance(types, list) or not types or not all(_slug(item) for item in types):
        raise ValueError("Cần danh sách loại nội dung viết dưới dạng mã.")
    if not isinstance(manifest["niche"], str) or not manifest["niche"].strip():
        raise ValueError("Cần mô tả ngách nghề.")
    if not notes or len(notes) >= MAX_FILES:
        raise ValueError("Gói cần từ 1 đến 63 file Markdown.")
    for name, text in notes.items():
        if not isinstance(name, str) or not name.endswith(".md") or not _slug(name[:-3]):
            raise ValueError("Gói chỉ nhận tên file Markdown nằm cùng cấp với manifest.")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("File Markdown của gói phải có nội dung.")
    total = len(json.dumps(manifest, ensure_ascii=False).encode("utf-8"))
    total += sum(len(text.encode("utf-8")) for text in notes.values())
    if total > MAX_BYTES:
        raise ValueError("Gói vượt quá 10 MiB nội dung.")


def _entries(source):
    if source.is_dir():
        paths = list(source.iterdir())
        if any(path.is_symlink() or not path.is_file() for path in paths):
            raise ValueError("Gói thư mục chỉ chứa file cùng cấp.")
        if len(paths) > MAX_FILES or sum(path.stat().st_size for path in paths) > MAX_BYTES:
            raise ValueError("Gói vượt giới hạn kích thước.")
        return {path.name: path.read_bytes() for path in paths}

    if source.suffix.lower() != ".zip":
        raise ValueError("Chọn thư mục gói hoặc file ZIP.")
    with ZipFile(source) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_FILES or sum(item.file_size for item in entries) > MAX_BYTES:
            raise ValueError("Gói vượt giới hạn kích thước.")
        if len({item.filename for item in entries}) != len(entries) or any(item.is_dir() for item in entries):
            raise ValueError("ZIP có thư mục hoặc tên file trùng nhau.")
        # Each member is read as data. No ZIP entry is extracted to disk.
        return {item.filename: archive.read(item) for item in entries}


def import_pack(source, memory_root):
    entries = _entries(Path(source))
    if "manifest.json" not in entries:
        raise ValueError("Không tìm thấy manifest.json trong gói.")
    manifest = json.loads(entries.pop("manifest.json").decode("utf-8"))
    notes = {name: data.decode("utf-8") for name, data in entries.items()}
    validate_pack(manifest, notes)
    memory = Path(memory_root).resolve()
    community = memory / "community"
    if community.resolve() != community:
        raise ValueError("Thư mục community phải nằm trực tiếp trong memory.")
    target = community / manifest["name"]
    if target.exists() or target.is_symlink():
        raise FileExistsError("Đã có gói cùng tên trong memory.")
    community.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=community) as temporary:
        staged = Path(temporary) / manifest["name"]
        staged.mkdir()
        (staged / "manifest.json").write_text(
            json.dumps({**manifest, "source": "community"}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        for name, text in notes.items():
            append_note(staged, name, text, source="community", on=date.fromisoformat(manifest["date"]))
        staged.rename(target)
    return target


def main():
    setup()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("import",))
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    try:
        print(import_pack(args.package, ROOT / "memory"))
    except (OSError, ValueError, RuntimeError, BadZipFile) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

