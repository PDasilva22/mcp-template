"""HTTP transport entry point for the FastMCP weather server."""

from __future__ import annotations

import argparse
from typing import Sequence

from base_mcp.server import mcp


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="base-mcp-server-http",
        description="Run the FastMCP weather server over streamable HTTP",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Interface to bind (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to listen on (default: 8000)",
    )
    parser.add_argument(
        "--path",
        default="/mcp",
        help="HTTP path where the MCP endpoint will be exposed (default: /mcp)",
    )
    parser.add_argument(
        "--stateless",
        action="store_true",
        help="Enable stateless_http mode (recommended for production)",
    )
    parser.add_argument(
        "--json-response",
        action="store_true",
        help="Return compact JSON responses (matches official example)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    mcp.settings.host = args.host
    mcp.settings.port = args.port
    mcp.settings.streamable_http_path = args.path
    mcp.settings.stateless_http = args.stateless
    mcp.settings.json_response = args.json_response

    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
