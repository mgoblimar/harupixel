# HaruPixel for agents

Start with the skill that fits the task:

- Still art (sprite, tile, prop, scene): [skills/pixel-art/SKILL.md](skills/pixel-art/SKILL.md)
- Motion (walk cycle, idle, rig, frames): [skills/pixel-animation/SKILL.md](skills/pixel-animation/SKILL.md)

Both skills follow the shared rules in [rulebook/](rulebook/README.md).

The tool works from any shell:

- `harupixel check <png or folder> [--profile harupixel.toml] [--kind sprite|scene] [--out dir]` prints JSON and draws overlays, plus a contact sheet for a folder. It exits with 0 even when it flags something, so read the results. An empty `results` list means that none of the five checks flagged the image, not that a person passed it.
- `harupixel preview <folder of frames, or strip.png --frames N> [--fps 12] [--scale N] [--out dir]` makes GIFs. It checks nothing.

You propose; only a person passes, fails or accepts a fix.

## Changing this repo

- Edit rules in `rulebook/` only, then run `python tools/build_rules.py`. The copies in `skills/*/references/rulebook/` are built.
- Before a commit, run `ruff check .`, `pyright`, `pytest` and `python tools/build_rules.py --check`.
- Stage files by path; never use `git add -A` or `git add .`.
- This repo is public. Add only posted art or examples drawn by code.
