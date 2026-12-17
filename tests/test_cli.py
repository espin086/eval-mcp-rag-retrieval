"""CLI adapter tests. Behaviour lives in core; these check wiring only."""

from __future__ import annotations

import sys

import pytest
from typer.testing import CliRunner

from eval_mcp_rag_retrieval import __version__
from eval_mcp_rag_retrieval.cli.main import app

runner = CliRunner()


def test_version_flag() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.stdout


def test_hello_default() -> None:
    result = runner.invoke(app, ["hello"])
    assert result.exit_code == 0
    assert "Hello, world." in result.stdout


def test_hello_empty_name_is_usage_error() -> None:
    result = runner.invoke(app, ["hello", "   "])
    assert result.exit_code == 2


def test_serve_defaults_to_loopback(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append({"app": app, **kw}))
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 0
    assert calls[0]["host"] == "127.0.0.1"
    assert calls[0]["port"] == 8000


def test_serve_passes_host_and_port(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr("uvicorn.run", lambda app, **kw: calls.append(kw))
    result = runner.invoke(app, ["serve", "--host", "0.0.0.0", "--port", "9000"])  # noqa: S104
    assert result.exit_code == 0
    assert calls[0] == {"host": "0.0.0.0", "port": 9000}  # noqa: S104


def test_serve_without_api_extra_exits_3_with_install_line(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(sys.modules, "uvicorn", None)
    result = runner.invoke(app, ["serve"])
    assert result.exit_code == 3
    assert 'uv tool install "eval-mcp-rag-retrieval[api]"' in result.output
    assert 'pip install "eval-mcp-rag-retrieval[api]"' in result.output


def test_mcp_without_extra_exits_3_with_install_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "eval_mcp_rag_retrieval.mcp_server.server", None)
    result = runner.invoke(app, ["mcp"])
    assert result.exit_code == 3
    assert 'uv tool install "eval-mcp-rag-retrieval[mcp]"' in result.output
    assert 'pip install "eval-mcp-rag-retrieval[mcp]"' in result.output


def test_tui_without_extra_exits_3_with_install_line(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: The extra is missing."""
    monkeypatch.setitem(sys.modules, "eval_mcp_rag_retrieval.tui.app", None)
    result = runner.invoke(app, ["tui"])
    assert result.exit_code == 3
    assert 'uv tool install "eval-mcp-rag-retrieval[tui]"' in result.output
    assert 'pip install "eval-mcp-rag-retrieval[tui]"' in result.output


@pytest.mark.parametrize(("args", "light"), [(["tui"], False), (["tui", "--light"], True)])
def test_tui_builds_the_app_in_the_chosen_theme_and_runs_it(
    monkeypatch: pytest.MonkeyPatch, args: list[str], light: bool
) -> None:
    """Scenario: The command opens the app."""
    from eval_mcp_rag_retrieval.tui import app as screen
    from eval_mcp_rag_retrieval.tui.theme import DARK, LIGHT

    started: list[str] = []
    monkeypatch.setattr(screen.TuiApp, "run", lambda self: started.append(self.theme))
    result = runner.invoke(app, args)
    assert result.exit_code == 0
    assert started == [LIGHT if light else DARK]
