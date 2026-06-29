#!/usr/bin/env python3
"""
obsidian_mcp_server.py — MCP stdio server for Obsidian vault
Bridges HappyCapy Claude Code ↔ Obsidian Local REST API via Mac Bridge

Protocol: MCP over stdio (JSON-RPC 2.0)
Register: claude mcp add --transport stdio obsidian -- python3 /home/node/capy-second-brain/obsidian_mcp_server.py
"""

import sys
import json
import os
import requests
from datetime import date, datetime

# Config
CAPY_SECRET = os.environ.get("CAPY_SECRET", "")
CAPY_USER_ID = os.environ.get("CAPY_USER_ID", "")
BRIDGE_BASE = "https://happycapy.ai"
BRIDGE_ID = "br_cae5e0a4dee79bbeecd75145"
OBS_BASE = "http://localhost:27123"
API_KEY = "4f334e3d540f176544766e661645e490b891f3bbc2f63c9035acf841fec5f79b"
AUTH_HEADER = f"Bearer {API_KEY}"

TOOLS = [
    {
        "name": "vault_list",
        "description": "List notes in the Obsidian vault. Returns files in a directory.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path relative to vault root (e.g. '0-inbox/', '10-projects/'). Empty string for root.",
                    "default": ""
                }
            }
        }
    },
    {
        "name": "vault_read",
        "description": "Read the content of a note from the Obsidian vault.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "File path relative to vault root (e.g. 'CLAUDE.md', '50-daily/2026-06-29.md')"
                }
            },
            "required": ["path"]
        }
    },
    {
        "name": "vault_write",
        "description": "Write or create a note in the Obsidian vault. The note will appear immediately in Obsidian.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "File path relative to vault root (e.g. '0-inbox/my-idea.md')"
                },
                "content": {
                    "type": "string",
                    "description": "Markdown content to write. Include YAML frontmatter."
                }
            },
            "required": ["path", "content"]
        }
    },
    {
        "name": "vault_append",
        "description": "Append text to an existing note in the vault without overwriting it.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "File path relative to vault root"
                },
                "content": {
                    "type": "string",
                    "description": "Text to append to the note"
                }
            },
            "required": ["path", "content"]
        }
    },
    {
        "name": "vault_search",
        "description": "Search for text across all notes in the Obsidian vault.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query text"
                },
                "context_length": {
                    "type": "integer",
                    "description": "Characters of context around each match (default 100)",
                    "default": 100
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "vault_daily",
        "description": "Read or create today's daily note. Returns the content of today's daily note.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "date": {
                    "type": "string",
                    "description": "Date in YYYY-MM-DD format. Defaults to today.",
                    "default": ""
                }
            }
        }
    },
    {
        "name": "vault_open",
        "description": "Open a specific note in the Obsidian UI on Mac.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "File path relative to vault root"
                }
            },
            "required": ["path"]
        }
    },
    {
        "name": "vault_active",
        "description": "Get the currently active (open) note in Obsidian.",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "vault_commands",
        "description": "List or execute Obsidian commands. Pass command_id to execute.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "command_id": {
                    "type": "string",
                    "description": "Command ID to execute. Leave empty to list available commands.",
                    "default": ""
                }
            }
        }
    }
]


def obsidian_request(method, path, body=None, content_type="application/json"):
    """Make request to Obsidian REST API via Mac Bridge."""
    bridge_cmd = build_curl(method, path, body, content_type)

    r = requests.post(
        f"{BRIDGE_BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "terminal/exec",
            "payload": {"command": bridge_cmd, "timeout": 15}
        },
        timeout=20
    )
    data = r.json().get("data", {})
    stdout = data.get("stdout", "")
    stderr = data.get("stderr", "")

    if not stdout and stderr:
        return {"error": stderr}

    try:
        return json.loads(stdout) if stdout.strip() else {"success": True}
    except:
        return {"content": stdout}


