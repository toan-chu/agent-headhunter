"""Keep private recruiting runs, draft rounds, approvals and lessons with a trace."""

import argparse
from datetime import datetime
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from uuid import uuid4

from . import cli
from .memory_io import _append, confirmed_notes
from .replies import NOT_CLEAR, affirms
from .sourcing import canonical_profile
from .workspace import atomic_output, key, private_path, read_json, workspace_lock, write_json


ROOT = Path(__file__).resolve().parents[1]
RUN_ID = re.compile(r"\d{8}-\d{4}_[a-z0-9_-]+_[a-z0-9_-]+")
RUN_AREAS = ("runs", "run")


def _now():
    return datetime.now().astimezone()


def _run(root, identifier):
    if not isinstance(identifier, str) or not RUN_ID.fullmatch(identifier) or len(identifier) > 160:
        raise ValueError("Mã run không hợp lệ.")
    for area in RUN_AREAS:
        expected = root.resolve() / area / identifier
        directory = private_path(root, area, identifier)
        if directory == expected and _run_path(directory, "state.json").is_file():
            return directory
    raise ValueError("Không tìm thấy run.")


def _run_path(directory, *parts):
    """Resolve the known children of a case without following path aliases."""
    path = directory.joinpath(*parts)
    if path.resolve() != path or not path.is_relative_to(directory):
        raise ValueError("Đường dẫn dữ liệu phải nằm trực tiếp trong ca.")
    return path


def _case_lock(root, identifier):
    """Serialize writes for the same case on both supported storage layouts."""
    digest = sha256(identifier.encode()).hexdigest()[:32]
    return workspace_lock(root, scope=f"case-{digest}")

def _trace(directory, event, **details):
    with _run_path(directory, "trace.md").open("a", encoding="utf-8", newline="\n") as output:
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


def _file_name(label):
    if not isinstance(label, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}", label):
        raise ValueError("Dùng tên file ngắn bằng chữ không dấu, số, dấu chấm hoặc gạch.")
    key(label.partition(".")[0].lower())
    if label.endswith("."):
        raise ValueError("Tên file không được kết thúc bằng dấu chấm.")
    return label


def _input(directory, root, entries):
    for item in entries:
        path = _run_path(directory, "input", _file_name(item["name"]))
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
    return _run_path(directory, "draft", f"lượt-{state['round']}")


def _result(directory, state, result=None):
    return {"run": directory.name, "path": str(directory), "state": state["status"],
            "round": state["round"], **(result or {})}


def _open_run(root, data):
    """Publish a new case only after its input and initial state are ready."""
    stamp = _now().strftime("%Y%m%d-%H%M")
    job = key(data.get("job", "chua-chot"))
    work = key(data["work"])
    base = f"{stamp}_{job}_{work}"
    opened = "teaching" if data.get("awaiting_teaching") else "working"
    state = {"schema_version": 1, "status": opened, "round": 1, "feedback": []}
    area = private_path(root, RUN_AREAS[0])
    with workspace_lock(root, scope="run-create"):
        area.mkdir(exist_ok=True)
        identifier = base
        collision = 1
        while any((root / folder / identifier).exists() or (root / folder / identifier).is_symlink()
                  for folder in RUN_AREAS):
            collision += 1
            identifier = f"{base}-{collision}"
        directory = area / identifier
        with TemporaryDirectory(prefix=".opening-", dir=area) as temporary:
            staged = Path(temporary).resolve() / "case"
            (staged / "input").mkdir(parents=True)
            _round(staged, state).mkdir(parents=True)
            _trace(staged, "Mở run", phase=opened, job=job, work=work)
            _input(staged, root, data.get("files", []))
            write_json(staged / "state.json", state)
            staged.rename(directory)
    return _result(directory, state)


def _draft_digest(directory):
    """Bind an approval to the exact files and contents offered for review."""
    snapshot = sha256()
    for item in sorted(directory.rglob("*"), key=lambda path: path.relative_to(directory).as_posix()):
        if item.resolve() != item or item.is_symlink():
            raise ValueError("Bản nháp chứa đường dẫn liên kết. Lưu nội dung thực trong ca trước khi duyệt.")
        if item.is_file():
            snapshot.update(item.relative_to(directory).as_posix().encode("utf-8") + b"\0")
            with item.open("rb") as source:
                snapshot.update(file_digest(source, "sha256").digest())
    return snapshot.hexdigest()


