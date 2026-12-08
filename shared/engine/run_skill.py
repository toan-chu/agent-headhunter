"""Run a named recruiting skill locally with a UTF-8 JSON object as input."""

import argparse
import importlib
import json
from pathlib import Path
import sys

from .run_log import SKILLS, run_in_context


ROOT = Path(__file__).resolve().parents[2]


def run_skill(root, name, payload):
    skills = ROOT / "skills"
    if not (skills / name / "manifest.json").is_file() or name not in {p.name for p in skills.iterdir()}:
        raise ValueError("Không tìm thấy skill.")
    if not isinstance(payload, dict):
        raise ValueError("Đầu vào phải là một đối tượng JSON.")
    module = importlib.import_module(f"skills.{name}.engine.run")
    if "run" in payload and name in SKILLS:
        return run_in_context(root, name, payload, module.run)
    return module.run({field: value for field, value in payload.items() if not field.startswith("_")}, root)


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill")
    args = parser.parse_args()
    try:
        result = run_skill(ROOT, args.skill, json.load(sys.stdin))
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"Chưa chạy được {args.skill}. {error}\n")


if __name__ == "__main__":
    main()