def build_curl(method, path, body=None, content_type="application/json"):
    url = f"{OBS_BASE}{path}"
    cmd = f"curl -s -X {method} -H \"Authorization: {AUTH_HEADER}\""
    if body is not None:
        if isinstance(body, str):
            # Write to temp file to avoid quoting
            escaped = body.replace("'", "'\\''")
            cmd = f"echo '{escaped}' > /tmp/obs_body.txt && " + cmd
            cmd += f" -H \"Content-Type: {content_type}\" --data-binary @/tmp/obs_body.txt"
        else:
            body_str = json.dumps(body)
            cmd += f" -H \"Content-Type: application/json\" -d '{body_str}'"
    cmd += f" \"{url}\""
    return cmd


# Tool implementations
def tool_vault_list(args):
    directory = args.get("directory", "").strip("/")
    path = f"/vault/{directory}/" if directory else "/vault/"
    result = obsidian_request("GET", path)
    if "error" in result:
        return f"Error: {result['error']}"
    files = result.get("files", [])
    if not files:
        return f"Directory '{directory or 'root'}' is empty."
    lines = [f"Files in '{directory or 'vault root'}' ({len(files)} items):"]
    for f in files:
        lines.append(f"  {f}")
    return "\n".join(lines)


def tool_vault_read(args):
    path = args.get("path", "").lstrip("/")
    result = obsidian_request("GET", f"/vault/{path}")
    if isinstance(result, dict):
        if "error" in result:
            return f"Error reading {path}: {result['error']}"
        if "content" in result:
            return result["content"]
        if "message" in result:
            return f"Error: {result['message']}"
        return json.dumps(result)
    return str(result)


VAULT_ROOT = "/Users/nivesh/Documents/HappyCapy-Vault"


def tool_vault_write(args):
    path = args.get("path", "").lstrip("/")
    content = args.get("content", "")
    vault_abs_path = f"{VAULT_ROOT}/{path}"

    # Use bridge files/write directly to vault filesystem (works reliably for vault paths)
    r = requests.post(
        f"{BRIDGE_BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "files/write",
            "payload": {"path": vault_abs_path, "content": content, "mkdir": True}
        },
        timeout=20
    )
    resp = r.json()
    if resp.get("success"):
        return f"Written: {path} (visible in Obsidian immediately)"
    return f"Write failed for {path}: {resp}"


def tool_vault_append(args):
    path = args.get("path", "").lstrip("/")
    content = args.get("content", "")

    # Read existing content
    existing = tool_vault_read({"path": path})
    if existing.startswith("Error"):
        # File doesn't exist, create it
        new_content = content
    else:
        new_content = existing + "\n" + content

    return tool_vault_write({"path": path, "content": new_content})


def tool_vault_search(args):
    from urllib.parse import quote
    query = args.get("query", "")
    ctx_len = args.get("context_length", 100)
    encoded_query = quote(query)

    r = requests.post(
        f"{BRIDGE_BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "terminal/exec",
            "payload": {
                "command": f'curl -s -X POST -H "Authorization: {AUTH_HEADER}" "{OBS_BASE}/search/simple/?query={encoded_query}&contextLength={ctx_len}"',
                "timeout": 15
            }
        },
        timeout=20
    )
    stdout = r.json().get("data", {}).get("stdout", "")
    try:
        results = json.loads(stdout)
        if not isinstance(results, list):
            return f"Search error: {results.get('message', str(results))}"

        if not results:
            return f"No results for: {query}"

        lines = [f"Search results for '{query}' ({len(results)} matches):"]
        for res in results[:8]:
            lines.append(f"\n  {res.get('filename', '?')}")
            for match in res.get("matches", [])[:2]:
                ctx = match.get("context", "").strip()
                if ctx:
                    lines.append(f"    ...{ctx}...")
        return "\n".join(lines)
    except:
        return f"Search error: {stdout[:200]}"


