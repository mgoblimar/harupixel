# Rulebook

The single source for HaruPixel's rules, with one Markdown file per area.

| File | Area |
| --- | --- |
| CS | Canvas and scale |
| LN | Lines and clusters |
| CL | Colour |
| SH | Shading and light |
| OL | Outlines |
| RD | Readability |
| GN | Generated art |
| MO | Motion |
| TM | Timing |

## How to read a rule

Each rule has an ID and a level in its heading, one sentence that states it, and three lines below:

- **Why:** the reason, so you can tell when the rule doesn't fit.
- **Check:** `auto` names the check in the `harupixel` tool and its threshold; `eye` means a person looks.
- **Since** is the version that added the rule. **Source** is the page it comes from. "HaruPixel practice" means it comes from this project's own work and has no outside source.

## Levels

- **MUST** is for rules a person checks and that never bend.
- **SHOULD** is the default. Break it only with a written reason, in the review or in the project's `harupixel.toml`.
- **MAY** is a technique to try. An automatic check at this level is a hint: look at what it flags, but no reason is needed to leave it.

Every automatic check starts as a SHOULD. It can become a MUST only after it has proved itself on real art, and it drops to MAY when it flags too much good art.

The agent proposes; only a person passes, fails or accepts a fix. A person's Pass overrides a failed rule.

## Changing rules

- While HaruPixel is in 0.x, any rule change is a minor version, and the CHANGELOG names each rule added, changed or retired.
- Rules are retired, never deleted, and an ID is never used again.
- Edit rules only in the repo's `rulebook/` folder, then run `python tools/build_rules.py`. It writes `src/harupixel/rules.json` and the copies in each skill's `references/rulebook/`.
