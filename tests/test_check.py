import json
import tomllib
from pathlib import Path

import numpy as np
import pytest
from jsonschema import Draft202012Validator
from PIL import Image

from harupixel import __version__
from harupixel.check import (
    HaruPixelError,
    Profile,
    Result,
    default_profile,
    load_profile,
    open_rgba,
    package_text,
    read_overrides,
    run_checks,
)
from harupixel.cli import main
from harupixel.examples import EXAMPLES, draw_mushroom, draw_zoomed, rgba
from harupixel.sheet import RULE_COLOURS, SheetItem, draw_overlay, write_sheets

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads(package_text("schema.json"))
RED, BLUE = rgba("e43b44"), rgba("0099db")

# Any other rule that a bad example flags is listed here. So far there is none.
OTHER_FLAGS: dict[str, set[str]] = {
    "cs-1": set(),
    "cs-2": set(),
    "ln-1": set(),
    "cl-1": set(),
    "cl-2": set(),
}


def flagged_rules(results: list[Result]) -> set[str]:
    return {result.rule for result in results}


def check(image: Image.Image, profile: Profile | None = None) -> list[Result]:
    return run_checks(image, profile or default_profile(), "sprite")


def only(results: list[Result]) -> Result:
    assert len(results) == 1
    return results[0]


@pytest.fixture
def art(tmp_path: Path) -> Path:
    folder = tmp_path / "art"
    folder.mkdir()
    return folder


def write_profile(folder: Path, text: str) -> Path:
    path = folder / "harupixel.toml"
    path.write_text(text, encoding="utf-8")
    return path


# --- the checks ---------------------------------------------------------------


def test_clean_sprite_passes() -> None:
    assert check(draw_mushroom()) == []


@pytest.mark.parametrize("rule", OTHER_FLAGS)
def test_good_example_flags_nothing(rule: str) -> None:
    assert check(EXAMPLES[f"{rule}-good"]()) == []


@pytest.mark.parametrize("rule", OTHER_FLAGS)
def test_bad_example_flags_its_own_rule(rule: str) -> None:
    results = check(EXAMPLES[f"{rule}-bad"]())

    assert flagged_rules(results) == {rule.upper()} | OTHER_FLAGS[rule]


def test_scenes_only_get_the_scale_check() -> None:
    flagged = {
        rule: flagged_rules(
            run_checks(EXAMPLES[f"{rule}-bad"](), default_profile(), "scene")
        )
        for rule in OTHER_FLAGS
    }

    assert flagged == {rule: set() for rule in OTHER_FLAGS} | {"cs-1": {"CS-1"}}


def test_pixels_are_x_then_y() -> None:
    result = only(check(EXAMPLES["ln-1-bad"]()))

    assert result.finding.pixels == ((11, 5), (8, 6), (3, 8), (6, 9))
    assert result.finding.message == "4 lone pixels"


@pytest.mark.parametrize("canvas", [10, 40])
def test_lone_pixels_are_flagged_only_over_2_percent_of_the_visible_ones(
    canvas: int,
) -> None:
    image = Image.new("RGBA", (canvas, canvas))
    image.paste(RED, (0, 0, 10, 10))
    image.putpixel((1, 1), BLUE)
    image.putpixel((4, 4), BLUE)
    assert check(image) == []

    image.putpixel((7, 7), BLUE)
    finding = only(check(image)).finding
    assert (finding.flagged, finding.threshold) == (3, 2)


def test_a_diagonal_neighbour_is_enough() -> None:
    image = Image.new("RGBA", (6, 6), RED)
    image.putpixel((2, 2), BLUE)
    image.putpixel((3, 3), BLUE)

    assert check(image) == []


def test_a_lone_pixel_on_the_edge_is_flagged_but_clear_pixels_are_not() -> None:
    image = Image.new("RGBA", (6, 6))
    image.putpixel((0, 5), RED)

    assert only(check(image)).finding.pixels == ((0, 5),)


def test_colour_limit_is_the_last_number_allowed() -> None:
    image = EXAMPLES["cl-2-good"]()
    palette = default_profile().palette

    assert check(image, Profile(palette, max_colours=5)) == []
    result = only(check(image, Profile(palette, max_colours=4)))
    assert (result.finding.flagged, result.finding.threshold) == (5, 4)
    assert result.level == "MAY"


def test_colours_under_clear_pixels_do_not_count() -> None:
    image = draw_mushroom()
    image.putpixel((0, 0), (1, 2, 3, 0))

    assert check(image) == []


@pytest.mark.parametrize("zoom", [1.5, 2.5, 3.3])
def test_uneven_zoom_is_flagged(zoom: float) -> None:
    result = only([r for r in check(draw_zoomed(zoom)) if r.rule == "CS-1"])

    size = float(result.finding.message.split()[4])
    assert size == pytest.approx(zoom, rel=0.05)


def test_uneven_zoom_is_flagged_after_a_crop() -> None:
    image = draw_zoomed(2.5).crop((3, 2, 37, 39))

    assert flagged_rules(check(image)) == {"CS-1"}


