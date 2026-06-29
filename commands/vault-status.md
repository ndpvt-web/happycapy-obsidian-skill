# /vault-status — Second Brain Health Check

Get a health overview of the Obsidian vault.

## Steps

1. Count files in each PARA folder:
   `python3 /home/node/capy-second-brain/vault_bridge.py list`
   Count lines by folder prefix.

2. Check inbox:
   `python3 /home/node/capy-second-brain/vault_bridge.py inbox`

3. Check today's daily note exists:
   `python3 /home/node/capy-second-brain/vault_bridge.py daily`

4. Check memory sync status — compare ~/.claude/memory/MEMORY.md modification time vs vault/claude-memory/MEMORY-MIRROR.md

5. Report a status card:
```
VAULT STATUS — YYYY-MM-DD
━━━━━━━━━━━━━━━━━━━━━━━━
0-inbox         N items (pending)
10-projects     N notes
20-areas        N notes
30-resources    N notes
40-archive      N notes
50-daily        N notes (last: YYYY-MM-DD)
Atlas-Knowledge N notes (code docs, read-only)
claude-memory   N files (last synced: ?)

Daily note: EXISTS / MISSING
Memory sync: UP TO DATE / STALE

Recommendations:
- Process N inbox items (/inbox)
- Run /memory-sync if stale
```
