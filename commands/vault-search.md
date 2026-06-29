# /vault-search — Search the Obsidian Vault

Search across all notes in the Obsidian vault for a query.

## Usage
/vault-search <query>

## Steps

1. Run grep search:
   `python3 /home/node/capy-second-brain/vault_bridge.py search <query from $ARGUMENTS>`

2. For each matching file (up to 5), read the note:
   `python3 /home/node/capy-second-brain/vault_bridge.py read <path>`

3. Synthesize: What does the vault know about this query? Show:
   - Key quotes from matching notes
   - Links between the notes
   - Gaps (what's NOT in the vault about this topic)

4. Offer: "Want me to /research this topic further and add new notes?"

## Notes
- Search is keyword-based (grep). For concept search, describe the concept in multiple ways.
- Atlas-Knowledge/ contains auto-generated code docs — mention these separately if they match.
