"""Turn frames into GIFs to judge motion by eye. It checks nothing."""

import contextlib
import re
import struct
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from PIL import GifImagePlugin, Image

from harupixel.check import KEEP_SUFFIX, SOLID, HaruPixelError, open_rgba

CLEAR_INDEX = 255
HALF = 128
MAX_FPS = 50  # browsers slow down a GIF frame shorter than 2/100 s
MAX_GIF_SIDE = 65535
MAX_FRAME_PIXELS = 4096 * 4096


@dataclass(frozen=True)
class Preview:
    paths: list[Path]
    frames: int
    fps: int
    seconds: float


@dataclass(frozen=True)
class Source:
    """Where the frames come from: a folder's files, or one strip."""

    files: list[Path]
    size: tuple[int, int]
    count: int

    def __iter__(self) -> Iterator[Image.Image]:
        if len(self.files) == self.count:
            yield from map(open_rgba, self.files)
            return
        strip = open_rgba(self.files[0])
        width, height = self.size
        for index in range(self.count):
            yield strip.crop((index * width, 0, (index + 1) * width, height))


def natural_key(path: Path) -> list[tuple[int, str]]:
    """Sort frame2 before frame10."""
    parts = re.findall(r"\d+|\D+", path.name.lower())
    return [(int(p), "") if p.isdecimal() else (-1, p) for p in parts]


def image_size(path: Path) -> tuple[int, int]:
    try:
        with Image.open(path) as image:  # reads only the header
            return image.size
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise HaruPixelError(f"can't read {path} as an image: {error}") from error


def find_frames(path: Path, frames: int | None) -> Source:
    if path.is_dir():
        if frames is not None:
            raise HaruPixelError("--frames is only for a strip, not a folder")
        names = (p for p in path.iterdir() if p.suffix.lower() == ".png")
        art = (p for p in names if not p.name.lower().endswith(KEEP_SUFFIX))
        files = sorted(art, key=natural_key)
        if not files:
            raise HaruPixelError(f"no PNG frames in {path}")
        size = image_size(files[0])
        for file in files:
            if image_size(file) != size:
                raise HaruPixelError(f"{file.name} isn't the size of {files[0].name}")
        return Source(files, size, len(files))
    if frames is None:
        raise HaruPixelError("a strip needs --frames, the number of frames in it")
    width, height = image_size(path)
    if frames < 1 or width % frames:
        raise HaruPixelError(
            f"{path.name} is {width} px wide: not {frames} even frames"
        )
    return Source([path], (width // frames, height), frames)


def to_gif_frame(image: Image.Image) -> Image.Image:
    """At most 255 colours, plus one index for clear pixels. No dithering."""
    clear = image.getchannel("A").point([SOLID] * HALF + [0] * HALF)
    solid = image.convert("RGB")
    solid.paste((0, 0, 0), mask=clear)
    frame = solid.quantize(
        CLEAR_INDEX, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    colours = bytes(frame.getpalette() or [])[: CLEAR_INDEX * 3]
    frame.putpalette(colours.ljust(768, b"\0"))
    frame.paste(CLEAR_INDEX, mask=clear)
    return frame


def gif_header(size: tuple[int, int]) -> bytes:
    """A GIF with no shared palette that loops for ever."""
    screen = struct.pack("<HHBBB", *size, 0x70, 0, 0)
    return b"GIF89a" + screen + b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"


def frame_delay(index: int, fps: int) -> int:
    """In 1/100 s, the GIF unit. Rounding the running total keeps the speed true."""
    return round((index + 1) * 100 / fps) - round(index * 100 / fps)


def write_preview(
    path: Path, out: Path, *, frames: int | None = None, fps: int = 12, scale: int = 4
) -> Preview:
    """Write preview-1x.gif and preview-<scale>x.gif, one frame at a time.

    Pillow's own GIF writer holds every frame in memory and merges equal ones,
    so the file is put together here from frames that Pillow encodes.
    """
    if not 1 <= fps <= MAX_FPS:
        raise HaruPixelError(f"--fps must be 1 to {MAX_FPS}")
    if scale < 1:
        raise HaruPixelError("--scale must be a whole number, 1 or more")
    source = find_frames(path, frames)
    width, height = source.size
    if (
        max(width, height) * scale > MAX_GIF_SIDE
        or width * height * scale**2 > MAX_FRAME_PIXELS
    ):
        raise HaruPixelError(f"--scale {scale} makes the GIF too large")

    out.mkdir(parents=True, exist_ok=True)
    zooms = sorted({1, scale})
    targets = [out / f"preview-{zoom}x.gif" for zoom in zooms]
    parts = [target.with_suffix(".part") for target in targets]
    try:
        with contextlib.ExitStack() as stack:
            files = [stack.enter_context(part.open("wb")) for part in parts]
            for zoom, file in zip(zooms, files, strict=True):
                file.write(gif_header((width * zoom, height * zoom)))
            for index, image in enumerate(source):
                frame = to_gif_frame(image)
                for zoom, file in zip(zooms, files, strict=True):
                    size = (width * zoom, height * zoom)
                    chunks = GifImagePlugin.getdata(
                        frame.resize(size, Image.Resampling.NEAREST),
                        duration=frame_delay(index, fps) * 10,
                        disposal=2,
                        transparency=CLEAR_INDEX,
                        include_color_table=True,
                    )
                    file.writelines(chunks)
            for file in files:
                file.write(b";")
        for part, target in zip(parts, targets, strict=True):
            part.replace(target)
    finally:
        for part in parts:
            part.unlink(missing_ok=True)
    return Preview(targets, source.count, fps, source.count / fps)
