# file_manager_mcp.py

"""Simple MCP server with file management capabilities."""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path
from textwrap import dedent
from typing import Sequence

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("file-manager")

# Directorios aprobados (solo se permiten operaciones en estos)
APPROVED_DIRECTORIES = [
    str(Path.home() / "mcp_files"),
]

# Directorio de trabajo actual (se puede cambiar)
WORKING_DIR = Path.home() / "mcp_files"

def _is_directory_approved(directory: str) -> bool:
    """Verifica si el directorio está aprobado."""
    abs_path = os.path.abspath(directory)
    for approved in APPROVED_DIRECTORIES:
        if abs_path.startswith(os.path.abspath(approved)):
            return True
    return False

def _validate_path(path: str) -> str:
    """Valida y normaliza la ruta."""
    abs_path = os.path.abspath(path)
    if not _is_directory_approved(os.path.dirname(abs_path)):
        raise ValueError(f"Acceso denegado: {abs_path} no está en directorios aprobados")
    return abs_path

@mcp.tool()
def list_files(directory: str = WORKING_DIR) -> str:
    """Lista archivos en un directorio."""
    try:
        directory = _validate_path(directory)
        if not os.path.exists(directory):
            return f"Directorio no encontrado: {directory}"
        
        files = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isfile(item_path):
                files.append(f"📄 {item}")
            else:
                files.append(f"📁 {item}")
        
        return "\n".join(files) if files else "Directorio vacío"
    except Exception as e:
        return f"Error al listar archivos: {str(e)}"

@mcp.tool()
def list_directory_tree(directory: str = WORKING_DIR, max_depth: int = 3) -> str:
    """Lista recursivamente todo el contenido de un directorio en forma de árbol.
    
    Args:
        directory: Directorio base a listar (por defecto usa el directorio de trabajo)
        max_depth: Profundidad máxima de recursión (por defecto 3 niveles)
    """
    try:
        directory = _validate_path(directory)
        if not os.path.exists(directory):
            return f"Directorio no encontrado: {directory}"
        
        if not os.path.isdir(directory):
            return f"No es un directorio: {directory}"
        
        def build_tree(path: str, prefix: str = "", depth: int = 0) -> list:
            """Construye el árbol de directorios recursivamente."""
            if depth >= max_depth:
                return []
            
            items = []
            try:
                entries = sorted(os.listdir(path))
                # Separar directorios y archivos
                dirs = [e for e in entries if os.path.isdir(os.path.join(path, e))]
                files = [e for e in entries if os.path.isfile(os.path.join(path, e))]
                
                # Procesar archivos primero
                for i, file in enumerate(files):
                    is_last = (i == len(files) - 1) and len(dirs) == 0
                    connector = "└── " if is_last else "├── "
                    items.append(f"{prefix}{connector}📄 {file}")
                
                # Procesar directorios
                for i, dir_name in enumerate(dirs):
                    is_last = i == len(dirs) - 1
                    connector = "└── " if is_last else "├── "
                    items.append(f"{prefix}{connector}📁 {dir_name}/")
                    
                    # Recursión
                    extension = "    " if is_last else "│   "
                    dir_path = os.path.join(path, dir_name)
                    items.extend(build_tree(dir_path, prefix + extension, depth + 1))
                    
            except PermissionError:
                items.append(f"{prefix}└── [Acceso denegado]")
            
            return items
        
        tree_lines = [f"📁 {os.path.basename(directory) or directory}/"]
        tree_lines.extend(build_tree(directory))
        
        return "\n".join(tree_lines)
    except Exception as e:
        return f"Error al listar árbol de directorios: {str(e)}"

@mcp.tool()
def get_working_directory_info() -> str:
    """Obtiene información completa sobre el directorio de trabajo actual."""
    try:
        if not os.path.exists(WORKING_DIR):
            return f"El directorio de trabajo {WORKING_DIR} no existe."
        
        # Contar archivos y directorios
        total_files = 0
        total_dirs = 0
        total_size = 0
        
        for root, dirs, files in os.walk(WORKING_DIR):
            total_dirs += len(dirs)
            total_files += len(files)
            for file in files:
                try:
                    file_path = os.path.join(root, file)
                    total_size += os.path.getsize(file_path)
                except:
                    pass
        
        # Convertir tamaño a formato legible
        def format_size(size):
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
            return f"{size:.2f} TB"
        
        info = f"""📂 Información del Directorio de Trabajo

Ruta: {WORKING_DIR}
Aprobado: {"✓ Sí" if WORKING_DIR in APPROVED_DIRECTORIES else "✗ No (agregar con add_approved_directory)"}

Estadísticas:
  • Archivos: {total_files}
  • Directorios: {total_dirs}
  • Tamaño total: {format_size(total_size)}

Directorios aprobados activos:
{chr(10).join([f"  • {d}" for d in APPROVED_DIRECTORIES])}
"""
        return info.strip()
    except Exception as e:
        return f"Error al obtener información del directorio: {str(e)}"

