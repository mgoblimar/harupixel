import re
from pathlib import Path

import pytest

from harupixel import __version__

ROOT = Path(__file__).resolve().parents[1]
INSTALL = (
    'pip install "harupixel @ git+https://github.com/mgoblimar/harupixel'
    f'@v{__version__}"'
)
LINK = re.compile(r"\]\((?!https?://)([^)#]+)\)")
MAX_BODY_LINES = 500

TRIGGERS = {
    "pixel-art": ["sprite", "pixel art", "palette", "tileset", "cleanup"],
    "pixel-animation": [
        *("sprite", "pixel art", "walk cycle", "run cycle", "idle", "rig"),
        *("keyframes", "frames"),
    ],
}


def read_skill(skill: str) -> tuple[str, str]:
    text = (ROOT / "skills" / skill / "SKILL.md").read_text("utf-8")
    _, frontmatter, body = text.split("---\n", 2)
    return frontmatter, body


@pytest.mark.parametrize("skill", TRIGGERS)
def test_description_names_the_trigger_words(skill: str) -> None:
    frontmatter, _ = read_skill(skill)

    missing = [
        word for word in TRIGGERS[skill] if not re.search(rf"\b{word}\b", frontmatter)
    ]
    assert missing == []


@pytest.mark.parametrize("skill", TRIGGERS)
def test_body_is_short_and_installs_this_version(skill: str) -> None:
    _, body = read_skill(skill)

    assert len(body.splitlines()) < MAX_BODY_LINES
    assert INSTALL in body
    assert f"already prints `{__version__}`" in body


@pytest.mark.parametrize("skill", TRIGGERS)
def test_links_lead_to_files_inside_the_skill(skill: str) -> None:
    folder = ROOT / "skills" / skill
    pages = [folder / "SKILL.md", *(folder / "references").glob("*.md")]

    broken = [
        f"{page.name}: {link}"
        for page in pages
        for link in LINK.findall(page.read_text("utf-8"))
        if not (page.parent / link).resolve().is_relative_to(folder)
        or not (page.parent / link).is_file()
    ]
    assert broken == []
