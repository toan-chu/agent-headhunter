"""Propose exact Boolean searches from a scorecard and run each only after approval."""

import re
from urllib.error import HTTPError, URLError

from shared.engine.duckduckgo import search
from shared.engine.rate_limit import SourcingStopped, sourcing_budget
from shared.engine.sourcing import CORNERS, approved, match_results, propose, session
from shared.engine.workspace import key, private_path, read_json, settings, workspace_lock


def _quote(text):
    return '"' + " ".join(str(text).replace('"', " ").split())[:140] + '"'


def _proposals(data, root):
    job = key(data["job"])
    scorecard = read_json(private_path(root, "memory", "jobs", job, "scorecard.json"))
    if not scorecard or scorecard.get("state") != "confirmed" or not scorecard.get("confirmation") or not scorecard.get("business_context"):
        raise ValueError("Cần xác nhận bảng tiêu chí và bối cảnh ca trước khi tìm.")
    triangle = data.get("triangle", {})
    if not isinstance(triangle, dict) or not triangle or set(triangle) - (CORNERS - {"unmapped"}):
        raise ValueError("Ghi công ty hoặc từ khóa của ít nhất một góc tam giác.")
    region = data.get("region", "").strip()
    site = data.get("site", "linkedin.com/in")
    if not isinstance(site, str) or not re.fullmatch(r"[a-zA-Z0-9.-]+(?:/[a-zA-Z0-9/_-]+)?", site):
        raise ValueError("Ghi tên miền hoặc đường dẫn tìm kiếm, ví dụ linkedin.com/in.")
    requirements = [row["terms"][0] for row in scorecard["criteria"] if row["required"]][:3]
    title = _quote(scorecard["title"])
    skill_group = " OR ".join(_quote(term) for term in requirements)
    clauses = [f"site:{site}", title]
    if region:
        clauses.append(_quote(region))
    result = []
    for corner, names in triangle.items():
        if not isinstance(names, list) or not names or not all(isinstance(term, str) and term.strip() for term in names):
            raise ValueError("Mỗi góc cần một danh sách tên công ty hoặc từ khóa đã thống nhất.")
        organizations = " OR ".join(_quote(name) for name in names[:3])
        query = " ".join([*clauses, f"({organizations})", f"({skill_group})" if skill_group else "", "-tuyển -jobs"])
        if len(query) > 600:
            raise ValueError("Rút gọn tên công ty, khu vực hoặc tiêu chí để câu tìm dưới 600 ký tự.")
        item = {"job": job, "corner": corner, "query": query}
        result.append({**item, "approval_id": propose(root, "web", session(data), item)})
    return {"queries": result, "state": "awaiting_approval"}


def _search(root, data):
    token, reply, run_id = data.get("approval_id"), data.get("reply"), session(data)
    item = approved(root, "web", run_id, token, reply)
    with sourcing_budget(root, settings(root), "web", "duckduckgo.com", run_id, data.get("resolved_reply")) as budget:
        try:
            budget.reserve()
            approved(root, "web", run_id, token, reply, consume=True)
            try:
                raw = search(item["query"])
            except HTTPError as error:
                budget.stop("DuckDuckGo từ chối hoặc báo lỗi. Chị kiểm tra trước khi thử tiếp.",
                            verify=error.code in {401, 403, 429, 503})
            except SourcingStopped as error:
                budget.stop(str(error), verify=True)
            except (URLError, TimeoutError):
                budget.stop("DuckDuckGo chưa phản hồi. Chị thử lại sau.")
            result = {"results": match_results(root, raw, "DuckDuckGo", item["corner"])}
        except SourcingStopped as error:
            result = {"state": "stopped", "message": str(error)}
        return {**item, **result, "session": budget.metrics}


def run(data, root):
    action = data.get("action")
    if action not in {"propose", "search"}:
        raise ValueError("Soạn truy vấn bằng propose và chờ user duyệt trước khi dùng search.")
    with workspace_lock(root, scope="sourcing"):
        return _proposals(data, root) if action == "propose" else _search(root, data)

