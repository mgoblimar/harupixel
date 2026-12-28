# HaruPixel

HaruPixel helps AI agents make better pixel art, and shows a person what to look at before they approve it. It has three parts:

- **Two [Agent Skills](https://agentskills.io/specification):** `pixel-art` for sprites, tiles, props and scenes, and `pixel-animation` for motion.
- **One rulebook** that both skills share, in `rulebook/`.
- **A checking tool,** `harupixel`, that will flag the pixels that break a rule.

The agent proposes; only a person passes, fails or accepts a fix.

## Status

Version 0.1 is in progress. The rulebook has its first 15 rules, `harupixel check` runs five checks and `harupixel preview` turns frames into GIFs. Both skills are still stubs.

Version 0.1 is small on purpose: 10-15 rules and five checks, used on real work before anything else is added.

## Development

Needs Python 3.12 or newer.

```sh
python -m venv .venv
. .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"

ruff check .
pyright
pytest
python tools/build_rules.py --check
```

## Licence

[MIT](LICENSE)
