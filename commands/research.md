# /research — Autonomous Research → Vault

Research a topic and save structured findings as notes in the vault.

## Usage
/research <topic>

## Steps

1. Parse topic from $ARGUMENTS

2. Search existing vault first:
   `python3 /home/node/capy-second-brain/vault_bridge.py search <topic>`
   Report what the vault already knows.

3. Search the web for current information on the topic using the web-search tool.
   Perform 3-5 targeted searches:
   - "<topic> overview"
   - "<topic> first principles"
   - "<topic> latest developments 2025 2026"
   - "<topic> how it works"
   - Any specific aspect the user mentioned

4. Synthesize findings into a structured research note using the template:
```markdown
---
title: <topic>
date: YYYY-MM-DD
type: resource
tags: [research, <relevant-tags>]
status: active
sources: [list of URLs]
---

# <topic>

## TL;DR
[2-3 sentence synthesis]

## First Principles
[What are the fundamental truths about this topic?]

## Key Findings
[Organized by subtopic]

## Open Questions
[What don't we know? What would be worth exploring further?]

## Connections
[What does this connect to in the vault? [[wikilinks]]]

## Sources
[numbered list]
```

5. Write to 30-resources/<topic-kebab-case>.md:
   `python3 /home/node/capy-second-brain/vault_bridge.py write-stdin 30-resources/<filename>.md`

6. If topic relates to an active project, also append a link to the relevant project note.

7. Report: "Saved research on <topic> to 30-resources/<filename>.md"

## Notes
- Always think first principles: what are the fundamental causes, not just surface descriptions
- Wikilink aggressively — connect to existing notes
- Include source URLs always
