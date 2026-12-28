# HaruPixel

HaruPixel helps AI agents make better pixel art, and shows a person what to look at before they approve it. It has three parts:

- **Two [Agent Skills](https://agentskills.io/specification):** `pixel-art` for sprites, tiles, props and scenes, and `pixel-animation` for motion.
- **One rulebook** that both skills share, in `rulebook/`.
- **A checking tool,** `harupixel`, that flags the pixels that break a rule.

The agent proposes; only a person passes, fails or accepts a fix.

## Status

Version 0.1 is small on purpose: two skills, 15 rules and five checks, used on real work before anything else is added. The checks look at single images. Nothing checks motion yet; `harupixel preview` makes GIFs for a person to judge.

## Install

The skills install the tool themselves in their first step. To install only the tool, with Python 3.12 or newer:

```sh
pip install "harupixel @ git+https://github.com/mgoblimar/harupixel@v0.1.0"
```

### Claude Code

Get the repo at the released version:

```sh
git clone --branch v0.1.0 https://github.com/mgoblimar/harupixel
cd harupixel
```

Then copy both skills into `~/.claude/skills` to use them in every project, or into a project's `.claude/skills` to use them only there:

```sh
mkdir -p ~/.claude/skills
cp -r skills/pixel-art skills/pixel-animation ~/.claude/skills/
```

In Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
Copy-Item -Recurse skills\pixel-art, skills\pixel-animation "$HOME\.claude\skills"
```

Or link them, so that updating the clone updates the skills:

```sh
mkdir -p ~/.claude/skills
ln -s "$PWD/skills/pixel-art" "$PWD/skills/pixel-animation" ~/.claude/skills/
```

On Windows, making links needs PowerShell run as administrator, or PowerShell 7 with Developer Mode on:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
foreach ($skill in "pixel-art", "pixel-animation") {
    New-Item -ItemType SymbolicLink -Path "$HOME\.claude\skills\$skill" -Target "$PWD\skills\$skill"
}
```

### Other agents

Clone the repo and point your agent to [AGENTS.md](AGENTS.md). It names the skill to read for each kind of task, and the commands work from any shell.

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
