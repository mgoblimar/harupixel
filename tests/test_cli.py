import subprocess
import sys
from pathlib import Path

import pytest

from harupixel.cli import main


def test_installed_command_shows_help() -> None:
    suffix = ".exe" if sys.platform == "win32" else ""
    command = Path(sys.executable).parent / f"harupixel{suffix}"

    result = subprocess.run([command, "--help"], capture_output=True, text=True)

    assert result.returncode == 0, result.stderr
    assert "check" in result.stdout


def test_check_says_it_is_not_built_and_does_not_pass(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main(["check"])

    assert capsys.readouterr().out == "not built yet\n"
    assert exit_code != 0
