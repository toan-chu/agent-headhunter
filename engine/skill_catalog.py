"""Discover Agent Skills from their checked-in metadata."""

import json
from pathlib import Path
import re


_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def _metadata(path: Path) -> dict[str, str]:
    """Read the repository's single-line skill name and description fields."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"{path}: thiếu phần metadata bắt đầu bằng ---.")

    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line == "---":
            break
        key, _, value = line.partition(":")
        if key not in {"name", "description"}:
            continue
        if key in fields or not value.strip():
            raise ValueError(f"{path}: trường {key} phải có một giá trị.")
        value = value.strip()
        if value.startswith('"'):
            value = json.loads(value)
        if value in {">", "|", ">-", "|-"}:
            raise ValueError(f"{path}: trường {key} cần nằm trên một dòng.")
        fields[key] = value
    else:
        raise ValueError(f"{path}: thiếu dấu --- đóng phần metadata.")

    return fields


def discover_skills(root: Path) -> list[dict[str, str]]:
    """Return listed skills with validated names and descriptions, sorted by name."""
    directory = root.resolve() / "skills"
    if directory.resolve() != directory:
        raise ValueError("Thư mục skills không được là đường dẫn liên kết.")

    skills = []
    for path in sorted(directory.glob("*/SKILL.md")):
        if path.resolve() != path:
            raise ValueError(f"{path}: skill không được là đường dẫn liên kết.")

        fields = _metadata(path)
        name = fields.get("name", "")
        description = fields.get("description", "")
        if name != path.parent.name or len(name) > 64 or not _NAME.fullmatch(name):
            raise ValueError(f"{path}: tên skill phải trùng tên thư mục và theo chuẩn Agent Skills.")
        if not description.strip() or len(description) > 1024:
            raise ValueError(f"{path}: mô tả skill cần có từ 1 đến 1024 ký tự.")
        skills.append({"name": name, "description": description})
    return skills
