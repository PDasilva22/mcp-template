# Plantilla base MCP (FastMCP)

Colección de servidores MCP en Python usando el SDK oficial `mcp` 1.2+. Incluye tres ejemplos completos que sirven como plantilla para crear tus propios servidores MCP:

1. **🌦️ Weather Server** - Herramientas meteorológicas con datos del National Weather Service (NWS)
2. **📁 File Manager Server** - Gestión segura de archivos con directorios aprobados
3. **👋 Hello World Server** - Ejemplo minimalista para aprender la estructura básica

Cada servidor demuestra herramientas, recursos y prompts reales, listos para usar con Claude Desktop, Open WebUI o cualquier cliente MCP.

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

## Servidores MCP disponibles

Este proyecto incluye tres servidores MCP de ejemplo que puedes ejecutar:

### 1. Weather MCP Server (`server.py`)

Servidor meteorológico con herramientas para consultar alertas y pronósticos del National Weather Service.

**Ejecutar con mcpo:**
```bash
# STDIO vía mcpo en puerto 8002
.venv/bin/mcpo --host 0.0.0.0 --port 8002 -- .venv/bin/python server.py

# O si tienes mcpo instalado globalmente
mcpo --host 0.0.0.0 --port 8002 -- .venv/bin/python server.py
```

**Herramientas disponibles:**
- `get_alerts(state)` - Alertas meteorológicas por estado
- `get_forecast(latitude, longitude)` - Pronóstico para coordenadas

---

### 2. File Manager MCP Server (`file_mcp.py`)

Servidor de gestión de archivos con operaciones seguras en directorios aprobados.

**Ejecutar con mcpo:**
```bash
# Con directorio de trabajo personalizado
.venv/bin/mcpo --host 0.0.0.0 --port 8003 -- .venv/bin/python file_mcp.py --working-dir /Users/pato/VSCode

# Sin directorio personalizado (usa directorios por defecto)
.venv/bin/mcpo --host 0.0.0.0 --port 8003 -- .venv/bin/python file_mcp.py
```

**Herramientas disponibles:**
- `list_files(directory)` - Lista archivos
- `read_file(filepath)` - Lee contenido
- `write_file(filepath, content, overwrite)` - Escribe archivo
- `delete_file(filepath, confirm)` - Elimina archivo
- `copy_file(src, dst)` - Copia archivo
- `move_file(src, dst)` - Mueve archivo
- `search_files(directory, pattern, file_type)` - Busca archivos
- `create_directory(path)` - Crea directorio
- `get_file_info(filepath)` - Información del archivo
- `set_permissions(filepath, permissions)` - Establece permisos
- `list_approved_directories()` - Directorios aprobados
- `add_approved_directory(directory)` - Agrega directorio aprobado
- `remove_approved_directory(directory)` - Elimina directorio aprobado
- `get_current_working_directory()` - Directorio actual
- `set_working_directory(directory)` - Cambia directorio

**Argumentos especiales:**
- `--working-dir` / `-w`: Establece el directorio de trabajo y lo agrega automáticamente a los directorios aprobados

---

### 3. Hello World MCP Server (`hello_mcp.py`)

Servidor de ejemplo simple para aprender la estructura básica de MCP.

**Ejecutar con mcpo:**
```bash
# STDIO vía mcpo en puerto 8004
.venv/bin/mcpo --host 0.0.0.0 --port 8004 -- .venv/bin/python hello_mcp.py
```

**Herramientas disponibles:**
- `hello_world(name)` - Saluda a alguien

---

### Comparación rápida

| Servidor | Puerto sugerido | Propósito | Archivo |
|----------|-----------------|-----------|---------|
| Weather | 8002 | Datos meteorológicos NWS | `server.py` |
| File Manager | 8003 | Gestión de archivos | `file_mcp.py` |
| Hello World | 8004 | Ejemplo básico | `hello_mcp.py` |

**Nota:** Puedes ejecutar varios servidores simultáneamente usando diferentes puertos.

## Integración con Claude Desktop

Edita `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) o `%APPDATA%\Claude\claude_desktop_config.json` (Windows).

### Configurar un solo servidor

Para el servidor de Weather:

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

### Configurar múltiples servidores

Puedes ejecutar todos los servidores simultáneamente:

```json
{
  "mcpServers": {
    "weather": {
      "command": "/ruta/absoluta/a/Base_MCP/.venv/bin/python",
      "args": ["server.py"]
    },
    "file-manager": {
      "command": "/ruta/absoluta/a/Base_MCP/.venv/bin/python",
      "args": ["file_mcp.py", "--working-dir", "/Users/tu-usuario/Documents"]
    },
    "hello": {
      "command": "/ruta/absoluta/a/Base_MCP/.venv/bin/python",
      "args": ["hello_mcp.py"]
    }
  }
}
```

### Configuración con uv

Si prefieres usar `uv`:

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
    },
    "file-manager": {
      "command": "uv",
      "args": [
        "--directory",
        "/ruta/absoluta/a/Base_MCP",
        "run",
        "python",
        "file_mcp.py",
        "-w",
        "/Users/tu-usuario/Documents"
      ]
    }
  }
}
```

**Importante:** Reemplaza `/ruta/absoluta/a/Base_MCP` con la ruta real de tu proyecto.

Reinicia Claude Desktop completamente (salir de la aplicación, no solo cerrar ventanas) y verás los conectores disponibles con todas sus herramientas y recursos.

## Capacidades del protocolo MCP

