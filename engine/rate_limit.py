"""Pace sourcing by channel, enforce hourly and daily limits and pause on verification."""

from contextlib import contextmanager, closing
from datetime import datetime, time as wall_time, timedelta
import random
import re
import sqlite3
import time

from .workspace import private_path


class SourcingStopped(ValueError):
    pass


CHALLENGE = re.compile(
    r"\bcaptcha\b|challenge-platform|verify (?:that )?you(?: are|'re) human|security verification"
    r"|unusual (?:activity|traffic)|automated requests|access denied|too many requests"
    r"|vérifiez que vous|hoạt động bất thường|xác minh (?:bảo mật|danh tính)|xác nhận bạn là người"
    r"|/(?:checkpoint|challenge|captcha|authwall|login)(?:[/?.-]|$)", re.I,
)
VERIFIED_REPLIES = {
    "đã xác minh", "tôi đã xác minh", "tôi đã xác minh, mở việc tìm mới",
    "verified", "i've verified it", "i’ve verified it", "i've verified it, start a new sourcing task",
    "i’ve verified it, start a new sourcing task",
}


def _database(root, config):
    path = config["state_paths"]["browser_action_counter"]
    if not path.startswith(".local/"):
        raise ValueError("Bộ đếm phải nằm trong .local/.")
    if path.endswith(".json"):
        path = path.removesuffix(".json") + ".sqlite3"
    db = private_path(root, ".local", path.removeprefix(".local/"))
    db.parent.mkdir(parents=True, exist_ok=True)
    return db


def verification_required(*texts):
    return any(CHALLENGE.search(text) for text in texts if isinstance(text, str))


class SourcingBudget:
    def __init__(self, connection, config, channel, host, session, resolved_reply=None):
        self.db, self.config, self.channel, self.host, self.session = connection, config, channel, host, session
        self.metrics = {"channel": channel, "site": host, "actions": 0, "wait_seconds": 0, "stop_reason": None}
        self.db.execute("CREATE TABLE IF NOT EXISTS sourcing_actions "
                        "(channel TEXT, site TEXT, at REAL, day TEXT, profile INTEGER, delay REAL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS sourcing_pauses "
                        "(site TEXT PRIMARY KEY, session TEXT, until REAL, resolved INTEGER)")
        self.db.execute("CREATE TABLE IF NOT EXISTS sourcing_batches "
                        "(site TEXT PRIMARY KEY, profiles INTEGER, threshold INTEGER)")
        self.db.commit()
        self.resolved_reply = resolved_reply

    def stop(self, reason, *, verify=False):
        self.metrics["stop_reason"] = reason
        if verify:
            with self.db:
                self.db.execute("INSERT OR REPLACE INTO sourcing_pauses VALUES (?,?,?,0)",
                                (self.host, self.session, time.time() + 24 * 3600))
        raise SourcingStopped(reason)

    def _check(self, now, profile):
        local = datetime.fromtimestamp(now)
        config = self.config["browser"]
        start, end = (wall_time.fromisoformat(config[field]) for field in ("start_time", "end_time"))
        if not start < end:
            raise ValueError("Giờ bắt đầu phải sớm hơn giờ kết thúc trong cùng ngày.")
        if not start <= local.time() < end:
            self.stop(f"Ngoài giờ tìm nguồn đã đặt ({start:%H:%M}–{end:%H:%M}).")
        pause = self.db.execute("SELECT session, until, resolved FROM sourcing_pauses WHERE site=?",
                                (self.host,)).fetchone()
        if pause:
            prior, until, resolved = pause
            if prior == self.session:
                self.stop("Phiên này đã dừng vì trang yêu cầu xác minh. Mở việc mới sau khi đã kiểm trang.")
            if not resolved:
                reply = " ".join(str(self.resolved_reply).casefold().split()).rstrip(".!")
                if reply not in VERIFIED_REPLIES:
                    self.stop("Trang từng yêu cầu xác minh. Chị tự mở trang kiểm tra rồi báo “đã xác minh”.")
                with self.db:
                    self.db.execute("UPDATE sourcing_pauses SET resolved=1 WHERE site=?", (self.host,))
        slower = bool(pause and now < pause[1])
        field = "max_searches_per_hour" if self.channel == "web" else "max_actions_per_hour"
        maximum, daily = config[field], config["max_profiles_per_day"]
        if any(type(x) is not int or x <= 0 for x in (maximum, daily)):
            raise ValueError("Giới hạn nguồn tìm phải là số nguyên dương.")
        if slower:
            maximum, daily = max(1, maximum // 2), max(1, daily // 2)
        now_start = now - 3600
        count, first = self.db.execute("SELECT count(*), min(at) FROM sourcing_actions WHERE channel=? AND at>?",
                                       (self.channel, now_start)).fetchone()
        if count >= maximum:
            next_time = datetime.fromtimestamp(first + 3600).astimezone()
            self.stop(f"Đã chạm giới hạn thao tác mỗi giờ. Thử sau {next_time.isoformat(timespec='minutes')}.")
        if profile:
            opened = self.db.execute("SELECT count(*) FROM sourcing_actions WHERE site=? AND day=? AND profile=1",
                                     (self.host, local.date().isoformat())).fetchone()[0]
            if opened >= daily:
                self.stop("Đã chạm giới hạn mở hồ sơ trong ngày trên trang này.")
        return local.date().isoformat(), (2 if slower else 1)

    def reserve(self, *, profile=False):
        now = time.time()
        _, factor = self._check(now, profile)
        latest = self.db.execute("SELECT at, delay FROM sourcing_actions WHERE channel=? ORDER BY at DESC LIMIT 1",
                                 (self.channel,)).fetchone()
        wait = max(0, latest[0] + latest[1] * factor - now) if latest else 0
        if wait:
            time.sleep(wait)
            self.metrics["wait_seconds"] = round(self.metrics["wait_seconds"] + wait, 3)
        now = time.time()
        today, _ = self._check(now, profile)
        spacing = (10, 30) if self.channel == "web" else (20, 60) if profile else (4, 12)
        delay = random.uniform(*spacing)
        with self.db:
            if profile:
                batch = self.db.execute("SELECT profiles, threshold FROM sourcing_batches WHERE site=?",
                                        (self.host,)).fetchone()
                profiles, limit = batch if batch else (0, random.randint(8, 15))
                profiles += 1
                if profiles >= limit:
                    delay = random.uniform(180, 480)
                    profiles, limit = 0, random.randint(8, 15)
                self.db.execute("INSERT OR REPLACE INTO sourcing_batches VALUES (?,?,?)", (self.host, profiles, limit))
            self.db.execute("INSERT INTO sourcing_actions VALUES (?,?,?,?,?,?)",
                            (self.channel, self.host, now, today, int(profile), delay))
            old = (datetime.fromtimestamp(now).date() - timedelta(days=2)).isoformat()
            self.db.execute("DELETE FROM sourcing_actions WHERE day<?", (old,))
        self.metrics["actions"] += 1


@contextmanager
def sourcing_budget(root, config, channel, host, session, resolved_reply=None):
    with closing(sqlite3.connect(_database(root, config), timeout=15)) as connection:
        yield SourcingBudget(connection, config, channel, host, session, resolved_reply)

