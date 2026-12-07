"""Generate the shared and skill ARSENAL.md indexes from module docstrings."""

import argparse
import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def engine_directories(root):
    return [root / "shared" / "engine", *sorted((root / "skills").glob("*/engine"))]


def render_index(directory):
    lines = ["# ARSENAL", "", "Generated from module docstrings. Do not edit by hand.", ""]
    modules = sorted(directory.glob("*.py"))
    for module in modules:
        tree = ast.parse(module.read_text(encoding="utf-8"), filename=str(module))
        summary = ast.get_docstring(tree, clean=False)
        if not summary or not summary.strip() or "\n" in summary:
            raise ValueError(f"{module}: expected a one-line module docstring")
        lines.append(f"- `{module.name}` — {summary.strip()}")
    if not modules:
        lines.append("No modules yet.")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if any index needs regenerating.")
    args = parser.parse_args()

    outdated = []
    for directory in engine_directories(ROOT):
        target = directory / "ARSENAL.md"
        expected = render_index(directory).encode("utf-8")
        if target.is_file() and target.read_bytes() == expected:
            continue
        outdated.append(target.relative_to(ROOT).as_posix())
        if not args.check:
            target.write_bytes(expected)

    if args.check and outdated:
        parser.exit(1, "Outdated: " + ", ".join(outdated) + "\n")
    print("ARSENAL indexes are up to date." if not outdated else "Generated: " + ", ".join(outdated))


if __name__ == "__main__":
    main()

