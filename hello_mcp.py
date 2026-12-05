# hola_mcp.py

"""Simple MCP server with hello world functionality."""

from __future__ import annotations

import argparse
from textwrap import dedent
from typing import Sequence

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("hello-world")


@mcp.tool()
def hello_world(name: str = "world") -> str:
    """Say hello to someone."""
    return f"Hello, {name}!"


@mcp.resource("hello://welcome")
def welcome_resource() -> str:
    return dedent(
        """
        # Hello World MCP Server

        Available capabilities:
        - `hello_world(name)`: says hello to someone
        - `hello://welcome`: this welcome message

        Combine these to create simple greetings or prompts.
        """
    ).strip()


@mcp.prompt()
def greeting_prompt(name: str) -> str:
    return dedent(
        f"""
        You are preparing a greeting for {name}.
        1. Call `hello_world(name)` to generate the greeting.
        2. Return the result in a clear, friendly way.

        Example:
        "Hello, {name}! Welcome to the MCP world."
        """
    ).strip()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hello-mcp",
        description="Run the hello world MCP server over STDIO or HTTP",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="Transport to use (default: stdio)",
    )
    parser.add_argument("--host", default="127.0.0.1", help="HTTP host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="HTTP port (default: 8000)")
    parser.add_argument("--path", default="/mcp", help="HTTP path (default: /mcp)")
    parser.add_argument(
        "--stateless",
        action="store_true",
        help="Enable stateless_http mode for streamable HTTP",
    )
    parser.add_argument(
        "--json-response",
        action="store_true",
        help="Return compact JSON responses when using HTTP",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = _build_parser().parse_args(None if argv is None else list(argv))

    if args.transport == "streamable-http":
        mcp.run(
            transport="streamable-http",
            host=args.host,
            port=args.port,
            streamable_http_path=args.path,
            stateless_http=args.stateless,
            json_response=args.json_response,
        )
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()