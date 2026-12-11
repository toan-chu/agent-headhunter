"""Install project skill discovery files and print optional local MCP configuration."""

import argparse
from collections.abc import Iterator
from hashlib import sha256
import json
from pathlib import Path
import sys

from .cli import setup
from .skill_catalog import discover_skills
from .workspace import atomic_output, read_json, workspace_lock, write_json


ROOT = Path(__file__).resolve().parents[1]
SKILL_AREAS = {"codex": ".agents", "claude": ".claude"}


def _direct(path: Path) -> Path:
    """Allow real directories and files only, without following links or junctions."""
    if path.resolve() != path:
        raise ValueError(f"Cần đường dẫn trực tiếp cho {path.name}.")
    return path


def _files_under(path: Path) -> Iterator[Path]:
    """Enumerate plain files without traversing links."""
    _direct(path)
    if path.is_dir():
        for child in sorted(path.iterdir()):
            yield from _files_under(child)
    elif path.is_file():
        yield path


def _bundle(root: Path) -> dict[str, bytes]:
    """Read metadata and optional resources from canonical project skills."""
    source = _direct(root / "skills")
    files = {}
    for skill in discover_skills(root):
        directory = _direct(source / skill["name"])
        for name in ("SKILL.md", "references", "assets"):
            for path in _files_under(directory / name):
                files[path.relative_to(source).as_posix()] = path.read_bytes()
    return files


def _install(
    root: Path, agent: str, files: dict[str, bytes],
) -> dict[str, list[str]]:
    """Update one discovery tree while leaving locally customized files in place."""
    target = _direct(root / SKILL_AREAS[agent] / "skills")
    receipt = _direct(root / ".local" / "bootstrap" / f"{agent}.json")
    previous = read_json(receipt, {})
    managed = previous.copy()
    result: dict[str, list[str]] = {"updated": [], "removed": [], "kept": []}

    try:
        for relative in sorted(previous.keys() | files.keys()):
            path = _direct(target / relative)
            if not path.is_relative_to(target):
                raise ValueError("Đường dẫn cài skill nằm ngoài thư mục của agent.")
            desired = files.get(relative)
            current = path.read_bytes() if path.is_file() else None
            signature = sha256(current).hexdigest() if current is not None else None
            if path.exists() and (signature is None or previous.get(relative) != signature):
                if current != desired:
                    result["kept"].append(path.relative_to(root).as_posix())
                continue
            if desired is None:
                if current is not None:
                    path.unlink()
                    for folder in path.parents:
                        if folder == target:
                            break
                        try:
                            folder.rmdir()
                        except OSError:
                            break
                    result["removed"].append(path.relative_to(root).as_posix())
                managed.pop(relative, None)
            else:
                if current != desired:
                    with atomic_output(path) as temporary:
                        temporary.write_bytes(desired)
                    result["updated"].append(path.relative_to(root).as_posix())
                managed[relative] = sha256(desired).hexdigest()
    finally:
        if managed != previous:
            write_json(receipt, managed)
    return result


def install_skills(root: Path, target: str) -> dict[str, dict[str, list[str]]]:
    """Install the discovery files for one or both supported project hosts."""
    root = root.resolve()
    agents = SKILL_AREAS if target == "both" else (target,)
    files = _bundle(root)
    if not files:
        raise ValueError("Chưa tìm thấy skill để cài trong dự án.")
    with workspace_lock(root, scope="bootstrap"):
        return {agent: _install(root, agent, files) for agent in agents}


def mcp_config(root: Path, agent: str, python: str) -> str:
    """Render the MCP settings for the selected project's interpreter."""
    directory = str(root.resolve())
    args = ["-B", "-m", "engine.mcp_server"]
    if agent == "codex":
        return "\n".join((
            "[mcp_servers.agent-headhunter]",
            f"command = {json.dumps(python, ensure_ascii=False)}",
            f"args = {json.dumps(args)}",
            f"cwd = {json.dumps(directory, ensure_ascii=False)}",
        ))
    return json.dumps({
        "mcpServers": {
            "agent-headhunter": {
                "type": "stdio", "command": python, "args": ["-P", *args],
                "env": {"PYTHONPATH": directory},
            },
        },
    }, indent=2, ensure_ascii=False)


def main() -> None:
    """Install discovery files or print a configuration to copy into the project."""
    setup()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=("codex", "claude", "both"), default="codex", nargs="?")
    parser.add_argument("--mcp-config", action="store_true", help="In cấu hình MCP để chép vào dự án.")
    args = parser.parse_args()
    if args.mcp_config:
        if args.agent == "both":
            parser.error("Chọn codex hoặc claude để in cấu hình MCP.")
        print(mcp_config(ROOT, args.agent, sys.executable))
        return

    try:
        installed = install_skills(ROOT, args.agent)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Chưa cài được bộ skill. {exc}\n")
    for agent, result in installed.items():
        print(f"{agent} · {len(result['updated'])} tệp cập nhật, {len(result['removed'])} tệp cũ đã gỡ")
        for path in result["kept"]:
            print(f"Giữ bản đang có tại {path}. Chuyển tệp này ra ngoài thư mục skill nếu muốn cài bản từ repo.")


if __name__ == "__main__":
    main()
