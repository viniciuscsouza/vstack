"""The maintenance scripts: exit codes are the gate, so they are tested."""

from __future__ import annotations

import importlib.util
import zipfile
from pathlib import Path
from types import ModuleType

import pytest

REPO = Path(__file__).resolve().parent.parent


def _load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _wheel(tmp_path: Path, names: list[str]) -> Path:
    path = tmp_path / "sample.whl"
    with zipfile.ZipFile(path, "w") as archive:
        for name in names:
            archive.writestr(name, b"x")
    return path


@pytest.fixture(scope="module")
def inspect_wheel() -> ModuleType:
    return _load_script("inspect_wheel")


def test_a_clean_wheel_passes(inspect_wheel: ModuleType, tmp_path: Path) -> None:
    wheel = _wheel(tmp_path, ["v_mcp/__init__.py", "v_mcp/assets.py", "v_mcp-0.3.0.dist-info/METADATA"])
    assert inspect_wheel.main([str(wheel)]) == 0


@pytest.mark.parametrize(
    "name",
    ["v_mcp/sse.py", "v_mcp/starlette.py", "v_mcp/server/uvicorn.py", "starlette/__init__.py"],
)
def test_an_http_module_inside_the_package_fails_the_build(
    inspect_wheel: ModuleType, tmp_path: Path, name: str
) -> None:
    wheel = _wheel(tmp_path, ["v_mcp/__init__.py", name])
    assert inspect_wheel.main([str(wheel)]) == 1


def test_javascript_outside_skills_fails_the_build(inspect_wheel: ModuleType, tmp_path: Path) -> None:
    wheel = _wheel(tmp_path, ["v_mcp/__init__.py", "v_mcp/app.js"])
    assert inspect_wheel.main([str(wheel)]) == 1
