"""Submit one bounded Boolean DuckDuckGo search for an explicitly configured source."""

from shared.engine.duckduckgo import search
from shared.engine.profile import require_site
from shared.engine.rate_limit import reserve_action
from shared.engine.workspace import settings


def run(data, root):
    require_site(root, "duckduckgo.com")
    query = data["query"]
    if not isinstance(query, str) or not query.strip() or len(query) > 600:
        raise ValueError("Cần câu tìm kiếm tối đa 600 ký tự.")
    reserve_action(root, settings(root))
    return {"query": query, "results": search(query)}

