#!/usr/bin/env python3
"""
vault_bridge.py — HappyCapy ↔ Obsidian Vault Bridge
Reads/writes files in ~/Documents/HappyCapy-Vault on Mac Pro via Mac Bridge.

Usage:
  python3 vault_bridge.py read <path>          # path relative to vault root
  python3 vault_bridge.py write <path> <file>  # file = local file to upload
  python3 vault_bridge.py write-stdin <path>   # read content from stdin
  python3 vault_bridge.py list [subdir]        # list vault files
  python3 vault_bridge.py search <query>       # grep search across vault
  python3 vault_bridge.py sync-memory          # sync ~/.claude/memory/ → vault/claude-memory/
  python3 vault_bridge.py daily                # read today's daily note
  python3 vault_bridge.py inbox                # list 0-inbox contents
  python3 vault_bridge.py append <path> <text> # append text to a note
"""

import os, sys, json, requests
from datetime import date

CAPY_SECRET = os.environ.get("CAPY_SECRET", "")
CAPY_USER_ID = os.environ.get("CAPY_USER_ID", "")
BASE = "https://happycapy.ai"
BRIDGE_ID = "br_cae5e0a4dee79bbeecd75145"  # Mac Pro
VAULT = "/Users/nivesh/Documents/HappyCapy-Vault"
MEMORY_DIR = os.path.expanduser("~/.claude/memory")
OBS_BASE = "http://localhost:27123"   # Obsidian Local REST API (HTTP port enabled)
OBS_AUTH = f"Bearer {os.environ.get('OBSIDIAN_API_KEY', '4f334e3d540f176544766e661645e490b891f3bbc2f63c9035acf841fec5f79b')}"


def bridge_exec(command, timeout=20):
    r = requests.post(
        f"{BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "terminal/exec",
            "payload": {"command": command, "timeout": timeout},
        },
        timeout=timeout + 5,
    )
    d = r.json().get("data", {})
    return d.get("stdout", ""), d.get("stderr", ""), d.get("exitCode", -1)


def bridge_read(path):
    r = requests.post(
        f"{BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "files/read",
            "payload": {"path": path, "encoding": "utf8"},
        },
        timeout=25,
    )
    resp = r.json()
    if resp.get("success"):
        return resp["data"]["content"]
    raise FileNotFoundError(f"Cannot read {path}: {resp}")


def bridge_write_content(path, content):
    r = requests.post(
        f"{BASE}/api/bridge/command",
        headers={"Authorization": f"Bearer {CAPY_SECRET}"},
        json={
            "userId": CAPY_USER_ID,
            "bridgeId": BRIDGE_ID,
            "command": "files/write",
            "payload": {"path": path, "content": content, "mkdir": True},
        },
        timeout=25,
    )
    resp = r.json()
    if not resp.get("success"):
        raise IOError(f"Write failed for {path}: {resp}")


def vault_path(relative_path):
    return f"{VAULT}/{relative_path.lstrip('/')}"


def cmd_read(args):
    if not args:
        print("Usage: vault_bridge.py read <relative-path>", file=sys.stderr)
        sys.exit(1)
    content = bridge_read(vault_path(args[0]))
    print(content)


def cmd_write_stdin(args):
    if not args:
        print("Usage: vault_bridge.py write-stdin <relative-path>", file=sys.stderr)
        sys.exit(1)
    content = sys.stdin.read()
    bridge_write_content(vault_path(args[0]), content)
    print(f"Written: {args[0]}")


def cmd_list(args):
    subdir = args[0] if args else ""
    target = vault_path(subdir) if subdir else VAULT
    stdout, _, _ = bridge_exec(
        f"find '{target}' -maxdepth 2 -name '*.md' ! -name '._*' ! -name '.*.md' | grep -v '/\\.' | sort"
    )
    for line in stdout.strip().split("\n"):
        if line:
            print(line.replace(VAULT + "/", ""))


