"""A minimal stdio JSON-RPC client, used by the wire tests.

Deliberately not the SDK client: these tests check what a foreign process sees
on the pipe, including that nothing but JSON-RPC ever reaches stdout.
"""

from __future__ import annotations

import json
import select
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Self

MODERN = "2026-07-28"
_META_KEY = "io.modelcontextprotocol/protocolVersion"
_CLIENT_INFO = "io.modelcontextprotocol/clientInfo"
_CLIENT_CAPS = "io.modelcontextprotocol/clientCapabilities"


class RpcError(AssertionError):
    """The server answered a request with a JSON-RPC error."""

    def __init__(self, message: str, error: Mapping[str, Any]) -> None:
        super().__init__(message)
        self.error = error
        self.code = error.get("code")


def modern_meta() -> dict[str, Any]:
    return {
        _META_KEY: MODERN,
        _CLIENT_INFO: {"name": "v-mcp-tests", "version": "0.0.0"},
        _CLIENT_CAPS: {},
    }


class StdioServer:
    """A `v-mcp` process spoken to over stdin/stdout."""

    def __init__(self, *args: str, cwd: Path | None = None) -> None:
        self.process = subprocess.Popen(
            [sys.executable, "-m", "v_mcp", *args],
            cwd=cwd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            encoding="utf-8",
        )
        self._next_id = 0
        self.stdout_lines: list[str] = []

    # -- transport -------------------------------------------------------

    def _write(self, payload: Mapping[str, Any]) -> None:
        assert self.process.stdin is not None
        self.process.stdin.write(json.dumps(payload) + "\n")
        self.process.stdin.flush()

    def _read(self) -> dict[str, Any]:
        assert self.process.stdout is not None
        ready, _, _ = select.select([self.process.stdout.fileno()], [], [], 15)
        if not ready:
            raise AssertionError("server did not answer within 15s; the suite would hang forever")
        line = self.process.stdout.readline()
        if not line:
            raise AssertionError(f"server closed stdout; stderr:\n{self.stderr()}")
        self.stdout_lines.append(line)
        try:
            return json.loads(line)
        except json.JSONDecodeError as exc:  # pragma: no cover - failure path
            raise AssertionError(f"stdout carried a non-JSON line: {line!r}") from exc

    def request(self, method: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        self._next_id += 1
        payload: dict[str, Any] = {"jsonrpc": "2.0", "id": self._next_id, "method": method}
        if params is not None:
            payload["params"] = dict(params)
        self._write(payload)
        message = self._read()
        if "error" in message:
            raise RpcError(f"{method} failed: {message['error']}", message["error"])
        return message["result"]

    def notify(self, method: str, params: Mapping[str, Any] | None = None) -> None:
        payload: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = dict(params)
        self._write(payload)

    # -- lifecycles ------------------------------------------------------

    def initialize_legacy(self) -> dict[str, Any]:
        result = self.request(
            "initialize",
            {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "v-mcp-tests", "version": "0.0.0"},
            },
        )
        self.notify("notifications/initialized")
        self.initialize_result = result
        return result

    def discover_modern(self) -> dict[str, Any]:
        result = self.request("server/discover", {"_meta": modern_meta()})
        self.discover_result = result
        return result

    def modern(self, method: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """A request on the modern era, which requires the `_meta` envelope."""
        merged = {**(params or {}), "_meta": modern_meta()}
        return self.request(method, merged)

    def call_tool(self, name: str, arguments: Mapping[str, Any], *, modern: bool = False) -> dict[str, Any]:
        if modern:
            return self.modern("tools/call", {"name": name, "arguments": dict(arguments)})
        return self.request("tools/call", {"name": name, "arguments": dict(arguments)})

    def stderr(self) -> str:
        assert self.process.stderr is not None
        return self.process.stderr.read() if self.process.poll() is not None else ""

    def close(self) -> None:
        if self.process.stdin is not None and not self.process.stdin.closed:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=15)
        except subprocess.TimeoutExpired:  # pragma: no cover - failure path
            self.process.kill()
            raise

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
