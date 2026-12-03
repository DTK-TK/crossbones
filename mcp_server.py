"""Crossbones MCP server (stdio, newline-delimited JSON-RPC).

Exposes one tool: is_real_symbol(repo_path, name) — checks whether *name*
is a real symbol (function, class, or file) in the repo at *repo_path*
using extract_symbols from extractor.py.

Standard library only. Nothing is ever printed to stdout except protocol
messages; diagnostics go to stderr.
"""

import json
import os
import sys

from extractor import extract_symbols

TOOL = {
    "name": "is_real_symbol",
    "description": (
        "Check whether a name is a real symbol (function, class, or file) "
        "in the given repository."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "repo_path": {
                "type": "string",
                "description": "Path to the repository to inspect.",
            },
            "name": {
                "type": "string",
                "description": "Symbol name to look for.",
            },
        },
        "required": ["repo_path", "name"],
    },
}


def is_real_symbol(repo_path, name):
    """Return the human-readable answer string for a symbol lookup."""
    if not os.path.isdir(repo_path):
        return f"NOT FOUND: {repo_path!r} is not a directory"
    symbols = extract_symbols(repo_path)
    for s in symbols:
        if s["name"] == name or (name.isidentifier() and s["answer"] == name.upper().replace("_", "")):
            return (
                f"REAL: {s['name']} ({s['kind']}) at "
                f"{s['file']}:{s['line']}"
            )
    return "NOT FOUND"


def text_result(text):
    return {"content": [{"type": "text", "text": text}]}


def error_result(message):
    return {"content": [{"type": "text", "text": message}], "isError": True}


def handle_request(msg):
    """Handle one JSON-RPC request; return a response dict or None."""
    method = msg.get("method")
    msg_id = msg.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "crossbones", "version": "1.0.0"},
            },
        }

    if method == "notifications/initialized":
        return None  # notification, no response

    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {"tools": [TOOL]},
        }

    if method == "tools/call":
        params = msg.get("params") or {}
        if params.get("name") != TOOL["name"]:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": error_result(f"Unknown tool: {params.get('name')!r}"),
            }
        args = params.get("arguments") or {}
        repo_path = args.get("repo_path")
        name = args.get("name")
        if not isinstance(repo_path, str) or not isinstance(name, str):
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": error_result(
                    "Both 'repo_path' and 'name' must be strings."
                ),
            }
        try:
            answer = is_real_symbol(repo_path, name)
        except Exception as err:  # noqa: BLE001 — report, never crash
            print(f"tool error: {err}", file=sys.stderr)
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": error_result(f"Tool failed: {err}"),
            }
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": text_result(answer),
        }

    if msg_id is None:
        return None  # unknown notification

    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method!r}"},
    }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as err:
            print(f"bad JSON line: {err}", file=sys.stderr)
            continue
        response = handle_request(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