@mcp.tool()
def read_file(filepath: str) -> str:
    """Lee el contenido de un archivo."""
    try:
        filepath = _validate_path(filepath)
        if not os.path.exists(filepath):
            return f"Archivo no encontrado: {filepath}"
        
        if not os.path.isfile(filepath):
            return f"No es un archivo: {filepath}"
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    except Exception as e:
        return f"Error al leer archivo: {str(e)}"

@mcp.tool()
def write_file(filepath: str, content: str, overwrite: bool = False) -> str:
    """Escribe contenido en un archivo."""
    try:
        filepath = _validate_path(filepath)
        if not overwrite and os.path.exists(filepath):
            return f"Error: El archivo {filepath} ya existe. Usa overwrite=true para sobrescribir."
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Archivo escrito exitosamente: {filepath}"
    except Exception as e:
        return f"Error al escribir archivo: {str(e)}"

@mcp.tool()
def move_file(src: str, dst: str) -> str:
    """Mueve un archivo o directorio."""
    try:
        src = _validate_path(src)
        dst = _validate_path(dst)
        
        if not os.path.exists(src):
            return f"Error: El archivo o directorio {src} no existe."
        
        # Crear directorio destino si no existe
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        
        shutil.move(src, dst)
        return f"Archivo movido exitosamente de {src} a {dst}"
    except Exception as e:
        return f"Error al mover archivo: {str(e)}"

@mcp.tool()
def delete_file(filepath: str, confirm: bool = False) -> str:
    """Elimina un archivo."""
    try:
        filepath = _validate_path(filepath)
        if not confirm:
            return f"Error: Eliminación requiere confirmación. Usa delete_file('{filepath}', confirm=true)"
        
        if not os.path.exists(filepath):
            return f"Error: El archivo {filepath} no existe."
        
        if not os.path.isfile(filepath):
            return f"Error: {filepath} no es un archivo."
        
        os.remove(filepath)
        return f"Archivo eliminado exitosamente: {filepath}"
    except Exception as e:
        return f"Error al eliminar archivo: {str(e)}"

@mcp.tool()
def create_directory(path: str) -> str:
    """Crea un nuevo directorio."""
    try:
        path = _validate_path(path)
        os.makedirs(path, exist_ok=True)
        return f"Directorio creado exitosamente: {path}"
    except Exception as e:
        return f"Error al crear directorio: {str(e)}"

@mcp.tool()
def get_file_info(filepath: str) -> str:
    """Obtiene información detallada de un archivo."""
    try:
        filepath = _validate_path(filepath)
        if not os.path.exists(filepath):
            return f"Error: El archivo {filepath} no existe."
        
        stat = os.stat(filepath)
        info = {
            "ruta": filepath,
            "nombre": os.path.basename(filepath),
            "tamaño": f"{stat.st_size} bytes",
            "creado": stat.st_ctime,
            "modificado": stat.st_mtime,
            "permisos": oct(stat.st_mode)[-3:],
            "es_directorio": os.path.isdir(filepath),
            "es_archivo": os.path.isfile(filepath)
        }
        
        return f"Información del archivo:\n" + "\n".join([f"{k}: {v}" for k, v in info.items()])
    except Exception as e:
        return f"Error al obtener información del archivo: {str(e)}"

@mcp.tool()
def copy_file(src: str, dst: str) -> str:
    """Copia un archivo."""
    try:
        src = _validate_path(src)
        dst = _validate_path(dst)
        
        if not os.path.exists(src):
            return f"Error: El archivo fuente {src} no existe."
        
        if not os.path.isfile(src):
            return f"Error: {src} no es un archivo."
        
        # Crear directorio destino si no existe
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        
        shutil.copy2(src, dst)
        return f"Archivo copiado exitosamente de {src} a {dst}"
    except Exception as e:
        return f"Error al copiar archivo: {str(e)}"

