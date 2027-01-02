"""The five automatic checks. They report; only a person passes or fails art."""

import json
import math
import tomllib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from importlib import resources
from pathlib import Path
from typing import Any, Literal

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from harupixel import __version__

Kind = Literal["sprite", "scene"]
Pixels = NDArray[np.uint8]
Mask = NDArray[np.bool_]
Edges = NDArray[np.signedinteger[Any]]
Point = tuple[int, int]

SOLID = 255
DEFAULT_PALETTE = "endesga-32.hex"
DEFAULT_MAX_COLOURS = 16
MAX_LONE_PERCENT = 2  # of the visible pixels
KEEP_SUFFIX = ".keep.png"

# Scale detection: the block sizes to look for, how much of the picture one
# must explain, and how likely it may be that it fits by chance.
MAX_BLOCK, MAX_DENOMINATOR = 32, 8
MIN_EDGES, MIN_FIT = 3, 0.9
MAX_CHANCE = 1e-4
ROUNDING = 1e-6


class HaruPixelError(ValueError):
    """Something the user gave can't be used."""


@dataclass(frozen=True)
class Accepted:
    """Colours outside the palette that a person accepted for one sprite."""

    colours: frozenset[str]
    reason: str


@dataclass(frozen=True)
class Profile:
    palette: frozenset[str]
    max_colours: int = DEFAULT_MAX_COLOURS
    overrides: Mapping[str, str] = field(default_factory=dict)
    accepted: Mapping[str, Accepted] = field(default_factory=dict)

    def for_sprite(self, name: str) -> "Profile":
        """The same profile, with this sprite's accepted colours in the palette."""
        if name not in self.accepted:
            raise HaruPixelError(f"the profile has no [accepted.{name}]")
        return replace(self, palette=self.palette | self.accepted[name].colours)


@dataclass(frozen=True)
class Finding:
    """What one check measured. It is flagged when it is over the threshold."""

    flagged: int
    threshold: int
    message: str
    pixels: tuple[Point, ...] = ()
    colours: tuple[str, ...] = ()


@dataclass(frozen=True)
class Result:
    rule: str
    level: str
    check: str
    finding: Finding
    override: str | None = None

    def to_json(self) -> dict[str, Any]:
        reason = {} if self.override is None else {"override": self.override}
        strays = self.finding.colours
        colours = {"colours": list(strays)} if strays else {}
        return {
            "rule": self.rule,
            "level": self.level,
            "check": self.check,
            "flagged": self.finding.flagged,
            "threshold": self.finding.threshold,
            "pixels": [list(point) for point in self.finding.pixels],
            "message": self.finding.message,
            **colours,
            **reason,
        }


# --- profile -----------------------------------------------------------------


def package_text(name: str) -> str:
    return resources.files("harupixel").joinpath(name).read_text("utf-8")


def rule_levels() -> dict[str, str]:
    return {
        rule["id"]: rule["level"] for rule in json.loads(package_text("rules.json"))
    }


def parse_palette(text: str, name: str) -> frozenset[str]:
    colours = [line.strip().removeprefix("#").lower() for line in text.splitlines()]
    colours = [colour for colour in colours if colour]
    for colour in colours:
        if len(colour) != 6 or not set(colour) <= set("0123456789abcdef"):
            raise HaruPixelError(f"{name}: not a hex colour: {colour}")
    if not colours:
        raise HaruPixelError(f"{name}: no colours in this palette")
    return frozenset(colours)


def default_profile() -> Profile:
    return Profile(parse_palette(package_text(DEFAULT_PALETTE), DEFAULT_PALETTE))


def read_overrides(table: object, name: str) -> dict[str, str]:
    if not isinstance(table, dict):
        raise HaruPixelError(f"{name}: [overrides] must be a table")
    levels = rule_levels()
    for rule, reason in table.items():
        if rule not in levels:
            raise HaruPixelError(f"{name}: [overrides] names an unknown rule: {rule}")
        if levels[rule] == "MUST":
            raise HaruPixelError(f"{name}: {rule} is a MUST and can't be overridden")
        if not isinstance(reason, str) or not reason.strip():
            raise HaruPixelError(f"{name}: the override of {rule} needs a reason")
    return dict(table)


