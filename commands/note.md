# /note — Create a New Note in the Vault

Create a structured note in the appropriate vault folder.

## Usage
/note <title> [in <folder>]

## Steps

1. Parse title and optional destination from $ARGUMENTS
   - Default destination: 30-resources/ (for reference notes)
   - If title suggests project work: 10-projects/
   - If title suggests daily activity: 50-daily/

2. Generate a filename: kebab-case-title.md (no date prefix for non-daily notes)

3. Create the note with YAML frontmatter:
```markdown
---
title: <title>
date: YYYY-MM-DD
type: note
tags: []
project: ""
status: active
links: []
---

# <title>

## Summary

## Content

## Related
```

4. Write to vault: `python3 /home/node/capy-second-brain/vault_bridge.py write-stdin <path>`

5. If the user provided content (e.g., "note this article about X"), fill in the content section.

6. Report: "Created <filename> in <folder>"
