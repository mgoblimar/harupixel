from pathlib import Path

import pytest
from PIL import Image, ImageSequence

from harupixel.cli import main
from harupixel.examples import draw_mushroom
from harupixel.preview import write_preview

WIDTH, HEIGHT = 20, 18


def draw_frame(step: int) -> Image.Image:
    """The mushroom, one pixel further along at each step."""
    frame = Image.new("RGBA", (WIDTH, HEIGHT))
    frame.paste(draw_mushroom(), (step % 4, 1))
    return frame


def save_frames(folder: Path, count: int) -> Path:
    folder.mkdir()
    for step in range(count):
        draw_frame(step).save(folder / f"walk{step + 1}.png")
    return folder


def save_strip(path: Path, count: int) -> Path:
    strip = Image.new("RGBA", (WIDTH * count, HEIGHT))
    for step in range(count):
        strip.paste(draw_frame(step), (step * WIDTH, 0))
    strip.save(path)
    return path


def read_gif(path: Path) -> tuple[list[Image.Image], list[int]]:
    with Image.open(path) as gif:
        shown = [
            (frame.convert("RGBA"), int(frame.info["duration"]))
            for frame in ImageSequence.Iterator(gif)
        ]
        assert gif.info["loop"] == 0
    return [frame for frame, _ in shown], [duration for _, duration in shown]


def test_folder_makes_two_gifs_that_match_the_frames(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Twelve frames, so walk10 must come after walk9 and not after walk1.
    folder, out = save_frames(tmp_path / "walk", 12), tmp_path / "out"

    assert main(["preview", str(folder), "--scale", "3", "--out", str(out)]) == 0

    assert sorted(p.name for p in out.iterdir()) == ["preview-1x.gif", "preview-3x.gif"]
    for zoom in (1, 3):
        frames, durations = read_gif(out / f"preview-{zoom}x.gif")
        size = (WIDTH * zoom, HEIGHT * zoom)
        assert len(frames) == 12
        assert set(durations) == {80, 90}
        assert sum(durations) == 1000
        for step, frame in enumerate(frames):
            wanted = draw_frame(step).resize(size, Image.Resampling.NEAREST)
            assert frame.size == size
            assert frame.getchannel("A").tobytes() == wanted.getchannel("A").tobytes()
            blank = Image.new("RGBA", size)
            assert (
                Image.alpha_composite(blank, frame).tobytes()
                == Image.alpha_composite(blank, wanted).tobytes()
            )
    assert capsys.readouterr().out.startswith("12 frames, 12 fps, 1.00 s\n")


def test_strip_is_cut_into_frames(tmp_path: Path) -> None:
    strip = save_strip(tmp_path / "strip.png", 4)

    preview = write_preview(strip, tmp_path / "out", frames=4, fps=10, scale=2)

    frames, durations = read_gif(preview.paths[1])
    assert (preview.frames, preview.fps, preview.seconds) == (4, 10, 0.4)
    assert durations == [100] * 4
    assert {frame.size for frame in frames} == {(WIDTH * 2, HEIGHT * 2)}
    assert frames[0].tobytes() != frames[1].tobytes()


def test_equal_frames_are_not_merged(tmp_path: Path) -> None:
    folder = tmp_path / "hold"
    folder.mkdir()
    for step in range(3):
        draw_mushroom().save(folder / f"{step}.png")

    preview = write_preview(folder, tmp_path / "out", scale=1)

    assert [path.name for path in preview.paths] == ["preview-1x.gif"]
    frames, durations = read_gif(preview.paths[0])
    assert len(frames) == len(durations) == 3


def test_close_colours_stay_apart(tmp_path: Path) -> None:
    folder = tmp_path / "close"
    folder.mkdir()
    frame = Image.new("RGBA", (16, 15))
    for index in range(240):
        frame.putpixel((index % 16, index // 16), (100, index // 16, index % 16, 255))
    frame.save(folder / "1.png")

    preview = write_preview(folder, tmp_path / "out", scale=1)

    assert read_gif(preview.paths[0])[0][0].tobytes() == frame.tobytes()


def test_many_colours_still_make_a_gif(tmp_path: Path) -> None:
    folder = tmp_path / "scene"
    folder.mkdir()
    Image.linear_gradient("L").convert("RGB").save(folder / "1.png")
    many = Image.merge(
        "RGB", [Image.linear_gradient("L").rotate(a) for a in (0, 90, 180)]
    )
    many.save(folder / "2.png")

    preview = write_preview(folder, tmp_path / "out", scale=1)

    assert len(read_gif(preview.paths[0])[0]) == 2


@pytest.mark.parametrize(
    "options",
    [
        ["strip.png"],
        ["strip.png", "--frames", "3"],
        ["strip.png", "--frames", "0"],
        ["strip.png", "--frames", "4", "--fps", "0"],
        ["strip.png", "--frames", "4", "--scale", "0"],
        ["strip.png", "--frames", "4", "--scale", "9999"],
        ["strip.png", "--frames", "4", "--scale", "1000"],
        ["walk", "--frames", "2"],
        ["empty"],
        ["mixed"],
        ["gone.png", "--frames", "2"],
    ],
)
def test_bad_input_writes_nothing(tmp_path: Path, options: list[str]) -> None:
    save_strip(tmp_path / "strip.png", 4)
    save_frames(tmp_path / "walk", 2)
    (tmp_path / "empty").mkdir()
    draw_mushroom().save(save_frames(tmp_path / "mixed", 2) / "walk3.png")
    out = tmp_path / "out"

    assert (
        main(["preview", str(tmp_path / options[0]), *options[1:], "--out", str(out)])
        == 2
    )
    assert not out.exists()


def test_scale_must_be_a_whole_number(tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        main(["preview", str(tmp_path), "--scale", "2.5"])


def test_a_broken_frame_leaves_no_half_gif(tmp_path: Path) -> None:
    folder, out = save_frames(tmp_path / "walk", 3), tmp_path / "out"
    last = folder / "walk3.png"
    last.write_bytes(last.read_bytes()[:60])

    assert main(["preview", str(folder), "--out", str(out)]) == 2
    assert list(out.iterdir()) == []


def test_a_keep_mask_is_not_a_frame(tmp_path: Path) -> None:
    folder = save_frames(tmp_path / "walk", 3)
    Image.new("L", (WIDTH, HEIGHT)).save(folder / "walk1.keep.png")

    assert write_preview(folder, tmp_path / "out").frames == 3
