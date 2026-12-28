# HaruPixel for agents

Start with the skill that fits the task:

- Still art (sprite, tile, prop, scene): [skills/pixel-art/SKILL.md](skills/pixel-art/SKILL.md)
- Motion (walk cycle, idle, rig, frames): [skills/pixel-animation/SKILL.md](skills/pixel-animation/SKILL.md)

Both skills follow the shared rules in [rulebook/](rulebook/README.md).

The checking tool works from any shell: `harupixel --help`. In this version `harupixel check` only prints "not built yet", so don't report any art as checked.

You propose; only a person passes, fails or accepts a fix.

## Changing this repo

- Edit rules in `rulebook/` only, then run `python tools/build_rules.py`. The copies in `skills/*/references/rulebook/` are built.
- Before a commit, run `ruff check .`, `pyright`, `pytest` and `python tools/build_rules.py --check`.
- Stage files by path; never use `git add -A` or `git add .`.
- This repo is public. Add only posted art or examples drawn by code.
