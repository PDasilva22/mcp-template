# Plantilla base MCP (Hola mundo)

Plantilla mínima en Python que implementa un servidor MCP por STDIO sin dependencias externas. Expone todas las rutas básicas del protocolo: herramientas, recursos y prompts.

## Requisitos

- Python 3.10+

## Ejecutar el servidor

```bash
python main.py
```

El proceso queda a la espera de mensajes MCP en STDIO.

## Añadirlo a un cliente MCP (ej. Claude Desktop)

Agrega esto en tu configuración de Claude Desktop (`settings.json`):

```json
{
  "mcpServers": {
    "base-mcp": {
      "command": "python",
      "args": ["/ruta/a/main.py"]
    }
  }
}
```

Reinicia el cliente y deberías ver las herramientas, recursos y prompts listados.

## Capacidades incluidas

### Herramientas (`tools`)
- `hello`: saludo opcional con nombre.
- `utc_time`: devuelve fecha/hora actual en UTC.
- `echo`: retorna el texto enviado.

### Recursos (`resources`)
- `local://welcome`: markdown con la descripción del servidor.

### Prompts (`prompts`)
- `mini_plan(tema)`: genera un mensaje de usuario para pedir un plan en 3 pasos.

## Estructura del protocolo implementado

El servidor responde a estos métodos JSON-RPC:

- `initialize`: entrega `serverInfo`, `protocolVersion` y `capabilities` (`tools`, `resources`, `prompts`).
- `tools/list`: lista de herramientas con `inputSchema` en JSON Schema.
- `tools/call`: ejecuta una herramienta y retorna `content` (tipo `text`).
- `resources/list`: lista de recursos disponibles.
- `resources/read`: retorna contenido del recurso solicitado.
- `prompts/list`: lista de prompts disponibles.
- `prompts/get`: devuelve los mensajes que conforman un prompt.

El framing usa cabecera `Content-Length` y cuerpo JSON compacto, como define MCP.

## Cómo extender

1. **Agregar herramientas:** suma un dict a `TOOLS` y extiende el `if` en `handle_tools_call`.
2. **Agregar recursos:** añade a `RESOURCES` y maneja la URI en `handle_resources_read`.
3. **Agregar prompts:** añade a `PROMPTS` y construye la respuesta en `handle_prompts_get`.

## Pruebas rápidas manuales

Puedes enviar mensajes MCP manualmente con `printf` o usando un cliente MCP existente. Ejemplo de `initialize`:

```bash
printf 'Content-Length: 62\r\n\r\n{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python main.py
```

## Licencia

MIT
