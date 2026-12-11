"""Open a recruiting case, prepare evidence and resume at the next safe step."""

import argparse
from datetime import date
from importlib import import_module
import json
from pathlib import Path
import re
import sys
from typing import Any

from . import cli
from .replies import affirms
from .run_log import command
from .run_skill import run_skill
from .workspace import key, read_json, workspace_lock, write_json


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = import_module("skills.headhunt-case.scripts.evidence")
VERSION = 1
RESULT = "shortlist.json"
STAGES = ("sourced", "contacted", "screening", "shortlisted", "interview",
          "reference_check", "offer", "joined", "guarantee", "closed")
LIMIT = 100
PERSONAL_FILTER = re.compile(
    r"\b(?:giới tính|chủng tộc|tôn giáo|tình trạng hôn nhân|tình trạng mang thai|"
    r"date of birth|marital status|pregnancy status|ethnicity)\b"
    r"|\b(?:tuổi(?: tác)?|age)\s*(?:từ|dưới|trên|under|over|between|[:<>=]|\d)", re.I
)


def _text(value: Any, field: str, *, limit: int = 100_000) -> str:
    """Validate a bounded, required text field."""
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{field} cần có nội dung và tối đa {limit} ký tự.")
    return value.strip()


def _response(state: dict, case: dict, **extra: Any) -> dict:
    """Return a compact status and tell the agent what to do next."""
    scorecard = case.get("scorecard", {})
    needs_criteria = not scorecard.get("criteria")
    request = "ok"
    next_step = "Xem tiến độ hoặc ghi một mốc người dùng đã báo."
    approval = None
    identifier, version = state["run"], case.get("criteria_version", 0)
    if state["state"] == "teaching":
        request, next_step = "needs_input", "Tiếp tục ca đang chờ từ luồng cũ trước khi làm bước tiếp theo."
    elif state["state"] == "awaiting_review":
        request, next_step = "needs_review", "Trình lượt nháp hiện tại cho người dùng."
        approval = f"python -B -m engine.case approve {identifier} shortlist {state['round']}"
    elif state["state"] == "awaiting_feedback":
        request, next_step = "needs_input", "Ghi phần người dùng yêu cầu sửa."
    elif state["state"] == "working":
        if needs_criteria:
            request, next_step = "needs_input", "Làm rõ tiêu chí bắt buộc và điểm cộng bằng bước intake."
        elif case.get("approved_criteria") != version:
            request, next_step = "needs_review", "Trình bảng tiêu chí để người dùng chốt."
            approval = f"python -B -m engine.case approve {identifier} criteria {version}"
        elif not _eligible(case):
            request, next_step = "needs_input", "Lập hướng tìm hoặc nhập hồ sơ từ nguồn người dùng cho phép."
        elif not case.get("prepared"):
            next_step = "Chạy bước prepare để đối chiếu hồ sơ và soạn nháp."
        else:
            next_step = "Mở lượt duyệt bằng review khi bản nháp sẵn sàng trình người dùng."
    return {**state, "status": request, "job": case["job"], "client": case["client"],
            "criteria_version": version,
            "criteria_approved": bool(version and case.get("approved_criteria") == version),
            "profile_count": len(case["profile_ids"]), "eligible_count": len(_eligible(case)), "next_step": next_step,
            **({"approval_command": approval} if approval else {}), **extra}


def _run_area(root: Path, state: dict) -> Path:
    """Validate the run directory returned by the run log."""
    directory = Path(state["path"])
    if directory.resolve() != directory or directory.parent not in (root / "runs", root / "run"):
        raise ValueError("Thư mục ca nằm ngoài workspace.")
    return directory


def _file(directory: Path, *parts: str) -> Path:
    """Use a canonical case-relative file without following redirected paths."""
    target = directory.joinpath(*parts)
    if target.resolve() != target:
        raise ValueError("Tệp của ca không được trỏ qua liên kết.")
    return target