def read_accepted(table: object, name: str) -> dict[str, Accepted]:
    if not isinstance(table, dict):
        raise HaruPixelError(f"{name}: [accepted] must be a table")
    accepted: dict[str, Accepted] = {}
    for sprite, entry in table.items():
        where = f"{name}: [accepted.{sprite}]"
        if not isinstance(entry, dict):
            raise HaruPixelError(f"{where} must be a table")
        colours, reason = entry.get("colours"), entry.get("reason")
        if not isinstance(colours, list) or not all(
            isinstance(colour, str) for colour in colours
        ):
            raise HaruPixelError(f"{where} needs a list of hex colours")
        if not isinstance(reason, str) or not reason.strip():
            raise HaruPixelError(f"{where} needs a reason")
        accepted[sprite] = Accepted(parse_palette("\n".join(colours), where), reason)
    return accepted


def load_profile(path: Path) -> Profile:
    """Read a harupixel.toml. Its palette path is relative to its own folder."""
    try:
        data = tomllib.loads(path.read_text("utf-8-sig"))
        table = data.get("palette", {})
        if not isinstance(table, dict):
            raise HaruPixelError(f"{path}: [palette] must be a table")
        file = table.get("file")
        if file is None:
            palette = default_profile().palette
        elif isinstance(file, str):
            palette = parse_palette((path.parent / file).read_text("utf-8-sig"), file)
        else:
            raise HaruPixelError(f"{path}: palette file must be a path in quotes")
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise HaruPixelError(f"can't read the profile {path}: {error}") from error
    limit = table.get("max_colours_sprite", DEFAULT_MAX_COLOURS)
    if type(limit) is not int or limit < 1:
        raise HaruPixelError(f"{path}: max_colours_sprite must be 1 or more")
    return Profile(
        palette,
        limit,
        read_overrides(data.get("overrides", {}), str(path)),
        read_accepted(data.get("accepted", {}), str(path)),
    )


# --- images ------------------------------------------------------------------


def open_rgba(path: Path) -> Image.Image:
    try:
        with Image.open(path) as image:
            if image.mode[0] in "IF":  # Pillow would clip these, not scale them
                raise HaruPixelError(f"{path} has 16 bits or more: save it as 8-bit")
            return image.convert("RGBA")
    except HaruPixelError:
        raise
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise HaruPixelError(f"can't read {path} as an image: {error}") from error


def read_keep_mask(path: Path, size: tuple[int, int]) -> Mask | None:
    """The mask beside an image: any visible pixel that isn't black is kept."""
    mask_path = path.with_name(path.stem + KEEP_SUFFIX)
    if not mask_path.is_file():
        return None
    mask = open_rgba(mask_path)
    if mask.size != size:
        raise HaruPixelError(f"{mask_path} must be the same size as {path.name}")
    pixels = np.asarray(mask)
    return (pixels[..., 3] > 0) & pixels[..., :3].any(axis=2)


def points(mask: Mask) -> tuple[Point, ...]:
    """Flagged pixels as (x, y), row by row."""
    return tuple((int(x), int(y)) for y, x in np.argwhere(mask))


def count(number: int, noun: str) -> str:
    return f"{number} {noun}{'' if number == 1 else 's'}"


def packed_rgb(pixels: Pixels) -> NDArray[np.int64]:
    wide = pixels.astype(np.int64)
    return wide[..., 0] << 16 | wide[..., 1] << 8 | wide[..., 2]


def visible_colours(pixels: Pixels) -> NDArray[np.int64]:
    return np.unique(packed_rgb(pixels)[pixels[..., 3] > 0])


# --- the checks --------------------------------------------------------------


def check_alpha(pixels: Pixels) -> Finding:
    alpha = pixels[..., 3]
    found = points((alpha != 0) & (alpha != SOLID))
    return Finding(len(found), 0, count(len(found), "half-transparent pixel"), found)


