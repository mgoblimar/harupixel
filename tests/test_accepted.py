"""Old colours that a person accepted for one sprite, in harupixel.toml."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from PIL import Image

from harupixel.check import HaruPixelError, load_profile, package_text
from harupixel.cli import main
from harupixel.examples import rgba

SCHEMA = json.loads(package_text("schema.json"))
INSIDE, OLD, NEW = rgba("e43b44"), rgba("123456"), rgba("abcdef")
LOLA = '[accepted.lola]\ncolours = ["#123456"]\nreason = "her old colours"\n'


@pytest.fixture
def art(tmp_path: Path) -> Path:
    """Three stripes: a palette colour, an old one and a new one."""
    folder = tmp_path / "art"
    folder.mkdir()
    image = Image.new("RGBA", (6, 6), INSIDE)
    image.paste(OLD, (0, 2, 6, 4))
    image.paste(NEW, (0, 4, 6, 6))
    image.save(folder / "lola.png")
    (folder / "harupixel.toml").write_text(LOLA, encoding="utf-8")
    return folder


def run(art: Path, *extra: str) -> int:
    profile = str(art / "harupixel.toml")
    out = str(art.parent / "out")
    image = str(art / "lola.png")
    return main(["check", image, "--profile", profile, "--out", out, *extra])


def test_only_colours_that_were_not_accepted_are_flagged(
    art: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(art, "--sprite", "lola") == 0

    printed = json.loads(capsys.readouterr().out)
    Draft202012Validator(SCHEMA).validate(printed)
    [result] = printed["results"]
    assert result["rule"] == "CL-1"
    assert result["colours"] == ["abcdef"]
    assert result["flagged"] == 12
    assert {y for _, y in result["pixels"]} == {4, 5}


def test_report_says_whose_accepted_colours_it_used(
    art: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run(art, "--sprite", "lola")

    used = json.loads(capsys.readouterr().out)["accepted"]
    assert used == {"sprite": "lola", "reason": "her old colours"}


def test_without_the_sprites_name_every_stray_colour_is_flagged(
    art: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run(art)

    printed = json.loads(capsys.readouterr().out)
    assert printed["results"][0]["colours"] == ["123456", "abcdef"]
    assert "accepted" not in printed


def test_a_sprite_the_profile_does_not_name_is_an_error(
    art: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(art, "--sprite", "lolo") == 2

    printed = capsys.readouterr()
    assert printed.out == ""
    assert "[accepted.lolo]" in printed.err


def test_a_scene_has_no_sprite_to_accept_colours_for(
    art: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(art, "--sprite", "lola", "--kind", "scene") == 2
    assert "--kind scene" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("accepted = 3", "must be a table"),
        ("[accepted]\nlola = 3", "must be a table"),
        ('[accepted.lola]\ncolours = ["123456"]', "needs a reason"),
        ('[accepted.lola]\ncolours = ["123456"]\nreason = " "', "needs a reason"),
        ('[accepted.lola]\nreason = "ok"', "list of hex colours"),
        ('[accepted.lola]\ncolours = [1]\nreason = "ok"', "list of hex colours"),
        ('[accepted.lola]\ncolours = ["red"]\nreason = "ok"', "not a hex colour: red"),
        ('[accepted.lola]\ncolours = []\nreason = "ok"', "no colours"),
    ],
)
def test_broken_accepted_table_is_refused(
    tmp_path: Path, text: str, message: str
) -> None:
    path = tmp_path / "harupixel.toml"
    path.write_text(text, encoding="utf-8")

    with pytest.raises(HaruPixelError, match=message):
        load_profile(path)
