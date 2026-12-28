"""Pictures of check results: an overlay for one image, a sheet for a batch."""

from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import islice
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from harupixel.check import Point, Result, open_rgba

RULE_COLOURS = {
    "CS-2": "#00e5ff",
    "CS-1": "#ff9100",
    "LN-1": "#ffea00",
    "CL-1": "#76ff03",
    "CL-2": "#d500f9",
}
BACKDROP = "#8a8a8a"  # behind clear pixels
PAPER, INK = "#1e1e1e", "#f2f2f2"

OVERLAY_SIZE, MAX_ZOOM = 1200, 16
MIN_HALO_ZOOM = 8  # room for a dark line inside a box, so it shows on any colour
MARGIN, LINE, SWATCH, FONT_SIZE = 8, 20, 12, 14

CELL, SHEET_COLUMNS, SHEET_ITEMS = 320, 2, 80
ART_SIZE = CELL - 16  # leaves room for the frames around it


@dataclass(frozen=True)
class SheetItem:
    path: Path
    title: str
    results: Sequence[Result]


def whole_zoom(size: tuple[int, int], target: int) -> int:
    return max(1, min(MAX_ZOOM, target // max(size)))


def enlarge(image: Image.Image, zoom: int) -> Image.Image:
    """The image at a whole-number zoom, on a plain backdrop."""
    size = (image.width * zoom, image.height * zoom)
    big = image.resize(size, Image.Resampling.NEAREST)
    flat = Image.new("RGB", size, BACKDROP)
    flat.paste(big, (0, 0), big)
    return flat


def draw_boxes(
    image: Image.Image, results: Sequence[Result], zoom: int, shrink: int = 1
) -> Image.Image:
    """Box each flagged pixel, or frame the image when a rule flags all of it.

    shrink is how many of the flagged art's pixels went into one of the image's.
    """
    whole = [result for result in results if not result.finding.pixels]
    frame = 3 * len(whole) + 1
    picture = enlarge(image, zoom)
    canvas = Image.new(
        "RGB", (picture.width + 2 * frame, picture.height + 2 * frame), PAPER
    )
    canvas.paste(picture, (frame, frame))
    draw = ImageDraw.Draw(canvas)
    for index, result in enumerate(whole):
        inset = 3 * index
        corner = (canvas.width - 1 - inset, canvas.height - 1 - inset)
        draw.rectangle(
            (inset, inset, *corner), outline=RULE_COLOURS[result.rule], width=2
        )
    drawn: Counter[Point] = Counter()
    for result in results:
        for point in dict.fromkeys(
            (x // shrink, y // shrink) for x, y in result.finding.pixels
        ):
            # Two rules on one pixel: the second box goes around the first.
            drawn[point] += 1
            gap = drawn[point]
            left, top = (frame + value * zoom for value in point)
            right, bottom = left + zoom - 1, top + zoom - 1
            if zoom >= MIN_HALO_ZOOM:
                halo = (
                    left + gap - 1,
                    top + gap - 1,
                    right - gap + 1,
                    bottom - gap + 1,
                )
                draw.rectangle(halo, outline=PAPER)
            box = (left - gap, top - gap, right + gap, bottom + gap)
            draw.rectangle(box, outline=RULE_COLOURS[result.rule])
    return canvas


def legend_line(result: Result) -> str:
    note = " (overridden in the profile)" if result.override is not None else ""
    return f"{result.rule} {result.check}: {result.finding.message}{note}"


def draw_overlay(image: Image.Image, results: Sequence[Result]) -> Image.Image:
    """The boxed image above a legend of the rules it goes over."""
    boxed = draw_boxes(image, results, whole_zoom(image.size, OVERLAY_SIZE))
    font = ImageFont.load_default(FONT_SIZE)
    lines = [legend_line(result) for result in results] or ["No flags"]
    text_left = 2 * MARGIN + SWATCH
    text_width = max(int(font.getlength(line)) for line in lines)
    width = max(boxed.width, text_left + text_width + MARGIN)
    canvas = Image.new(
        "RGB", (width, boxed.height + 2 * MARGIN + LINE * len(lines)), PAPER
    )
    canvas.paste(boxed, (0, 0))
    draw = ImageDraw.Draw(canvas)
    for index, line in enumerate(lines):
        top = boxed.height + MARGIN + LINE * index
        if results:
            colour = RULE_COLOURS[results[index].rule]
            draw.rectangle((MARGIN, top + 3, MARGIN + SWATCH, top + 15), fill=colour)
        draw.text((text_left, top), line, fill=INK, font=font)
    return canvas


def draw_item(item: SheetItem, width: int, height: int) -> Image.Image:
    art = open_rgba(item.path)
    shrink = -(-max(art.size) // ART_SIZE)
    image = art.reduce(shrink) if shrink > 1 else art
    zoom = whole_zoom(image.size, ART_SIZE)
    tile = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(tile)
    font = ImageFont.load_default(FONT_SIZE)
    draw.text((MARGIN, MARGIN), item.title, fill=INK, font=font)
    left = MARGIN
    for result in item.results:
        text = f"{result.rule} ({result.finding.flagged})"
        colour = RULE_COLOURS[result.rule]
        draw.text((left, MARGIN + LINE), text, fill=colour, font=font)
        left += int(font.getlength(text)) + 2 * MARGIN
    if not item.results:
        draw.text((left, MARGIN + LINE), "No flags", fill=INK, font=font)
    top = 2 * MARGIN + 2 * LINE
    tile.paste(enlarge(image, zoom), (MARGIN, top))
    boxed = draw_boxes(image, item.results, zoom, shrink)
    tile.paste(boxed, (2 * MARGIN + CELL, top))
    return tile


def draw_sheet(items: Iterable[SheetItem], count: int) -> Image.Image:
    """Each image beside its overlay. Only one item is held at a time."""
    columns = min(SHEET_COLUMNS, count)
    rows = -(-count // columns)
    width, height = 2 * CELL + 3 * MARGIN, CELL + 3 * MARGIN + 2 * LINE
    sheet = Image.new("RGB", (columns * width, rows * height), PAPER)
    for index, item in enumerate(items):
        row, column = divmod(index, columns)
        sheet.paste(draw_item(item, width, height), (column * width, row * height))
    return sheet


def write_sheets(items: Iterable[SheetItem], count: int, path: Path) -> list[Path]:
    """Write one sheet, or sheet.png, sheet-2.png and so on for a large batch."""
    waiting = iter(items)
    written: list[Path] = []
    for start in range(0, count, SHEET_ITEMS):
        page = start // SHEET_ITEMS + 1
        name = path.name if page == 1 else f"{path.stem}-{page}{path.suffix}"
        target = path.with_name(name)
        on_page = min(SHEET_ITEMS, count - start)
        draw_sheet(islice(waiting, on_page), on_page).save(target)
        written = [*written, target]
    return written
