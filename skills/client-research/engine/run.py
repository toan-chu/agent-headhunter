"""Publish a company brief from sourced facts into a private HTML or PPTX file."""

from shared.engine.export import export_brief
from shared.engine.workspace import key, private_path


def run(data, root):
    client = key(data["client"])
    title = data["title"].strip()
    facts = data["facts"]
    if not title or not isinstance(facts, list) or not facts:
        raise ValueError("Cần đúng tên công ty và ít nhất một phát hiện có nguồn.")
    format_name = data.get("format", "html")
    if format_name not in {"html", "pptx"}:
        raise ValueError("Chọn HTML hoặc PPTX.")
    target = private_path(root, "memory", "clients", client, f"research.{format_name}")
    export_brief(target, title, facts, data.get("questions", []))
    return {"file": target.relative_to(root.resolve()).as_posix(), "facts": len(facts)}