def _case(directory: Path | None, job: str | None = None) -> dict:
    """Load a case or initialize metadata for a run created by an earlier version."""
    stored = read_json(_file(directory, "case.json")) if directory else None
    if stored is not None:
        if stored.get("version") != VERSION:
            raise ValueError("Phiên bản dữ liệu ca chưa được hỗ trợ.")
        return stored
    fallback = f"ca-{directory.name.lower().replace('_', '-')}"[:64].rstrip("-") if directory else "ca-moi"
    return {"version": VERSION, "job": key(job or fallback), "client": "", "language": "vi",
            "profile_ids": [], "criteria_version": 0, "events": []}


def _intake(root: Path, directory: Path | None, case: dict, payload: dict) -> None:
    """Build a new criteria draft only when the table changes."""
    if not payload.keys() <= {"jd", "criteria", "context"}:
        raise ValueError("Chỉ nhận JD, tiêu chí và bối cảnh của ca.")
    previous = case.get("scorecard", {})
    jd = payload.get("jd", previous.get("jd"))
    if jd is None and directory is not None:
        jd_file = _file(directory, "input", "jd.md")
        if jd_file.is_file():
            jd = jd_file.read_text(encoding="utf-8")
    jd = _text(jd, "JD")
    criteria = payload.get("criteria", [])
    if not isinstance(criteria, list) or len(criteria) > 50:
        raise ValueError("Dùng danh sách tối đa 50 tiêu chí.")
    for item in criteria:
        if not isinstance(item, dict) or type(item.get("required")) is not bool:
            raise ValueError("Mỗi tiêu chí cần label và required đúng hoặc sai.")
        _text(item.get("label"), "Tiêu chí", limit=240)
        if "terms" in item:
            if not isinstance(item["terms"], list) or len(item["terms"]) > 12:
                raise ValueError("Mỗi tiêu chí có tối đa 12 cụm từ để đối chiếu.")
            for term in item["terms"]:
                _text(term, "Cụm từ đối chiếu", limit=160)
    context = payload.get("context", previous.get("context", {}))
    if not isinstance(context, dict) or not context.keys() <= {"offering", "customers", "actual_work", "source"}:
        raise ValueError("Bối cảnh chỉ gồm offering, customers, actual_work và source nếu có.")
    for name, value in context.items():
        _text(value, name, limit=2500)
    if previous and "criteria" not in payload and jd == previous["jd"]:
        scorecard = {**previous, "context": context}
    else:
        title = jd.splitlines()[0].lstrip("# ").strip() or "Vị trí tuyển dụng"
        result = run_skill(root, "jd-intake", {"job": case["job"], "jd": jd, "criteria": criteria, "title": title})
        rows = result.get("criteria", [])
        clarification = [item["label"] for item in rows if PERSONAL_FILTER.search(item["label"])]
        retained = [item for item in rows if item["label"] not in clarification]
        scorecard = {"title": result.get("title", title), "jd": jd,
                     "criteria": [{**item, "id": f"c-{number}"} for number, item in enumerate(retained, 1)],
                     "clarify_job_requirement": clarification, "context": context}
    if scorecard != previous:
        case["criteria_version"] += 1
        case["scorecard"] = scorecard
        case.pop("approved_criteria", None)
        case.pop("criteria_confirmation", None)


def _start(root: Path, data: dict) -> dict:
    """Open a case and save its first criteria draft."""
    jd = _text(data.get("jd"), "JD")
    job = key(data["job"]) if "job" in data else run_skill(root, "jd-intake", {"jd": jd})["suggested_job"]
    client = _text(data["client"], "Bên tuyển", limit=240) if "client" in data else ""
    language = data.get("language", "vi")
    if language not in ("vi", "en"):
        raise ValueError("Chọn ngôn ngữ vi hoặc en.")
    case = _case(None, job)
    case.update(client=client, language=language)
    _intake(root, None, case, {"jd": jd})
    state = command(root, "new", {"work": "headhunt", "job": job, "files": [{"name": "jd.md", "text": jd}]})
    directory = _run_area(root, state)
    write_json(_file(directory, "case.json"), case)
    return _response(state, case, scorecard=case["scorecard"])