def _review_output(directory, state, state_file, reply):
    """Publish the reviewed draft and complete a previously interrupted approval."""
    output = _run_path(directory, "output")
    pending = state.get("publishing")
    expected = state.get("review_digest")
    draft = _round(directory, state)
    if output.exists() and not output.is_dir():
        raise ValueError("Đường dẫn kết quả phải là một thư mục của ca.")
    if pending and pending["round"] != state["round"]:
        raise ValueError("Lượt đang xuất không khớp với lượt nháp hiện tại.")
    changed = "Nội dung nháp đã thay đổi. Mở lượt sửa và trình lại để duyệt."
    if expected and _draft_digest(output if output.exists() else draft) != expected:
        if pending and not output.exists():
            state.pop("publishing")
            write_json(state_file, state)
        raise ValueError(changed)
    if not pending:
        if output.exists():
            raise ValueError("Đã có thư mục kết quả chưa khớp lượt duyệt. Giữ lại để người dùng kiểm tra.")
        state["publishing"] = {"round": state["round"], "reply": reply}
        write_json(state_file, state)
    if not output.exists():
        with TemporaryDirectory(prefix=".duyet-", dir=directory) as temporary:
            staged = Path(temporary) / "output"
            shutil.copytree(draft, staged)
            if expected and _draft_digest(staged) != expected:
                state.pop("publishing")
                write_json(state_file, state)
                raise ValueError(changed)
            staged.rename(output)
    _trace(directory, "User duyệt", reply=state.pop("publishing")["reply"], round=state["round"])
    state["status"] = "approved"
    return {"output": str(output)}


