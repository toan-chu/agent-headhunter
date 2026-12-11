"""Use user-confirmed recruiting recipes with one-step approval while learning."""

from datetime import date
from hashlib import sha256
import re
from urllib.parse import unquote

from engine.browser import ChromeTab, FORBIDDEN, OPERATIONS, READS, exact_https, find_ref
from engine.memory_io import _append, confirmed_notes
from engine.replies import affirms
from engine.profile import require_site
from engine.rate_limit import SourcingStopped, sourcing_budget, verification_required
from engine.sourcing import CORNERS, approved, match_results, propose, session
from engine.workspace import key, private_path, settings, workspace_lock


LABELS = {
    "fill-search": {"searchbox", "textbox"},
    "submit-search": {"button"},
    "filter": {"checkbox", "option", "radio", "button"},
    "save-to-project": {"button"},
}
SEARCH = {"search", "find candidates", "search candidates", "tìm kiếm", "tìm ứng viên"}
PROJECT = {"save to project", "add to project", "lưu vào dự án", "thêm vào dự án"}


def _site(payload):
    url = exact_https(payload.get("site_url"))
    if not url:
        raise ValueError("Cần URL HTTPS của trang user đã xác nhận.")
    return url.hostname


def _validate_action(raw, host):
    action = raw["operation"]
    if action not in OPERATIONS:
        raise ValueError("Chỉ hỗ trợ tìm, lọc, mở và lưu hồ sơ trong project theo recipe.")
    step = {"operation": action}
    if action == "navigate":
        url = exact_https(raw.get("url"))
        if not url or url.hostname != host or verification_required(url.path) or FORBIDDEN.search(unquote(url.path)):
            raise ValueError("Chọn một màn hình tuyển dụng đã xác nhận trên đúng trang.")
        step["url"] = url.geturl()
    elif action in {"open-profile", "save-profile", "save-to-project"}:
        prefix = raw.get("profile_prefix", "")
        if (not re.fullmatch(r"/[a-zA-Z0-9/_-]+/", prefix) or "//" in prefix or FORBIDDEN.search(prefix)):
            raise ValueError("Cần tiền tố đường dẫn dành riêng cho hồ sơ ứng viên.")
        step["profile_prefix"] = prefix
    if action in LABELS:
        label, role = raw.get("label", ""), raw.get("role", "")
        comparable = label.strip().casefold()
        if role not in LABELS[action] or not 1 <= len(comparable) <= 120 or FORBIDDEN.search(label):
            raise ValueError("Nhãn nút hoặc vai trò điều khiển không thuộc phạm vi tuyển dụng.")
        if (action == "submit-search" and comparable not in SEARCH) or (action == "save-to-project" and comparable not in PROJECT):
            raise ValueError("Chỉ dùng nút Tìm kiếm hoặc Lưu vào dự án có tên được hỗ trợ.")
        step.update(label=label.strip(), role=role)
    return step


def _recipe(root, host):
    id_tail = sha256(host.encode()).hexdigest()[:10]
    filename = f"recipes/{host.replace('.', '-')[:48]}-{id_tail}.md"
    return filename, private_path(root, "memory", filename)


def _steps(path, host):
    steps = {}
    for row in confirmed_notes(path):
        if row.get("site") == host and row.get("kind") == "portal-step":
            steps[row["step"]] = _validate_action(row["definition"], host)
    return steps


def _graduated(path):
    if not path.is_file():
        return False
    import json
    graduated = False
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = line.split(" | ", 2)
        if len(fields) != 3:
            continue
        try:
            record = json.loads(fields[2])
        except ValueError:
            continue
        if not isinstance(record, dict):
            continue
        if record.get("status") == "learning" or record.get("kind") == "portal-step":
            graduated = False
        if (fields[1] == "user-xác-nhận" and record.get("status") == "graduated"
                and record.get("user_reply", "").strip().casefold() in {"graduate", "a. graduate"}):
            graduated = True
    return graduated


def _profile_url(value, host, prefix):
    url = exact_https(value)
    if (not url or url.hostname != host or not url.path.startswith(prefix) or len(url.path) == len(prefix)
            or not re.fullmatch(r"/[a-zA-Z0-9/%._~-]+", url.path)
            or any(segment in {".", ".."} for segment in unquote(url.path).split("/"))
            or re.search(r"%2f|%5c|%25", url.path, re.I)
            or verification_required(url.path) or FORBIDDEN.search(unquote(url.path))):
        raise ValueError("Đường dẫn không thuộc vùng hồ sơ đã học trên trang này.")
    return url._replace(query="", fragment="").geturl()


