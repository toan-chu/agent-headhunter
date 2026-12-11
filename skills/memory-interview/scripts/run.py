"""Track confirmed teaching, readiness and scoped hard rules for recruiting."""

from datetime import date
import json

from engine.memory_io import _append, _record_hard_rule, append_note, confirmed_notes
from engine.profile import _host
from engine.replies import NOT_CLEAR, affirms, scope_of
from engine.workspace import key, private_path, workspace_lock

# Teaching may continue while a recruiting run is still waiting for input.
DRAFT_IN_RUN = False


QUESTIONS = {
    "fee": "Bạn tính phí thế nào và khi nào client thanh toán?",
    "guarantee": "Bạn bảo hành bao lâu và điều kiện nào áp dụng?",
    "off-limits": "Bạn tránh săn người từ những client cũ nào?",
    "confidentiality": "Client cấm tiết lộ điều gì?",
    "never": "Điều gì bạn tuyệt đối không làm?",
}
PROFILE = {
    "niche": "Chị thường tuyển trong ngành hoặc ngách nào?",
    "roles": "Chị thường tuyển loại vị trí nào?",
    "region": "Chị thường tuyển ở khu vực nào?",
    "sites_tools": "Chị thường dùng trang tuyển dụng hoặc công cụ nào?",
    "cv_folder": "Chị để kho CV ở thư mục nào? Nếu chưa có, chị cứ nói chưa có.",
}
STEPS = (
    ("process", "Chị làm rõ JD thế nào trước khi chốt tiêu chí?"),
    ("process", "Chị chốt phí và quyền giới thiệu như thế nào?"),
    ("sourcing", "Chị lập bản đồ thị trường và xác định công ty không tiếp cận thế nào?"),
    ("sourcing", "Chị ưu tiên tìm theo nguồn và dấu hiệu nào?"),
    ("templates", "Chị tiếp cận ứng viên và nhắc lại khi nào?"),
    ("screening", "Chị kiểm bằng chứng và quyết định qua vòng sàng lọc thế nào?"),
    ("screening", "Chị kiểm gì trước khi đưa ứng viên vào shortlist?"),
    ("process", "Chị phối hợp phỏng vấn và lấy phản hồi thế nào?"),
    ("screening", "Chị xin phép và xác minh với người tham chiếu thế nào?"),
    ("process", "Chị phối hợp chốt offer và xử lý đàm phán thế nào?"),
    ("process", "Chị theo những mốc nào khi ứng viên nhận việc?"),
    ("process", "Chị theo dõi bảo hành và thay thế như thế nào?"),
)


def _gaps(memory, step=None):
    me = memory / "me"
    notes = {file.stem: list(confirmed_notes(file)) for file in me.glob("*.md")}
    profile = {note.get("field") for note in notes.get("profile", []) if note.get("kind") == "profile"}
    learned = {note.get("step") for note in notes.get("process", []) if note.get("kind") == "learned-step"}
    rules = {note["text"].partition(":")[0] for note in notes.get("hard-rules", [])
             if isinstance(note.get("text"), str)}
    missing_profile = [field for field in PROFILE if field not in profile]
    missing_steps = [number for number in range(1, 13) if number not in learned]
    missing_rules = [category for category in QUESTIONS if category not in rules]
    onboarding = (
        [PROFILE[field] for field in missing_profile]
        + [STEPS[number - 1][1] for number in (1, 6) if number in missing_steps]
        + [QUESTIONS[category] for category in missing_rules]
    )
    questions = onboarding if step is None else [STEPS[step - 1][1]] if step in missing_steps else []
    return {"has_memory": any(notes.values()), "ready": not onboarding,
            "missing_profile": missing_profile, "missing_steps": missing_steps,
            "missing_rules": missing_rules, "onboarding_questions_left": len(onboarding),
            "questions": questions[:2]}


