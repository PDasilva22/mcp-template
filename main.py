"""
MCP "hola mundo" server por STDIO sin dependencias externas.

Implementa los métodos básicos del protocolo JSON-RPC usados por MCP:
- initialize
- tools/list
- tools/call
- resources/list
- resources/read
- prompts/list
- prompts/get

Diseñado como plantilla mínima para extender con tus propias herramientas.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def log(message: str) -> None:
	"""Escribe logs en stderr para no interferir con STDIO MCP."""

	sys.stderr.write(f"[mcp-template] {message}\n")
	sys.stderr.flush()


def read_message() -> Optional[Dict[str, Any]]:
	"""Lee un mensaje enmarcado con Content-Length desde stdin."""

	header_lines: List[bytes] = []
	while True:
		line = sys.stdin.buffer.readline()
		if not line:
			return None
		if line in (b"\r\n", b"\n", b""):
			break
		header_lines.append(line)

	headers: Dict[str, str] = {}
	for raw in header_lines:
		if b":" not in raw:
			continue
		key, value = raw.split(b":", 1)
		headers[key.decode().strip().lower()] = value.decode().strip()

	length = int(headers.get("content-length", "0"))
	if length <= 0:
		return None

	body = sys.stdin.buffer.read(length)
	try:
		return json.loads(body)
	except json.JSONDecodeError as exc:
		log(f"JSON inválido: {exc}")
		return None


def write_message(payload: Dict[str, Any]) -> None:
	"""Escribe un mensaje JSON-RPC en STDOUT con framing Content-Length."""

	data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
	sys.stdout.buffer.write(f"Content-Length: {len(data)}\r\n\r\n".encode())
	sys.stdout.buffer.write(data)
	sys.stdout.buffer.flush()


def json_rpc_result(request_id: Any, result: Any) -> Dict[str, Any]:
	return {"jsonrpc": "2.0", "id": request_id, "result": result}


def json_rpc_error(request_id: Any, code: int, message: str) -> Dict[str, Any]:
	return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


# ----- Datos de ejemplo que exponen las capacidades MCP -----

TOOLS = [
	{
		"name": "hello",
		"description": "Devuelve un saludo simple.",
		"inputSchema": {
			"type": "object",
			"properties": {
				"name": {"type": "string", "description": "Nombre a saludar."}
			},
			"required": [],
		},
	},
	{
		"name": "utc_time",
		"description": "Entrega la fecha y hora actual en UTC.",
		"inputSchema": {"type": "object", "properties": {}, "required": []},
	},
	{
		"name": "echo",
		"description": "Regresa el texto que envíes (eco).",
		"inputSchema": {
			"type": "object",
			"properties": {
				"text": {"type": "string", "description": "Texto a devolver."}
			},
			"required": ["text"],
		},
	},
]

RESOURCES = [
	{
		"uri": "local://welcome",
		"name": "Bienvenida",
		"description": "Información estática sobre este servidor de ejemplo.",
		"mimeType": "text/markdown",
	}
]

PROMPTS = [
	{
		"name": "mini_plan",
		"description": "Crea un plan en tres pasos sobre un tema dado.",
		"arguments": [
			{
				"name": "tema",
				"description": "El tema principal del plan.",
				"required": True,
			}
		],
	}
]


# ----- Handlers de métodos MCP -----


def handle_initialize(request_id: Any) -> Dict[str, Any]:
	result = {
		"protocolVersion": "1.0",
		"serverInfo": {"name": "base-mcp-template", "version": "0.1.0"},
		"capabilities": {"tools": {}, "resources": {}, "prompts": {}},
	}
	return json_rpc_result(request_id, result)


def handle_tools_list(request_id: Any) -> Dict[str, Any]:
	return json_rpc_result(request_id, {"tools": TOOLS})


def handle_tools_call(request_id: Any, params: Dict[str, Any]) -> Dict[str, Any]:
	name = params.get("name")
	arguments = params.get("arguments") or {}

	if name == "hello":
		target = arguments.get("name") or "MCP"
		text = f"Hola {target}!"
	elif name == "utc_time":
		now = datetime.now(timezone.utc).isoformat()
		text = f"Fecha y hora UTC: {now}"
	elif name == "echo":
		text_val = arguments.get("text")
		if text_val is None:
			return json_rpc_error(request_id, -32602, "Falta el argumento 'text'")
		text = f"Eco: {text_val}"
	else:
		return json_rpc_error(request_id, -32601, f"Herramienta desconocida: {name}")

	return json_rpc_result(
		request_id,
		{
			"content": [
				{
					"type": "text",
					"text": text,
				}
			]
		},
	)


def handle_resources_list(request_id: Any) -> Dict[str, Any]:
	return json_rpc_result(request_id, {"resources": RESOURCES})


def handle_resources_read(request_id: Any, params: Dict[str, Any]) -> Dict[str, Any]:
	uri = params.get("uri")
	if uri != "local://welcome":
		return json_rpc_error(request_id, -32602, f"Recurso no encontrado: {uri}")

	content = """
# Servidor MCP base

Este recurso demuestra cómo exponer contenido estático a un cliente MCP.
Incluye herramientas, recursos y prompts listos para extender.
"""

	return json_rpc_result(
		request_id,
		{
			"contents": [
				{
					"uri": uri,
					"mimeType": "text/markdown",
					"text": content.strip(),
				}
			]
		},
	)


def handle_prompts_list(request_id: Any) -> Dict[str, Any]:
	return json_rpc_result(request_id, {"prompts": PROMPTS})


def handle_prompts_get(request_id: Any, params: Dict[str, Any]) -> Dict[str, Any]:
	name = params.get("name")
	arguments = params.get("arguments") or {}

	if name != "mini_plan":
		return json_rpc_error(request_id, -32601, f"Prompt desconocido: {name}")

	tema = arguments.get("tema") or "tu idea"
	prompt_text = f"Genera un plan en 3 pasos concisos para {tema}."

	return json_rpc_result(
		request_id,
		{
			"messages": [
				{
					"role": "user",
					"content": [
						{
							"type": "text",
							"text": prompt_text,
						}
					],
				}
			]
		},
	)


HANDLERS = {
	"initialize": lambda rid, params=None: handle_initialize(rid),
	"tools/list": lambda rid, params=None: handle_tools_list(rid),
	"tools/call": handle_tools_call,
	"resources/list": lambda rid, params=None: handle_resources_list(rid),
	"resources/read": handle_resources_read,
	"prompts/list": lambda rid, params=None: handle_prompts_list(rid),
	"prompts/get": handle_prompts_get,
}


def main() -> None:
	log("Servidor MCP inicializado y esperando mensajes...")
	while True:
		message = read_message()
		if message is None:
			break

		method = message.get("method")
		request_id = message.get("id")
		params = message.get("params") or {}

		if method in HANDLERS:
			try:
				response = HANDLERS[method](request_id, params)
			except Exception as exc:  # pragma: no cover - defensivo
				log(f"Error procesando {method}: {exc}")
				response = json_rpc_error(request_id, -32000, "Error interno del servidor")
		else:
			response = json_rpc_error(request_id, -32601, f"Método no soportado: {method}")

		# Sólo respondemos a llamadas con id (no a notificaciones).
		if request_id is not None:
			write_message(response)


if __name__ == "__main__":
	main()