def _criteria_ready(case: dict) -> bool:
    """Confirm that the current criteria revision has a recorded approval."""
    return bool(case.get("criteria_version") and case.get("approved_criteria") == case["criteria_version"])


def _eligible(case: dict) -> set[str]:
    """Return the profiles selected for the current review round."""
    return set(case["profile_ids"]) - set(case.get("excluded_profiles", []))


def _sourcing_plan(case: dict, payload: dict) -> dict:
    """Propose searches without sending role or candidate details to an external service."""
    card = case.get("scorecard", {})
    market = _text(payload["market"], "Thị trường", limit=240) if "market" in payload else None
    title = _text(payload.get("title", card.get("title", "")), "Chức danh", limit=240)
    criteria = [item["terms"][0] for item in card.get("criteria", []) if item["required"]][:4]
    return {"title": title, "market": market, "business_context": card.get("context", {}),
            "local_first": "Kho hồ sơ do người dùng chỉ định",
            "market_map": ["Nhà cung cấp của bên tuyển", "Khách hàng của bên tuyển", "Đối thủ cùng ngành"],
            "query_terms": [title, *criteria, *([market] if market else [])],
            "permission": "Duyệt phạm vi truy cập trước khi mở rộng ra nguồn bên ngoài."}


def _progress(case: dict, payload: dict) -> dict:
    """Record a user-reported stage once and summarize the latest known progress."""
    if payload:
        candidate, stage = key(payload["candidate"]), payload["stage"]
        if candidate not in case["profile_ids"] or stage not in STAGES:
            raise ValueError("Cần mã hồ sơ trong ca và chặng tuyển hợp lệ.")
        day = date.fromisoformat(payload.get("on", date.today().isoformat())).isoformat()
        row = {"candidate": candidate, "stage": stage, "date": day}
        for field in ("next_action", "owner"):
            if field in payload:
                row[field] = _text(payload[field], field, limit=240)
        if "follow_up_on" in payload:
            row["follow_up_on"] = date.fromisoformat(payload["follow_up_on"]).isoformat()
        if row not in case["events"]:
            case["events"].append(row)
    latest = {row["candidate"]: row for row in sorted(case["events"], key=lambda row: row["date"])}
    return {"current": list(latest.values()),
            "passed_through": {stage: len({row["candidate"] for row in case["events"] if row["stage"] == stage})
                               for stage in STAGES}}


def _add_profiles(directory: Path, case: dict, payload: dict) -> dict:
    """Update case evidence and selections without discarding source files."""
    if not payload or not payload.keys() <= {"profiles", "exclude", "include"}:
        raise ValueError("Chọn profiles, exclude hoặc include.")
    source = _file(directory, "input", "profiles.json")
    records = read_json(source, [])
    merged = EVIDENCE.merge_profiles(records, payload["profiles"], limit=LIMIT) if "profiles" in payload else records
    identities = {identifier: row["id"] for row in merged for identifier in (row["id"], *row["aliases"])}
    excluded = {identities[value] for value in case.get("excluded_profiles", []) if value in identities}
    for name, operation in (("exclude", excluded.add), ("include", excluded.discard)):
        values = payload.get(name, [])
        if not isinstance(values, list) or len(values) > LIMIT:
            raise ValueError("Chọn các mã hồ sơ trong danh sách.")
        for value in values:
            identifier = key(value)
            if identifier not in identities:
                raise ValueError("Hồ sơ chưa nằm trong ca.")
            operation(identities[identifier])
    if merged != records:
        write_json(source, merged)
    case["profile_ids"] = [row["id"] for row in merged]
    case["excluded_profiles"] = sorted(excluded)
    for event in case["events"]:
        event["candidate"] = identities.get(event["candidate"], event["candidate"])
    return {"profiles": [{"id": row["id"], "sources": row["sources"], "selected": row["id"] not in excluded}
                         for row in merged]}


