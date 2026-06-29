# /weekly — Weekly Review & Synthesis

Generate a weekly review by synthesizing the past 7 daily notes and active projects.

## Steps

1. Read the last 7 daily notes from 50-daily/:
   `python3 /home/node/capy-second-brain/vault_bridge.py list 50-daily`
   Then read each one: `python3 /home/node/capy-second-brain/vault_bridge.py read 50-daily/YYYY-MM-DD.md`

2. Read active project notes from 10-projects/:
   `python3 /home/node/capy-second-brain/vault_bridge.py list 10-projects`
   Read any that have recent activity.

3. Synthesize a weekly review note with:

```markdown
---
title: Weekly Review YYYY-Wnn
date: YYYY-MM-DD
type: daily
tags: [weekly-review]
status: active
---

# Weekly Review: [date range]

## What Happened
[2-3 sentence summary of the week]

## Wins
- 

## Didn't Finish
- 

## Key Decisions Made
- 

## Patterns & Insights
[What patterns do I see across this week? First-principles observations]

## Next Week Focus
1. 
2. 
3. 

## Open Questions
- 
```

4. Write to vault: `python3 /home/node/capy-second-brain/vault_bridge.py write-stdin 50-daily/YYYY-W##-review.md`

5. Append a link to this week's review in the relevant area notes.

## Notes
- Be honest about what wasn't done — it belongs in "Didn't Finish"
- Patterns & Insights is the most valuable section — think Aristotle: causes, not just events
