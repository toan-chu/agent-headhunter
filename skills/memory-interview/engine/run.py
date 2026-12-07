"""Read confirmed hard rules, repeat a proposal and save it after an explicit reply."""

import json

from shared.engine.memory_io import append_note
from shared.engine.profile import _host
from shared.engine.workspace import private_path


QUESTIONS = {
    "fee": "Bạn tính phí thế nào và khi nào client thanh toán?",
    "guarantee": "Bạn bảo hành bao lâu và điều kiện nào áp dụng?",
    "off-limits": "Bạn tránh săn người từ những client cũ nào?",
    "confidentiality": "Client cấm tiết lộ điều gì?",
    "never": "Điều gì bạn tuyệt đối không làm?",
}
CONFIRMED = {"đúng", "xác nhận", "correct", "confirm", "yes"}


def run(data, root):
    memory = private_path(root, "memory")
    action = data.get("action", "questions")
    if action == "questions":
        return {"questions": QUESTIONS}
    if action == "profile-site":
        name, active = data["name"].strip(), data.get("active", True)
        if not name or type(active) is not bool or not _host(data["site_url"]) or data.get("reply", "").strip().casefold() not in CONFIRMED:
            raise ValueError("Cần tên và URL HTTPS của trang cùng xác nhận rõ từ user.")
        site = {"site_url": data["site_url"], "name": name, "active": active}
        append_note(memory, "me/profile.md", json.dumps(site, ensure_ascii=False), source="user-xác-nhận")
        return {"site": site, "saved": "memory/me/profile.md"}
    if action in {"propose", "confirm"}:
        rule = data["rule"].strip()
        category = data["category"]
        if category not in QUESTIONS or not rule:
            raise ValueError("Cần chọn nhóm luật và nêu rõ câu muốn ghi.")
        if action == "propose":
            return {"category": category, "rule": rule, "question": f"Tôi hiểu là “{rule}”. Bạn xác nhận dòng này đúng chứ?"}
        if data.get("reply", "").strip().casefold() not in CONFIRMED:
            raise ValueError("Đọc lại quy tắc và chờ user xác nhận rõ.")
        append_note(memory, "me/hard-rules.md", f"{category}: {rule}", source="user-xác-nhận")
        return {"saved": "memory/me/hard-rules.md", "rule": rule}
    if action in {"note", "inference"}:
        source = "agent-suy-ra" if action == "inference" else "user-xác-nhận"
        if action == "note" and data.get("reply", "").strip().casefold() not in CONFIRMED:
            raise ValueError("Chờ user xác nhận cách hiểu ghi chú.")
        append_note(memory, "me/lessons.md", data["text"], source=source)
        if action == "note" and data.get("inbox_file"):
            original = private_path(root, "memory", "inbox", data["inbox_file"])
            inbox = private_path(root, "memory", "inbox")
            if original.is_file() and original.is_relative_to(inbox):
                append_note(memory, "inbox/digested.md", original.relative_to(inbox).as_posix(), source=source)
        return {"saved": "memory/me/lessons.md", "source": source}
    raise ValueError("Chọn questions, propose, confirm, note hoặc inference.")