def _request(data, step, host):
    kind = step["operation"]
    arguments = {}
    if kind == "fill-search":
        text = data.get("text")
        if not isinstance(text, str) or not text.strip() or len(text) > 300 or any(c in text for c in "\r\n\x00"):
            raise ValueError("Cần từ khóa tìm kiếm ngắn trên một dòng.")
        arguments["text"] = text
    if kind in {"open-profile", "save-profile", "save-to-project"}:
        arguments["url"] = _profile_url(data.get("url"), host, step["profile_prefix"])
        arguments["corner"] = data.get("corner", "unmapped")
        if arguments["corner"] not in CORNERS:
            raise ValueError("Ghi góc tam giác của ứng viên, hoặc unmapped khi chưa rõ.")
    return {"site": host, "step": data["step"], "definition": step, "arguments": arguments}


def _browser(root, data, config, host, selected=None):
    action = data.get("action", "snapshot")
    with sourcing_budget(root, config, "portal", host, session(data), data.get("resolved_reply")) as budget:
        try:
            setup = action == "prepare-profile"
            kind = selected["definition"]["operation"] if selected else action
            budget.reserve(profile=kind == "open-profile")
            tab = ChromeTab(root, config, budget, setup=setup)
            url, snapshot = tab.inspect(host, allow_blank=setup)
            if setup:
                if url == "about:blank":
                    tab.call("open", f"https://{host}/")
                result = {"needs_user_login": True, "url": f"https://{host}/"}
            elif kind == "title":
                result = {"url": url, "title": tab.call("get", "title")}
            elif kind in READS:
                result = {"url": url, **({"snapshot": snapshot} if kind == "snapshot" else {})}
            else:
                definition, args = selected["definition"], selected["arguments"]
                if kind == "navigate":
                    tab.call("open", definition["url"])
                elif kind == "open-profile":
                    tab.call("open", args["url"])
                elif kind == "save-profile":
                    if _profile_url(url, host, definition["profile_prefix"]) != args["url"]:
                        raise ValueError("Mở đúng hồ sơ đã chọn trước khi lưu.")
                else:
                    if kind == "save-to-project" and _profile_url(url, host, definition["profile_prefix"]) != args["url"]:
                        raise ValueError("Mở đúng hồ sơ đã chọn trước khi lưu lên dự án.")
                    ref = find_ref(snapshot, definition["role"], definition["label"])
                    if kind == "fill-search":
                        tab.call("fill", ref, args["text"])
                    else:
                        tab.call("click", ref)
                url, snapshot = tab.inspect(host)
                result = {"step": selected["step"], "url": url, "snapshot": snapshot}
                if kind in {"open-profile", "save-profile", "save-to-project"}:
                    if _profile_url(url, host, definition["profile_prefix"]) != args["url"]:
                        raise ValueError("Trang không ở đúng hồ sơ đã chọn.")
                    result["results"] = match_results(root, [{"url": args["url"], "title": tab.call("get", "title")}],
                                                      host, args["corner"])
        except SourcingStopped as error:
            result = {"state": "stopped", "message": str(error)}
        except (ValueError, OSError) as error:
            budget.metrics["stop_reason"] = str(error)
            result = {"state": "stopped", "message": str(error)}
        return {**result, "session": budget.metrics}


def run(data, root):
    action = data.get("action", "snapshot")
    host = _site(data)
    if host == "linkedin.com" or host.endswith(".linkedin.com"):
        raise ValueError("Dùng bộ lọc thủ công trên LinkedIn rồi nhập hồ sơ đã chọn vào ca.")
    require_site(root, host)
    if action not in READS | {"teach", "propose", "execute", "prepare-profile"}:
        raise ValueError("Chỉ cho xem tab hoặc chạy một bước tuyển dụng từ recipe, không nhận lệnh mạng tự do.")
    filename, recipe_path = _recipe(root, host)
    with workspace_lock(root, scope="sourcing"):
        if action == "prepare-profile" and not affirms(data.get("reply")):
            raise ValueError("Hỏi user có muốn mở cửa sổ để tự đăng nhập trước.")
        if action == "teach":
            definition = _validate_action(data, host)
            step = key(data["step"])
            if not affirms(data.get("reply")):
                raise ValueError("Đọc lại thao tác và chờ user xác nhận trước khi lưu recipe.")
            _append(private_path(root, "memory"), filename, "user-xác-nhận", date.today(),
                    {"kind": "portal-step", "site": host, "step": step, "definition": definition})
            return {"saved": f"memory/{filename}", "step": step, "status": "learning"}
        if action in READS | {"prepare-profile"}:
            return _browser(root, data, settings(root), host)
        steps = _steps(recipe_path, host)
        if data.get("step") not in steps:
            raise ValueError("Cần dạy và lưu thao tác tuyển dụng này trước.")
        requested = _request(data, steps[data["step"]], host)
        if action == "propose":
            token = propose(root, "portal", session(data), requested)
            return {"approval_id": token, **requested, "recipe": filename}
        if not _graduated(recipe_path):
            token, reply = data.get("approval_id"), data.get("reply")
            if approved(root, "portal", session(data), token, reply) != requested:
                raise ValueError("Lời duyệt thuộc thao tác khác. Đọc lại bước này cho user.")
            approved(root, "portal", session(data), token, reply, consume=True)
        return _browser(root, data, settings(root), host, requested)
