"""CLI surface: version, help, skills directory resolution and stdout hygiene."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from v_mcp import __version__

REPO = Path(__file__).resolve().parent.parent


def run(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "v_mcp", *args],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
        env={**os.environ, **(env or {})},
    )


def test_version_is_the_package_version() -> None:
    result = run("--version")
    assert result.returncode == 0
    assert result.stdout.strip() == __version__
    assert result.stderr == ""


def test_help_documents_stdio_and_the_skills_dir() -> None:
    result = run("--help")
    assert result.returncode == 0
    assert "--skills-dir" in result.stdout
    assert "stdio" in result.stdout
    assert "V_MCP_SKILLS_DIR" in result.stdout


def test_a_missing_skills_directory_exits_non_zero_on_stderr(tmp_path: Path) -> None:
    result = run("--skills-dir", str(tmp_path / "nope"))
    assert result.returncode == 1
    assert result.stdout == ""
    assert "skills directory not found" in result.stderr


def test_a_broken_catalog_is_reported_on_stderr(tmp_path: Path) -> None:
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "SKILL.md").write_text("# nada\n", encoding="utf-8")
    result = run("--skills-dir", str(tmp_path))
    assert result.returncode == 1
    assert result.stdout == ""
    assert "must begin" in result.stderr


def test_the_flag_wins_over_the_environment(tmp_path: Path) -> None:
    env = {"V_MCP_SKILLS_DIR": str(tmp_path / "from-env")}
    result = run("--skills-dir", str(tmp_path / "from-flag"), env=env)
    assert result.returncode == 1
    assert "from-flag" in result.stderr


def test_the_environment_variable_is_honoured(tmp_path: Path) -> None:
    result = run(env={"V_MCP_SKILLS_DIR": str(tmp_path / "from-env")})
    assert result.returncode == 1
    assert "from-env" in result.stderr


@pytest.mark.parametrize("flag", ["--host", "--port", "--transport", "--http"])
def test_no_http_surface_exists(flag: str) -> None:
    result = run(flag, "0.0.0.0")
    assert result.returncode == 2
    assert flag in result.stderr
    assert result.stdout == ""
