from collections import Counter
from pathlib import Path

import pytest
from PIL import Image

from harupixel.examples import EXAMPLES, main

ROOT = Path(__file__).resolve().parents[1]
COLOUR_LIMIT = 16
AUTO_RULES = ["cs-1", "cs-2", "ln-1", "cl-1", "cl-2"]

Pixels = dict[tuple[int, int], tuple[int, int, int, int]]


def visible_pixels(image: Image.Image) -> Pixels:
    rgba = image.convert("RGBA")
    pixels: Pixels = {}
    for y in range(rgba.height):
        for x in range(rgba.width):
            red, green, blue, alpha = rgba.getpixel((x, y))  # type: ignore[misc]
            if alpha:
                pixels[x, y] = (red, green, blue, alpha)
    return pixels


def palette() -> set[str]:
    return set((ROOT / "palettes/endesga-32.hex").read_text("utf-8").split())


def colours(pixels: Pixels) -> set[str]:
    return {bytes(pixel[:3]).hex() for pixel in pixels.values()}


def lone_pixels(pixels: Pixels) -> int:
    steps = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]
    return sum(
        all(pixels.get((x + dx, y + dy)) != colour for dx, dy in steps)
        for (x, y), colour in pixels.items()
    )


def column_run_widths(image: Image.Image) -> Counter[int]:
    """Widths between the columns where the picture changes."""
    rgba = image.convert("RGBA")
    columns = [
        rgba.crop((x, 0, x + 1, rgba.height)).tobytes() for x in range(rgba.width)
    ]
    edges = [0, *(x for x in range(1, len(columns)) if columns[x] != columns[x - 1])]
    ends = [*edges[1:], len(columns)]
    return Counter(end - start for start, end in zip(edges, ends, strict=True))


def test_palette_has_32_different_colours() -> None:
    lines = (ROOT / "palettes/endesga-32.hex").read_text("utf-8").splitlines()

    assert len(lines) == len(set(lines)) == 32
    assert all(len(bytes.fromhex(line)) == 3 for line in lines)


@pytest.mark.parametrize("rule", AUTO_RULES)
def test_good_examples_break_no_auto_rule(rule: str) -> None:
    image = EXAMPLES[f"{rule}-good"]()
    pixels = visible_pixels(image)

    assert {pixel[3] for pixel in pixels.values()} == {255}
    assert lone_pixels(pixels) == 0
    assert colours(pixels) <= palette()
    assert len(colours(pixels)) <= COLOUR_LIMIT


def test_cs_1_only_the_bad_example_has_uneven_blocks() -> None:
    good = column_run_widths(EXAMPLES["cs-1-good"]())
    bad = column_run_widths(EXAMPLES["cs-1-bad"]())

    assert all(width % 4 == 0 for width in good)
    assert {2, 3} <= set(bad)


def test_cs_2_bad_example_has_half_transparent_pixels() -> None:
    pixels = visible_pixels(EXAMPLES["cs-2-bad"]())

    assert {pixel[3] for pixel in pixels.values()} == {128, 255}


def test_ln_1_bad_example_has_four_lone_pixels() -> None:
    assert lone_pixels(visible_pixels(EXAMPLES["ln-1-bad"]())) == 4


def test_cl_1_bad_example_has_one_colour_off_the_palette() -> None:
    assert len(colours(visible_pixels(EXAMPLES["cl-1-bad"]())) - palette()) == 1


def test_cl_2_bad_example_only_has_too_many_colours() -> None:
    pixels = visible_pixels(EXAMPLES["cl-2-bad"]())

    assert len(colours(pixels)) > COLOUR_LIMIT
    assert colours(pixels) <= palette()
    assert lone_pixels(pixels) == 0


@pytest.mark.parametrize("skill", ["pixel-art", "pixel-animation"])
def test_saved_examples_match_the_code(skill: str) -> None:
    folder = ROOT / "skills" / skill / "assets" / "examples"

    assert {path.stem for path in folder.glob("*.png")} == set(EXAMPLES)
    for name, draw in EXAMPLES.items():
        drawn = draw()
        with Image.open(folder / f"{name}.png") as saved:
            assert (saved.size, saved.tobytes()) == (drawn.size, drawn.tobytes()), name


def test_main_writes_into_every_skill(tmp_path: Path) -> None:
    skill = tmp_path / "skills" / "demo"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("demo", encoding="utf-8")

    assert main(["--root", str(tmp_path)]) == 0
    assert len(list((skill / "assets/examples").glob("*.png"))) == len(EXAMPLES)


def test_main_fails_outside_the_repo(tmp_path: Path) -> None:
    assert main(["--root", str(tmp_path)]) == 1