@mcp.tool()
def search_files(directory: str, pattern: str = "", file_type: str = "") -> str:
    """Busca archivos en un directorio por patrón y tipo."""
    try:
        directory = _validate_path(directory)
        if not os.path.exists(directory):
            return f"Error: El directorio {directory} no existe."
        
        if not os.path.isdir(directory):
            return f"Error: {directory} no es un directorio."
        
        results = []
        for root, dirs, files in os.walk(directory):
            for file in files:
                if pattern and pattern not in file:
                    continue
                if file_type and not file.endswith(f".{file_type}"):
                    continue
                full_path = os.path.join(root, file)
                results.append(full_path)
        
        if not results:
            return f"No se encontraron archivos en {directory} que coincidan con los criterios."
        
        return "Archivos encontrados:\n" + "\n".join(results)
    except Exception as e:
        return f"Error al buscar archivos: {str(e)}"

@mcp.tool()
def set_permissions(filepath: str, permissions: str) -> str:
    """Establece permisos de archivo."""
    try:
        filepath = _validate_path(filepath)
        if not os.path.exists(filepath):
            return f"Error: El archivo {filepath} no existe."
        
        # Convertir permisos a modo octal
        perm_mode = int(permissions, 8) if permissions.startswith('0') else int(permissions, 10)
        os.chmod(filepath, perm_mode)
        return f"Permisos establecidos exitosamente para {filepath}: {permissions}"
    except Exception as e:
        return f"Error al establecer permisos: {str(e)}"

@mcp.tool()
def list_approved_directories() -> str:
    """Lista todos los directorios aprobados."""
    return "Directorios aprobados:\n" + "\n".join([f"- {d}" for d in APPROVED_DIRECTORIES])

@mcp.resource("files://welcome")
def welcome_resource() -> str:
    """Documento de bienvenida del servidor de gestión de archivos."""
    return dedent(
        """
        # Servidor de Gestión de Archivos MCP
        
        Este servidor MCP proporciona capacidades de gestión de archivos.
        
        ## Herramientas disponibles
        
        ### Operaciones básicas
        - `list_files(directory)`: Lista archivos en un directorio
        - `list_directory_tree(directory, max_depth)`: Lista recursivamente todo el contenido en forma de árbol
        - `read_file(filepath)`: Lee el contenido de un archivo
        - `write_file(filepath, content, overwrite)`: Escribe contenido en un archivo
        - `delete_file(filepath, confirm)`: Elimina un archivo (requiere confirmación)
        
        ### Operaciones de directorio
        - `create_directory(path)`: Crea un nuevo directorio
        - `list_approved_directories()`: Muestra los directorios aprobados
        - `add_approved_directory(directory)`: Agrega un directorio a la lista de aprobados
        - `remove_approved_directory(directory)`: Elimina un directorio de la lista
        - `get_current_working_directory()`: Muestra el directorio de trabajo actual
        - `get_working_directory_info()`: Información completa del directorio de trabajo (estadísticas, tamaño, etc.)
        - `set_working_directory(directory)`: Cambia el directorio de trabajo
        
        ### Operaciones avanzadas
        - `move_file(src, dst)`: Mueve un archivo o directorio
        - `copy_file(src, dst)`: Copia un archivo
        - `search_files(directory, pattern, file_type)`: Busca archivos por patrón
        - `get_file_info(filepath)`: Obtiene información detallada de un archivo
        - `set_permissions(filepath, permissions)`: Establece permisos de archivo
        
        ## Seguridad
        
        Por seguridad, solo se permiten operaciones en directorios aprobados.
        Usa `list_approved_directories()` para ver los directorios permitidos.
        
        ## Uso rápido
        
        1. Ver información del directorio actual: `get_working_directory_info()`
        2. Ver todo el contenido: `list_directory_tree()`
        3. Listar archivos: `list_files()`
        4. Buscar archivos: `search_files(directory, "nombre", "extension")`
        """
    ).strip()

@mcp.tool()
def add_approved_directory(directory: str) -> str:
    """Agrega un nuevo directorio a la lista de aprobados."""
    try:
        # Normalizar la ruta
        directory = os.path.abspath(directory)
        
        # Verificar que el directorio exista
        if not os.path.exists(directory):
            return f"Error: El directorio {directory} no existe."
        
        # Verificar que no esté ya en la lista
        if directory in APPROVED_DIRECTORIES:
            return f"El directorio {directory} ya está en la lista de aprobados."
        
        # Agregar a la lista
        APPROVED_DIRECTORIES.append(directory)
        return f"Directorio aprobado agregado exitosamente: {directory}"
        
    except Exception as e:
        return f"Error al agregar directorio aprobado: {str(e)}"