def _step(root: Path, directory: Path, state: dict, case: dict, data: dict) -> dict:
    """Perform one known case step without dispatching arbitrary skills or paths."""
    step, payload = data["step"], data.get("payload", {})
    if not isinstance(payload, dict):
        raise ValueError("Dữ liệu bước phải là một đối tượng JSON.")
    if step == "progress":
        return {"progress": _progress(case, payload)}
    if step == "sourcing_plan":
        return {"sourcing_plan": _sourcing_plan(case, payload)}
    if state["state"] != "working":
        raise ValueError("Mở lại lượt sửa trước khi thay đổi hồ sơ hoặc bảng tiêu chí.")
    draft = _file(directory, "draft", f"lượt-{state['round']}", RESULT)
    if draft.is_file() and step != "prepare":
        raise ValueError("Đã có nháp. Mở lượt sửa trước khi thay đổi dữ liệu.")
    if step == "intake":
        _intake(root, directory, case, payload)
        return {"scorecard": case["scorecard"]}
    if step == "add_profiles":
        return _add_profiles(directory, case, payload)
    if step != "prepare" or not payload.keys() <= {"notes"}:
        raise ValueError("Bước không được hỗ trợ hoặc nhận tham số ngoài hợp đồng.")
    eligible = _eligible(case)
    if not _criteria_ready(case) or not eligible:
        raise ValueError("Cần chốt tiêu chí và có ít nhất một hồ sơ trước khi soạn nháp.")
    notes = _text(payload["notes"], "Ghi chú trình duyệt", limit=2500) if "notes" in payload else None
    shortlist = read_json(draft)
    if shortlist is None:
        profiles = [row for row in read_json(_file(directory, "input", "profiles.json")) if row["id"] in eligible]
        shortlist = EVIDENCE.build_shortlist(root, case, profiles)
        if notes:
            shortlist["notes"] = notes
        command(root, "draft", {"run": state["run"], "name": RESULT, "expected_round": state["round"],
                                "text": json.dumps(shortlist, ensure_ascii=False, indent=2)})
    elif notes and shortlist.get("notes") != notes:
        raise ValueError("Mở lượt sửa để đổi ghi chú của bản nháp.")
    case["prepared"] = True
    return {"draft": shortlist}


def _approve(root: Path, state: dict, case: dict, data: dict) -> dict:
    """Apply a human decision to the specific scorecard version or draft round."""
    version = data["version"]
    if type(version) is not int or version < 1:
        raise ValueError("Số phiên bản duyệt phải là số nguyên dương.")
    if data["target"] == "criteria":
        if state["state"] != "working" or version != case["criteria_version"] or not case["scorecard"]["criteria"]:
            raise ValueError("Bảng tiêu chí đã đổi hoặc không còn chờ duyệt.")
        if not affirms(data["reply"], "scorecard"):
            raise ValueError("Gõ nguyên lời xác nhận rõ, ví dụ Xác nhận bảng tiêu chí.")
        case["approved_criteria"] = version
        case["criteria_confirmation"] = data["reply"]
        return state
    if data["target"] != "shortlist" or version != state["round"]:
        raise ValueError("Lượt nháp đã đổi hoặc loại duyệt không hợp lệ.")
    if state["state"] == "approved":
        return state
    if not affirms(data["reply"], "approve"):
        raise ValueError("Gõ lời duyệt rõ, ví dụ Duyệt bản này.")
    return command(root, "approve", {"run": state["run"], "reply": data["reply"], "expected_round": version})


