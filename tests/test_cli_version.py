"""CLI version introspection tests for glon."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from glon import __version__
from glon.cli import main

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("flag", ["--version", "-V"])
def test_cli_version_flag(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, flag: str
) -> None:
    """`glon --version` / `-V` prints the version without running update checks."""
    called = False

    def _unexpected_update_check(_pkg: str) -> None:
        nonlocal called
        called = True

    monkeypatch.setattr("glon.autoupdate.check_for_updates", _unexpected_update_check)
    main([flag])
    assert not called
    captured = capsys.readouterr()
    assert captured.out.strip() == f"glon {__version__}"


def test_cli_version_subprocess() -> None:
    """Running `python -m glon.cli --version` exits 0 and prints the version."""
    env = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(REPO_ROOT),
    }
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "glon.cli", "--version"],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert proc.returncode == 0
    assert proc.stdout.strip() == f"glon {__version__}"