def tool_vault_daily(args):
    day = args.get("date", "").strip() or date.today().isoformat()
    path = f"50-daily/{day}.md"
    content = tool_vault_read({"path": path})
    if not content.startswith("Error"):
        return f"Daily note for {day}:\n\n{content}"

    # Create daily note
    new_content = f"""---
title: Daily Note {day}
date: {day}
type: daily
tags: [daily]
status: active
---

# {day}

## Morning Focus
- [ ]

## Top 3 Priorities
1.
2.
3.

## Captures

## Work Log

## Evening Review
- Wins:
- Blockers:
- Tomorrow:
"""
    write_result = tool_vault_write({"path": path, "content": new_content})
    return f"Created daily note for {day}:\n\n{new_content}"


def tool_vault_open(args):
    path = args.get("path", "").lstrip("/")
    r = requests.post(
        f"{BRIDGE_BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "terminal/exec",
            "payload": {
                "command": f'curl -s -X POST -H "Authorization: {AUTH_HEADER}" "{OBS_BASE}/open/{path}"',
                "timeout": 10
            }
        },
        timeout=15
    )
    return f"Opened {path} in Obsidian."


def tool_vault_active(args):
    r = requests.post(
        f"{BRIDGE_BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "terminal/exec",
            "payload": {
                "command": f'curl -s -H "Authorization: {AUTH_HEADER}" {OBS_BASE}/active/',
                "timeout": 10
            }
        },
        timeout=15
    )
    stdout = r.json().get("data", {}).get("stdout", "")
    if stdout:
        return f"Active note in Obsidian:\n\n{stdout}"
    return "No active note (Obsidian may not be in focus)."


def tool_vault_commands(args):
    command_id = args.get("command_id", "").strip()

    if command_id:
        # Execute command
        r = requests.post(
            f"{BRIDGE_BASE}/api/bridge/command",
            headers={"Authorization": f"Bearer {CAPY_SECRET}"},
            json={
                "userId": CAPY_USER_ID,
                "bridgeId": BRIDGE_ID,
                "command": "terminal/exec",
                "payload": {
                    "command": f'curl -s -X POST -H "Authorization: {AUTH_HEADER}" "{OBS_BASE}/commands/{command_id}/"',
                    "timeout": 10
                }
            },
            timeout=15
        )
        return f"Executed command: {command_id}"

    # List commands
    r = requests.post(
        f"{BRIDGE_BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "terminal/exec",
            "payload": {
                "command": f'curl -s -H "Authorization: {AUTH_HEADER}" {OBS_BASE}/commands/',
                "timeout": 10
            }
        },
        timeout=15
    )
    stdout = r.json().get("data", {}).get("stdout", "")
    try:
        data = json.loads(stdout)
        cmds = data.get("commands", [])
        lines = [f"Obsidian commands ({len(cmds)} total). First 20:"]
        for c in cmds[:20]:
            lines.append(f"  {c['id']} — {c['name']}")
        return "\n".join(lines)
    except:
        return stdout[:500]


TOOL_HANDLERS = {
    "vault_list": tool_vault_list,
    "vault_read": tool_vault_read,
    "vault_write": tool_vault_write,
    "vault_append": tool_vault_append,
    "vault_search": tool_vault_search,
    "vault_daily": tool_vault_daily,
    "vault_open": tool_vault_open,
    "vault_active": tool_vault_active,
    "vault_commands": tool_vault_commands,
}


def handle_request(req):
    method = req.get("method")
    params = req.get("params", {})
    req_id = req.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {
                    "name": "obsidian-vault",
                    "version": "1.0.0"
                }
            }
        }

    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": TOOLS}
        }

    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        handler = TOOL_HANDLERS.get(tool_name)
        if not handler:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}
            }

        try:
            result = handler(arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": str(result)}]
                }
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32603, "message": str(e)}
            }

    elif method == "notifications/initialized":
        return None  # No response needed

    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"}
        }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            response = handle_request(req)
            if response is not None:
                print(json.dumps(response), flush=True)
        except json.JSONDecodeError:
            pass
        except Exception as e:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
            print(json.dumps(err), flush=True)


if __name__ == "__main__":
    main()
