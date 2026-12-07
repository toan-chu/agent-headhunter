"""Record candidate progress, keep one owner per client and report activity by week."""

from contextlib import closing
from datetime import date, timedelta
import sqlite3

from shared.engine.workspace import key, private_path, read_json


STAGES = {"sourced", "screening", "shortlisted", "interview", "offer", "joined", "closed"}


def _identities(root, candidate):
    catalog = read_json(private_path(root, "memory", "candidates", "index.json"), [])
    for item in catalog:
        aliases = [item["id"], *item.get("aliases", [])]
        if candidate in aliases:
            return item["id"], aliases
    return candidate, [candidate]


def run(data, root):
    action = data["action"]
    if action not in {"claim", "progress", "list", "week"}:
        raise ValueError("Chọn claim, progress, list hoặc week.")
    day = date.fromisoformat(data.get("on", date.today().isoformat()))
    database = private_path(root, "memory", "jobs", "pipeline.sqlite3")
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database, timeout=15)) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("CREATE TABLE IF NOT EXISTS owners (client TEXT, candidate TEXT, owner TEXT, "
                               "on_date TEXT, PRIMARY KEY(client, candidate))")
            connection.execute("CREATE TABLE IF NOT EXISTS events (job TEXT, candidate TEXT, stage TEXT, "
                               "on_date TEXT, note TEXT, source TEXT, UNIQUE(job, candidate, stage, on_date, note))")
            if action == "week":
                end = day + timedelta(days=7)
                rows = connection.execute(
                    "SELECT job, stage, count(*) FROM events WHERE on_date >= ? AND on_date < ? "
                    "GROUP BY job, stage ORDER BY job, stage", (day.isoformat(), end.isoformat())
                ).fetchall()
                return {"from": day.isoformat(), "through": (end - timedelta(days=1)).isoformat(),
                        "activity": [{"job": job, "stage": phase, "count": count} for job, phase, count in rows]}
            if action == "list":
                job = key(data["job"])
                rows = connection.execute(
                    "SELECT candidate, stage, on_date, note, source FROM events WHERE job=? ORDER BY on_date, rowid",
                    (job,),
                ).fetchall()
                return {"job": job, "events": [dict(zip(("candidate", "stage", "date", "note", "source"), row)) for row in rows]}
            candidate, known = _identities(root, key(data["candidate"]))
            if action == "claim":
                client, owner = key(data["client"]), key(data["owner"])
                placeholders = ",".join("?" for _ in known)
                previous = connection.execute(
                    f"SELECT DISTINCT owner FROM owners WHERE client=? AND candidate IN ({placeholders})",
                    (client, *known),
                ).fetchall()
                if previous:
                    return {"claimed": False, "reason": "Hồ sơ đã có người giới thiệu. Cần user quyết nếu có tranh chấp.",
                            "owners": sorted(item[0] for item in previous)}
                connection.execute("INSERT OR IGNORE INTO owners VALUES (?,?,?,?)",
                                   (client, candidate, owner, day.isoformat()))
                return {"claimed": True, "owner": owner, "candidate": candidate}
            stage = data["stage"]
            if stage not in STAGES:
                raise ValueError("Mốc tuyển dụng chưa được hỗ trợ.")
            if data.get("confirmed") is not True:
                raise ValueError("Cần xác nhận mốc trước khi lưu.")
            job = key(data["job"])
            connection.execute("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?)",
                               (job, candidate, stage, day.isoformat(), data.get("note", ""), "user-xác-nhận"))
            return {"job": job, "candidate": candidate, "stage": stage}

