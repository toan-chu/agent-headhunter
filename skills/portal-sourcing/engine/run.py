"""Inspect the current logged-in recruiting tab with a budget and explicit read actions."""

from shared.engine.browser import read_tab
from shared.engine.profile import require_site, _host
from shared.engine.workspace import settings


def run(data, root):
    action = data.get("action", "snapshot")
    host = _host(data.get("site_url"))
    if not host:
        raise ValueError("Cần URL HTTPS của trang user đã xác nhận.")
    require_site(root, host)
    return read_tab(root, settings(root), host, action)