def _teach(data, memory, root):
    text, reply = data.get("text", "").strip(), data.get("reply")
    if not text:
        raise ValueError("Cần nội dung user vừa dạy.")
    if not affirms(reply):
        raise ValueError(NOT_CLEAR)
    field, step = data.get("field"), data.get("step")
    if field in PROFILE and step is None:
        file = "me/profile.md"
        payload = {"kind": "profile", "field": field, "text": text, "user_reply": reply}
        if field == "cv_folder":
            supplied = data.get("folder", text)
            if supplied is None or (isinstance(supplied, str) and supplied.casefold().strip() in {"chưa có", "none", "no folder"}):
                payload["folder"] = None
            elif isinstance(supplied, str) and supplied.strip():
                path = (root / supplied.strip()).resolve()
                if path.is_relative_to(root.resolve()):
                    raise ValueError("Chọn kho CV ở ngoài thư mục repo để giữ tài liệu gốc riêng.")
                payload["folder"] = str(path)
            else:
                raise ValueError("Cần thư mục kho CV đã chỉ, hoặc xác nhận chưa có.")
        _append(memory, file, "user-xác-nhận", date.today(), payload, replace_keys=("kind", "field"))
    elif field is None and type(step) is int and 1 <= step <= len(STEPS):
        file = f"me/{STEPS[step - 1][0]}.md"
        with workspace_lock(root):
            payload = {"step": step, "text": text, "user_reply": reply}
            if file != "me/process.md":
                _append(memory, file, "user-xác-nhận", date.today(), payload, replace_keys=("step",))
            _append(memory, "me/process.md", "user-xác-nhận", date.today(),
                    {"kind": "learned-step", **payload}, replace_keys=("kind", "step"))
    else:
        raise ValueError("Chọn một trường hồ sơ hoặc một bước từ 1 tới 12.")
    return {"saved": f"memory/{file}", **_gaps(memory)}


def run(data, root):
    memory = private_path(root, "memory")
    action = data.get("action", "questions")
    if action == "questions":
        return {"questions": QUESTIONS}
    if action == "gaps":
        return _gaps(memory, data.get("step"))
    if action == "teach":
        return _teach(data, memory, root)
    if action == "profile-site":
        name, active = data["name"].strip(), data.get("active", True)
        if not name or type(active) is not bool or not _host(data["site_url"]) or not affirms(data.get("reply")):
            raise ValueError("Cần tên và URL HTTPS của trang cùng xác nhận rõ từ user.")
        site = {"site_url": data["site_url"], "name": name, "active": active}
        append_note(memory, "me/profile.md", json.dumps(site, ensure_ascii=False), source="user-xác-nhận")
        return {"site": site, "saved": "memory/me/profile.md"}
    if action in {"propose", "confirm"}:
        rule = data["rule"].strip()
        category = data["category"]
        if category not in QUESTIONS or not rule:
            raise ValueError("Cần chọn nhóm luật và nêu rõ câu muốn ghi.")
        scope = data.get("scope")
        if action == "propose":
            return {"category": category, "rule": rule,
                    "question": f'Tôi hiểu là “{rule}”. Chị xác nhận đúng và dùng cho mọi client hay chỉ ca này?'}
        stated = scope_of(data.get("reply"))
        if stated is not None and stated != scope:
            raise ValueError("Lời user và scope gửi vào nói hai phạm vi khác nhau. "
                             "Hỏi lại luật này dùng cho mọi client hay chỉ ca này.")
        if scope == "all":
            file = "me/hard-rules.md"
        elif scope == "job":
            file = f"jobs/{key(data.get('job'))}/hard-rules.md"
        else:
            raise ValueError("Hỏi user muốn áp dụng cho mọi client hay chỉ ca này.")
        _record_hard_rule(memory, file, category, rule, data.get("reply"))
        return {"saved": f"memory/{file}", "rule": rule, "scope": scope}
    if action in {"note", "inference"}:
        source = "agent-suy-ra" if action == "inference" else "user-xác-nhận"
        if action == "note":
            if not affirms(data.get("reply")):
                raise ValueError(f"Chờ user xác nhận cách hiểu ghi chú. {NOT_CLEAR}")
            if not isinstance(data.get("text"), str) or not data["text"].strip():
                raise ValueError("A memory note cannot be empty.")
            _append(memory, "me/lessons.md", source, date.today(),
                    {"text": data["text"], "user_reply": data["reply"]})
        else:
            append_note(memory, "me/lessons.md", data["text"], source=source)
        if action == "note" and data.get("inbox_file"):
            original = private_path(root, "memory", "inbox", data["inbox_file"])
            inbox = private_path(root, "memory", "inbox")
            if original.is_file() and original.is_relative_to(inbox):
                append_note(memory, "inbox/digested.md", original.relative_to(inbox).as_posix(), source=source)
        return {"saved": "memory/me/lessons.md", "source": source}
