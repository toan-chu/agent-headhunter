"""Talk to one pinned Chrome tab using only the browser operations needed for recruiting."""

import json
import os
import re
import shutil
import subprocess
from urllib.parse import urlsplit

from .rate_limit import verification_required
from .workspace import private_path


FORBIDDEN = re.compile(
    r"\b(?:send|inmail|message|mail|e-?mail|connect|connection|invite|buy|purchase|payment|billing|pay|checkout|settings|subscribe|unsubscribe|password|credentials?|login|sign.?in)\b"
    r"|gửi|kết nối|thanh toán|trả phí|cài đặt|mật khẩu|đăng nhập|lời mời", re.I,
)
REF = re.compile(r'^\s*-\s+(?P<role>[\w-]+)\s+"(?P<label>(?:[^"\\]|\\.)+)"[^\n]*?\[ref=(?P<ref>e\d+)\]', re.M)
READS = {"url", "title", "snapshot"}
OPERATIONS = {"navigate", "fill-search", "submit-search", "filter", "open-profile", "save-profile", "save-to-project"}


def exact_https(value):
    if not isinstance(value, str) or len(value) > 1500 or "\\" in value or any(c.isspace() for c in value):
        return None
    try:
        url = urlsplit(value)
        if (url.scheme == "https" and url.hostname and not url.username and not url.password
                and url.port in {None, 443} and re.fullmatch(r"[a-z0-9.-]+", url.hostname, re.I)):
            return url
    except ValueError:
        pass
    return None


def _state_path(root, config, field):
    value = config["state_paths"][field]
    if not value.startswith(".local/"):
        raise ValueError("Phiên trình duyệt riêng phải nằm dưới .local/.")
    return private_path(root, ".local", value.removeprefix(".local/"))


class ChromeTab:
    def __init__(self, root, config, budget, *, setup=False):
        self.budget = budget
        tool = shutil.which("agent-browser")
        if not tool:
            raise ValueError("Chưa có agent-browser. Xem hướng dẫn tại https://agent-browser.dev/installation")
        browser = config["browser"]
        mode, port = browser["connection"], browser["cdp_port"]
        if mode == "auto-connect":
            flags = ["--auto-connect"]
        elif mode == "cdp" and type(port) is int and 1 <= port <= 65535:
            flags = ["--cdp", str(port)]
        elif mode == "profile":
            profile = _state_path(root, config, "browser_profile")
            flags = ["--no-auto-connect", "--profile", str(profile)]
            if setup or browser["headed"] is True:
                flags.append("--headed")
            else:
                flags.append("--headed=false")
        else:
            raise ValueError("Chọn auto-connect, cổng CDP cục bộ hợp lệ hoặc profile riêng.")
        if setup and mode != "profile":
            raise ValueError("Để đăng nhập, chị mở Chrome đang dùng và tự đăng nhập trên trang.")
        self.command = [tool, "--session", f"headhunter-{mode}", "--no-auto-dialog", *flags]
        state = _state_path(root, config, "browser_socket")
        state.mkdir(parents=True, exist_ok=True)
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("AGENT_BROWSER_")},
                    "AGENT_BROWSER_SOCKET_DIR": str(state), "AGENT_BROWSER_NO_VERSION_CHECK": "1"}
        self.setup = setup
        self.bound = None

    def call(self, *args):
        try:
            result = subprocess.run([*self.command, *args], capture_output=True, check=False, timeout=35, env=self.env)
        except subprocess.TimeoutExpired:
            self.budget.stop("Chrome hết thời gian chờ. Chị kiểm tra cửa sổ và hộp thoại kết nối.")
        stdout = result.stdout.decode("utf-8", errors="replace").strip()
        stderr = (result.stderr or b"").decode("utf-8", errors="replace").strip()
        signals = (stderr, stdout) if args[-2:] == ("get", "url") or args[-1:] == ("snapshot",) else (stderr,)
        if verification_required(*signals):
            self.budget.stop("Trang yêu cầu xác minh hoặc báo truy cập bất thường. Chị tự kiểm tra trang.", verify=True)
        if re.search(r"dialog|new tab|active tab is now", stderr, re.I) or result.returncode:
            self.budget.stop("Chrome hoặc trang trả lỗi bất thường. Chị kiểm tra tab, hộp thoại và phiên đăng nhập.",
                             verify=True)
        return stdout

    def inspect(self, host, *, allow_blank=False):
        try:
            tabs = json.loads(self.call("--json", "tab", "list"))["data"]["tabs"]
        except (KeyError, TypeError, json.JSONDecodeError):
            self.budget.stop("Chưa kiểm được danh sách tab. Mở một tab và kiểm lại phiên bản agent-browser.")
        if not isinstance(tabs, list) or len(tabs) != 1:
            self.budget.stop("Chị để một tab tuyển dụng trong phiên Chrome này rồi thử lại.")
        target = tabs[0].get("targetId") if isinstance(tabs[0], dict) else None
        if not isinstance(target, str) or not re.fullmatch(r"[0-9a-fA-F]{16,64}", target):
            self.budget.stop("Chưa nhận diện được tab Chrome. Kiểm lại phiên bản agent-browser.")
        if self.bound is None:
            # Binding an existing target first avoids creating a blank tab on the initial attach.
            self.command.append("--pin-tab")
            self.call("tab", target)
            self.bound = target
        elif self.bound != target:
            self.budget.stop("Tab đã đổi trong lúc làm. Chị kiểm tra lại trước khi tiếp tục.")
        url = self.call("get", "url")
        if url == "about:blank" and allow_blank and self.setup:
            return url, ""
        decoded = exact_https(url)
        if not decoded or decoded.hostname != host:
            self.budget.stop("Tab hiện tại khác trang đã chọn. Chị mở đúng tab rồi thử lại.")
        content = self.call("--content-boundaries", "snapshot")
        return url, content


def find_ref(snapshot, role, label):
    matches = []
    for item in REF.finditer(snapshot):
        name = json.loads('"' + item["label"] + '"')
        line = snapshot[item.start():].splitlines()[0]
        if (item["role"] == role and name.casefold() == label.casefold() and not FORBIDDEN.search(name)
                and "[disabled]" not in line):
            matches.append("@" + item["ref"])
    if len(matches) != 1:
        raise ValueError("Nút hoặc ô tìm không còn khớp duy nhất với công thức đã học.")
    return matches[0]