def dispatch(root: Path, action: str, data: dict) -> dict:
    """Run a local case action and return a structured result."""
    if not isinstance(data, dict):
        raise ValueError("Đầu vào phải là một đối tượng JSON.")
    root = root.resolve()
    with workspace_lock(root, scope="case"):
        if action == "start":
            return _start(root, data)
        state = command(root, "status", {"run": data["run"]})
        directory = _run_area(root, state)
        case = _case(directory)
        case_file = _file(directory, "case.json")
        if action == "status":
            paths = command(root, "data_paths", {"run": data["run"]})["paths"]
            return _response(state, case, scorecard=case.get("scorecard"), data_paths=paths)
        payload: dict = {}
        if action == "step":
            payload = _step(root, directory, state, case, data)
        elif action == "review":
            if state["state"] == "working":
                draft = _file(directory, "draft", f"lượt-{state['round']}", RESULT)
                if not draft.is_file():
                    raise ValueError("Cần chuẩn bị danh sách trước khi mời người dùng duyệt.")
                state = command(root, "review", {"run": state["run"], "expected_round": state["round"]})
            if state["state"] != "awaiting_review":
                raise ValueError("Ca không có lượt đang chờ duyệt.")
            current = _file(directory, "draft", f"lượt-{state['round']}")
            shortlist = read_json(_file(current, RESULT))
            payload = {"draft": shortlist, "draft_files": sorted(item.name for item in current.iterdir())}
        elif action == "revise":
            change = _text(data["change"], "Điều chỉnh", limit=2000)
            if case.get("last_revision") != {"round": state["round"], "change": change}:
                state = command(root, "correct", {"run": state["run"], "reply": change, "change": change,
                                                  "expected_round": state["round"]})
                case["last_revision"] = {"round": state["round"], "change": change}
                case.pop("prepared", None)
        elif action == "approve":
            state = _approve(root, state, case, data)
        else:
            raise ValueError("Thao tác ca không được hỗ trợ.")
        if read_json(case_file) != case:
            write_json(case_file, case)
        return _response(state, case, **payload)


def _main() -> None:
    """Read UTF-8 CLI data or prompt for a human approval in a terminal."""
    cli.setup()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("start", "status", "step", "review", "revise"):
        commands.add_parser(action, help=f"Đọc dữ liệu {action} từ stdin ở dạng JSON UTF-8.")
    approve = commands.add_parser("approve", help="Duyệt trực tiếp trong cửa sổ terminal của bạn.")
    approve.add_argument("run")
    approve.add_argument("target", choices=["criteria", "shortlist"])
    approve.add_argument("version", type=int)
    attach = commands.add_parser("import-profiles", help="Nhập các tệp hoặc thư mục CV bạn chỉ định.")
    attach.add_argument("run")
    attach.add_argument("paths", type=Path, nargs="+")
    attach.add_argument("--recursive", action="store_true")
    args = parser.parse_args()
    try:
        if args.action == "approve":
            if not sys.stdin.isatty():
                raise ValueError("Mở terminal của bạn và nhập lời duyệt trực tiếp.")
            state = dispatch(ROOT, "status", {"run": args.run})
            print(f"Ca {state['run']} · {state['job']} · {args.target} {args.version}")
            prompt = "Gõ Xác nhận bảng tiêu chí hoặc nhấn Enter để giữ nguyên: " if args.target == "criteria" else (
                "Gõ Duyệt bản này hoặc nhấn Enter để giữ nguyên: "
            )
            reply = input(prompt)
            result = dispatch(ROOT, "approve", {"run": args.run, "target": args.target,
                                                "version": args.version, "reply": reply})
        elif args.action == "import-profiles":
            profiles, skipped = EVIDENCE.read_profiles(args.paths, recursive=args.recursive, limit=LIMIT)
            if not profiles:
                raise ValueError(f"Không đọc được hồ sơ từ nguồn đã chỉ định. {skipped}")
            result = dispatch(ROOT, "step", {"run": args.run, "step": "add_profiles", "payload": {"profiles": profiles}})
            result["unread"] = skipped
        else:
            result = dispatch(ROOT, args.action, cli.load_json())
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (EOFError, KeyError, OSError, RuntimeError, TypeError, ValueError) as error:
        parser.exit(1, f"Chưa thực hiện được. {error}\n")


if __name__ == "__main__":
    _main()
