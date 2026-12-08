"""Create an isolated trial directory containing only public instructions and runtime files."""

import argparse
from datetime import datetime
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from .workspace import key


ROOT = Path(__file__).resolve().parents[2]
TRIALS = Path("handoff/archive/chay-thu")
FILES = ("AGENTS.md", "CLAUDE.md", "HARNESS.md", "config/settings.example.json",
         "memory/README.md", "run/README.md")
TREES = ("shared/engine", "skills")
SKIP = {"tests", "__pycache__", ".pytest_cache", ".git", ".local", "memory", "settings.json"}


def _skip_private(directory, names):
    parent = Path(directory)
    return {name for name in names
            if name.casefold() in SKIP or (parent / name).resolve() != parent / name}


def create_trial(root, name=None):
    root = Path(root).resolve()
    name = key(name if name is not None else datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    archive = root / TRIALS
    if archive.resolve() != archive:
        raise ValueError("Thư mục bản thử phải nằm trực tiếp trong handoff/archive/chay-thu/.")
    target = archive / name
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Bản thử '{name}' đã có. Dùng tên khác.")

    archive.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".preparing-", dir=archive) as temporary:
        staged = Path(temporary).resolve()
        if not staged.is_relative_to(archive):
            raise ValueError("Thư mục tạm phải nằm bên trong thư mục bản thử.")
        for filename in FILES:
            source = root / filename
            if source.resolve() != source:
                raise ValueError(f"Không sao chép đường dẫn liên kết: {filename}.")
            destination = staged / filename
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
        for dirname in TREES:
            source = root / dirname
            if source.resolve() != source:
                raise ValueError(f"Không sao chép đường dẫn liên kết: {dirname}.")
            shutil.copytree(source, staged / dirname, ignore=_skip_private)

        try:
            target.mkdir()
        except FileExistsError as error:
            raise FileExistsError(f"Bản thử '{name}' đã có. Dùng tên khác.") from error
        published = []
        try:
            for child in staged.iterdir():
                child.rename(target / child.name)
                published.append(child.name)
        except OSError:
            for entry in reversed(published):
                (target / entry).rename(staged / entry)
            target.rmdir()
            raise
    return target


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="Tạo bản thử mới.")
    new.add_argument("name", nargs="?", help="Mã chữ thường không dấu. Bỏ trống để dùng ngày giờ.")
    args = parser.parse_args()
    try:
        print(create_trial(ROOT, args.name))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