def check_orphans(pixels: Pixels, keep: Mask | None) -> Finding:
    """Pixels with no neighbour of their own colour among the eight around them."""
    height, width = pixels.shape[:2]
    visible = pixels[..., 3] > 0
    colour = packed_rgb(pixels) << 8 | pixels[..., 3]
    padded = np.pad(colour, 1, constant_values=-1)
    lone = visible.copy()
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            if (dy, dx) != (1, 1):
                lone &= padded[dy : dy + height, dx : dx + width] != colour
    if keep is not None:
        lone &= ~keep
    found = points(lone)
    threshold = int(visible.sum()) * MAX_LONE_PERCENT // 100
    return Finding(len(found), threshold, count(len(found), "lone pixel"), found)


def check_off_palette(pixels: Pixels, palette: frozenset[str]) -> Finding:
    allowed = np.array([int(colour, 16) for colour in palette], dtype=np.int64)
    strays = np.setdiff1d(visible_colours(pixels), allowed)
    found = points(np.isin(packed_rgb(pixels), strays) & (pixels[..., 3] > 0))
    message = (
        f"{count(len(found), 'pixel')} in {count(len(strays), 'colour')} "
        "outside the palette"
    )
    return Finding(len(found), 0, message, found, tuple(f"{c:06x}" for c in strays))


def check_colour_count(pixels: Pixels, limit: int) -> Finding:
    colours = len(visible_colours(pixels))
    return Finding(colours, limit, f"{count(colours, 'colour')}, the limit is {limit}")


def edge_positions(pixels: Pixels) -> Edges:
    """The columns where the picture differs from the column before."""
    return np.flatnonzero((pixels[:, 1:] != pixels[:, :-1]).any(axis=(0, 2))) + 1


def block_sizes(longest: int) -> list[float]:
    """Zooms to try: simple fractions, and any whole size enlarged to this one."""
    fractions = {
        top / bottom
        for bottom in range(1, MAX_DENOMINATOR + 1)
        for top in range(bottom + 1, MAX_BLOCK * bottom + 1)
    }
    resized = {longest / source for source in range(2, longest)}
    return sorted(size for size in fractions | resized if size <= MAX_BLOCK)


def edges_on_even_grid(edges: Edges, block: float) -> int:
    """The most edges that one grid of this block size explains, wherever it starts.

    Rounded to whole pixels, the lines of a grid leave remainders within one
    pixel of each other. So count the remainders in the best one-pixel window.
    """
    rest = np.sort(edges % block)
    around = np.concatenate([rest, rest + block])
    start = rest - ROUNDING
    inside = np.searchsorted(around, start + 1) - np.searchsorted(around, start)
    return int(inside.max())


def resize_lines(source: int, length: int) -> Edges:
    """Where the blocks start when Pillow enlarges a side to this length.

    Pillow rounds exact halves both ways, so 150% and 250% need its own lines.
    """
    ramp = Image.fromarray(np.arange(source, dtype=np.int32)[None, :])
    big = np.asarray(ramp.resize((length, 1), Image.Resampling.NEAREST))[0]
    return np.flatnonzero(np.diff(big)) + 1


def log_tail(places: int, lines: int, edges: int, hits: int) -> float:
    """The log chance that at least this many random edges fall on the lines."""

    def log_choose(total: int, chosen: int) -> float:
        if not 0 <= chosen <= total:
            return -math.inf
        rest = math.lgamma(chosen + 1) + math.lgamma(total - chosen + 1)
        return math.lgamma(total + 1) - rest

    terms = [
        log_choose(lines, n) + log_choose(places - lines, edges - n)
        for n in range(hits, edges + 1)
    ]
    largest = max(terms)
    if largest == -math.inf:
        return 0.0
    scale = math.log(math.fsum(math.exp(term - largest) for term in terms))
    return min(0.0, largest + scale - log_choose(places, edges))


