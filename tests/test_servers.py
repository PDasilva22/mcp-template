"""Smoke tests for the MCP template servers (mcp 2.x / MCPServer).

Verifies that each server module imports cleanly, registers its
tools/resources/prompts, and that the security-relevant helpers behave
correctly. No network or MCP client round-trips needed — these run in
CI on every push.
"""

import asyncio
import importlib
import sys
from pathlib import Path

import pytest

# Ensure repo root is importable
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class TestImports:
    """Every server module must import without side effects."""

    @pytest.mark.parametrize("module", ["hello_mcp", "server", "file_mcp"])
    def test_import(self, module: str):
        mod = importlib.import_module(module)
        assert hasattr(mod, "mcp")


class TestHelloServer:
    def test_tool_registered(self):
        from hello_mcp import hello_world

        assert hello_world("MCP") == "Hello, MCP!"

    def test_default_argument(self):
        from hello_mcp import hello_world

        assert hello_world() == "Hello, world!"

    def test_resource_registered(self):
        from hello_mcp import welcome_resource

        text = welcome_resource()
        assert "hello_world" in text


class TestWeatherServer:
    def test_format_alert(self):
        from server import _format_alert

        feature = {
            "properties": {
                "headline": "Flood Warning",
                "areaDesc": "Mobile County",
                "description": "Heavy rain expected.",
                "severity": "Severe",
            }
        }
        out = _format_alert(feature)
        assert "Flood Warning" in out
        assert "Severe" in out

    def test_format_alert_missing_fields(self):
        from server import _format_alert

        out = _format_alert({"properties": {}})
        assert "Untitled alert" in out


class TestFileManagerSecurity:
    """The file manager is the security-critical server — test its guard."""

    def test_path_traversal_blocked(self, tmp_path):
        from file_mcp import _validate_path

        with pytest.raises(ValueError):
            _validate_path("../../etc/passwd")

    def test_absolute_path_outside_approved_blocked(self):
        from file_mcp import _validate_path

        with pytest.raises(ValueError):
            _validate_path("/etc/passwd")

    def test_is_directory_approved(self):
        from file_mcp import _is_directory_approved

        # The approved root must always approve itself
        from file_mcp import DEFAULT_PATH_ABS

        assert _is_directory_approved(DEFAULT_PATH_ABS) is True

    def test_delete_requires_confirmation(self):
        from file_mcp import delete_file

        result = delete_file("somefile.txt", confirm=False)
        assert "confirmation" in result.lower() or "Error" in result


class TestServerStructure:
    """Each server exposes tools, resources, and prompts via MCPServer."""

    def test_hello_has_tools(self):
        from hello_mcp import mcp

        tools = asyncio.run(mcp.list_tools())
        assert len(tools) >= 1

    def test_file_manager_has_tools(self):
        from file_mcp import mcp

        tools = asyncio.run(mcp.list_tools())
        assert len(tools) >= 10

    def test_file_manager_welcome_resource(self):
        from file_mcp import welcome_resource

        text = welcome_resource()
        assert "Security" in text
        assert "list_files" in text

    def test_hello_has_resource(self):
        from hello_mcp import mcp

        resources = asyncio.run(mcp.list_resources())
        assert len(resources) >= 1

    def test_hello_has_prompt(self):
        from hello_mcp import mcp

        prompts = asyncio.run(mcp.list_prompts())
        assert len(prompts) >= 1