"""Keep private recruiting runs, draft rounds, approvals and lessons with a trace."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from .memory_io import CONFIRMED, _append, confirmed_notes
from .sourcing import canonical_profile
from .workspace import atomic_output, key, private_path, read_json, workspace_lock, write_json


ROOT = Path(__file__).resolve().parents[2]
RUN_ID = re.compile(r"\d{8}-\d{4}_[a-z0-9_-]+_[a-z0-9_-]+")
APPROVALS = {"đạt", "ok", "duyệt", "ok làm đi", "đồng ý", "approved", "approve"}
SKILLS = {
    "jd-intake": "Bảng tiêu chí đã chốt nếu có",
    "cv-reader": "Chỉ mục hồ sơ ứng viên",
    "candidate-match": "Bảng tiêu chí, chỉ mục ứng viên và cách sàng lọc",
    "blind-profile": "Hồ sơ ứng viên đã gộp",
    "outreach": "Mẫu tiếp cận do user chỉ định",
    "client-research": "Ngữ cảnh client và nguồn do user chỉ định",
    "web-sourcing": "Bảng tiêu chí, tam giác tìm nguồn và chỉ mục hồ sơ",
    "portal-sourcing": "Hồ sơ làm việc, recipe trang và chỉ mục hồ sơ",
    "pipeline": "Sổ tiến độ và chỉ mục hồ sơ",
    "case-debrief": "Bài học hoặc ghi chú do user chỉ định",
}


def _now():
    return datetime.now().astimezone()


def _run(root, identifier):
    if not isinstance(identifier, str) or not RUN_ID.fullmatch(identifier) or len(identifier) > 160:
        raise ValueError("Mã run không hợp lệ.")
    directory = private_path(root, "run", identifier)
    if directory != root.resolve() / "run" / identifier or not (directory / "state.json").is_file():
        raise ValueError("Không tìm thấy run.")
    return directory


def _trace(directory, event, **details):
    with (directory / "trace.md").open("a", encoding="utf-8", newline="\n") as output:
        output.write(f"\n## {_now().isoformat(timespec='seconds')} · {event}\n")
        for name, value in details.items():
            if isinstance(value, str):
                output.write(f"\n{name}\n\n{value}\n")
            else:
                output.write(f"\n{name} · {json.dumps(value, ensure_ascii=False)}\n")


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Cần nội dung nguyên văn từ user.")
    return value


def _reply(value):
    return " ".join(_text(value).casefold().split()).rstrip(".!")


def _file_name(label):
    if not isinstance(label, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}", label):
        raise ValueError("Dùng tên file ngắn bằng chữ không dấu, số, dấu chấm hoặc gạch.")
    key(label.partition(".")[0].lower())
    if label.endswith("."):
        raise ValueError("Tên file không được kết thúc bằng dấu chấm.")
    return label


def _input(directory, root, entries):
    for item in entries:
        path = directory / "input" / _file_name(item["name"])
        if path.exists() or path.is_symlink():
            raise ValueError(f"Run đã có đầu vào {path.name}. Dùng tên khác khi bổ sung.")
        if ("text" in item) == ("path" in item):
            raise ValueError("Mỗi đầu vào cần một đoạn text hoặc đường dẫn file.")
        with atomic_output(path) as temp:
            if "text" in item:
                temp.write_text(_text(item["text"]), encoding="utf-8")
            else:
                source = (root / item["path"]).resolve(strict=True)
                if not source.is_file():
                    raise ValueError("Chọn một file đính kèm.")
                shutil.copyfile(source, temp)
        _trace(directory, "Nhận đầu vào", file=path.name)


def _round(directory, state):
    return directory / "draft" / f"lượt-{state['round']}"


def _result(directory, state, result=None):
    return {"run": directory.name, "path": str(directory), "state": state["status"],
            "round": state["round"], **(result or {})}


def command(root, action, data):
    root = root.resolve()
    if action == "new":
        stamp, job, work = _now().strftime("%Y%m%d-%H%M"), key(data.get("job", "chua-chot")), key(data["work"])
        base = f"{stamp}_{job}_{work}"
        area = private_path(root, "run")
        area.mkdir(exist_ok=True)
        directory = private_path(root, "run", base)
        collision = 1
        while True:
            try:
                directory.mkdir()
                break
            except FileExistsError:
                collision += 1
                directory = private_path(root, "run", f"{base}-{collision}")
        state = {"status": "teaching" if data.get("awaiting_teaching") else "working", "round": 1, "feedback": []}
        (directory / "input").mkdir()
        _round(directory, state).mkdir(parents=True)
        write_json(directory / "state.json", state)
        _trace(directory, "Mở run", phase=state["status"], job=job, work=work)
        with workspace_lock(root, scope="runs"):
            _input(directory, root, data.get("files", []))
        return _result(directory, state)

    directory = _run(root, data["run"])
    state_file = directory / "state.json"
    with workspace_lock(root, scope="runs"):
        state = read_json(state_file)
        if action == "status":
            return _result(directory, state)
        active = state["status"] != "approved"
        result = {}
        if action == "input" and state["status"] in {"teaching", "working", "awaiting_feedback"}:
            _input(directory, root, data["files"])
        elif action == "resume" and state["status"] == "teaching":
            reply = _text(data["reply"])
            state["status"] = "working"
            _trace(directory, "Tiếp tục xử lý", reply=reply)
        elif action == "draft" and state["status"] == "working":
            name = _file_name(data["name"])
            path = _round(directory, state) / name
            if path.exists():
                raise ValueError("Bản nháp đã có tên đó trong lượt này.")
            with atomic_output(path) as temp:
                temp.write_text(_text(data["text"]), encoding="utf-8")
            _trace(directory, "Lưu nháp", file=name, memory=data.get("memory_used", []), tools=data.get("tools", []))
        elif action == "review" and state["status"] == "working":
            if not any(_round(directory, state).iterdir()):
                raise ValueError("Cần bản nháp trước khi hỏi user duyệt.")
            state["status"] = "awaiting_review"
            _trace(directory, "Mời user duyệt", round=state["round"])
        elif action in {"reject", "correct"} and active:
            if action == "reject" and state["status"] not in {"awaiting_review", "awaiting_feedback"}:
                raise ValueError("Chỉ từ chối khi đang xem bản nháp.")
            reply = _text(data["reply"])
            change = data.get("change")
            if change is not None:
                _text(change)
            _trace(directory, "Phản hồi user", reply=reply, change=change)
            state["feedback"].append({"reply": reply, "change": change})
            if state["status"] != "teaching":
                if action == "reject" and change is None:
                    state["status"] = "awaiting_feedback"
                    result["question"] = "Chị muốn em sửa gì, và vì sao?"
                elif state["status"] in {"awaiting_review", "awaiting_feedback"} or any(_round(directory, state).iterdir()):
                    state["status"] = "working"
                    state["round"] += 1
                    _round(directory, state).mkdir(exist_ok=True)
        elif action == "approve" and state["status"] == "awaiting_review":
            reply = _text(data["reply"])
            if _reply(reply) not in APPROVALS:
                _trace(directory, "Chờ xác nhận rõ", reply=reply)
                return _result(directory, state, {"question": "Chị duyệt bản này hay muốn em sửa?"})
            output = directory / "output"
            if not output.exists():
                if any(item.is_symlink() for item in _round(directory, state).rglob("*")):
                    raise ValueError("Bản nháp chứa đường dẫn liên kết. Lưu nội dung thực vào run trước khi duyệt.")
                with TemporaryDirectory(prefix=".duyet-", dir=directory) as temporary:
                    staged = Path(temporary) / "output"
                    shutil.copytree(_round(directory, state), staged)
                    staged.rename(output)
            state["status"] = "approved"
            _trace(directory, "User duyệt", reply=reply, round=state["round"])
            result["output"] = str(output)
        elif action == "lessons" and not active:
            result["feedback"] = state["feedback"]
            result["question"] = "Chị xem lại các điểm đã sửa để chốt bài học muốn lưu."
        elif action == "propose_lesson" and not active:
            lesson = _text(data["text"])
            state["lesson"] = lesson
            _trace(directory, "Bài học đề xuất", lesson=lesson)
        elif action == "confirm_lesson" and not active and state.get("lesson"):
            reply = data["reply"]
            if _reply(reply) not in CONFIRMED:
                raise ValueError("Chờ user xác nhận bài học.")
            memory = private_path(root, "memory")
            path = "me/lessons.md"
            source_run = f"run/{directory.name}/trace.md"
            details = {"text": state["lesson"], "run": source_run, "user_reply": reply}
            with workspace_lock(root):
                exists = any(row.get("run") == source_run and row.get("text") == details["text"]
                             for row in confirmed_notes(memory / path))
                if not exists:
                    _append(memory, path, "user-xác-nhận", _now().date(), details)
            _trace(directory, "User xác nhận bài học", reply=reply, lesson=details["text"])
            result["saved"] = f"memory/{path}"
        elif action == "trace" and active:
            _trace(directory, "Ghi bước làm", detail=_text(data["text"]),
                   memory=data.get("memory_used", []), tools=data.get("tools", []))
        else:
            raise ValueError(f"Không thể dùng {action} khi run đang ở trạng thái {state['status']}.")
        write_json(state_file, state)
        return _result(directory, state, result)


def run_in_context(root, name, payload, operation):
    identifier = payload["run"]
    directory = _run(root, identifier)
    with workspace_lock(root, scope="runs"):
        state = read_json(directory / "state.json")
        if state["status"] != "working":
            raise ValueError("Chỉ chạy skill khi run đang xử lý. Xong lượt dạy hoặc xử lý phản hồi trước.")
        round_dir = _round(directory, state)
        step = f"{name}-{uuid4().hex[:8]}"
        original = {field: value for field, value in payload.items()
                    if field not in {"run", "memory_used"} and not field.startswith("_")}
        write_json(directory / "input" / f"{step}.json", original)
        _trace(directory, "Chạy skill", skill=name, tool=f"run_skill {name}", input=f"{step}.json",
               memory=payload.get("memory_used", [SKILLS[name]]), round=state["round"])
        try:
            result = operation({**original, "_run_dir": (round_dir / step).relative_to(root.resolve() / "run").as_posix()}, root)
        except (KeyError, TypeError, ValueError, OSError, RuntimeError) as error:
            _trace(directory, "Skill dừng", skill=name, error=str(error))
            raise
        stored = dict(result)
        for field in ("file", "zip"):
            filename = result.get(field)
            if filename and name in {"client-research", "case-debrief"}:
                artifact = (root / filename).resolve(strict=True)
                if not artifact.is_relative_to(round_dir):
                    raise ValueError("Kết quả file phải nằm trong thư mục nháp.")
                stored[field] = artifact.relative_to(round_dir).as_posix()
        write_json(round_dir / f"{step}.json", stored)
        if name in {"cv-reader", "portal-sourcing", "web-sourcing"} and result.get("results"):
            summary = round_dir / "sourcing.json"
            leads = read_json(summary, {})
            for row in result["results"]:
                identity = row.get("candidate") or canonical_profile(row.get("url"))
                if identity:
                    group = leads.setdefault(identity, [])
                    if row not in group:
                        group.append(row)
            write_json(summary, leads)
        _trace(directory, "Kết quả nháp", skill=name, file=f"{step}.json",
               state=result.get("state"), metrics=result.get("session"))
        return {**result, "run": identifier}


def skill_artifact(root, payload, filename, *legacy):
    if "_run_dir" in payload:
        return private_path(root, "run", *Path(payload["_run_dir"]).parts, filename)
    return private_path(root, "memory", *legacy, filename)


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action")
    args = parser.parse_args()
    try:
        print(json.dumps(command(ROOT, args.action, json.load(sys.stdin)), ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