Cada servidor expone capacidades diferentes. Consulta la sección [Servidores MCP disponibles](#servidores-mcp-disponibles) para ver las herramientas específicas de cada uno.

### Tipos de capacidades implementadas

Los servidores de este proyecto demuestran los tres tipos de capacidades del protocolo MCP:

#### 🛠️ Tools (Herramientas)

Funciones que el LLM puede invocar para realizar acciones o consultar datos externos. Ejemplos:
- Weather: `get_alerts(state)`, `get_forecast(latitude, longitude)`
- File Manager: `read_file(filepath)`, `write_file(filepath, content)`, `list_files(directory)`
- Hello World: `hello_world(name)`

#### 📦 Resources (Recursos)

URIs estáticos o dinámicos que el servidor puede resolver como contenido estructurado. Ejemplos:
- `weather://welcome` - Documentación del servidor weather
- `weather://alerts/{state}` - Feed de alertas vía URI
- `files://welcome` - Documentación del file manager
- `hello://welcome` - Documentación del hello world

#### 💬 Prompts (Plantillas)

Instrucciones predefinidas que ayudan al LLM a usar herramientas de forma estructurada. Ejemplos:
- `weather_brief_prompt` - Genera briefs meteorológicos completos
- `file_operation_prompt` - Guía operaciones de archivos
- `directory_management_prompt` - Gestión de directorios

## Estructura del proyecto

```
Base_MCP/
├── .gitignore            # Archivos excluidos del repositorio
├── pyproject.toml        # Metadatos, dependencias y entry points
├── requirements.txt      # Dependencias en formato pip (alternativa a pyproject)
├── uv.lock               # Lockfile de uv para reproducibilidad
├── main.py               # Entry point de compatibilidad (delega en server.py)
├── server.py             # 🌦️  Weather MCP Server - Herramientas meteorológicas
├── file_mcp.py           # 📁 File Manager MCP Server - Gestión de archivos
├── hello_mcp.py          # 👋 Hello World MCP Server - Ejemplo básico
└── .venv/                # Entorno virtual (creado por uv sync o venv)
```

**Arquitectura simplificada**: Cada servidor MCP es un archivo independiente y autónomo. Todos siguen el patrón del quickstart oficial de FastMCP:
- Crean una instancia `FastMCP`
- Registran herramientas con `@mcp.tool()`
- Definen recursos con `@mcp.resource()`
- Implementan prompts con `@mcp.prompt()`
- Exponen CLI para seleccionar transporte (STDIO/HTTP)

**Sin complejidad innecesaria**: No hay estructura de paquete `src/`, ni módulos anidados. Cada servidor es independiente y puede copiarse/modificarse sin afectar a los demás. Esta es una plantilla lista para extender o usar como referencia.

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

### Desde Claude Desktop

Una vez integrados los servidores con Claude Desktop, puedes hacer preguntas como:

**Weather Server:**
- _"¿Hay alertas meteorológicas en California?"_ → Claude invocará `get_alerts("CA")`
- _"Dame el pronóstico para San Francisco (37.7749, -122.4194)"_ → Claude usará `get_forecast(37.7749, -122.4194)`
- _"Usa el weather brief prompt para Texas considerando camping"_ → Claude aplicará el prompt estructurado

**File Manager Server:**
- _"Lista los archivos en mi directorio de trabajo"_ → Claude invocará `list_files()`
- _"Lee el contenido del archivo README.md"_ → Claude usará `read_file("README.md")`
- _"Crea un archivo llamado notas.txt con el contenido 'Hola mundo'"_ → Claude invocará `write_file("notas.txt", "Hola mundo")`
- _"Busca todos los archivos .py en el directorio actual"_ → Claude usará `search_files(directory, "", "py")`

**Hello World Server:**
- _"Saluda a María"_ → Claude invocará `hello_world("María")`

### Pruebas con mcpo

Ejecuta cualquier servidor con mcpo para probarlo vía HTTP:

```bash
# Weather Server en puerto 8002
.venv/bin/mcpo --host 0.0.0.0 --port 8002 -- .venv/bin/python server.py

# File Manager en puerto 8003 con directorio personalizado
.venv/bin/mcpo --host 0.0.0.0 --port 8003 -- .venv/bin/python file_mcp.py -w /Users/pato/VSCode

# Hello World en puerto 8004
.venv/bin/mcpo --host 0.0.0.0 --port 8004 -- .venv/bin/python hello_mcp.py
```

Luego puedes interactuar desde el navegador, curl o cualquier cliente HTTP:

```bash
# Listar capacidades del servidor Weather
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

### Error: "Acceso denegado" en File Manager Server
El servidor File Manager solo permite operaciones en directorios aprobados. Usa `--working-dir` al iniciar el servidor para agregar tu directorio automáticamente:
```bash
.venv/bin/python file_mcp.py -w /ruta/a/tu/directorio
```
O invoca la herramienta `add_approved_directory("/ruta/a/tu/directorio")` desde el cliente.

### Ejecutar múltiples servidores simultáneamente
Asegúrate de usar puertos diferentes para cada servidor. Ejemplo:
- Weather: puerto 8002
- File Manager: puerto 8003  
- Hello World: puerto 8004

## Recursos adicionales

- [Especificación oficial del MCP](https://spec.modelcontextprotocol.io/)
- [Quickstart: Build a server](https://modelcontextprotocol.io/docs/develop/build-server)
- [FastMCP SDK en GitHub](https://github.com/jlowin/fastmcp)
- [mcpo - MCP Over HTTP](https://mcp.run/mcpo)

## Licencia

MIT
