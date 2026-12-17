"""Cover the CLI directly and exercise its installed entry point outside the source tree."""

import subprocess
from importlib.metadata import version
from pathlib import Path

import pytest

from llm_eval.cli import main


def test_no_arguments_show_help(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.argv", ["llm-eval"])
    assert main() == 0
    output = capsys.readouterr()
    assert "LLM Eval Engine" in output.out
    assert "--version" in output.out
    assert not output.err


def test_installed_help(tmp_path: Path) -> None:
    result = subprocess.run(
        ["llm-eval", "--help"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
    )
    assert "LLM Eval Engine" in result.stdout
    assert "--version" in result.stdout
    assert not result.stderr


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