@pytest.mark.parametrize("zoom", [1, 2, 3, 4, 8])
def test_whole_zoom_passes_also_after_a_crop(zoom: int) -> None:
    image = draw_zoomed(zoom)

    assert check(image) == []
    assert check(image.crop((1, 1, image.width, image.height))) == []


def test_native_art_is_not_taken_for_a_broken_zoom() -> None:
    # Blobs of random size at 1x, with a fixed seed.
    random = np.random.default_rng(7)
    for _ in range(100):
        image = Image.new("RGBA", (48, 48), RED)
        for _ in range(int(random.integers(1, 30))):
            left, top = (int(value) for value in random.integers(0, 44, 2))
            width, height = (int(value) for value in random.integers(2, 14, 2))
            image.paste(BLUE, (left, top, left + width, top + height))
        assert "CS-1" not in flagged_rules(check(image))


@pytest.mark.parametrize("size", [(1, 1), (1, 9), (2, 2)])
def test_tiny_and_empty_images_work(size: tuple[int, int]) -> None:
    assert check(Image.new("RGBA", size)) == []


# --- the profile --------------------------------------------------------------


def test_packaged_palette_matches_the_repo_palette() -> None:
    saved = (ROOT / "palettes/endesga-32.hex").read_text("utf-8")

    assert package_text("endesga-32.hex") == saved


def test_example_profile_works_once_copied_to_a_project() -> None:
    text = (ROOT / "examples/profile.toml").read_text("utf-8")
    data = tomllib.loads(text)

    assert (ROOT / data["palette"]["file"]).is_file()
    assert read_overrides(data["overrides"], "example") == data["overrides"]


def test_profile_brings_its_own_palette_limit_and_reasons(art: Path) -> None:
    (art / "two.hex").write_text("#E43B44\n0099db\n", encoding="utf-8")
    path = write_profile(
        art,
        '[palette]\nfile = "two.hex"\nmax_colours_sprite = 1\n'
        '[overrides]\n"LN-1" = "eyes"\n',
    )
    image = Image.new("RGBA", (6, 6), RED)
    image.putpixel((2, 2), BLUE)

    results = check(image, load_profile(path))

    assert [(r.rule, r.override) for r in results] == [("LN-1", "eyes"), ("CL-2", None)]
    assert results[0].to_json()["override"] == "eyes"
    assert "override" not in results[1].to_json()


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ('[overrides]\n"GN-1" = "no"', "GN-1 is a MUST"),
        ('[overrides]\n"XX-9" = "no"', "unknown rule: XX-9"),
        ('[overrides]\n"LN-1" = ""', "needs a reason"),
        ("overrides = 3", "must be a table"),
        ("palette = 3", "must be a table"),
        ("[palette]\nfile = 3", "path in quotes"),
        ('[palette]\nfile = "gone.hex"', "can't read the profile"),
        ('[palette]\nfile = "bad.hex"', "not a hex colour: red"),
        ('[palette]\nfile = "empty.hex"', "no colours"),
        ("[palette]\nmax_colours_sprite = 0", "1 or more"),
        ("[palette", "can't read the profile"),
    ],
)
def test_broken_profile_is_refused(art: Path, text: str, message: str) -> None:
    (art / "bad.hex").write_text("red\n", encoding="utf-8")
    (art / "empty.hex").write_text("\n", encoding="utf-8")

    with pytest.raises(HaruPixelError, match=message):
        load_profile(write_profile(art, text))


# --- the command --------------------------------------------------------------