def command(root, action, data):
    """Open, inspect or change a private case through explicit actions."""
    root = root.resolve()
    if action == "new":
        return _open_run(root, data)

    directory = _run(root, data["run"])
    state_file = _run_path(directory, "state.json")
    with _case_lock(root, directory.name):
        state = read_json(state_file)
        if action == "status":
            return _result(directory, state)
        if action == "data_paths":
            files = {name: str(_run_path(directory, name))
                     for name in ("input", "draft", "output", "trace.md", "state.json")}
            return _result(directory, state, {"paths": files})
        round_actions = {"draft", "review", "approve", "correct", "reject"}
        if action in round_actions and "expected_round" in data:
            expected = data["expected_round"]
            if type(expected) is not int or expected != state["round"]:
                raise ValueError(f"Thao tác phải gắn với lượt nháp hiện tại ({state['round']}).")
            if action == "review" and state["status"] == "awaiting_review":
                return _result(directory, state)
            if action == "approve" and state["status"] == "approved" and affirms(_text(data["reply"]), "approve"):
                return _result(directory, state, {"output": str(_run_path(directory, "output"))})
        if state.get("publishing") and action != "approve":
            raise ValueError("Ca đang xuất kết quả đã duyệt. Hãy tiếp tục thao tác duyệt.")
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
            path = _run_path(_round(directory, state), name)
            text = _text(data["text"])
            if path.exists():
                if "expected_round" in data and path.read_bytes() == text.encode("utf-8"):
                    return _result(directory, state)
                raise ValueError("Bản nháp đã có tên đó trong lượt này.")
            with atomic_output(path) as temp:
                temp.write_text(text, encoding="utf-8", newline="\n")
            _trace(directory, "Lưu nháp", file=name, memory=data.get("memory_used", []), tools=data.get("tools", []))
        elif action == "review" and state["status"] == "working":
            draft = _round(directory, state)
            if not any(draft.iterdir()):
                raise ValueError("Cần bản nháp trước khi hỏi user duyệt.")
            state["review_digest"] = _draft_digest(draft)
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
                    state.pop("review_digest", None)
                    _round(directory, state).mkdir(exist_ok=True)
        elif action == "approve" and state["status"] == "awaiting_review":
            reply = _text(data["reply"])
            if not affirms(reply, "approve"):
                _trace(directory, "Chờ xác nhận rõ", reply=reply)
                return _result(directory, state, {"question": "Chị duyệt bản này hay muốn em sửa?"})
            if any(item.resolve() != item for item in _round(directory, state).rglob("*")):
                raise ValueError("Bản nháp chứa đường dẫn liên kết. Lưu nội dung thực vào run trước khi duyệt.")
            result = _review_output(directory, state, state_file, reply)
        elif action == "lessons" and not active:
            result["feedback"] = state["feedback"]
            result["question"] = "Chị xem lại các điểm đã sửa để chốt bài học muốn lưu."
        elif action == "propose_lesson" and not active:
            lesson = _text(data["text"])
            state["lesson"] = lesson
            _trace(directory, "Bài học đề xuất", lesson=lesson)
        elif action == "confirm_lesson" and not active and state.get("lesson"):
            reply = _text(data["reply"])
            if not affirms(reply):
                raise ValueError(f"Chờ user xác nhận bài học. {NOT_CLEAR}")
            memory = private_path(root, "memory")
            path = "me/lessons.md"
            source_run = _run_path(directory, "trace.md").relative_to(root).as_posix()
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
    """Run one skill and save its inputs, receipts and results for this draft."""
    identifier = payload["run"]
    directory = _run(root, identifier)
    with _case_lock(root, identifier):
        state = read_json(_run_path(directory, "state.json"))
        if state["status"] != "working":
            raise ValueError("Chỉ chạy skill khi run đang xử lý. Xong lượt dạy hoặc xử lý phản hồi trước.")
        round_dir = _round(directory, state)
        original = {field: value for field, value in payload.items()
                    if field not in {"run", "memory_used", "request_id"} and not field.startswith("_")}
        request_id = payload.get("request_id")
        step = f"{name}-{uuid4().hex[:8]}"
        if request_id is not None:
            token = key(request_id)
            digest = sha256(f"{state['round']}:{name}:{token}".encode()).hexdigest()[:24]
            step = f"{name}-{digest}"
        request_file = _run_path(directory, "input", f"{step}.json")
        result_file = _run_path(round_dir, f"{step}.json")
        if request_id is not None and request_file.is_file():
            if read_json(request_file) != original:
                raise ValueError("Mã yêu cầu đã dùng cho một đầu vào khác trong lượt này.")
            if result_file.is_file():
                recorded = read_json(result_file)
                for field in _artifact_fields(name, recorded):
                    recorded[field] = _run_path(round_dir, recorded[field]).relative_to(root.resolve()).as_posix()
                return {**recorded, "run": identifier}
        write_json(request_file, original)
        _trace(directory, "Chạy skill", skill=name, tool=f"run_skill {name}", input=f"{step}.json",
               memory=payload.get("memory_used", []), round=state["round"])
        try:
            result = operation({**original, "_run_dir": (round_dir / step).relative_to(directory.parent).as_posix()}, root)
        except (KeyError, TypeError, ValueError, OSError, RuntimeError) as error:
            _trace(directory, "Skill dừng", skill=name, error=str(error))
            raise
        stored = dict(result)
        for field in _artifact_fields(name, result):
            artifact = (root / result[field]).resolve(strict=True)
            if not artifact.is_relative_to(round_dir):
                raise ValueError("Kết quả file phải nằm trong thư mục nháp.")
            stored[field] = artifact.relative_to(round_dir).as_posix()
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
        write_json(result_file, stored)
        return {**result, "run": identifier}


def _artifact_fields(name, result):
    """Select returned paths that must stay portable when a draft is published."""
    return [field for field in ("file", "zip")
            if name in {"client-research", "case-debrief"} and result.get(field)]


def skill_artifact(root, payload, filename, *legacy):
    """Find a generated artifact inside the owning draft or private memory."""
    if "_run_dir" in payload:
        identifier, *parts = Path(payload["_run_dir"]).parts
        directory = _run(root, identifier)
        return _run_path(directory, *parts, filename)
    return private_path(root, "memory", *legacy, filename)


def main():
    cli.setup()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action")
    args = parser.parse_args()
    try:
        print(json.dumps(command(ROOT, args.action, cli.load_json()), ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
