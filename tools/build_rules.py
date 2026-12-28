"""Build rules.json and each skill's rulebook copy, or check they are current.

Usage: python tools/build_rules.py [--check]
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_JSON = Path("src/harupixel/rules.json")
README = "README.md"

HEADING = "### "
TITLE = re.compile(r"# [A-Z]{2}: .+\n\n")
RULE = re.compile(
    r"### (?P<id>(?P<area>[A-Z]{2})-[1-9]\d*) "
    r"(?P<level>MUST|SHOULD|MAY): (?P<title>.+)\n"
    r"(?P<sentence>[^-#\n].*)\n"
    r"- Why: (?P<why>.+)\n"
    r"- Check: (?P<check>(?:auto \([a-z -]+\)|eye)\..*)\n"
    r"- Since: (?P<since>\d+\.\d+)\. Source: (?P<source>.+)\n*"
)


class RuleError(ValueError):
    """A rule file doesn't follow the rule format."""


def parse_rule(block: str, file_name: str) -> dict[str, str]:
    heading = block.splitlines()[0]
    match = RULE.fullmatch(block)
    if match is None:
        raise RuleError(f"{file_name}: not in the rule format: {heading}")
    rule = match.groupdict()
    if rule["area"] != Path(file_name).stem:
        raise RuleError(f"{file_name}: rule of another area: {heading}")
    if rule["check"].startswith("auto") and rule["level"] != "SHOULD":
        raise RuleError(f"{file_name}: an auto check starts as SHOULD: {heading}")
    title = rule["title"][0].upper() + rule["title"][1:]
    return {
        "id": rule["id"],
        "level": rule["level"],
        "area": rule["area"],
        "text": f"{title}. {rule['sentence']}",
        "why": rule["why"],
        "check": rule["check"].removesuffix("."),
        "since": rule["since"],
        "source": rule["source"].removesuffix("."),
    }


def parse_file(text: str, file_name: str) -> list[dict[str, str]]:
    title, *blocks = re.split(rf"^{HEADING}", text, flags=re.MULTILINE)
    if TITLE.fullmatch(title) is None or not blocks:
        raise RuleError(f"{file_name}: needs one title line, then '{HEADING}' rules")
    return [parse_rule(HEADING + block, file_name) for block in blocks]


def parse_rules(files: dict[str, str]) -> list[dict[str, str]]:
    """Read every rule in the area files. The README holds no rules."""
    rules = [
        rule
        for name, text in files.items()
        if name != README
        for rule in parse_file(text, name)
    ]
    ids = [rule["id"] for rule in rules]
    repeated = sorted({rule_id for rule_id in ids if ids.count(rule_id) > 1})
    if repeated:
        raise RuleError(f"used more than once: {', '.join(repeated)}")
    return rules


def read_markdown(folder: Path) -> dict[str, str]:
    return {
        path.name: path.read_text(encoding="utf-8")
        for path in sorted(folder.glob("*.md"))
    }


def copy_folders(root: Path) -> list[Path]:
    skills = sorted(path.parent for path in root.glob("skills/*/SKILL.md"))
    return [skill / "references" / "rulebook" for skill in skills]


def built_files(root: Path) -> dict[Path, str]:
    """Return the text of every file the rulebook builds, by path."""
    source = read_markdown(root / "rulebook")
    rules = json.dumps(parse_rules(source), indent=2, ensure_ascii=False)
    copies = {
        folder / name: text
        for folder in copy_folders(root)
        for name, text in source.items()
    }
    return {root / RULES_JSON: rules + "\n", **copies}


def leftover_copies(root: Path, built: dict[Path, str]) -> list[Path]:
    copies = [path for folder in copy_folders(root) for path in folder.glob("*.md")]
    return sorted(path for path in copies if path not in built)


def find_differences(root: Path) -> list[str]:
    """List every built file that is missing, changed or no longer needed."""
    built = built_files(root)
    changed = [
        path
        for path, text in built.items()
        if not path.is_file() or path.read_text(encoding="utf-8") != text
    ]
    paths = [*changed, *leftover_copies(root, built)]
    return [path.relative_to(root).as_posix() for path in paths]


def build(root: Path) -> int:
    """Write every built file and return how many there are."""
    built = built_files(root)
    for path in leftover_copies(root, built):
        path.unlink()
    for path, text in built.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return len(built)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the rulebook files.")
    parser.add_argument(
        "--check", action="store_true", help="change nothing; fail if a file differs"
    )
    args = parser.parse_args()

    try:
        if not args.check:
            print(f"Wrote {build(ROOT)} files.")
            return 0
        differences = find_differences(ROOT)
    except RuleError as error:
        print(error, file=sys.stderr)
        return 1

    if differences:
        print("Out of date; run python tools/build_rules.py:", file=sys.stderr)
        print("\n".join(differences), file=sys.stderr)
        return 1
    print("Built rulebook files are up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
