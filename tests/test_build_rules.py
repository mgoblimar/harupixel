import importlib.util
import json
from importlib import resources
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "build_rules", ROOT / "tools/build_rules.py"
)
assert SPEC and SPEC.loader
build_rules = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_rules)

RULE = """# LN: Lines

### LN-1 SHOULD: no orphan pixels
Every pixel touches its own colour.
- Why: a lone pixel is noise.
- Check: auto (orphans). Threshold: 0 on sprites.
- Since: 0.1. Source: Someone, Somewhere.
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "rulebook").mkdir()
    (tmp_path / "rulebook/README.md").write_text("### Not a rule\n", encoding="utf-8")
    (tmp_path / "rulebook/LN.md").write_text(RULE, encoding="utf-8")
    (tmp_path / "skills/demo").mkdir(parents=True)
    (tmp_path / "skills/demo/SKILL.md").write_text("demo", encoding="utf-8")
    return tmp_path


def test_parses_every_field_of_a_rule() -> None:
    assert build_rules.parse_rules({"LN.md": RULE}) == [
        {
            "id": "LN-1",
            "level": "SHOULD",
            "area": "LN",
            "text": "No orphan pixels. Every pixel touches its own colour.",
            "why": "a lone pixel is noise.",
            "check": "auto (orphans). Threshold: 0 on sprites",
            "since": "0.1",
            "source": "Someone, Somewhere",
        }
    ]


@pytest.mark.parametrize(
    ("file_name", "text", "message"),
    [
        ("LN.md", RULE.replace("- Why: a lone pixel is noise.\n", ""), "rule format"),
        ("LN.md", RULE.replace("SHOULD", "OUGHT"), "rule format"),
        ("LN.md", RULE.replace("SHOULD", "MUST"), "can't be a MUST"),
        ("LN.md", RULE.replace("### LN-1", "## LN-1"), "one title line"),
        ("LN.md", "\ufeff" + RULE, "one title line"),
        ("LN.md", "# LN: Lines\n\n", "one title line"),
        ("CS.md", RULE, "another area"),
        ("LN.md", RULE + RULE.removeprefix("# LN: Lines\n"), "more than once: LN-1"),
    ],
)
def test_rejects_a_broken_rule(file_name: str, text: str, message: str) -> None:
    with pytest.raises(build_rules.RuleError, match=message):
        build_rules.parse_rules({file_name: text})


def test_an_auto_check_can_be_demoted_to_may() -> None:
    [rule] = build_rules.parse_rules({"LN.md": RULE.replace("SHOULD", "MAY")})

    assert rule["level"] == "MAY"


def test_build_then_check_finds_no_difference(repo: Path) -> None:
    build_rules.build(repo)

    copies = repo / "skills/demo/references/rulebook"
    assert (copies / "LN.md").read_text(encoding="utf-8") == RULE
    assert (copies / "README.md").is_file()
    assert build_rules.find_differences(repo) == []


def test_check_lists_changed_missing_and_leftover_files(repo: Path) -> None:
    build_rules.build(repo)
    copies = repo / "skills/demo/references/rulebook"
    (repo / "src/harupixel/rules.json").write_text("[]", encoding="utf-8")
    (copies / "LN.md").unlink()
    (copies / "OLD.md").write_text("old", encoding="utf-8")

    assert build_rules.find_differences(repo) == [
        "src/harupixel/rules.json",
        "skills/demo/references/rulebook/LN.md",
        "skills/demo/references/rulebook/OLD.md",
    ]


def test_build_removes_leftover_copies(repo: Path) -> None:
    build_rules.build(repo)
    leftover = repo / "skills/demo/references/rulebook/OLD.md"
    leftover.write_text("old", encoding="utf-8")

    build_rules.build(repo)

    assert not leftover.exists()


def test_built_files_in_this_repo_are_current() -> None:
    assert build_rules.find_differences(ROOT) == []


def test_package_holds_the_15_rules() -> None:
    text = resources.files("harupixel").joinpath("rules.json").read_text("utf-8")
    rules = json.loads(text)

    assert len(rules) == 15
    assert {rule["since"] for rule in rules} == {"0.1"}
    assert [rule["id"] for rule in rules if rule["check"].startswith("auto")] == [
        *("CL-1", "CL-2", "CS-1", "CS-2", "LN-1"),
    ]
    assert [rule["id"] for rule in rules if rule["level"] == "MAY"] == ["CL-2"]
