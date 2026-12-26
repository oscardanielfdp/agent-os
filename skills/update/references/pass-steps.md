# The pass, step by step

Contents: 1 check, 2 inbox, 3 work areas, 4 maps and links, 5 content, 6 monthly review, 7 check again, 8 log

Folder names below are the defaults. Use the ones in `.agent-os/config.json`.

## 1. Check

If MAIN RULES reports a change, compare the root behavior file with `.agent-os/approved-<name>`, show the difference in plain words and ask whether they meant it. Yes: record it with `scaffold.py --record` and note it under decisions in `MEMORY.md`. No: put the approved copy back, after moving the changed one to the root archive. Continue only after this is settled.

Read root `MEMORY.md`, `INDEX.md` and the last entries of `knowledge/LOG.md`.

## 2. Inbox

Follow "Process the inbox" in `knowledge/CLAUDE.md`. Something you cannot read or place stays in the inbox and goes in the report.

## 3. Work areas

- Loose files at the top of an area go in a folder named for what they hold.
- Ideas or lessons inside a work file: merge them into the right note and link both ways. The file stays.
- Clearly replaced versions and duplicates go to the area's archive. If unsure, leave it and ask.
- Loose items at the top of the OS: move the obvious ones, ask about the rest.
- A folder the person made at the top that is not in the config: ask whether it is a new space. If yes, give it its three files and add it to the config, the table in the main rules (with their yes) and the map.

## 4. Maps and links

- Every folder has an `INDEX.md` with a link up and one line per item. Keep lines written by hand.
- Fix each broken link by finding where the file went. Remove the link only if the file is truly gone.
- Link each orphan from its folder's map, and from a related note when there is one.

## 5. Content

- Recent notes without the standard opening: add the header (`name`, `description`) and the contents line. Leave the body alone.
- Same text in two notes: keep it in the one that owns the subject and link from the other.
- Old names: point them at the replacement. Whenever this pass renames or retires something, add a line to the retired list.
- Two notes or rules that contradict each other: quote both and ask.
- Facts inside a behavior file, or rules inside a `MEMORY.md`: mention it, do not move it alone.
- Too long: move rarely read detail to its own note and link it.

## 6. Monthly review

Ask, in one message, no more than four short questions:

- Are these still your active projects and goals?
- Is there a space you do not use, or one you miss?
- What did I get wrong this month that I should remember?
- Does your voice file still sound like you?

Update `MEMORY.md`, the voice files and the config with the answers. Log it as `## [YYYY-MM-DD] review | summary`. In a scheduled run, put the questions in the report and do not log it.

## 7. Check again

Run the audit again and fix what is left. Anything you leave on purpose goes in the report.

## 8. Log

Add one entry to `knowledge/LOG.md`: `## [YYYY-MM-DD] update | n filed, n archived, n links repaired`, with one line per notable change. When the log passes 300 lines, move the older half to `knowledge/archive/log-YYYY.md` and list it in that folder's map.
