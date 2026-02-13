"""Filesystem operation tools for OpenJaw."""

import os
import json
from pathlib import Path
from typing import Dict, List, Any, Optional

from .registry import register_tool
from ..logging import get_logger


@register_tool(
    name="list_directory",
    description="List files and directories in a given path (like 'ls' command)",
    schema={
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Directory path to list (defaults to current directory)"
                }
            },
            "required": []
        }
    },
    category="filesystem"
)
def list_directory(path: str = ".") -> Dict[str, Any]:
    """List contents of a directory.

    Args:
        path: Directory path to list (defaults to current directory)

    Returns:
        Dictionary with directory contents and metadata

    Raises:
        FileNotFoundError: If directory doesn't exist
        PermissionError: If directory can't be accessed
        NotADirectoryError: If path is not a directory
    """
    logger = get_logger()

    try:
        dir_path = Path(path).resolve()

        if not dir_path.exists():
            raise FileNotFoundError(f"Directory does not exist: {path}")

        if not dir_path.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {path}")

        logger.debug(f"Listing directory: {dir_path}")

        entries = []

        # Get directory entries
        for entry in dir_path.iterdir():
            try:
                stat_info = entry.stat()

                entry_info = {
                    "name": entry.name,
                    "type": "directory" if entry.is_dir() else "file",
                    "size": stat_info.st_size if entry.is_file() else None,
                    "modified": stat_info.st_mtime,
                    "permissions": oct(stat_info.st_mode)[-3:],  # Last 3 digits of octal mode
                    "hidden": entry.name.startswith(".")
                }

                entries.append(entry_info)

            except (OSError, PermissionError) as e:
                # Skip entries we can't access
                logger.warning(f"Could not access {entry.name}: {e}")
                entries.append({
                    "name": entry.name,
                    "type": "unknown",
                    "error": str(e)
                })

        # Sort entries: directories first, then files, both alphabetically
        entries.sort(key=lambda x: (x["type"] != "directory", x["name"].lower()))

        result = {
            "path": str(dir_path),
            "entries": entries,
            "total_count": len(entries),
            "directory_count": sum(1 for e in entries if e.get("type") == "directory"),
            "file_count": sum(1 for e in entries if e.get("type") == "file")
        }

        logger.debug(f"Listed {len(entries)} entries in {dir_path}")
        return result

    except Exception as e:
        logger.error(f"Error listing directory {path}: {e}")
        raise


# Additional filesystem tools can be added here later
# TODO: Implement read_file, write_file, create_directory, delete_file, get_file_info
