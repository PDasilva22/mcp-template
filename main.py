"""Compatibility entry point for running the FastMCP server."""

from __future__ import annotations

from base_mcp.server import main as run_server


if __name__ == "__main__":
    run_server()
