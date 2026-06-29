# /capture — Quick Capture to Inbox

Capture a thought, idea, link, or piece of information to the Obsidian vault inbox without any organization overhead.

## Usage
/capture <whatever you want to save>

## Steps

1. Take the text from $ARGUMENTS (everything after /capture)
2. Create a timestamped note in 0-inbox/:
   - Filename: `0-inbox/YYYY-MM-DD-HHMMSS-capture.md`
   - Use today's date and current time

3. Note content format:
```markdown
---
title: Quick Capture YYYY-MM-DD HH:MM
date: YYYY-MM-DD
type: capture
tags: [inbox, capture]
status: pending
---

CAPTURED CONTENT HERE

---
*Captured via /capture on YYYY-MM-DD HH:MM*
```

4. Write to vault via: `python3 /home/node/capy-second-brain/vault_bridge.py write-stdin 0-inbox/<filename>.md`

5. Confirm: "Captured to 0-inbox/<filename>.md — run /inbox to process"

## Notes
- If no arguments provided, ask "What do you want to capture?"
- If a URL is provided, note it as a link to process
- Never ask for organization — that's /inbox's job
