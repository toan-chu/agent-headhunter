"""Reserve one action in a persistent UTC rolling-hour limit shared by sourcing tools."""

from contextlib import closing
from datetime import datetime, timezone
import sqlite3
import time

from .workspace import private_path


def reserve_action(root, config, now=None):
    limit = config["browser"]["max_actions_per_hour"]
    if type(limit) is not int or limit < 1:
        raise ValueError("Giới hạn thao tác phải là số nguyên dương.")
    state = config["state_paths"]["browser_action_counter"]
    if not state.startswith(".local/"):
        raise ValueError("Bộ đếm trình duyệt phải nằm trong .local/.")
    if state.endswith(".json"):
        state = state.removesuffix(".json") + ".sqlite3"
    db = private_path(root, ".local", state.removeprefix(".local/"))
    db.parent.mkdir(parents=True, exist_ok=True)
    now = time.time() if now is None else now
    with closing(sqlite3.connect(db, timeout=15)) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("CREATE TABLE IF NOT EXISTS actions (at REAL NOT NULL)")
            connection.execute("DELETE FROM actions WHERE at <= ?", (now - 3600,))
            count, first = connection.execute("SELECT count(*), min(at) FROM actions").fetchone()
            if count >= limit:
                next_time = datetime.fromtimestamp(first + 3600, timezone.utc).astimezone()
                raise ValueError(f"Đã chạm giới hạn thao tác. Thử lại sau {next_time.isoformat(timespec='minutes')}.")
            connection.execute("INSERT INTO actions VALUES (?)", (now,))

