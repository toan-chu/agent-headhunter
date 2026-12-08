"""Bind sourcing approvals to exact actions and join leads with existing CV identities."""

from hashlib import sha256
import json
import re
from urllib.parse import urlsplit

from .workspace import private_path, read_json, write_json


CORNERS = {"vendor", "client-customer", "competitor", "unmapped"}
YES = {"duyệt", "đồng ý", "ok", "làm đi", "ok làm đi", "approved", "approve"}


def session(payload):
    return payload.get("_run_dir", "standalone").split("/", 1)[0]


def _approval_file(root, channel, run_id):
    digest = sha256(run_id.encode()).hexdigest()
    return private_path(root, ".local", "sourcing-approvals", f"{channel}-{digest}.json")


def propose(root, channel, run_id, item):
    path = _approval_file(root, channel, run_id)
    pending = read_json(path, {})
    token = sha256(json.dumps(item, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:24]
    pending[token] = item
    write_json(path, pending)
    return token


def approved(root, channel, run_id, token, reply, *, consume=False):
    if not isinstance(reply, str) or " ".join(reply.casefold().split()).rstrip(".!") not in YES:
        raise ValueError("Cần lời duyệt rõ ràng cho đúng thao tác hoặc chuỗi tìm.")
    path = _approval_file(root, channel, run_id)
    pending = read_json(path, {})
    if not isinstance(token, str) or token not in pending:
        raise ValueError("Đề xuất chưa có, đã dùng hoặc thuộc lần làm việc khác.")
    item = pending[token]
    if consume:
        del pending[token]
        write_json(path, pending)
    return item


def canonical_profile(value):
    if not value:
        return ""
    url = urlsplit(value)
    host = (url.hostname or "").lower().removeprefix("www.")
    if url.scheme not in {"https", "http"} or not host or url.username or url.password:
        return ""
    if host.endswith(".linkedin.com"):
        host = "linkedin.com"
    path = url.path.rstrip("/")
    if host == "linkedin.com" and re.fullmatch(r"/in/[\w%.~-]+", path, re.I):
        return "linkedin.com" + path.casefold()
    return f"{host}{path}" + (f"?{url.query}" if url.query else "")


def match_results(root, rows, source, corner):
    if corner not in CORNERS:
        raise ValueError("Chọn một góc tam giác hoặc unmapped nếu chưa rõ.")
    index = read_json(private_path(root, "memory", "candidates", "index.json"), [])
    known = {canonical_profile(url): candidate["id"] for candidate in index for url in candidate.get("linkedin", [])}
    seen, linked = set(), []
    for row in rows:
        url_key = canonical_profile(row.get("url"))
        if not url_key or url_key in seen:
            continue
        seen.add(url_key)
        lead = {**row, "source": source, "corner": corner}
        if url_key in known:
            lead["candidate"] = known[url_key]
        linked.append(lead)
    return linked
