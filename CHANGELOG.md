# Changelog

All notable changes to HaruPixel are listed here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

While HaruPixel is in 0.x, any rule change is a minor version, and its entry names each rule added, changed or retired.

## [Unreleased]

### Added

- Repo scaffold: stubs of the `pixel-art` and `pixel-animation` skills, an empty rulebook, the `harupixel` command, the rulebook build script and CI.
- Rulebook 0.1, the first 15 rules: CS-1, CS-2, LN-1, CL-1, CL-2, SH-1, SH-2, OL-1, RD-1, GN-1, GN-2, GN-3, GN-4, MO-1 and TM-1.
- `rules.json`, built from the rulebook and shipped inside the package.
- The Endesga 32 palette, and a good and a bad example image for each auto-checked rule, drawn by code.
- `harupixel check`: the alpha, scale, orphans, off-palette and colour count checks, for one PNG or a folder. It prints JSON (`schema.json`) and draws an overlay for each image, and a contact sheet for a folder.
- `<name>.keep.png` beside an image marks the lone pixels that LN-1 leaves alone.
- `harupixel preview`: GIFs at 1x and at a whole-number scale, from a folder of frames or a strip.