def log_chance(edges: Edges, length: int, block: float) -> float:
    """The log chance that random edges fit blocks of this size as well."""
    total, places = len(edges), length - 1
    enough = math.ceil(total * MIN_FIT)
    most_lines = math.ceil(length / block)
    if enough > most_lines + 1:
        return 0.0  # far more edges than the grid has lines
    chances = [0.0]
    hits = edges_on_even_grid(edges, block)
    if hits >= enough:
        # The grid may start at any edge, which gives that many ways to fit.
        fit = log_tail(places, max(hits, most_lines), total, hits)
        chances.append(fit + math.log(total))
    lines = resize_lines(max(1, round(length / block)), length)
    hits = len(np.intersect1d(edges, lines))
    if hits >= enough:
        chances.append(log_tail(places, len(lines), total, hits))
    return min(chances)


def broken_block(axes: Sequence[tuple[Edges, int]]) -> float | None:
    """The block size when it isn't a whole number, or None.

    Each axis is its edges and its length. A size counts only when chance
    can't explain how well it fits both axes.
    """
    axes = [(edges, length) for edges, length in axes if len(edges) >= MIN_EDGES]
    if not axes:
        return None
    longest = max(length for _, length in axes)
    sizes = block_sizes(longest)
    chances = {
        size: sum(log_chance(edges, length, size) for edges, length in axes)
        for size in sizes
    }

    sure = math.log(MAX_CHANCE / len(sizes))
    found = [size for size in sizes if chances[size] < sure]
    if not found or any(size.is_integer() for size in found):
        return None  # nothing stands out, or a whole size explains it

    def order(size: float) -> tuple[float, float]:
        """Least likely by chance first, then the size nearest a real resize."""
        exact = longest / max(1, round(longest / size))
        return round(chances[size], 6), abs(size - exact)

    return min(found, key=order)


def check_scale(pixels: Pixels) -> Finding:
    """Uneven blocks, as left by a nearest-neighbour zoom such as 250%.

    A blurred zoom has no blocks left to measure, so this doesn't find it.
    """
    turned = pixels.transpose(1, 0, 2)
    block = broken_block(
        [(edge_positions(side), side.shape[1]) for side in (pixels, turned)]
    )
    if block is None:
        return Finding(0, 0, "pixel blocks are a whole number wide")
    return Finding(1, 0, f"pixel blocks are about {block:.2f} px, not a whole number")


# --- running them ------------------------------------------------------------


def run_checks(
    image: Image.Image, profile: Profile, kind: Kind, keep: Mask | None = None
) -> list[Result]:
    """Every rule the image goes over, in the order of the check table."""
    pixels: Pixels = np.asarray(image.convert("RGBA"))
    sprite_only = kind == "sprite"
    checks: list[tuple[str, str, bool, Callable[[], Finding]]] = [
        ("CS-2", "alpha", sprite_only, lambda: check_alpha(pixels)),
        ("CS-1", "scale", True, lambda: check_scale(pixels)),
        ("LN-1", "orphans", sprite_only, lambda: check_orphans(pixels, keep)),
        (
            *("CL-1", "off-palette", sprite_only),
            lambda: check_off_palette(pixels, profile.palette),
        ),
        (
            *("CL-2", "colour count", sprite_only),
            lambda: check_colour_count(pixels, profile.max_colours),
        ),
    ]
    levels = rule_levels()
    results = [
        Result(rule, levels[rule], name, run(), profile.overrides.get(rule))
        for rule, name, applies, run in checks
        if applies
    ]
    return [r for r in results if r.finding.flagged > r.finding.threshold]


def check_file(path: Path, profile: Profile, kind: Kind) -> list[Result]:
    image = open_rgba(path)
    return run_checks(image, profile, kind, read_keep_mask(path, image.size))


def report(
    name: str,
    kind: Kind,
    results: list[Result],
    accepted: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    return {
        "harupixel": __version__,
        "image": name,
        "kind": kind,
        **({} if accepted is None else {"accepted": dict(accepted)}),
        "results": [result.to_json() for result in results],
    }
