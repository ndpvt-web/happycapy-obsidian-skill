# HappyCapy Obsidian Second Brain Skill

Connect your HappyCapy AI agent to an Obsidian vault on your Mac. Enables read/write/search operations on your vault directly from Claude Code sessions using the Mac Bridge relay and Obsidian Local REST API.

## Trigger

Use this skill when:
- User wants to set up Obsidian as a second brain with HappyCapy
- User says "connect Obsidian", "set up second brain", "vault setup"
- User wants to save notes to Obsidian from Claude
- User wants to search or read Obsidian notes from Claude
- User says `/obsidian-setup` or `/second-brain`

## Prerequisites (What to verify first)

Before running setup, check:
1. Mac Bridge is connected: `curl -s -H "Authorization: Bearer $CAPY_SECRET" "$CAPY_BASE_URL/api/bridge/machines?userId=$CAPY_USER_ID"`
2. Obsidian is installed on the Mac (check `/Applications/Obsidian.app`)
3. Get the BRIDGE_ID from the machines response
4. Get the vault path from the user (default: `~/Documents/HappyCapy-Vault`)

## Setup Steps (Run in order)

### Phase 1 — Create Vault Structure

```bash
# Replace BRIDGE_ID and VAULT_PATH with actual values
BRIDGE_ID="br_your_bridge_id"
VAULT="/Users/username/Documents/HappyCapy-Vault"

# Create PARA folders
python3 -c "
import requests, os, json
SECRET = os.environ['CAPY_SECRET']
USER_ID = os.environ['CAPY_USER_ID']

folders = ['0-inbox','10-projects','20-areas','30-resources','40-archive','50-daily','claude-memory','Templates']
for folder in folders:
    r = requests.post('https://happycapy.ai/api/bridge/command',
        headers={'Authorization': f'Bearer {SECRET}'},
        json={'userId': USER_ID, 'bridgeId': '$BRIDGE_ID',
              'command': 'terminal/exec',
              'payload': {'command': f\"mkdir -p '$VAULT/{folder}' && echo ok\", 'timeout': 10}},
        timeout=15)
    print(folder, r.json().get('data',{}).get('stdout','').strip())
"
```

### Phase 2 — Install Obsidian Local REST API Plugin

Option A (plugin already installed — check first):
```bash
python3 -c "
import requests, os
r = requests.post('https://happycapy.ai/api/bridge/command',
    headers={'Authorization': f'Bearer {os.environ[\"CAPY_SECRET\"]}'},
    json={'userId': os.environ['CAPY_USER_ID'], 'bridgeId': '$BRIDGE_ID',
          'command': 'terminal/exec',
          'payload': {'command': 'ls $VAULT/.obsidian/plugins/ 2>/dev/null || echo MISSING', 'timeout': 10}},
    timeout=15)
print(r.json().get('data',{}).get('stdout',''))
"
```

Option B (manual install via Obsidian UI):
1. Open Obsidian on Mac
2. Settings > Community plugins > Browse
3. Search "Local REST API" (by coddingtonbear) 
4. Install + Enable
5. Settings > Local REST API: Enable non-encrypted (HTTP) server on port 27123
6. Copy the API key shown

### Phase 3 — Launch Obsidian

```bash
python3 -c "
import requests, os
r = requests.post('https://happycapy.ai/api/bridge/command',
    headers={'Authorization': f'Bearer {os.environ[\"CAPY_SECRET\"]}'},
    json={'userId': os.environ['CAPY_USER_ID'], 'bridgeId': '$BRIDGE_ID',
          'command': 'terminal/exec',
          'payload': {'command': 'open -a Obsidian \"$VAULT\" && echo LAUNCHED', 'timeout': 10}},
    timeout=15)
print(r.json().get('data',{}).get('stdout',''))
"
import time; time.sleep(10)  # Wait for Obsidian to start
```

### Phase 4 — Test REST API

```bash
python3 -c "
import requests, os
API_KEY = 'YOUR_API_KEY_FROM_OBSIDIAN_SETTINGS'
r = requests.post('https://happycapy.ai/api/bridge/command',
    headers={'Authorization': f'Bearer {os.environ[\"CAPY_SECRET\"]}'},
    json={'userId': os.environ['CAPY_USER_ID'], 'bridgeId': '$BRIDGE_ID',
          'command': 'terminal/exec',
          'payload': {'command': f'curl -s -H \"Authorization: Bearer {API_KEY}\" http://localhost:27123/', 'timeout': 10}},
    timeout=15)
print(r.json().get('data',{}).get('stdout',''))
# Should return JSON with 'status: OK'
"
```

### Phase 5 — Install vault_bridge.py

Write the script to `/home/node/capy-second-brain/vault_bridge.py`.
Full source: https://github.com/ndpvt-web/happycapy-obsidian-skill/blob/main/vault_bridge.py

Key constants to set at the top:
- `BRIDGE_ID` — your Mac Bridge ID
- `VAULT` — your vault path on Mac
- `API_KEY` — your Obsidian Local REST API key

### Phase 6 — Install MCP Server

