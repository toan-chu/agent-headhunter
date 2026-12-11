"""Run a named recruiting skill locally with a UTF-8 JSON object as input."""

import argparse
import importlib
import json
from pathlib import Path

from . import cli
from .run_log import run_in_context
from .skill_catalog import discover_skills


ROOT = Path(__file__).resolve().parents[1]


def run_skill(root, name, payload):
    """Execute the selected skill script with an object from the caller."""
    if name not in {skill["name"] for skill in discover_skills(ROOT)}:
        raise ValueError("Không tìm thấy skill.")
    script = ROOT / "skills" / name / "scripts" / "run.py"
    if not script.is_file() or script.resolve() != script:
        raise ValueError("Skill được dùng như hướng dẫn và không có công cụ dòng lệnh.")
    if not isinstance(payload, dict):
        raise ValueError("Đầu vào phải là một đối tượng JSON.")
    module = importlib.import_module(f"skills.{name}.scripts.run")
    if "run" in payload and getattr(module, "DRAFT_IN_RUN", True):
        return run_in_context(root, name, payload, module.run)
    return module.run({field: value for field, value in payload.items() if not field.startswith("_")}, root)


def main():
    cli.setup()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill")
    args = parser.parse_args()
    try:
        result = run_skill(ROOT, args.skill, cli.load_json())
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"Chưa chạy được {args.skill}. {error}\n")


if __name__ == "__main__":
    main()
