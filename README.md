# MCP Template — FastMCP Starter

A collection of production-ready MCP (Model Context Protocol) server templates using the official `mcp` 1.2+ Python SDK. Demonstrates tools, resources, and prompts in real-world patterns — ready to use with Claude Desktop, Open WebUI, or any MCP client.

## 📦 Included Servers

| Server | Purpose | File | Port (suggested) |
|---|---|---|---|
| 🌦️ **Weather** | Real-time alerts & forecasts (NWS API) | `server.py` | 8002 |
| 📁 **File Manager** | File operations with directory whitelisting | `file_mcp.py` | 8003 |
| 👋 **Hello World** | Minimal server showing tools, resources, prompts | `hello_mcp.py` | 8004 |

Each server follows the official FastMCP pattern: create a `FastMCP` instance, register tools with `@mcp.tool()`, define resources with `@mcp.resource()`, implement prompts with `@mcp.prompt()`, and expose a CLI to choose the transport (STDIO/HTTP).

## ⚡ Quick Start

### 1. Install

```bash
# Using uv (recommended)
uv sync

# Using pip
pip install -e ".[dev]"

# Optional: mcpo for STDIO→HTTP proxying
pip install mcpo
```

### 2. Run a server

**STDIO (for Claude Desktop, native MCP clients):**

```bash
uv run weather-mcp        # or: python server.py
file-mcp                  # or: python file_mcp.py
hello-mcp                 # or: python hello_mcp.py
```

**HTTP with mcpo (recommended for development):**

```bash
mcpo --host 0.0.0.0 --port 8002 -- python server.py
mcpo --host 0.0.0.0 --port 8003 -- python file_mcp.py
mcpo --host 0.0.0.0 --port 8004 -- python hello_mcp.py
```

**Native HTTP (advanced):**

```bash
python server.py --transport streamable-http --port 9000
```

### 3. Claude Desktop integration

Edit `claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/`, Windows: `%APPDATA%\Claude\`):

```json
{
  "mcpServers": {
    "weather": {
      "command": "python",
      "args": ["server.py"]
    },
    "file-manager": {
      "command": "python",
      "args": ["file_mcp.py"]
    },
    "hello": {
      "command": "python",
      "args": ["hello_mcp.py"]
    }
  }
}
```

Restart Claude Desktop completely (quit the app, don't just close windows) to see the connectors.

## 🔒 Security Model (File Manager)

The file manager demonstrates MCP security best practices:

- **Approved directories only** — operations restricted to whitelisted paths
- **Path traversal protection** — validates all paths against a common root (`os.path.commonpath`)
- **Confirmation required** — deletions need explicit `confirm=True`
- **Fixed working directory** — the sandbox path cannot be changed at runtime

```bash
# The --working-dir flag only accepts the default directory; anything
# else is ignored with a warning (by design — fixed sandbox)
python file_mcp.py -w ./mcp_files
```

## 🛠️ Available Tools

### Weather (`server.py`)
- `get_alerts(state)` — active weather alerts by US state
- `get_forecast(latitude, longitude)` — forecast for coordinates

### File Manager (`file_mcp.py`)
- `list_files(directory)` — list files and subdirectories
- `list_directory_tree(directory, max_depth)` — recursive tree view
- `read_file(filepath)` / `write_file(filepath, content, overwrite)` / `create_file(filepath, content)`
- `delete_file(filepath, confirm)` — requires confirmation
- `copy_file(src, dst)` / `move_file(src, dst)` / `search_files(directory, pattern, file_type)`
- `create_directory(path)` / `get_file_info(filepath)` / `set_permissions(filepath, permissions)`
- `list_approved_directories()` / `get_working_directory_info()` / `get_current_working_directory()`

### Hello World (`hello_mcp.py`)
- `hello_world(name)` — says hello

## 📚 MCP Protocol Components

| Component | Examples |
|---|---|
| `@mcp.tool()` | All three servers |
| `@mcp.resource()` | `files://welcome`, `hello://welcome` |
| `@mcp.prompt()` | `file_operation_prompt`, `directory_management_prompt`, `weather_brief_prompt` |
| STDIO transport | Default (Claude Desktop, CLI tools) |
| Streamable HTTP | `--transport streamable-http`, mcpo |

## 🧪 Development

```bash
# Run tests (smoke tests for imports, tools, security guards)
pytest tests/ -v

# Lint
ruff check .

# Auto-fix
ruff check . --fix
```

CI runs tests on Python 3.10, 3.11, and 3.12 on every push.

## 📖 How to Extend

1. **Add a tool** — async function with full type annotations and a descriptive docstring:

   ```python
   @mcp.tool()
   async def add_numbers(a: int, b: int) -> int:
       """Add two integers."""
       return a + b
   ```

2. **Add a resource** — `@mcp.resource("scheme://template")` for static or dynamic content:

   ```python
   @mcp.resource("calc://history")
   async def calculation_history() -> str:
       """Return the history of calculations performed."""
       return "History: 2+3=5, 10-4=6"
   ```

3. **Add a prompt** — reusable templates instructing the LLM how to use your tools:

   ```python
   @mcp.prompt()
   async def analysis_prompt(topic: str) -> str:
       """Generate a structured analysis of the given topic."""
       return f"Analyze {topic} considering: context, relevant data, and conclusions."
   ```

See the official docs for advanced patterns: <https://modelcontextprotocol.io/docs/develop/build-server>

## 🔧 Troubleshooting

| Problem | Fix |
|---|---|
| `No module named 'mcp'` | Activate the venv (`source .venv/bin/activate`) or use `uv run` |
| `command not found: mcpo` | `pip install mcpo` or `uv tool install mcpo` |
| Claude Desktop doesn't detect the server | Verify the absolute path in `claude_desktop_config.json` and restart Claude completely |
| HTTP server not responding | Check no other process uses the port: `lsof -i :8002` |
| "Access denied" in File Manager | By design — only approved directories work; use `list_approved_directories()` |
| Multiple servers at once | Use different ports (8002/8003/8004) |

## 📚 Additional Resources

- [Official MCP spec](https://spec.modelcontextprotocol.io/)
- [Quickstart: Build a server](https://modelcontextprotocol.io/docs/develop/build-server)
- [FastMCP SDK on GitHub](https://github.com/jlowin/fastmcp)
- [mcpo — MCP Over HTTP](https://mcp.run/mcpo)

## License

MIT © 2026 Patricio Da Silva