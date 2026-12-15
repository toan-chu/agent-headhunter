"""Read private Markdown and append dated notes or learning records with provenance."""

import argparse
from datetime import date, datetime
import json
from pathlib import Path
from urllib.parse import quote

from . import cli
from .replies import NOT_CLEAR, affirms
from .workspace import atomic_output, private_path, workspace_lock


SOURCES = ("user-xác-nhận", "agent-suy-ra", "tự-học", "community")
STATUS_SKILLS = {"outreach", "candidate-match", "portal-sourcing"}
ROOT = Path(__file__).resolve().parents[1]
TOPICS = {
    "profile": ("Hồ sơ làm việc", "Ngách, vùng, vị trí, nguồn hồ sơ và công cụ đã xác nhận."),
    "process": ("Quy trình tuyển", "Các bước và cách xử lý đã được người dùng xác nhận."),
    "sourcing": ("Cách tìm hồ sơ", "Thứ tự nguồn, bản đồ thị trường và dấu hiệu tìm kiếm."),
    "screening": ("Cách sàng lọc", "Dấu hiệu bằng chứng, câu hỏi và cách đánh giá hồ sơ."),
    "templates": ("Mẫu tiếp cận", "Mẫu nhắn và quy tắc trao đổi do người dùng dạy."),
    "lessons": ("Bài học đã lưu", "Điều rút ra từ các ca đã làm và ghi chú nghề."),
    "hard-rules": ("Quy tắc tuyển dụng", "Giới hạn được người dùng xác nhận cho phạm vi tương ứng."),
    "status": ("Trạng thái skill", "Những lần chuyển giữa học và tự chạy đã được ghi nhận."),
}
INDEX = "MEMORY.md"
INDEX_LIMIT = 100


def _memory_file(memory_root, filename):
    root = Path(memory_root)
    path = root / filename
    resolved_root = root.resolve()
    resolved = path.resolve()
    if not resolved.is_relative_to(resolved_root) or resolved.suffix.lower() != ".md":
        raise ValueError("Choose a Markdown file inside memory/.")
    return resolved


def read_memory(memory_root, filename):
    return _memory_file(memory_root, filename).read_text(encoding="utf-8")


def confirmed_notes(path):
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            fields = line.split(" | ", 2)
            if len(fields) != 3 or not fields[0].startswith("- ") or fields[1] != "user-xác-nhận":
                continue
            try:
                date.fromisoformat(fields[0][2:])
            except ValueError:
                continue
            try:
                record = json.loads(fields[2])
            except ValueError:
                record = {"text": fields[2]}
            if isinstance(record, dict) and record.get("superseded") is not True:
                yield record


def screening_guidance(root: Path) -> dict[str, list[str]]:
    """Read the current confirmed evidence terms by screening criterion."""
    path = private_path(root, "memory", "me", "screening.md")
    accepted = {}
    for record in confirmed_notes(path):
        try:
            known = json.loads(record.get("text", ""))
        except (TypeError, ValueError):
            continue
        if not isinstance(known, dict) or not isinstance(known.get("criterion"), str):
            continue
        terms = known.get("terms", [])
        if isinstance(terms, list) and all(isinstance(term, str) and term.strip() for term in terms):
            accepted[known["criterion"].casefold()] = terms
    return accepted


def _write_markdown(path, text):
    """Replace one private Markdown document without exposing incomplete writes."""
    with atomic_output(path) as temporary:
        temporary.write_text(text, encoding="utf-8", newline="\n")


def _topic_details(relative):
    """Use a known topic description or a neutral caption for another topic."""
    if relative.parts[0] == "recipes":
        return relative.stem, "Công thức thao tác trên nguồn đã xác nhận."
    return TOPICS.get(relative.stem, (relative.stem, "Ghi chú và quyết định đã ghi trong chủ đề."))


def _add_index_entry(path, relative, name, description):
    """Add one topic link without modifying the user's existing index content."""
    text = path.read_text(encoding="utf-8") if path.is_file() else "# Mục lục trí nhớ\n"
    raw = relative.as_posix()
    encoded = quote(raw, safe="/")
    if f"]({encoded})" in text or f"]({raw})" in text or len(text.splitlines()) >= INDEX_LIMIT:
        return
    content = text.rstrip("\n")
    _write_markdown(path, f"{content}\n- [{name}]({encoded}) — {description}\n")


def _record_line(source, on, payload):
    """Format a private note using the existing provenance format."""
    return f"- {on} | {source} | {json.dumps(payload, ensure_ascii=False)}"


def _refresh_topic(lines, payload, replace_keys):
    """Mark older matching facts as historical while keeping their exact content."""
    matches = []
    for number, line in enumerate(lines):
        fields = line.split(" | ", 2)
        if len(fields) != 3 or not fields[0].startswith("- ") or fields[1] != "user-xác-nhận":
            continue
        prefix, source, raw = fields
        try:
            record = json.loads(raw)
            date.fromisoformat(prefix[2:])
        except ValueError:
            continue
        if (isinstance(record, dict) and record.get("superseded") is not True
                and all(record.get(key) == payload[key] for key in replace_keys)):
            matches.append((number, prefix[2:], source, record))
    if len(matches) == 1 and matches[0][3] == payload:
        return False
    for number, on, source, record in matches:
        lines[number] = _record_line(source, on, {**record, "superseded": True})
    return True


