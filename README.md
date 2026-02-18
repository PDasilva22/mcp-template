# Plantilla base MCP (FastMCP Weather)

Plantilla en Python que replica el ejemplo oficial de [Model Context Protocol](https://modelcontextprotocol.io/docs/develop/build-server) usando el SDK `mcp` 1.2+. Expone herramientas, recursos y prompts reales sobre datos del National Weather Service (NWS), y sirve como punto de partida para nuevos servidores MCP.

## Requisitos

- Python 3.10+
- Dependencias declaradas en `pyproject.toml` (`mcp`, `httpx`)
- Opcional: [uv](https://github.com/astral-sh/uv) para gestionar entornos rápidamente

## Instalación

```bash
# Dentro de la carpeta del proyecto
uv sync  # o pip install -e .
```

Esto instalará el paquete `base-mcp` junto con sus dependencias.

## Ejecutar el servidor (STDIO)

```bash
# Entrypoint expuesto en pyproject
uv run base-mcp-server

# Alternativas equivalentes
python -m base_mcp.server
python main.py
```

El proceso escucha por STDIO, listo para ser adjuntado por cualquier cliente MCP (Claude Desktop, Claude Code, etc.).

## Ejecutar el servidor (HTTP/TCP)

Cuando prefieras exponer el servidor por un puerto HTTP (ideal para Claude Code o despliegues remotos) utiliza el segundo entrypoint:

```bash
# Host 0.0.0.0 y puerto 9000 con respuestas JSON compactas
uv run base-mcp-server-http -- --host 0.0.0.0 --port 9000 --json-response

# También puedes usar pip/python directamente
python -m base_mcp.server_http --host 0.0.0.0 --port 9000 --json-response
```

Parámetros disponibles:

- `--host`: interfaz de escucha (por defecto `127.0.0.1`).
- `--port`: puerto TCP (por defecto `8000`).
- `--path`: ruta HTTP donde quedará montado el endpoint (por defecto `/mcp`).
- `--stateless`: habilita `stateless_http` para entornos serverless.
- `--json-response`: responde en JSON compacto, alineado con el quickstart.

El endpoint HTTP quedará en `http://<host>:<port><path>` (ejemplo `http://localhost:8000/mcp`).

## Integración con Claude Desktop

En `~/Library/Application Support/Claude/claude_desktop_config.json` agrega:

```json
{
  "mcpServers": {
    "weather": {
      "command": "uv",
      "args": [
        "--directory",
        "/ruta/absoluta/a/Base_MCP",
        "run",
        "base-mcp-server"
      ]
    }
  }
}
```

Reinicia Claude Desktop y verás el conector `weather` disponible.

## Capacidades expuestas

### Tools
- `get_alerts(state: str)`: devuelve las alertas activas del NWS para un estado (código de dos letras).
- `get_forecast(latitude: float, longitude: float)`: resume los siguientes periodos de pronóstico para unas coordenadas.

### Resources
- `weather://welcome`: markdown con documentación rápida del servidor.
- `weather://alerts/{state}`: versión tipo recurso del feed de alertas, útil para enlazarlo desde prompts o clientes que prefieren URIs estáticas.

### Prompts
- `weather_brief_prompt(state, latitude, longitude, activity?, audience?)`: plantilla que guía al LLM para combinar herramientas y recursos y producir un brief estructurado.

## Estructura del proyecto

```
Base_MCP/
├── pyproject.toml        # Metadatos, dependencias y script base-mcp-server
├── main.py               # Shim que delega en base_mcp.server
└── src/base_mcp/
    ├── __init__.py
    └── server.py        # Implementación FastMCP (tools/resources/prompts)
```

`server.py` sigue el patrón del quickstart oficial: crea una instancia `FastMCP`, registra helpers y usa `mcp.run(transport="stdio")` como punto de entrada.

## Cómo extender

1. **Agregar herramientas:** crea una función con anotaciones de tipo y docstring, decórala con `@mcp.tool()`. FastMCP generará el `inputSchema` automáticamente.
2. **Agregar recursos:** usa `@mcp.resource("scheme://template")` para exponer contenido estático o dinámico. Puedes reutilizar lógica de tus herramientas (p.ej. extraer datos de APIs) para generar el cuerpo del recurso.
3. **Agregar prompts:** `@mcp.prompt()` permite definir plantillas reutilizables que instruyen al LLM sobre cómo usar tus herramientas/recursos.

Consulta la documentación oficial para más patrones: <https://modelcontextprotocol.io/docs/develop/build-server>.

## Licencia

MIT
