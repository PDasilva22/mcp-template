# Plantilla base MCP (FastMCP Weather)

Plantilla en Python que replica el ejemplo oficial de [Model Context Protocol](https://modelcontextprotocol.io/docs/develop/build-server) usando el SDK `mcp` 1.2+. Expone herramientas, recursos y prompts reales sobre datos del National Weather Service (NWS), y sirve como punto de partida para nuevos servidores MCP.

## Requisitos

- Python 3.10+
- Dependencias declaradas en `pyproject.toml` (`mcp`, `httpx`)
- Opcional: [uv](https://github.com/astral-sh/uv) para gestionar entornos rápidamente
- Recomendado: `mcpo` para desarrollo y pruebas con HTTP ([mcp.run/mcpo](https://mcp.run/mcpo))

## Instalación

```bash
# Opción 1: Con uv (recomendado)
uv sync

# Opción 2: Con pip y requirements.txt
pip install -r requirements.txt

# Opción 3: Instalar en modo editable con todas las dependencias dev
pip install -e ".[dev]"

# Instalar mcpo para desarrollo con HTTP (recomendado)
pip install mcpo
```

Esto instalará las dependencias necesarias (`mcp`, `httpx`) en tu entorno.

## ¿Qué es mcpo y por qué lo usamos?

`mcpo` (Model Context Protocol Over HTTP) es una utilidad oficial del ecosistema MCP que actúa como un **proxy HTTP** para servidores MCP. Permite ejecutar cualquier servidor MCP (que normalmente usa STDIO) y exponerlo automáticamente vía HTTP/Server-Sent Events (SSE), facilitando:

- **Desarrollo y pruebas**: Interactuar con el servidor desde navegadores, Postman o herramientas HTTP estándar.
- **Integración con clientes web**: Open WebUI, interfaces personalizadas o dashboards que consumen APIs HTTP.
- **Depuración simplificada**: Inspeccionar requests/responses en tiempo real sin necesidad de configurar transportes complejos.

En resumen, `mcpo` convierte tu servidor STDIO en un endpoint HTTP sin modificar tu código, ideal para desarrollo rápido.

## Ejecutar el servidor

### Opción 1: STDIO (Claude Desktop, CLI)

Modo estándar para clientes MCP nativos (Claude Desktop, código interactivo):

```bash
# Usando el entry point del proyecto
uv run weather-mcp

# Alternativas equivalentes
python server.py
python main.py
.venv/bin/python server.py
```

El proceso escucha por STDIO, listo para ser adjuntado por cualquier cliente MCP.

### Opción 2: HTTP con mcpo (Recomendado para desarrollo)

**Este es el comando correcto** para exponer el servidor vía HTTP usando `mcpo`:

```bash
mcpo --host 0.0.0.0 --port 8002 -- python server.py
```

El servidor quedará disponible en `http://0.0.0.0:8002` y podrá recibir conexiones HTTP estándar. `mcpo` se encarga de traducir las peticiones HTTP a mensajes MCP STDIO y viceversa.

Parámetros útiles de `mcpo`:
- `--host`: interfaz de escucha (por defecto `127.0.0.1`).
- `--port`: puerto TCP (por defecto `3000`).
- `--`: separa los argumentos de mcpo de los del servidor Python.

### Opción 3: HTTP nativo (avanzado)

El servidor también soporta HTTP nativo mediante argumentos CLI internos:

```bash
python server.py --transport http --host 0.0.0.0 --port 9000
```

Sin embargo, **recomendamos usar `mcpo` en su lugar** porque ofrece mejor compatibilidad, logging y es el estándar en el ecosistema MCP.

## Integración con Claude Desktop

Edita `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) o `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "weather": {
      "command": "uv",
      "args": [
        "--directory",
        "/ruta/absoluta/a/Base_MCP",
        "run",
        "weather-mcp"
      ]
    }
  }
}
```

O si prefieres usar Python directamente:

```json
{
  "mcpServers": {
    "weather": {
      "command": "/ruta/absoluta/a/Base_MCP/.venv/bin/python",
      "args": ["server.py"]
    }
  }
}
```

Reinicia Claude Desktop y verás el conector `weather` disponible con las herramientas y recursos del servidor.

## Capacidades expuestas

Este servidor implementa tres tipos de capacidades del protocolo MCP:

### 🛠️ Tools (Herramientas)

Funciones que el LLM puede invocar para realizar acciones o consultar datos externos:

- **`get_alerts(state: str)`**: Obtiene las alertas meteorológicas activas del National Weather Service para un estado de EE.UU. (código de dos letras, p.ej. `"CA"`, `"TX"`). Retorna un resumen formateado de cada alerta con severidad, área afectada y descripción.

- **`get_forecast(latitude: float, longitude: float)`**: Consulta el pronóstico extendido para unas coordenadas geográficas específicas. Devuelve los próximos periodos de pronóstico con temperatura, viento y descripción detallada.

### 📦 Resources (Recursos)

URIs estáticos o dinámicos que el servidor puede resolver como contenido estructurado:

- **`weather://welcome`**: Documento Markdown con la documentación de bienvenida del servidor, útil para que el LLM explique las capacidades disponibles.

- **`weather://alerts/{state}`**: Versión tipo recurso del feed de alertas (equivalente a la tool `get_alerts`). Permite al LLM referenciar alertas mediante URI en lugar de invocar la herramienta, útil para contextos que prefieren enlaces explícitos.

### 💬 Prompts (Plantillas)

Instrucciones predefinidas que ayudan al LLM a usar herramientas y recursos de forma estructurada:

- **`weather_brief_prompt`**: Genera un brief meteorológico completo para una ubicación. Acepta parámetros:
  - `state: str` — Estado para consultar alertas
  - `latitude: float`, `longitude: float` — Coordenadas para el pronóstico
  - `activity: str` (opcional) — Actividad planeada (ej. "senderismo", "evento al aire libre")
  - `audience: str` (opcional) — Audiencia objetivo (ej. "público general", "pilotos", "agricultores")
  
  El prompt combina automáticamente las herramientas y formatea el resultado según el contexto proporcionado.

## Estructura del proyecto

```
Base_MCP/
├── .gitignore            # Archivos excluidos del repositorio
├── pyproject.toml        # Metadatos, dependencias y entry point weather-mcp
├── requirements.txt      # Dependencias en formato pip (alternativa a pyproject)
├── uv.lock               # Lockfile de uv para reproducibilidad
├── main.py               # Entry point de compatibilidad (delega en server.py)
├── server.py             # Implementación FastMCP completa (tools/resources/prompts)
└── .venv/                # Entorno virtual (creado por uv sync o venv)
```

**Arquitectura simplificada**: Todo el código del servidor MCP reside en un único archivo `server.py`, siguiendo el patrón del quickstart oficial. El archivo crea una instancia `FastMCP`, registra herramientas/recursos/prompts y expone un CLI para seleccionar el transporte (STDIO por defecto, HTTP opcional).

**Sin complejidad innecesaria**: No hay estructura de paquete `src/`, ni módulos anidados. Esta es una plantilla lista para extender o usar como referencia.

## Cómo extender

1. **Agregar herramientas**: Crea una función asíncrona con anotaciones de tipo completas y docstring descriptivo. Decórala con `@mcp.tool()` y FastMCP generará el JSON Schema automáticamente:

   ```python
   @mcp.tool()
   async def calcular_suma(a: int, b: int) -> int:
       """Suma dos números enteros."""
       return a + b
   ```

2. **Agregar recursos**: Usa `@mcp.resource("scheme://template")` para exponer contenido estático o dinámico. Puedes reutilizar lógica de tus herramientas:

   ```python
   @mcp.resource("calculo://historial")
   async def historial_calculos() -> str:
       """Devuelve el historial de operaciones realizadas."""
       return "Historial: 2+3=5, 10-4=6"
   ```

3. **Agregar prompts**: Define plantillas reutilizables con `@mcp.prompt()` que instruyan al LLM sobre cómo usar tus capacidades:

   ```python
   @mcp.prompt()
   async def analisis_prompt(tema: str) -> str:
       """Genera un análisis estructurado del tema proporcionado."""
       return f"Analiza {tema} considerando: contexto, datos relevantes y conclusiones."
   ```

Consulta la documentación oficial para patrones avanzados: <https://modelcontextprotocol.io/docs/develop/build-server>.

## Ejemplos de uso

### Desde Claude Desktop (después de configurar)

Una vez integrado con Claude Desktop, puedes hacer preguntas como:

- _"¿Hay alertas meteorológicas en California?"_ → Claude invocará `get_alerts("CA")`
- _"Dame el pronóstico para San Francisco (37.7749, -122.4194)"_ → Claude usará `get_forecast(37.7749, -122.4194)`
- _"Usa el weather brief prompt para Texas considerando una actividad de camping"_ → Claude aplicará el prompt estructurado

### Pruebas con mcpo y curl

Si ejecutas el servidor con `mcpo --host 0.0.0.0 --port 8002 -- python server.py`, puedes probar las herramientas directamente:

```bash
# Listar capacidades del servidor
curl http://localhost:8002/v1/capabilities

# Invocar una herramienta (ejemplo simplificado)
curl -X POST http://localhost:8002/v1/tools/get_alerts \
  -H "Content-Type: application/json" \
  -d '{"state": "CA"}'
```

(Nota: La sintaxis exacta depende del cliente MCP que uses; consulta la documentación de `mcpo` para detalles.)

## Troubleshooting

### Error: `No module named 'mcp'`
Asegúrate de activar el entorno virtual: `source .venv/bin/activate` o usa `uv run`.

### Error: `command not found: mcpo`
Instala mcpo globalmente: `pip install mcpo` o `uv tool install mcpo`.

### Claude Desktop no detecta el servidor
Verifica que la ruta absoluta en `claude_desktop_config.json` sea correcta y reinicia Claude Desktop completamente (salir de la aplicación, no solo cerrar ventanas).

### El servidor HTTP no responde
Confirma que no haya otro proceso usando el puerto: `lsof -i :8002` (macOS/Linux) o `netstat -ano | findstr :8002` (Windows).

## Recursos adicionales

- [Especificación oficial del MCP](https://spec.modelcontextprotocol.io/)
- [Quickstart: Build a server](https://modelcontextprotocol.io/docs/develop/build-server)
- [FastMCP SDK en GitHub](https://github.com/jlowin/fastmcp)
- [mcpo - MCP Over HTTP](https://mcp.run/mcpo)

## Licencia

MIT
