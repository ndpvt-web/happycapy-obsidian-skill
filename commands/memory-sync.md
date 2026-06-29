# /memory-sync — Sync Claude Memory ↔ Obsidian Vault

Sync the HappyCapy sandbox memory files to the Obsidian vault's claude-memory/ folder.

## Steps

1. Run the sync:
   `python3 /home/node/capy-second-brain/vault_bridge.py sync-memory`

2. Also sync vault claude-memory/ back to sandbox:
   - Read key files from vault/claude-memory/ that might have been edited in Obsidian on mobile
   - For any file newer in vault than in sandbox, update the sandbox copy

3. Report: "Synced N files. Memory bridge up to date."

## When to run
- At the start of any important session
- After a session with significant new learnings
- Before switching devices (going from Mac to phone with Obsidian mobile)

## What gets synced
- ~/.claude/memory/MEMORY.md → vault/claude-memory/MEMORY-MIRROR.md
- ~/.claude/memory/*.md → vault/claude-memory/*.md
- Any user-edited notes in vault/claude-memory/ → ~/.claude/memory/ (reverse sync)
