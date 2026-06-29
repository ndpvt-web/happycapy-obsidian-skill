# HappyCapy Obsidian Second Brain Skill

Connect your HappyCapy AI agent to an Obsidian vault on your Mac. Read, write, search, and organize notes directly from Claude Code sessions.

## What This Does

This skill bridges HappyCapy (cloud AI agent) with Obsidian (local note-taking app) via the Mac Bridge relay. Your AI agent gets full read/write access to your Obsidian vault, enabling a true second brain workflow.

```
HappyCapy (cloud) ──► Mac Bridge ──► Mac local ──► Obsidian vault
```

## What's Included

- **`vault_bridge.py`** — CLI for all vault operations (read, write, search, sync)
- **`obsidian_mcp_server.py`** — MCP server exposing 9 vault tools to Claude Code natively
- **`SKILL.md`** — Full setup and usage documentation
- **`commands/`** — 9 slash commands: `/daily`, `/capture`, `/inbox`, `/weekly`, `/research`, `/vault-search`, `/note`, `/memory-sync`, `/vault-status`

## Quick Start

1. Copy `vault_bridge.py` and `obsidian_mcp_server.py` to `/home/node/capy-second-brain/`
2. Copy `commands/*.md` to `/home/node/.claude/commands/`
3. Set your `BRIDGE_ID` and `VAULT` path at the top of each script
4. Install [Local REST API plugin](https://github.com/coddingtonbear/obsidian-local-rest-api) in Obsidian
5. Run: `python3 vault_bridge.py list`

Full setup guide: see `SKILL.md` or the [blog article](https://www.happycapy.ai/blog).

## Key Technical Notes

- Auth: `Authorization: Bearer <api-key>` (not `ApiKey`)
- Port: Use HTTP 27123, not HTTPS 27124 (SSL cert issues via bridge relay)
- Writes: Use `files/write` bridge command, not REST API PUT
- MCP register: `claude mcp add --transport stdio obsidian -- python3 obsidian_mcp_server.py`

## License

MIT
