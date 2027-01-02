# Changelog

All notable changes to HaruPixel are listed here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

While HaruPixel is in 0.x, any rule change is a minor version, and its entry names each rule added, changed or retired.

## [Unreleased]

### Added

- `[accepted.<sprite>]` in `harupixel.toml` keeps the colours outside the palette that a person accepted for one sprite, with a reason. `harupixel check --sprite <sprite>` then flags only other colours (CL-1). The other checks don't change.
- The off-palette result lists its `colours`, and the report names the `accepted` entry it used.

### Changed

- Both skills: every character and prop, new or reused, is checked alone as a sprite before the first preview, because `--kind scene` runs only the scale check.

## [0.1.0] - 2026-12-28

### Added

- The `pixel-art` skill, with a prompting guide, and the `pixel-animation` skill, with a timing guide and a rig guide. In both, the agent checks its own work before it shows it, and only a person passes it.
- Rulebook 0.1, the first 15 rules: CS-1, CS-2, LN-1, CL-1, CL-2, SH-1, SH-2, OL-1, RD-1, GN-1, GN-2, GN-3, GN-4, MO-1 and TM-1. LN-1 is flagged only when over 2% of the visible pixels are lone. CL-2 is a MAY, with a limit of 16 colours unless the profile sets another.
- `rules.json`, built from the rulebook and shipped inside the package.
- The Endesga 32 palette, and a good and a bad example image for each auto-checked rule, drawn by code.
- `harupixel check`: the alpha, scale, orphans, off-palette and colour count checks, for one PNG or a folder. It prints JSON (`schema.json`) and draws an overlay for each image, and a contact sheet for a folder.
- `<name>.keep.png` beside an image marks the lone pixels that LN-1 leaves alone.
- `harupixel preview`: GIFs at 1x and at a whole-number scale, from a folder of frames or a strip.
- CI: lint, types, tests, a check that the built rule files are current, and `skills-ref validate` on both skills.

[Unreleased]: https://github.com/mgoblimar/harupixel/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/mgoblimar/harupixel/releases/tag/v0.1.0
