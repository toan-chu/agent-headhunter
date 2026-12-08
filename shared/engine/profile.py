"""Read only user-confirmed recruiting-site origins from private profile notes."""

import json
from urllib.parse import urlsplit

from .memory_io import confirmed_notes
from .workspace import private_path


def _host(value):
    if not isinstance(value, str):
        return None
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        return None
    return url.hostname.removeprefix("www.").lower()


def cv_folder(root):
    result = None
    for row in confirmed_notes(private_path(root, "memory", "me", "profile.md")):
        if row.get("kind") == "profile" and row.get("field") == "cv_folder":
            folder = row.get("folder", row.get("text"))
            result = (root / folder).resolve() if isinstance(folder, str) and folder.strip() else None
    return result


def require_site(root, host):
    host = host.lower().removeprefix("www.")
    profile = private_path(root, "memory", "me", "profile.md")
    active = False
    if profile.is_file():
        for line in profile.read_text(encoding="utf-8").splitlines():
            fields = line.split(" | ", 2)
            if len(fields) != 3 or fields[1] != "user-xác-nhận":
                continue
            try:
                contents = json.loads(json.loads(fields[2])["text"])
            except (KeyError, TypeError, ValueError):
                continue
            if isinstance(contents, dict) and _host(contents.get("site_url")) == host:
                active = contents.get("active", True) is True
    if not active:
        raise ValueError("Trang này chưa được user xác nhận trong hồ sơ riêng.")
    return host

