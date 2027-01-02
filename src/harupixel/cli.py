"""The harupixel command."""

import argparse
import json
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

from harupixel import __version__
from harupixel.check import (
    KEEP_SUFFIX,
    HaruPixelError,
    check_file,
    default_profile,
    load_profile,
    open_rgba,
    report,
)
from harupixel.preview import write_preview
from harupixel.sheet import SheetItem, draw_overlay, write_sheets

DEFAULT_OUT = Path("harupixel-out")
EXIT_BAD_INPUT = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="harupixel",
        description="Check pixel art against the HaruPixel rulebook.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser(
        "check",
        help="check a PNG or a folder of PNGs",
        description="Print what the five checks flag as JSON and draw overlays. "
        "Flags are for a person to judge, so they don't change the exit code.",
    )
    check.add_argument("path", type=Path, help="a PNG or a folder of PNGs")
    check.add_argument(
        "--profile",
        type=Path,
        help="a harupixel.toml (default: Endesga 32, 16 colours)",
    )
    check.add_argument("--kind", choices=("sprite", "scene"), default="sprite")
    check.add_argument(
        "--sprite",
        metavar="NAME",
        help="also allow the colours in the profile's [accepted.NAME]",
    )
    check.set_defaults(run=run_check)

    preview = commands.add_parser(
        "preview",
        help="turn frames into GIFs",
        description="Write a GIF at 1x and one enlarged. It checks nothing.",
    )
    preview.add_argument("path", type=Path, help="a folder of PNG frames, or a strip")
    preview.add_argument("--frames", type=int, help="how many frames the strip has")
    preview.add_argument("--fps", type=int, default=12)
    preview.add_argument("--scale", type=int, default=4, help="a whole number")
    preview.set_defaults(run=run_preview)

    for command in (check, preview):
        command.add_argument(
            "--out", type=Path, default=DEFAULT_OUT, help="default: %(default)s"
        )
    return parser


def find_images(path: Path) -> list[Path]:
    if not path.is_dir():
        return [path]
    images = sorted(
        file
        for file in path.iterdir()
        if file.suffix.lower() == ".png" and not file.name.lower().endswith(KEEP_SUFFIX)
    )
    if not images:
        raise HaruPixelError(f"no PNGs in {path}")
    return images


def run_check(args: argparse.Namespace) -> None:
    path: Path = args.path
    out: Path = args.out
    is_folder = path.is_dir()
    if out.resolve() == (path if is_folder else path.parent).resolve():
        raise HaruPixelError("--out must be another folder than the art's own")
    profile = load_profile(args.profile) if args.profile else default_profile()
    accepted = None
    if args.sprite is not None:
        if args.kind == "scene":
            raise HaruPixelError("--sprite can't be used with --kind scene")
        profile = profile.for_sprite(args.sprite)
        reason = profile.accepted[args.sprite].reason
        accepted = {"sprite": args.sprite, "reason": reason}

    images = find_images(path)
    reports: list[str] = []

    def check_each() -> Iterator[SheetItem]:
        """One image at a time, so a large batch doesn't fill the memory."""
        for image in images:
            results = check_file(image, profile, args.kind)
            out.mkdir(parents=True, exist_ok=True)
            name = f"{image.stem}-overlay.png" if is_folder else "overlay.png"
            draw_overlay(open_rgba(image), results).save(out / name)
            printed = report(image.name, args.kind, results, accepted)
            reports.append(json.dumps(printed))
            yield SheetItem(image, image.name, results)

    if is_folder:
        write_sheets(check_each(), len(images), out / "sheet.png")
        print("[" + ",\n ".join(reports) + "]")
    else:
        for _ in check_each():
            pass
        print(reports[0])


def run_preview(args: argparse.Namespace) -> None:
    done = write_preview(
        args.path, args.out, frames=args.frames, fps=args.fps, scale=args.scale
    )
    print(f"{done.frames} frames, {done.fps} fps, {done.seconds:.2f} s")
    for path in done.paths:
        print(path)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        args.run(args)
    except (HaruPixelError, OSError) as error:
        print(f"harupixel: {error}", file=sys.stderr)
        return EXIT_BAD_INPUT
    return 0
