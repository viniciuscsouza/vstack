"""Inspect a built wheel: what ships, and that nothing but Python + skills does."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

wheel = Path(sys.argv[1])
with zipfile.ZipFile(wheel) as archive:
    names = sorted(archive.namelist())

skills = [n for n in names if "/skills/" in n]
code = [n for n in names if n not in skills]

print(f"wheel: {wheel.name}")
print(f"entries: {len(names)}  skill files: {len(skills)}  other: {len(code)}")
print("other entries:")
for name in code:
    print(f"  {name}")

typescript = [n for n in names if n.endswith((".ts", ".tsx", ".js", ".mjs", ".cjs")) and "/skills/" not in n]
print("typescript/javascript in package:", typescript or "none")
http_modules = [n for n in code if any(part in n for part in ("starlette", "uvicorn", "sse"))]
print("http server modules:", http_modules or "none")
