"""Read a verified Chrome tab through agent-browser without allowing write commands."""

import os
import shutil
import subprocess

from .profile import _host
from .rate_limit import reserve_action
from .workspace import private_path


def read_tab(root, config, host, action):
    # Never forward caller-supplied CLI verbs, references, scripts or flags.
    if action not in {"url", "title", "snapshot"}:
        raise ValueError("Portal chỉ cho xem URL, tiêu đề và nội dung tab. user tự bấm các bước thay đổi hoặc gửi.")
    tool = shutil.which("agent-browser")
    if not tool:
        raise ValueError("Chưa có agent-browser. Chạy npm install -g agent-browser rồi thử lại. https://agent-browser.dev/installation")
    browser = config["browser"]
    if browser["connection"] == "auto-connect":
        connect = ["--auto-connect"]
    elif browser["connection"] == "cdp" and type(browser["cdp_port"]) is int and 1 <= browser["cdp_port"] <= 65535:
        connect = ["--cdp", str(browser["cdp_port"])]
    else:
        raise ValueError("Chọn auto-connect hoặc cổng CDP cục bộ hợp lệ.")
    command = [tool, "--session", "headhunter", "--no-auto-dialog", *connect]
    socket_dir = config["state_paths"]["browser_socket"]
    if not socket_dir.startswith(".local/"):
        raise ValueError("Trạng thái agent-browser phải nằm trong .local/.")
    state = private_path(root, ".local", socket_dir.removeprefix(".local/"))
    state.mkdir(parents=True, exist_ok=True)
    environment = {**os.environ, "AGENT_BROWSER_SOCKET_DIR": str(state), "AGENT_BROWSER_NO_VERSION_CHECK": "1"}

    def inspect(*arguments):
        reserve_action(root, config)
        try:
            result = subprocess.run([*command, *arguments], capture_output=True, check=False, timeout=35, env=environment)
        except subprocess.TimeoutExpired as error:
            raise ValueError("Chưa kết nối được với Chrome đã đăng nhập. Kiểm tab và hộp thoại cho phép kết nối.") from error
        if result.returncode:
            raise ValueError("Chrome chưa sẵn sàng. Mở đúng tab, đăng nhập và chấp nhận hộp thoại kết nối nếu xuất hiện.")
        return result.stdout.decode("utf-8", errors="replace").strip()

    url = inspect("get", "url")
    if _host(url) != host:
        raise ValueError("Tab đang mở khác trang user đã chọn. Mở đúng tab rồi thử lại.")
    if action == "url":
        return {"url": url}
    if action == "title":
        return {"url": url, "title": inspect("get", "title")}
    content = inspect("--content-boundaries", "snapshot", "-i")
    return {"url": url, "snapshot": content}


