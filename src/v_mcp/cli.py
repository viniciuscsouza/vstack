"""Command line entry point: stdio only.

stdout carries the MCP protocol, so nothing else may write to it. Every
diagnostic goes to stderr.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from v_mcp import __version__
from v_mcp.catalog import CatalogError
from v_mcp.server import build_server, default_skills_dir

__all__ = ["ENV_SKILLS_DIR", "main"]

ENV_SKILLS_DIR = "V_MCP_SKILLS_DIR"

_EPILOG = f"""\
Serve as skills do vstack por stdio (MCP). Nada escuta em porta: o host inicia o
processo e fala JSON-RPC por stdin/stdout.

A pasta de skills, em ordem de precedência:
  1. --skills-dir
  2. ${ENV_SKILLS_DIR}
  3. {default_skills_dir()} (o catálogo que vem instalado)

Logs e avisos vão para stderr."""


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="v-mcp",
        description="Servidor MCP local (stdio) que publica o framework vstack como skills.",
        epilog=_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--skills-dir", type=Path, default=None, help="pasta com as skills (padrão: as instaladas)")
    parser.add_argument("--version", action="version", version=__version__, help="mostra a versão e sai")
    return parser


def _skills_dir(explicit: Path | None) -> Path | None:
    if explicit is not None:
        return explicit
    from_env = os.environ.get(ENV_SKILLS_DIR)
    return Path(from_env) if from_env else None


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="v-mcp: %(levelname)s %(name)s: %(message)s")
    logging.getLogger("v_mcp").setLevel(logging.INFO)
    try:
        server = build_server(_skills_dir(args.skills_dir))
    except CatalogError as exc:
        print(f"v-mcp: {exc}", file=sys.stderr)
        return 1

    try:
        server.run("stdio")
    except KeyboardInterrupt:  # pragma: no cover - terminal interrupt
        return 130
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
