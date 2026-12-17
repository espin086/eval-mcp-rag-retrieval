"""eval_mcp_rag_retrieval: replace this docstring with what the project does.

The package root is the public Python API. Everything in ``__all__`` is supported;
the CLI, HTTP, MCP and terminal UI adapters call these names and nothing deeper.
"""

from eval_mcp_rag_retrieval.__about__ import __version__
from eval_mcp_rag_retrieval.core.greeting import greet

__all__ = ["__version__", "greet"]
