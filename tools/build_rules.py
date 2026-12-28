"""Copy the rulebook into each skill, or check that the copies are current.

Usage: python tools/build_rules.py [--check]

TODO: once the rulebook has rules, also write src/harupixel/rules.json.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_rule_files(folder: Path) -> dict[str, str]:
    """Return each area file's text by name. The README holds no rules."""
    return {
        path.name: path.read_text(encoding="utf-8")
        for path in sorted(folder.glob("*.md"))
        if path.name != "README.md"
    }


def copy_folders(root: Path) -> list[Path]:
    skills = sorted(path.parent for path in root.glob("skills/*/SKILL.md"))
    return [skill / "references" / "rulebook" for skill in skills]


def find_differences(root: Path) -> list[str]:
    """List every copy that is missing, changed or no longer in the rulebook."""
    source = read_rule_files(root / "rulebook")
    differences: list[str] = []
    for folder in copy_folders(root):
        copies = read_rule_files(folder)
        differences += [
            (folder / name).relative_to(root).as_posix()
            for name in sorted(source.keys() | copies.keys())
            if source.get(name) != copies.get(name)
        ]
    return differences


def build(root: Path) -> None:
    source = read_rule_files(root / "rulebook")
    for folder in copy_folders(root):
        for name in read_rule_files(folder).keys() - source.keys():
            (folder / name).unlink()
        if source:
            folder.mkdir(parents=True, exist_ok=True)
        for name, text in source.items():
            (folder / name).write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the rulebook copies.")
    parser.add_argument(
        "--check", action="store_true", help="change nothing; fail if a copy differs"
    )
    args = parser.parse_args()

    if not args.check:
        build(ROOT)
        print(f"Copied {len(read_rule_files(ROOT / 'rulebook'))} rule file(s).")
        return 0

    differences = find_differences(ROOT)
    if differences:
        print("Out of date; run python tools/build_rules.py:", file=sys.stderr)
        print("\n".join(differences), file=sys.stderr)
        return 1
    print("Rulebook copies are up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