@mcp.tool()
def remove_approved_directory(directory: str) -> str:
    """Elimina un directorio de la lista de aprobados."""
    try:
        directory = os.path.abspath(directory)
        
        if directory not in APPROVED_DIRECTORIES:
            return f"Error: El directorio {directory} no está en la lista de aprobados."
        
        APPROVED_DIRECTORIES.remove(directory)
        return f"Directorio aprobado eliminado exitosamente: {directory}"
        
    except Exception as e:
        return f"Error al eliminar directorio aprobado: {str(e)}"

@mcp.tool()
def get_current_working_directory() -> str:
    """Obtiene el directorio de trabajo actual."""
    return f"Directorio de trabajo actual: {WORKING_DIR}"

@mcp.tool()
def set_working_directory(directory: str) -> str:
    """Establece un nuevo directorio de trabajo."""
    try:
        directory = _validate_path(directory)
        if not os.path.exists(directory):
            return f"Error: El directorio {directory} no existe."
        
        global WORKING_DIR
        WORKING_DIR = directory
        return f"Directorio de trabajo cambiado exitosamente a: {directory}"
        
    except Exception as e:
        return f"Error al cambiar directorio de trabajo: {str(e)}"

@mcp.prompt()
def file_operation_prompt(operation: str, filepath: str = "", **kwargs) -> str:
    return dedent(
        f"""
        Eres un asistente que ayuda a gestionar archivos.
        Operación solicitada: {operation}
        Archivo/Path: {filepath}
        
        Instrucciones:
        1. Verifica que el directorio esté aprobado
        2. Realiza la operación solicitada
        3. Si es eliminación, asegúrate de que el usuario haya confirmado
        4. Devuelve resultados claros y útiles
        
        Parámetros: {kwargs}
        """
    ).strip()

@mcp.prompt()
def directory_management_prompt() -> str:
    return dedent(
        """
        Eres un asistente especializado en gestión de directorios.
        Puedes:
        - Listar directorios aprobados
        - Agregar nuevos directorios aprobados
        - Eliminar directorios de la lista de aprobados
        - Cambiar el directorio de trabajo actual
        - Mostrar información del directorio actual
        
        Instrucciones:
        1. Si el usuario solicita ver directorios aprobados, usa list_approved_directories()
        2. Si solicita agregar un directorio, usa add_approved_directory()
        3. Si solicita eliminar un directorio, usa remove_approved_directory()
        4. Si solicita cambiar el directorio de trabajo, usa set_working_directory()
        5. Si no estás seguro, pregunta por clarificaciones
        """
    ).strip()

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="file-manager-mcp",
        description="Run the file manager MCP server over STDIO or HTTP",
    )
    parser.add_argument(
        "--working-dir",
        "-w",
        default=None,
        help="Set the working directory for file operations (will be added to approved directories)",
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
    args = _build_parser().parse_args(None if argv is None else argv)
    
    # Configurar directorio de trabajo si se especifica
    if args.working_dir:
        global WORKING_DIR
        working_dir_abs = os.path.abspath(args.working_dir)
        
        # Verificar que el directorio existe
        if not os.path.exists(working_dir_abs):
            print(f"Advertencia: El directorio {working_dir_abs} no existe. Intentando crearlo...")
            try:
                os.makedirs(working_dir_abs, exist_ok=True)
                print(f"✓ Directorio creado: {working_dir_abs}")
            except Exception as e:
                print(f"✗ Error al crear directorio: {e}")
                return
        
        WORKING_DIR = working_dir_abs
        
        # Agregar automáticamente a directorios aprobados si no está
        if working_dir_abs not in APPROVED_DIRECTORIES:
            APPROVED_DIRECTORIES.append(working_dir_abs)
            print(f"✓ Directorio de trabajo configurado: {working_dir_abs}")
            print(f"✓ Agregado a directorios aprobados")
    
    # Configurar settings para HTTP si es necesario
    if args.transport == "streamable-http":
        mcp.settings.update({
            "host": args.host,
            "port": args.port,
            "path": args.path,
            "transport": args.transport,
        })
        if args.stateless:
            mcp.settings["stateless_http"] = True
        if args.json_response:
            mcp.settings["json_response"] = True
    
    # Ejecutar el servidor
    mcp.run(transport=args.transport if args.transport == "stdio" else None)

if __name__ == "__main__":
    main()

# Ejemplo de uso interactivo:
"""
# Listar directorios aprobados
list_approved_directories()

# Agregar un nuevo directorio aprobado
add_approved_directory('/home/user/nuevo_directorio')

# Eliminar un directorio de la lista de aprobados
remove_approved_directory('/home/user/nuevo_directorio')

# Cambiar el directorio de trabajo actual
set_working_directory('/home/user/nuevo_directorio')

# Mostrar el directorio de trabajo actual
get_current_working_directory()
"""