def _append(memory_root, filename, source, on, payload, *, interview=False, replace_keys=()):
    """Write a note and register its topic under the same memory write lock."""
    path = _memory_file(memory_root, filename)
    root = Path(memory_root).resolve()
    relative = path.relative_to(root)
    if relative.parts[0].casefold() == "source" or (
        len(relative.parts) == 1 and relative.name.casefold() in {"readme.md", INDEX.casefold()}
    ):
        raise ValueError("Source documents, the memory guide and the generated index are read-only.")
    if relative.name.casefold() == "hard-rules.md" and not interview:
        raise ValueError("Ghi luật cứng qua memory-interview với phạm vi và xác nhận của user.")

    with workspace_lock(root.parent, scope="memory"):
        content = path.read_text(encoding="utf-8") if path.is_file() else ""
        topic = relative.parts[0] not in {"inbox", "share", "community"}
        if topic:
            index = _memory_file(root, INDEX)
            if index != root / INDEX:
                raise ValueError("Mục lục trí nhớ phải nằm trực tiếp trong memory/.")
            name, description = _topic_details(relative)
            if not content.startswith("---\n"):
                header = [
                    "---", f"name: {json.dumps(name, ensure_ascii=False)}",
                    f"description: {json.dumps(description, ensure_ascii=False)}", "---", "",
                ]
                content = "\n".join(header) + "\n" + content
        lines = content.splitlines()
        if not replace_keys or _refresh_topic(lines, payload, replace_keys):
            lines.append(_record_line(source, on.isoformat(), payload))
        _write_markdown(path, "\n".join(lines) + "\n")
        if topic:
            _add_index_entry(index, relative, name, description)


def append_note(memory_root, filename, text, *, source, on=None):
    if source not in SOURCES:
        raise ValueError("Use one of the four memory sources.")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("A memory note cannot be empty.")
    if on is not None and type(on) is not date:
        raise ValueError("Use a calendar date for a memory note.")
    _append(memory_root, filename, source, on or date.today(), {"text": text})


def _record_hard_rule(memory_root, filename, category, text, reply):
    if not affirms(reply, "rule"):
        raise ValueError(f"Đọc lại quy tắc. {NOT_CLEAR}")
    _append(memory_root, filename, "user-xác-nhận", date.today(),
            {"text": f"{category}: {text}", "user_reply": reply}, interview=True)


def record_status(memory_root, filename, status, *, user_reply=None, at=None):
    path = _memory_file(memory_root, filename)
    parts = path.relative_to(Path(memory_root).resolve()).parts
    recipe = len(parts) == 2 and parts[0] == "recipes"
    skill = len(parts) == 3 and parts[0] == "skills" and parts[1] in STATUS_SKILLS and parts[2] == "status.md"
    if not (recipe or skill):
        raise ValueError("Store status in a recipe or a tracked skill's status.md.")
    if status not in ("learning", "graduated"):
        raise ValueError("Status must be learning or graduated.")
    if status == "graduated" and (
        not isinstance(user_reply, str) or user_reply.strip().casefold() not in {"graduate", "a. graduate"}
    ):
        raise ValueError("Hãy hỏi lại để user chọn rõ Graduate hoặc A. Graduate.")
    if at is None and status == "learning":
        at = datetime.now().astimezone()
    if not isinstance(at, datetime) or at.utcoffset() is None:
        raise ValueError("A status record requires a time with its UTC offset.")

    record = {"status": status, "at": at.isoformat()}
    source = "tự-học"
    if status == "graduated":
        source = "user-xác-nhận"
        record["user_reply"] = user_reply
    _append(memory_root, filename, source, at.date(), record)


def main():
    cli.setup()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("read").add_argument("file")
    append = commands.add_parser("append", help="Read a JSON string from standard input.")
    append.add_argument("file")
    append.add_argument("--source", choices=SOURCES, required=True)
    append.add_argument("--on", type=date.fromisoformat)
    status = commands.add_parser("status", help="For graduation, read the exact reply as a JSON string from stdin.")
    status.add_argument("file")
    status.add_argument("value", choices=("learning", "graduated"))
    status.add_argument("--at", type=datetime.fromisoformat)
    args = parser.parse_args()
    root = ROOT / "memory"
    try:
        if args.command == "read":
            print(read_memory(root, args.file), end="")
        elif args.command == "append":
            append_note(root, args.file, cli.load_json(), source=args.source, on=args.on)
        else:
            reply = cli.load_json() if args.value == "graduated" else None
            record_status(root, args.file, args.value, user_reply=reply, at=args.at)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
