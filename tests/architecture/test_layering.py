"""Architecture rules as tests. Fails the build; never relies on review.

Rule: ``core/`` is pure. It may not import I/O, logging, network, env, or
adapter modules. Extend ``FORBIDDEN_IN_CORE`` as the project grows.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "eval_mcp_rag_retrieval"
CORE = SRC / "core"

FORBIDDEN_IN_CORE = {
    "os",
    "sys",
    "io",
    "logging",
    "pathlib",
    "subprocess",
    "socket",
    "http",
    "urllib",
    "requests",
    "httpx",
    "typer",
    "rich",
    "eval_mcp_rag_retrieval.cli",
    "eval_mcp_rag_retrieval.rest",
    "eval_mcp_rag_retrieval.mcp_server",
    "eval_mcp_rag_retrieval.tui",
    "fastapi",
    "uvicorn",
    "mcp",
    "textual",
    "opentelemetry",
    "eval_mcp_rag_retrieval.telemetry",
}


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text())
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


@pytest.mark.parametrize("path", sorted(CORE.rglob("*.py")), ids=lambda p: p.name)
def test_core_has_no_io_imports(path: Path) -> None:
    bad = {
        name
        for name in _imports(path)
        if name in FORBIDDEN_IN_CORE or name.split(".")[0] in FORBIDDEN_IN_CORE
    }
    assert not bad, f"{path.relative_to(SRC)} imports I/O into core: {sorted(bad)}"


def test_core_has_no_telemetry_imports() -> None:
    assert {"opentelemetry", "eval_mcp_rag_retrieval.telemetry"} <= FORBIDDEN_IN_CORE
    for path in CORE.rglob("*.py"):
        found = {n for n in _imports(path) if "telemetry" in n or n.startswith("opentelemetry")}
        assert not found, f"{path.relative_to(SRC)} imports telemetry: {sorted(found)}"


def test_only_telemetry_module_imports_opentelemetry() -> None:
    offenders = [
        str(path.relative_to(SRC))
        for path in SRC.rglob("*.py")
        if path.name != "telemetry.py" or path.parent != SRC
        if any(n.split(".")[0] == "opentelemetry" for n in _imports(path))
    ]
    assert not offenders, offenders
