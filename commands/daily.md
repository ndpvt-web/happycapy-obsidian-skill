# /daily — Morning Briefing & Daily Note

Create or load today's daily note in the Obsidian vault, then give a morning briefing.

## Steps

1. Run: `python3 /home/node/capy-second-brain/vault_bridge.py daily`
   - This creates 50-daily/YYYY-MM-DD.md if it doesn't exist, or loads it if it does.

2. Check inbox count: `python3 /home/node/capy-second-brain/vault_bridge.py inbox`

3. Read today's daily note content and present it clearly.

4. If inbox has items, mention: "You have N items in 0-inbox — run /inbox to process them."

5. Optionally read yesterday's daily note (50-daily/YYYY-MM-DD.md for yesterday) and surface any open tasks that weren't completed.

6. Ask: "What's your main focus for today?"

## Output Format
- Show today's date prominently
- List any open tasks carried from yesterday
- Show inbox count
- Prompt for today's top priority