Write `/home/node/capy-second-brain/obsidian_mcp_server.py`.
Full source: https://github.com/ndpvt-web/happycapy-obsidian-skill/blob/main/obsidian_mcp_server.py

Register with Claude Code:
```bash
claude mcp add --transport stdio obsidian -- python3 /home/node/capy-second-brain/obsidian_mcp_server.py
```

### Phase 7 — Install Slash Commands

Copy all 9 command files to `/home/node/.claude/commands/`:
- daily.md, capture.md, inbox.md, weekly.md, research.md
- vault-search.md, note.md, memory-sync.md, vault-status.md

Full sources: https://github.com/ndpvt-web/happycapy-obsidian-skill/tree/main/commands/

### Phase 8 — Write CLAUDE.md to Vault

```bash
python3 /home/node/capy-second-brain/vault_bridge.py write-stdin CLAUDE.md << 'EOF'
[paste CLAUDE.md content — see full template at repo]
EOF
```

### Phase 9 — Sync Memory

```bash
python3 /home/node/capy-second-brain/vault_bridge.py sync-memory
```

### Phase 10 — Test Everything

```bash
python3 /home/node/capy-second-brain/vault_bridge.py list
python3 /home/node/capy-second-brain/vault_bridge.py daily
python3 /home/node/capy-second-brain/vault_bridge.py inbox
```

## Known Issues and Fixes

### Auth format: Bearer not ApiKey
**Wrong:** `Authorization: ApiKey <key>`
**Correct:** `Authorization: Bearer <key>`
The plugin uses Bearer format despite some docs saying ApiKey.

### Use HTTP port 27123, not HTTPS 27124
The self-signed SSL cert on port 27124 causes issues with curl via bridge relay.
Set `OBS_BASE = "http://localhost:27123"` in both scripts.

### vault_write uses files/write not REST PUT
The Obsidian REST API `PUT /vault/<path>` endpoint is unreliable via bridge relay.
Use bridge `files/write` command directly to vault filesystem instead.

### Mac must be awake and Bridge running
All vault operations require the Mac to be online and Bridge agent running.
Configure Mac to prevent sleep while on power (System Settings > Battery).

## Vault Architecture

```
HappyCapy-Vault/
├── CLAUDE.md              # Operating manual (auto-loaded by Claude Code)
├── 0-inbox/               # Raw captures — sort later
├── 10-projects/           # Active work with deadlines
├── 20-areas/              # Ongoing responsibilities
├── 30-resources/          # Reference notes and research
├── 40-archive/            # Closed items — never deleted
├── 50-daily/              # Daily notes (YYYY-MM-DD.md)
├── claude-memory/         # Synced from ~/.claude/memory/
└── Templates/             # Note templates
```

## Slash Commands Reference

| Command | What it does |
|---------|-------------|
| `/daily` | Load/create today's daily note + morning briefing |
| `/capture <text>` | Quick capture to 0-inbox |
| `/inbox` | Sort 0-inbox into PARA with AI suggestions |
| `/weekly` | Synthesize weekly review from 7 daily notes |
| `/research <topic>` | Web research → save to 30-resources |
| `/vault-search <query>` | Search across vault |
| `/note <title>` | Create structured note |
| `/memory-sync` | Sync ~/.claude/memory/ ↔ vault/claude-memory/ |
| `/vault-status` | Health check: counts, inbox, sync status |

## MCP Tools Reference (obsidian_mcp_server.py)

| Tool | Method | Description |
|------|--------|-------------|
| `vault_list` | REST GET /vault/ | List files in directory |
| `vault_read` | REST GET /vault/<path> | Read note content |
| `vault_write` | files/write bridge | Write/create note |
| `vault_append` | read + write | Append to existing note |
| `vault_search` | REST POST /search/simple/ | Full-text search |
| `vault_daily` | REST + write | Read or create daily note |
| `vault_open` | REST POST /open/<path> | Open note in Obsidian UI |
| `vault_active` | REST GET /active/ | Get currently open note |
| `vault_commands` | REST GET/POST /commands/ | List or execute Obsidian commands |

## Environment Variables Required

```
CAPY_SECRET     — HappyCapy API secret (set automatically in sandbox)
CAPY_USER_ID    — HappyCapy user ID (set automatically in sandbox)
```

Optional:
```
OBSIDIAN_API_KEY — override Obsidian API key (default is hardcoded in script)
```

## File Locations

```
/home/node/capy-second-brain/vault_bridge.py          # Bridge CLI
/home/node/capy-second-brain/obsidian_mcp_server.py   # MCP server
/home/node/.claude/commands/daily.md                  # /daily command
/home/node/.claude/commands/capture.md                # /capture command
/home/node/.claude/commands/inbox.md                  # /inbox command
/home/node/.claude/commands/weekly.md                 # /weekly command
/home/node/.claude/commands/research.md               # /research command
/home/node/.claude/commands/vault-search.md           # /vault-search command
/home/node/.claude/commands/note.md                   # /note command
/home/node/.claude/commands/memory-sync.md            # /memory-sync command
/home/node/.claude/commands/vault-status.md           # /vault-status command
```

## GitHub Repository

Full source code, templates, and documentation:
https://github.com/ndpvt-web/happycapy-obsidian-skill