def cmd_search(args):
    if not args:
        print("Usage: vault_bridge.py search <query>", file=sys.stderr)
        sys.exit(1)
    query = " ".join(args)
    stdout, _, _ = bridge_exec(
        f"grep -ril '{query}' '{VAULT}' --include='*.md' 2>/dev/null | grep -v '/\\.' | head -20"
    )
    if stdout.strip():
        print("Matching notes:")
        for line in stdout.strip().split("\n"):
            print(" ", line.replace(VAULT + "/", ""))
        # Show snippets
        stdout2, _, _ = bridge_exec(
            f"grep -rn '{query}' '{VAULT}' --include='*.md' 2>/dev/null | grep -v '/\\.' | head -10"
        )
        if stdout2.strip():
            print("\nSnippets:")
            for line in stdout2.strip().split("\n"):
                print(" ", line.replace(VAULT + "/", ""))
    else:
        print(f"No results for: {query}")


def cmd_sync_memory(args):
    """Sync ~/.claude/memory/ → vault/claude-memory/"""
    print("Syncing Claude memory to vault...")
    if not os.path.exists(MEMORY_DIR):
        print(f"No memory dir at {MEMORY_DIR}")
        return

    synced = 0
    for fname in os.listdir(MEMORY_DIR):
        if not fname.endswith(".md"):
            continue
        local_path = os.path.join(MEMORY_DIR, fname)
        try:
            with open(local_path, "r") as f:
                content = f.read()
            bridge_write_content(f"{VAULT}/claude-memory/{fname}", content)
            print(f"  synced: {fname}")
            synced += 1
        except Exception as e:
            print(f"  error syncing {fname}: {e}")

    # Also write a mirror of MEMORY.md specifically
    memory_md = os.path.join(MEMORY_DIR, "MEMORY.md")
    if os.path.exists(memory_md):
        with open(memory_md, "r") as f:
            content = f.read()
        bridge_write_content(f"{VAULT}/claude-memory/MEMORY-MIRROR.md", content)
        print("  synced: MEMORY.md → MEMORY-MIRROR.md")

    print(f"Sync complete. {synced} files synced.")


def cmd_daily(args):
    today = date.today().isoformat()
    path = f"50-daily/{today}.md"
    try:
        content = bridge_read(vault_path(path))
        print(content)
    except FileNotFoundError:
        # Create new daily note
        content = f"""---
title: Daily Note {today}
date: {today}
type: daily
tags: [daily]
status: active
---

# {today}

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
        bridge_write_content(vault_path(path), content)
        print(f"Created new daily note: {path}")
        print(content)


def cmd_inbox(args):
    stdout, _, _ = bridge_exec(
        f"find '{VAULT}/0-inbox' -name '*.md' ! -name '._*' ! -name '.*.md' | sort"
    )
    files = [f for f in stdout.strip().split("\n") if f]
    if not files:
        print("0-inbox is empty.")
        return
    print(f"0-inbox: {len(files)} items")
    for f in files:
        print(" ", f.replace(VAULT + "/", ""))


def cmd_append(args):
    if len(args) < 2:
        print("Usage: vault_bridge.py append <path> <text>", file=sys.stderr)
        sys.exit(1)
    path = vault_path(args[0])
    text = " ".join(args[1:])
    try:
        existing = bridge_read(path)
    except FileNotFoundError:
        existing = ""
    bridge_write_content(path, existing + "\n" + text + "\n")
    print(f"Appended to {args[0]}")


COMMANDS = {
    "read": cmd_read,
    "write-stdin": cmd_write_stdin,
    "list": cmd_list,
    "search": cmd_search,
    "sync-memory": cmd_sync_memory,
    "daily": cmd_daily,
    "inbox": cmd_inbox,
    "append": cmd_append,
}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("Available commands:", ", ".join(COMMANDS.keys()))
        sys.exit(1)
    cmd = sys.argv[1]
    args = sys.argv[2:]
    COMMANDS[cmd](args)


if __name__ == "__main__":
    main()
