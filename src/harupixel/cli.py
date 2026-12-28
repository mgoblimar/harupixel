"""The harupixel command."""

import argparse
from collections.abc import Sequence

from harupixel import __version__

EXIT_NOT_BUILT = 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="harupixel",
        description="Check pixel art against the HaruPixel rulebook.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="check an image (not built yet)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    build_parser().parse_args(argv)
    # `check` is the only command. It exits non-zero so that no script
    # mistakes the stub for a passed check.
    print("not built yet")
    return EXIT_NOT_BUILT
