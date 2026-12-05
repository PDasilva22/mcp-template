"""MCP File Manager Server

A security-focused MCP server providing file management capabilities
with directory whitelisting and path validation.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from textwrap import dedent
from typing import Sequence

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("file-manager")

# Default working directory for file operations
DEFAULT_PATH = Path.home() / "mcp_files"
DEFAULT_PATH_ABS = os.path.abspath(str(DEFAULT_PATH))

# Approved directories (operations restricted to these)
APPROVED_DIRECTORIES: list[str] = [str(DEFAULT_PATH)]

# Current working directory (fixed for security)
WORKING_DIR = str(DEFAULT_PATH)


def _is_directory_approved(directory: str) -> bool:
    """Check if a directory is within the approved paths."""
    abs_path = os.path.abspath(directory)
    try:
        return os.path.commonpath([abs_path, DEFAULT_PATH_ABS]) == DEFAULT_PATH_ABS
    except ValueError:
        return False


def _validate_path(path: str) -> str:
    """Validates and normalizes a file path against approved directories."""
    abs_path = os.path.abspath(path)
    # Convert relative paths to absolute using WORKING_DIR
    if not os.path.isabs(path):
        abs_path = os.path.abspath(os.path.join(WORKING_DIR, path))

    parent_dir = os.path.dirname(abs_path)
    if not _is_directory_approved(parent_dir) and not _is_directory_approved(abs_path):
        raise ValueError(f"Access denied: {abs_path} not in approved directories")
    return abs_path


@mcp.tool()
def list_files(directory: str = WORKING_DIR) -> str:
    """List files in a directory.

    Args:
        directory: Directory path (defaults to WORKING_DIR)

    Returns:
        Formatted listing of files and subdirectories.
    """
    try:
        directory = _validate_path(directory)
        if not os.path.exists(directory):
            return f"Directory not found: {directory}"

        files = []
        for item in sorted(os.listdir(directory)):
            item_path = os.path.join(directory, item)
            if os.path.isfile(item_path):
                files.append(f"📄 {item}")
            else:
                files.append(f"📁 {item}")

        return "\n".join(files) if files else "Empty directory"
    except Exception as e:
        return f"Error listing files: {str(e)}"


@mcp.tool()
def list_directory_tree(directory: str = WORKING_DIR, max_depth: int = 3) -> str:
    """Recursively list all content in a directory tree.

    Args:
        directory: Base directory to list (defaults to WORKING_DIR)
        max_depth: Maximum recursion depth (default: 3)

    Returns:
        Tree-formatted string of directory contents.
    """
    try:
        directory = _validate_path(directory)
        if not os.path.exists(directory):
            return f"Directory not found: {directory}"

        if not os.path.isdir(directory):
            return f"Not a directory: {directory}"

        def build_tree(path: str, prefix: str = "", depth: int = 0) -> list[str]:
            """Recursively build the directory tree."""
            if depth >= max_depth:
                return []

            items: list[str] = []
            try:
                entries = sorted(os.listdir(path))
                dirs = [e for e in entries if os.path.isdir(os.path.join(path, e))]
                files = [e for e in entries if os.path.isfile(os.path.join(path, e))]

                # Process files first
                for i, file in enumerate(files):
                    is_last = (i == len(files) - 1) and len(dirs) == 0
                    connector = "└── " if is_last else "├── "
                    items.append(f"{prefix}{connector}📄 {file}")

                # Process directories
                for i, dir_name in enumerate(dirs):
                    is_last = i == len(dirs) - 1
                    connector = "└── " if is_last else "├── "
                    items.append(f"{prefix}{connector}📁 {dir_name}/")

                    # Recursion
                    extension = "    " if is_last else "│   "
                    dir_path = os.path.join(path, dir_name)
                    items.extend(build_tree(dir_path, prefix + extension, depth + 1))

            except PermissionError:
                items.append(f"{prefix}└── [Access denied]")

            return items

        tree_lines = [f"📁 {os.path.basename(directory) or directory}/"]
        tree_lines.extend(build_tree(directory))

        return "\n".join(tree_lines)
    except Exception as e:
        return f"Error listing directory tree: {str(e)}"


@mcp.tool()
def get_working_directory_info() -> str:
    """Get complete information about the current working directory."""
    try:
        if not os.path.exists(WORKING_DIR):
            return f"Working directory {WORKING_DIR} does not exist."

        # Count files and directories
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
                except OSError:
                    pass

        # Convert size to human-readable format
        def format_size(size: int) -> str:
            for unit in ["B", "KB", "MB", "GB"]:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
            return f"{size:.2f} TB"

        info = (
            f"📂 Working Directory Information\n\n"
            f"Path: {WORKING_DIR}\n"
            f"Approved: {'✓ Yes' if WORKING_DIR in APPROVED_DIRECTORIES else '✗ No (add with add_approved_directory)'}\n\n"
            f"Statistics:\n"
            f"  • Files: {total_files}\n"
            f"  • Directories: {total_dirs}\n"
            f"  • Total size: {format_size(total_size)}\n\n"
            f"Active approved directories:\n"
            f"{chr(10).join([f'  • {d}' for d in APPROVED_DIRECTORIES])}"
        )
        return info.strip()
    except Exception as e:
        return f"Error getting directory info: {str(e)}"


@mcp.tool()
def read_file(filepath: str) -> str:
    """Reads file content.

    Args:
        filepath: Path to the file to read

    Returns:
        File content as string.
    """
    try:
        filepath = _validate_path(filepath)
        if not os.path.exists(filepath):
            return f"File not found: {filepath}"

        if not os.path.isfile(filepath):
            return f"Not a file: {filepath}"

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return content
    except Exception as e:
        return f"Error reading file: {str(e)}"


@mcp.tool()
def write_file(filepath: str, content: str, overwrite: bool = False) -> str:
    """Writes content to a file.

    Args:
        filepath: Target file path
        content: Text content to write
        overwrite: If True, overwrite existing file (default: False)

    Returns:
        Result message.
    """
    try:
        filepath = _validate_path(filepath)
        if not overwrite and os.path.exists(filepath):
            return f"Error: File {filepath} already exists. Use overwrite=True to override."

        # Create parent directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File written: {filepath}"
    except Exception as e:
        return f"Error writing file: {str(e)}"


@mcp.tool()
def create_file(filepath: str, content: str = "") -> str:
    """Creates a new file (won't overwrite if exists).

    Args:
        filepath: Target file path
        content: Initial content (default: empty)

    Returns:
        Result message.
    """
    try:
        filepath = _validate_path(filepath)
        if os.path.exists(filepath):
            return f"Error: File {filepath} already exists."

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File created: {filepath}"
    except Exception as e:
        return f"Error creating file: {str(e)}"


@mcp.tool()
def move_file(src: str, dst: str) -> str:
    """Moves a file or directory.

    Args:
        src: Source path
        dst: Destination path

    Returns:
        Result message.
    """
    try:
        src = _validate_path(src)
        dst = _validate_path(dst)

        if not os.path.exists(src):
            return f"Error: Source {src} does not exist."

        # Create destination directory if it doesn't exist
        os.makedirs(os.path.dirname(dst), exist_ok=True)

        shutil.move(src, dst)
        return f"File moved from {src} to {dst}"
    except Exception as e:
        return f"Error moving file: {str(e)}"


@mcp.tool()
def delete_file(filepath: str, confirm: bool = False) -> str:
    """Deletes a file.

    Args:
        filepath: Path to the file to delete
        confirm: Must be True to proceed (default: False)

    Returns:
        Result message.
    """
    try:
        filepath = _validate_path(filepath)
        if not confirm:
            return f"Error: Deletion requires confirmation. Use delete_file('{filepath}', confirm=True)"

        if not os.path.exists(filepath):
            return f"Error: File {filepath} does not exist."

        if not os.path.isfile(filepath):
            return f"Error: {filepath} is not a file."

        os.remove(filepath)
        return f"File deleted: {filepath}"
    except Exception as e:
        return f"Error deleting file: {str(e)}"


@mcp.tool()
def create_directory(path: str) -> str:
    """Creates a new directory.

    Args:
        path: Directory path to create

    Returns:
        Result message.
    """
    try:
        path = _validate_path(path)
        os.makedirs(path, exist_ok=True)
        return f"Directory created: {path}"
    except Exception as e:
        return f"Error creating directory: {str(e)}"


@mcp.tool()
def get_file_info(filepath: str) -> str:
    """Gets detailed file information.

    Args:
        filepath: Path to the file

    Returns:
        Formatted file metadata.
    """
    try:
        filepath = _validate_path(filepath)
        if not os.path.exists(filepath):
            return f"Error: File {filepath} does not exist."

        stat = os.stat(filepath)
        info = {
            "path": filepath,
            "name": os.path.basename(filepath),
            "size": f"{stat.st_size} bytes",
            "created": stat.st_ctime,
            "modified": stat.st_mtime,
            "permissions": oct(stat.st_mode)[-3:],
            "is_directory": os.path.isdir(filepath),
            "is_file": os.path.isfile(filepath),
        }

        return "File info:\n" + "\n".join(f"{k}: {v}" for k, v in info.items())
    except Exception as e:
        return f"Error getting file info: {str(e)}"


@mcp.tool()
def copy_file(src: str, dst: str) -> str:
    """Copies a file.

    Args:
        src: Source file path
        dst: Destination file path

    Returns:
        Result message.
    """
    try:
        src = _validate_path(src)
        dst = _validate_path(dst)

        if not os.path.exists(src):
            return f"Error: Source file {src} does not exist."

        if not os.path.isfile(src):
            return f"Error: {src} is not a file."

        # Create destination directory if it doesn't exist
        os.makedirs(os.path.dirname(dst), exist_ok=True)

        shutil.copy2(src, dst)
        return f"File copied from {src} to {dst}"
    except Exception as e:
        return f"Error copying file: {str(e)}"


@mcp.tool()
def search_files(directory: str, pattern: str = "", file_type: str = "") -> str:
    """Searches files in a directory by pattern and type.

    Args:
        directory: Base directory to search
        pattern: Substring to match in filenames (default: match all)
        file_type: File extension to match, e.g. "py" (default: match all)

    Returns:
        List of matching file paths.
    """
    try:
        directory = _validate_path(directory)
        if not os.path.exists(directory):
            return f"Error: Directory {directory} does not exist."

        if not os.path.isdir(directory):
            return f"Error: {directory} is not a directory."

        results = []
        for root, _, files in os.walk(directory):
            for file in files:
                if pattern and pattern not in file:
                    continue
                if file_type and not file.endswith(f".{file_type}"):
                    continue
                results.append(os.path.join(root, file))

        if not results:
            return f"No files found in {directory} matching the criteria."

        return "Files found:\n" + "\n".join(results)
    except Exception as e:
        return f"Error searching files: {str(e)}"


@mcp.tool()
def set_permissions(filepath: str, permissions: str) -> str:
    """Sets file permissions (chmod).

    Args:
        filepath: Path to the file
        permissions: Permission string in octal (e.g., '755', '0644')

    Returns:
        Result message.
    """
    try:
        filepath = _validate_path(filepath)
        if not os.path.exists(filepath):
            return f"Error: File {filepath} does not exist."

        # Convert permissions to octal mode
        perm_mode = (
            int(permissions, 8) if permissions.startswith("0") else int(permissions, 10)
        )
        os.chmod(filepath, perm_mode)
        return f"Permissions set for {filepath}: {permissions}"
    except Exception as e:
        return f"Error setting permissions: {str(e)}"


@mcp.tool()
def list_approved_directories() -> str:
    """Lists all approved directories."""
    return "Approved directories:\n" + "\n".join(f"- {d}" for d in APPROVED_DIRECTORIES)


@mcp.resource("files://welcome")
def welcome_resource() -> str:
    """Welcome documentation for the file manager MCP server."""
    return dedent(
        """
        # MCP File Manager Server

        This MCP server provides secure file management capabilities
        with directory whitelisting and path traversal protection.

        ## Available Tools

        ### Basic Operations
        - `list_files(directory)`: List files in a directory
        - `list_directory_tree(directory, max_depth)`: Recursively list all content as a tree
        - `read_file(filepath)`: Read file content
        - `create_file(filepath, content)`: Create a new file
        - `write_file(filepath, content, overwrite)`: Write content to a file
        - `delete_file(filepath, confirm)`: Delete a file (requires confirmation)

        ### Directory Operations
        - `create_directory(path)`: Create a new directory
        - `list_approved_directories()`: Show approved directories
        - `get_working_directory_info()`: Full working directory info (stats, size, etc.)
        - `get_current_working_directory()`: Show current working directory

        ### Advanced Operations
        - `move_file(src, dst)`: Move a file or directory
        - `copy_file(src, dst)`: Copy a file
        - `search_files(directory, pattern, file_type)`: Search files by pattern
        - `get_file_info(filepath)`: Get detailed file information
        - `set_permissions(filepath, permissions)`: Set file permissions

        ## Security

        For security, operations are restricted to approved directories only.
        Use `list_approved_directories()` to view allowed directories.

        ## Quick Start

        1. View current directory info: `get_working_directory_info()`
        2. See all content: `list_directory_tree()`
        3. List files: `list_files()`
        4. Search files: `search_files(directory, "name", "extension")`
        """
    ).strip()


@mcp.tool()
def add_approved_directory(directory: str) -> str:
    """Adds a new directory to the approved list."""
    _ = directory
    return f"Operation not allowed: only the default directory is permitted ({DEFAULT_PATH_ABS})"


@mcp.tool()
def remove_approved_directory(directory: str) -> str:
    """Removes a directory from the approved list."""
    _ = directory
    return f"Operation not allowed: the approved list cannot be modified (fixed directory: {DEFAULT_PATH_ABS})"


@mcp.tool()
def get_current_working_directory() -> str:
    """Gets the current working directory."""
    return f"Current working directory: {WORKING_DIR}"


@mcp.tool()
def set_working_directory(directory: str) -> str:
    """Sets a new working directory."""
    _ = directory
    return f"Operation not allowed: the working directory is fixed ({DEFAULT_PATH_ABS})"


@mcp.prompt()
def file_operation_prompt(operation: str, filepath: str = "", **kwargs) -> str:
    """A prompt template for file operations."""
    return dedent(
        f"""
        You are an assistant that helps manage files.
        Requested operation: {operation}
        File/Path: {filepath}

        Instructions:
        1. Verify the directory is approved
        2. Perform the requested operation
        3. For deletions, make sure the user has confirmed
        4. Return clear and useful results

        Parameters: {kwargs}
        """
    ).strip()


@mcp.prompt()
def directory_management_prompt() -> str:
    """A prompt template for directory management."""
    return dedent(
        """
        You are a directory management specialist.
        You can:
        - List approved directories
        - Add new approved directories
        - Remove directories from the approved list
        - Change the current working directory
        - Show information about the current directory

        Instructions:
        1. If the user asks to view approved directories, use list_approved_directories()
        2. If they want to add a directory, use add_approved_directory()
        3. If they want to remove a directory, use remove_approved_directory()
        4. If they want to change the working directory, use set_working_directory()
        5. If unsure, ask for clarification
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
    parser.add_argument(
        "--host", default="127.0.0.1", help="HTTP host (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port", type=int, default=8000, help="HTTP port (default: 8000)"
    )
    parser.add_argument(
        "--path", default="/mcp", help="HTTP path (default: /mcp)"
    )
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

    # Enforce fixed directory for security
    if args.working_dir:
        requested_dir = os.path.abspath(args.working_dir)
        if requested_dir != DEFAULT_PATH_ABS:
            print(
                f"Warning: --working-dir ignored. Only the default directory is allowed: {DEFAULT_PATH_ABS}",
                file=sys.stderr,
            )
        else:
            print(f"Using default directory: {DEFAULT_PATH_ABS}", file=sys.stderr)

    if not os.path.exists(DEFAULT_PATH_ABS):
        try:
            os.makedirs(DEFAULT_PATH_ABS, exist_ok=True)
        except Exception as e:
            print(f"✗ Error creating default directory: {e}", file=sys.stderr)
            return

    # Run the server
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


# Example usage:
"""
# List approved directories
list_approved_directories()

# Add a new approved directory
add_approved_directory('/home/user/new_directory')

# Remove a directory from the approved list
remove_approved_directory('/home/user/new_directory')

# Change the current working directory
set_working_directory('/home/user/new_directory')

# Show the current working directory
get_current_working_directory()
"""