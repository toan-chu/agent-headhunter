"""Draft a scorecard from a JD and lock it only with business context and attributed confirmation."""

from datetime import datetime
import re
import unicodedata
from urllib.parse import urlsplit

from shared.engine.file_reader import read_document
from shared.engine.workspace import key, private_path, read_json, workspace_lock, write_json


_APPROVAL = re.compile(
    r"(?:(?:tôi|chị|anh|em|mình|client|khách hàng) )?(?:xác nhận|chốt)"
    r"(?: (?:bảng này|tiêu chí này|bảng tiêu chí(?: này)?))?"
    r"|(?:i |we )?(?:confirm|approve)(?: (?:this|the) scorecard)?"
)


def _business_context(data):
    context = data.get("business_context")
    if not isinstance(context, dict):
        raise ValueError("Cần business_context trước khi khóa bảng tiêu chí.")
    for field in ("offering", "customers", "actual_work", "source"):
        if not isinstance(context.get(field), str) or not context[field].strip():
            raise ValueError(f"Bối cảnh còn thiếu nội dung {field}.")
    for field in ("jd_differences", "assumptions"):
        entries = context.get(field)
        if not isinstance(entries, list) or not all(isinstance(item, str) and item.strip() for item in entries):
            raise ValueError(f"Ghi {field} dưới dạng danh sách. Dùng [] nếu đã xác định không có.")
    source = context["source"].strip()
    if source.casefold() not in {"user kể", "user reported"}:
        url = urlsplit(source)
        if url.scheme not in {"http", "https"} or not url.hostname or url.username or url.password:
            raise ValueError("Nguồn bối cảnh phải là URL HTTP/HTTPS hoặc 'user kể'.")
    return context


def _confirmation(data):
    confirmation = data.get("confirmation")
    if not isinstance(confirmation, dict) or confirmation.get("by") not in ("user", "client qua user"):
        raise ValueError("Ghi ai xác nhận bảng tiêu chí: user hoặc client qua user.")
    reply = confirmation.get("reply")
    if not isinstance(reply, str) or not _APPROVAL.fullmatch(" ".join(reply.casefold().split()).rstrip(".!")):
        raise ValueError("Cần nguyên câu xác nhận rõ, ví dụ 'Tôi xác nhận bảng tiêu chí này'.")
    try:
        at = datetime.fromisoformat(confirmation.get("at", ""))
    except (TypeError, ValueError) as error:
        raise ValueError("Cần giờ xác nhận ISO 8601 kèm múi giờ.") from error
    if at.utcoffset() is None:
        raise ValueError("Cần giờ xác nhận ISO 8601 kèm múi giờ.")
    return confirmation


def _criteria(jd):
    section = None
    result = []
    for line in jd.splitlines():
        label = line.strip().rstrip(":").casefold()
        if label in {"yêu cầu", "yêu cầu bắt buộc", "requirements", "must have", "must-have"}:
            section = True
        elif label in {"ưu tiên", "điểm cộng", "nice to have", "preferred qualifications"}:
            section = False
        elif match := re.match(r"^\s*[-*•]\s+(.+)", line):
            if section is not None:
                result.append({"label": match[1].strip(), "required": section})
        elif label:
            section = None
    return result


def _add_engagement(scorecard, path, supplied):
    if not isinstance(supplied, dict):
        raise ValueError("Ghi engagement bằng các xác nhận đúng hoặc sai.")
    previous = read_json(path, {}).get("engagement", {})
    labels = {"fee_confirmed": "phí", "submission_rights_confirmed": "quyền giới thiệu"}
    flags = {field: supplied.get(field, previous.get(field, False)) for field in labels}
    if any(type(value) is not bool for value in flags.values()):
        raise ValueError("Chỉ ghi true cho điều khoản user đã xác nhận rõ.")
    missing = [label for field, label in labels.items() if not flags[field]]
    scorecard["engagement"] = flags
    if missing:
        scorecard["engagement_reminder"] = f"Xác nhận {' và '.join(missing)} trước khi mở rộng tìm ứng viên."


def run(data, root):
    jd = (data["jd"] if "jd" in data else read_document(root / data["jd_path"])).strip()
    if not jd:
        raise ValueError("Cần nội dung JD.")
    if not data.get("job"):
        title = data.get("title") or jd.splitlines()[0]
        ascii_title = unicodedata.normalize("NFKD", title.casefold().replace("đ", "d")).encode("ascii", "ignore").decode()
        proposed = re.sub(r"[^a-z0-9]+", "-", ascii_title).strip("-")[:64].rstrip("-") or "vi-tri"
        try:
            key(proposed)
        except ValueError:
            proposed = f"job-{proposed}"
        if private_path(root, "memory", "jobs", proposed).exists():
            stem = proposed[:55].rstrip("-")
            counter = 2
            while private_path(root, "memory", "jobs", f"{stem}-{counter}").exists():
                counter += 1
            proposed = f"{stem}-{counter}"
        return {"state": "awaiting_job", "suggested_job": proposed, "needs_confirmation": True,
                "question": f"Dùng mã {proposed} cho ca này được không?"}
    job = key(data["job"])
    path = private_path(root, "memory", "jobs", job, "scorecard.json")
    engagement = data.get("engagement", {})
    criteria = data.get("criteria") or _criteria(jd)
    confirmed = data.get("confirmed") is True
    note = "Nháp từ JD, chưa đối chiếu bối cảnh."
    if confirmed:
        context, confirmation = _business_context(data), _confirmation(data)
    if not criteria:
        if confirmed:
            raise ValueError("Cần tiêu chí công việc trước khi khóa bảng.")
        draft = {"job": job, "state": "draft", "note": note, "needs_confirmation": True,
                 "question": "Bạn xác nhận giúp tiêu chí bắt buộc và điểm cộng của vị trí?"}
        _add_engagement(draft, path, engagement)
        return draft
    rows = []
    for item in criteria:
        label = item["label"].strip()
        required = item["required"]
        weight = item.get("weight", 3 if required else 1)
        terms = item.get("terms", [label])
        if not label or type(required) is not bool or type(weight) is not int or weight <= 0:
            raise ValueError("Mỗi tiêu chí cần tên, nhóm bắt buộc/ưu tiên và trọng số nguyên dương.")
        if not isinstance(terms, list) or not terms or not all(isinstance(term, str) and term.strip() for term in terms):
            raise ValueError("Mỗi tiêu chí cần ít nhất một dấu hiệu tìm trong hồ sơ.")
        rows.append({"label": label, "required": required, "weight": weight, "terms": [t.strip() for t in terms]})
    if len({row["label"].casefold() for row in rows}) != len(rows):
        raise ValueError("Mỗi tiêu chí chỉ xuất hiện một lần.")
    scorecard = {"job": job, "title": data.get("title", jd.splitlines()[0]), "jd": jd, "criteria": rows}
    if confirmed:
        scorecard.update(state="confirmed", business_context=context, confirmation=confirmation)
        with workspace_lock(root):
            _add_engagement(scorecard, path, engagement)
            write_json(path, scorecard)
    else:
        scorecard.update(state="draft", note=note)
        _add_engagement(scorecard, path, engagement)
    return scorecard

