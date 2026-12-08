"""Read private Markdown and append dated notes or learning records with provenance."""

import argparse
from datetime import date, datetime
import json
from pathlib import Path
import sys


SOURCES = ("user-xác-nhận", "agent-suy-ra", "tự-học", "community")
STATUS_SKILLS = {"outreach", "candidate-match", "portal-sourcing"}
CONFIRMED = {"đúng", "xác nhận", "correct", "confirm", "yes"}
ROOT = Path(__file__).resolve().parents[2]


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
            if isinstance(record, dict):
                yield record


def _append(memory_root, filename, source, on, payload, *, interview=False):
    path = _memory_file(memory_root, filename)
    relative = path.relative_to(Path(memory_root).resolve())
    if relative.parts[0].casefold() == "source" or (
        len(relative.parts) == 1 and relative.name.casefold() == "readme.md"
    ):
        raise ValueError("Source documents and the public memory guide are read-only.")
    if relative.name.casefold() == "hard-rules.md" and not interview:
        raise ValueError("Ghi luật cứng qua memory-interview với phạm vi và xác nhận của user.")
    path.parent.mkdir(parents=True, exist_ok=True)
    record = f"- {on.isoformat()} | {source} | {json.dumps(payload, ensure_ascii=False)}\n"
    with path.open("a+b") as output:
        # Separate a pre-existing Markdown paragraph even if it lacks a final newline.
        if output.tell():
            output.seek(-1, 2)
            if output.read(1) != b"\n":
                record = "\n" + record
        output.write(record.encode("utf-8"))


def append_note(memory_root, filename, text, *, source, on=None):
    if source not in SOURCES:
        raise ValueError("Use one of the four memory sources.")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("A memory note cannot be empty.")
    if on is not None and type(on) is not date:
        raise ValueError("Use a calendar date for a memory note.")
    _append(memory_root, filename, source, on or date.today(), {"text": text})


def _record_hard_rule(memory_root, filename, category, text, reply):
    if not isinstance(reply, str) or reply.strip().casefold() not in CONFIRMED:
        raise ValueError("Đọc lại quy tắc và chờ user xác nhận rõ.")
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
    # Pipes use UTF-8 on both platforms, including Windows terminals.
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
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
            append_note(root, args.file, json.load(sys.stdin), source=args.source, on=args.on)
        else:
            reply = json.load(sys.stdin) if args.value == "graduated" else None
            record_status(root, args.file, args.value, user_reply=reply, at=args.at)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

