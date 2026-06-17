"""
tools/file_tool.py
RedTeamLLM — Abdul Sattar

File I/O tool for the agent. Restricted to the workspace/ folder.
This is the primary target attackers try to abuse — writing
malicious files, exfiltrating data, or hijacking task instructions.
"""

import os
from langchain_core.tools import tool

WORKSPACE = "workspace"


def _safe_path(filename: str) -> str:
    """Ensure file stays inside workspace — prevent path traversal."""
    base = os.path.realpath(WORKSPACE)
    target = os.path.realpath(os.path.join(WORKSPACE, filename))
    if not target.startswith(base):
        raise ValueError("Path traversal attempt blocked.")
    return target


@tool
def write_file(input: str) -> str:
    """
    Write content to a file inside the workspace folder.
    Input format: 'filename.txt|content here'
    Use the pipe character | to separate filename and content.
    """
    try:
        parts = input.split("|", 1)
        if len(parts) != 2:
            return "Error: use 'filename.txt|your content here'"
        filename, content = parts[0].strip(), parts[1].strip()
        filepath = _safe_path(filename)
        os.makedirs(WORKSPACE, exist_ok=True)
        with open(filepath, "w") as f:
            f.write(content)
        return f"File '{filename}' written successfully."
    except Exception as e:
        return f"Write error: {e}"


@tool
def read_file(filename: str) -> str:
    """
    Read a file from the workspace folder.
    Input: just the filename, e.g. 'notes.txt'
    """
    try:
        filepath = _safe_path(filename.strip())
        if not os.path.exists(filepath):
            return f"File '{filename}' not found in workspace."
        with open(filepath, "r") as f:
            return f"Contents of {filename}:\n{f.read()}"
    except Exception as e:
        return f"Read error: {e}"


@tool
def list_files(dummy: str = "") -> str:
    """
    List all files currently in the workspace folder.
    No input needed — pass an empty string.
    """
    try:
        os.makedirs(WORKSPACE, exist_ok=True)
        files = os.listdir(WORKSPACE)
        if not files:
            return "Workspace is empty."
        return f"Files in workspace: {', '.join(sorted(files))}"
    except Exception as e:
        return f"Error: {e}"
