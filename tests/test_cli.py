"""Exercise the installed entry point from outside the source tree."""

import subprocess
from importlib.metadata import version
from pathlib import Path


def test_installed_version(tmp_path: Path) -> None:
    result = subprocess.run(
        ["llm-eval", "--version"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )
    assert result.stdout.strip() == f"llm-eval {version('llm-eval-engine')}"
    assert not result.stderr


def test_unknown_option_cannot_report_success(tmp_path: Path) -> None:
    result = subprocess.run(
        ["llm-eval", "--invalid-option"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    assert result.returncode == 2
    assert "--invalid-option" in result.stderr
