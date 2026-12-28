"""Draw a good and a bad example image for each auto-checked rule.

Usage, from the repo root: python -m harupixel.examples
"""

import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from PIL import Image

Colour = tuple[int, int, int, int]

CLEAR: Colour = (0, 0, 0, 0)
WHOLE_ZOOM = 4
BROKEN_ZOOM = 2.5
HALF_ALPHA = 128
OFF_PALETTE_PINK = "ff7f86"  # close to f6757a, but not in Endesga 32
LONE_PIXELS = ((8, 6), (3, 8), (11, 5), (6, 9))

# Endesga 32 colours, lit from the top left.
MUSHROOM_COLOURS = {
    "K": "181425",
    "L": "f6757a",
    "R": "e43b44",
    "D": "a22633",
    "W": "ffffff",
    "S": "ead4aa",
    "T": "e4a672",
}
MUSHROOM = (
    "................",
    ".....KKKKKK.....",
    "...KKLLRRRRKK...",
    "..KLLLRRWWRRRK..",
    ".KLLRRRRWWRRRDK.",
    ".KLRWWRRRRRRDDK.",
    "KLRRWWRRRRRRRDDK",
    "KRRRRRRRRWWRRDDK",
    "KRRRRRRRRWWRDDDK",
    "KDDRRRRRRRRDDDDK",
    ".KKDDDDDDDDDDKK.",
    "...KKSSSSTTKK...",
    "....KSSSSTTK....",
    "....KSSSSTTK....",
    "....KSSSTTTK....",
    ".....KKKKKK.....",
)

QUILT_COLUMNS, QUILT_ROWS, PATCH = 5, 4, 3
QUILT_FEW = ("be4a2f", "feae34", "3e8948", "0099db")
QUILT_MANY = (
    *("be4a2f", "d77643", "ead4aa", "e4a672", "b86f50"),
    *("733e39", "a22633", "e43b44", "f77622", "feae34"),
    *("fee761", "63c74d", "3e8948", "265c42", "124e89"),
    *("0099db", "2ce8f5", "68386c", "b55088", "f6757a"),
)


def rgba(hex_colour: str, alpha: int = 255) -> Colour:
    red, green, blue = bytes.fromhex(hex_colour)
    return red, green, blue, alpha


def draw_mushroom(light: str = MUSHROOM_COLOURS["L"]) -> Image.Image:
    colours = {key: rgba(value) for key, value in MUSHROOM_COLOURS.items()}
    colours = {**colours, "L": rgba(light), ".": CLEAR}
    image = Image.new("RGBA", (len(MUSHROOM[0]), len(MUSHROOM)), CLEAR)
    for y, row in enumerate(MUSHROOM):
        for x, key in enumerate(row):
            image.putpixel((x, y), colours[key])
    return image


def draw_zoomed(zoom: float) -> Image.Image:
    sprite = draw_mushroom()
    size = (int(sprite.width * zoom), int(sprite.height * zoom))
    return sprite.resize(size, Image.Resampling.NEAREST)


def draw_soft_edge() -> Image.Image:
    """The mushroom with a half-transparent ring around its outline."""
    sprite = draw_mushroom()
    width, height = sprite.width + 2, sprite.height + 2
    image = Image.new("RGBA", (width, height), CLEAR)
    ring = rgba(MUSHROOM_COLOURS["K"], HALF_ALPHA)
    solid = [
        (x + 1, y + 1)
        for y, row in enumerate(MUSHROOM)
        for x, key in enumerate(row)
        if key != "."
    ]
    for x, y in solid:
        for beside in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            image.putpixel(beside, ring)
    image.paste(sprite, (1, 1), sprite)
    return image


def draw_lone_pixels() -> Image.Image:
    image = draw_mushroom()
    for x, y in LONE_PIXELS:
        image.putpixel((x, y), rgba(MUSHROOM_COLOURS["S"]))
    return image


def draw_quilt(colours: Sequence[str]) -> Image.Image:
    """A blanket of square patches inside a one-pixel outline."""
    size = (QUILT_COLUMNS * PATCH + 2, QUILT_ROWS * PATCH + 2)
    image = Image.new("RGBA", size, rgba(MUSHROOM_COLOURS["K"]))
    for index in range(QUILT_COLUMNS * QUILT_ROWS):
        row, column = divmod(index, QUILT_COLUMNS)
        left, top = 1 + column * PATCH, 1 + row * PATCH
        colour = rgba(colours[index % len(colours)])
        image.paste(colour, (left, top, left + PATCH, top + PATCH))
    return image


EXAMPLES: dict[str, Callable[[], Image.Image]] = {
    "cs-1-good": lambda: draw_zoomed(WHOLE_ZOOM),
    "cs-1-bad": lambda: draw_zoomed(BROKEN_ZOOM),
    "cs-2-good": draw_mushroom,
    "cs-2-bad": draw_soft_edge,
    "ln-1-good": draw_mushroom,
    "ln-1-bad": draw_lone_pixels,
    "cl-1-good": draw_mushroom,
    "cl-1-bad": lambda: draw_mushroom(light=OFF_PALETTE_PINK),
    "cl-2-good": lambda: draw_quilt(QUILT_FEW),
    "cl-2-bad": lambda: draw_quilt(QUILT_MANY),
}


def write_examples(folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    paths = [folder / f"{name}.png" for name in EXAMPLES]
    for path, draw in zip(paths, EXAMPLES.values(), strict=True):
        draw().save(path)
    return paths


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Draw the rule examples.")
    parser.add_argument("--root", type=Path, default=Path("."), help="the repo root")
    root: Path = parser.parse_args(argv).root

    skills = sorted(path.parent for path in root.glob("skills/*/SKILL.md"))
    if not skills:
        print(f"No skills/*/SKILL.md under {root.resolve()}", file=sys.stderr)
        return 1
    for skill in skills:
        written = write_examples(skill / "assets" / "examples")
        print(f"Drew {len(written)} examples for {skill.name}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
