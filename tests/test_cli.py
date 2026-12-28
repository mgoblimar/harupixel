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
    assert "preview" in result.stdout


def test_check_needs_an_image(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(["check"])

    assert stopped.value.code == 2
    assert capsys.readouterr().out == ""
