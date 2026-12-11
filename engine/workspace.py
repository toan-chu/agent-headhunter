"""Resolve private workspace paths, load settings and replace JSON records atomically."""

import json
from contextlib import closing, contextmanager
from pathlib import Path
import re
import sqlite3
import tempfile


DEFAULT_LOCK_PATH = ".local/workspace-lock.sqlite3"

def key(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", value):
        raise ValueError("Dùng mã chữ thường không dấu, có thể có số, gạch ngang hoặc gạch dưới.")
    if value in {"con", "prn", "aux", "nul", *(f"{stem}{i}" for stem in ("com", "lpt") for i in range(10))}:
        raise ValueError("Mã này trùng tên thiết bị trên Windows.")
    return value


def private_path(root, area, *parts):
    base = root.resolve() / area
    destination = base.joinpath(*parts).resolve()
    if base.resolve() != base or not destination.is_relative_to(base):
        raise ValueError(f"Đường dẫn phải nằm trong {area}/.")
    return destination


def settings(root):
    directory = root / "config"
    example = json.loads((directory / "settings.example.json").read_text(encoding="utf-8"))
    private = directory / "settings.json"
    override = json.loads(private.read_text(encoding="utf-8")) if private.is_file() else {}
    return {section: {**defaults, **override.get(section, {})} for section, defaults in example.items()}


def read_json(path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


@contextmanager
def atomic_output(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        temp = Path(staged.name)
    try:
        yield temp
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def write_json(path, value):
    with atomic_output(path) as temp:
        temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


@contextmanager
def workspace_lock(root, *, scope=None):
    """Take a SQLite write lock scoped to this workspace operation."""
    configured = (root / "config" / "settings.example.json").is_file()
    state = settings(root)["state_paths"]["workspace_lock"] if configured else DEFAULT_LOCK_PATH
    if not state.startswith(".local/"):
        raise ValueError("Khóa trạng thái phải nằm trong .local/.")
    database = private_path(root, ".local", state.removeprefix(".local/"))
    if scope is not None:
        database = database.with_name(f"{database.stem}-{key(scope)}{database.suffix}")
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database, timeout=15)) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            yield

