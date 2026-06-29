# /inbox — Process 0-inbox into PARA Structure

Review items in 0-inbox and help sort them into the right PARA folders.

## Steps

1. List all items in inbox:
   `python3 /home/node/capy-second-brain/vault_bridge.py inbox`

2. For each inbox item, read its content:
   `python3 /home/node/capy-second-brain/vault_bridge.py read 0-inbox/<filename>.md`

3. For each item, analyze and propose:
   - **Type**: project note / area note / resource / archive
   - **Destination**: which PARA folder (10-projects, 20-areas, 30-resources, 40-archive)
   - **Project/Area**: which specific project or area it belongs to
   - **Action**: create note / add to existing note / link from area index

4. Present all proposals at once in a table:
   | File | Proposed Destination | Reason |
   |------|---------------------|--------|
   | ...  | ...                 | ...    |

5. Ask: "Approve all / review individually / skip?"

6. For approved items:
   - Move file to destination (read → write to new path → then note the old path should be removed)
   - Add YAML frontmatter if missing
   - Add [[wikilinks]] to related notes
   - Update area index file if relevant

7. Report: "Processed N items. Inbox is now empty/has N remaining."

## Rules
- NEVER delete the original — the "move" is: write to new location, then the old can be archived (move to 40-archive)
- If unsure about destination, put in 30-resources
- If item is time-sensitive/actionable, put in 10-projects
