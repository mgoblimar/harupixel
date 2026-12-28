"""This repo is public: fail if anything private is tracked."""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_PNG = re.compile(r"skills/[^/]+/assets/examples/.+")


def tracked_paths() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
    )
    return [path for path in result.stdout.decode("utf-8").split("\0") if path]


def is_private(path: str) -> bool:
    lowered = path.lower()
    return lowered.startswith("docs/private/") or lowered.split("/")[-1] == "plan.md"


def is_misplaced_png(path: str) -> bool:
    return path.lower().endswith(".png") and not EXAMPLE_PNG.fullmatch(path)


def test_no_private_path_is_tracked() -> None:
    assert [path for path in tracked_paths() if is_private(path)] == []


def test_tracked_pngs_are_only_skill_examples() -> None:
    assert [path for path in tracked_paths() if is_misplaced_png(path)] == []


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("docs/private/notes.md", True),
        ("PLAN.md", True),
        ("docs/plan.md", True),
        ("docs/guide.md", False),
    ],
)
def test_is_private(path: str, expected: bool) -> None:
    assert is_private(path) is expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("hero.png", True),
        ("skills/pixel-art/assets/HERO.PNG", True),
        ("skills/pixel-art/assets/examples/ln-1-bad.png", False),
        ("README.md", False),
    ],
)
def test_is_misplaced_png(path: str, expected: bool) -> None:
    assert is_misplaced_png(path) is expected