def test_one_image_prints_the_planned_json(
    art: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    EXAMPLES["ln-1-bad"]().save(art / "hero.png")

    assert main(["check", str(art / "hero.png"), "--out", str(tmp_path / "out")]) == 0

    printed = json.loads(capsys.readouterr().out)
    Draft202012Validator(SCHEMA).validate(printed)
    pixels = printed["results"][0].pop("pixels")
    assert sorted(pixels) == [[3, 8], [6, 9], [8, 6], [11, 5]]
    assert printed == {
        "harupixel": __version__,
        "image": "hero.png",
        "kind": "sprite",
        "results": [
            {
                "rule": "LN-1",
                "level": "SHOULD",
                "check": "orphans",
                "flagged": 4,
                "threshold": 3,
                "message": "4 lone pixels",
            }
        ],
    }
    assert [path.name for path in (tmp_path / "out").iterdir()] == ["overlay.png"]


def test_folder_prints_a_list_and_writes_a_sheet(
    art: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for name, draw in EXAMPLES.items():
        draw().save(art / f"{name}.png")
    Image.new("L", (16, 16)).save(art / "ln-1-bad.keep.png")
    (art / "notes.txt").write_text("not art", encoding="utf-8")
    before = {path.name: path.read_bytes() for path in art.iterdir()}

    assert main(["check", str(art), "--out", str(tmp_path / "out")]) == 0

    printed = json.loads(capsys.readouterr().out)
    Draft202012Validator(SCHEMA).validate(printed)
    assert [one["image"] for one in printed] == sorted(f"{n}.png" for n in EXAMPLES)
    written = {path.name for path in (tmp_path / "out").iterdir()}
    assert written == {"sheet.png", *(f"{name}-overlay.png" for name in EXAMPLES)}
    assert {path.name: path.read_bytes() for path in art.iterdir()} == before


def test_keep_mask_skips_the_lone_pixels_it_marks(
    art: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    image = Image.new("RGBA", (6, 6), RED)
    image.putpixel((1, 1), BLUE)
    image.putpixel((4, 4), BLUE)
    image.save(art / "hero.png")
    mask = Image.new("L", (6, 6))
    mask.putpixel((1, 1), 255)
    mask.save(art / "hero.keep.png")

    main(["check", str(art / "hero.png"), "--out", str(tmp_path / "out")])

    pixels = json.loads(capsys.readouterr().out)["results"][0]["pixels"]
    assert pixels == [[4, 4]]


def test_bad_input_is_an_error_and_not_a_pass(
    art: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = ["--out", str(tmp_path / "out")]
    (art / "fake.png").write_text("not a picture", encoding="utf-8")
    empty = tmp_path / "empty"
    empty.mkdir()

    assert main(["check", str(art / "gone.png"), *out]) == 2
    assert main(["check", str(art / "fake.png"), *out]) == 2
    assert main(["check", str(empty), *out]) == 2
    draw_mushroom().save(art / "hero.png")
    Image.new("L", (3, 3)).save(art / "hero.keep.png")
    assert main(["check", str(art / "hero.png"), *out]) == 2
    assert main(["check", str(art / "hero.png"), "--out", str(art)]) == 2
    assert capsys.readouterr().out == ""


def test_schema_refuses_a_result_that_flags_nothing() -> None:
    Draft202012Validator.check_schema(SCHEMA)
    result = only(check(EXAMPLES["ln-1-bad"]())).to_json()
    bad = {"harupixel": "0", "image": "a.png", "kind": "sprite"}

    assert not Draft202012Validator(SCHEMA).is_valid(
        {**bad, "results": [{**result, "flagged": 0}]}
    )


# --- the pictures -------------------------------------------------------------


def test_overlay_boxes_each_flagged_pixel_in_its_rules_colour() -> None:
    image = EXAMPLES["ln-1-bad"]()
    zoom, frame = 16, 1

    overlay = draw_overlay(image, check(image))

    for x, y in ((8, 6), (3, 8), (11, 5), (6, 9)):
        corner = (frame + x * zoom, frame + y * zoom)
        assert overlay.getpixel((corner[0] - 1, corner[1] - 1)) == (255, 234, 0)
        middle = (corner[0] + zoom // 2, corner[1] + zoom // 2)
        assert overlay.getpixel(middle) == rgba("ead4aa")[:3]
    assert len(set(RULE_COLOURS.values())) == len(RULE_COLOURS) == 5


def test_overlay_frames_an_image_that_is_flagged_as_a_whole() -> None:
    image = EXAMPLES["cl-2-bad"]()

    overlay = draw_overlay(image, check(image))

    assert overlay.getpixel((0, 0)) == (213, 0, 249)


def test_a_large_batch_goes_on_more_than_one_sheet(art: Path, tmp_path: Path) -> None:
    draw_mushroom().save(art / "hero.png")
    items = [SheetItem(art / "hero.png", f"hero {n}", []) for n in range(81)]

    written = write_sheets(items, len(items), tmp_path / "sheet.png")

    assert [path.name for path in written] == ["sheet.png", "sheet-2.png"]
    assert all(path.is_file() for path in written)


def test_sheet_still_shows_the_box_on_a_large_image(art: Path, tmp_path: Path) -> None:
    for x in (300, 301, 302, 303, 511):
        image = Image.new("RGBA", (1024, 1024))
        image.putpixel((x, 77), BLUE)
        image.save(art / "large.png")
        item = SheetItem(art / "large.png", "large", check(image))

        [path] = write_sheets([item], 1, tmp_path / "sheet.png")

        with Image.open(path) as sheet:
            overlay_cell = sheet.crop((336, 56, sheet.width, sheet.height))
            colours = overlay_cell.getcolors(1 << 20) or []
        assert (255, 234, 0) in {colour for _, colour in colours}


def test_16_bit_art_is_refused_instead_of_misread(art: Path) -> None:
    Image.new("I;16", (4, 4), 30000).save(art / "deep.png")

    with pytest.raises(HaruPixelError, match="save it as 8-bit"):
        open_rgba(art / "deep.png")


def test_files_saved_with_a_byte_order_mark_work(art: Path) -> None:
    (art / "one.hex").write_text("e43b44\n", encoding="utf-8-sig")
    path = art / "harupixel.toml"
    path.write_text('[palette]\nfile = "one.hex"\n', encoding="utf-8-sig")

    assert load_profile(path).palette == {"e43b44"}
