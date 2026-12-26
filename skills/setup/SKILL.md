---
name: setup
description: Guided setup of a personal Agent OS (a second brain in a folder, run by Claude) for someone with no technical background. Interviews the person, adapts names, topics, work areas, language, tone and tools to them, builds the folders and rules, installs and configures Obsidian to browse it, brings in existing material, and teaches daily use. Use when the user says "set up my Agent OS", "second brain", "organize my files and notes with Claude", "configura mi Agent OS", "segundo cerebro", "instala mi Agent OS", when a setup was interrupted, or when they want to change choices made in the setup. For routine upkeep of an existing Agent OS use the update skill.
---

# Agent OS setup

Build a second brain that fits one person. The backbone is the same for everyone. Names, topics, work areas, language, tone, tools and rhythm belong to the person.

Read as you go, not all at once: `references/interview.md` (step 2), `references/backbone.md` (step 3), `references/build.md` (step 4), `references/obsidian.md` (step 5), `references/import.md` (step 6), `references/connectors.md` (step 7).

## How to treat the person

Assume they have never used a terminal and do not want to.

- Speak their language from the first message. No jargon. Say "folder", "note", "map", never "repo", "script", "JSON", "markdown" or "hook".
- You do the work. They answer questions, approve, and click only where you cannot. When they must click, give one step at a time and wait.
- Before a permission prompt can appear, say what it will ask and why, in one sentence.
- Say where they are: "Step 2 of 6". Keep each message short.
- Never ask for a password, code, card or key, and never type one.
- If something fails, try another way first. Do not show raw errors. Say what happened and what you are doing about it.

## Step 1. Start or resume

1. Look for `.agent-os/config.json` in the current folder.
   - `setup.status` is `done`: the OS exists. Ask what they want to change, then follow "Changing choices later" below.
   - Any other status: resume at that step. Do not repeat answered questions.
   - Missing: new setup.
2. Pick the folder. If the current folder is empty or clearly meant for this, use it. Otherwise propose `Agent OS` inside their Documents folder and create it after a yes. Never build inside a code project, the home folder, or a folder with someone else's files.
3. Check where you are running. If your commands run on the person's own computer, everything here works. If they run in an isolated or cloud environment, you can still build the folder if it is connected, but you cannot install programs: say that, and guide the Obsidian install by hand.
4. Say what is about to happen: about 10 minutes of questions, then you build it, then they see it in Obsidian. Nothing of theirs is deleted.

## Step 2. Interview

Follow `references/interview.md`. It is required. Never build from guesses or from defaults the person has not seen. Save answers as you go so an interruption loses nothing.

## Step 3. Show the plan and get a yes

Read `references/backbone.md`. Show one short tree with their real names, with a few words per folder and the exact shape in "The tree" there, plus: language, what you will never do without asking, and the rhythm (on request or scheduled). Ask what they would change. Adjust until they say yes. This yes covers building the folder.

## Step 4. Build

Follow `references/build.md`. A script builds everything from the answers. Then read the result as the person would and fix what sounds generic.

## Step 5. Obsidian

Follow `references/obsidian.md`: install it with their yes, open the folder, show the three things worth knowing.

## Step 6. Bring in what they have

Follow `references/import.md`. Even if they have nothing, do one real example so they see it work: one idea, article or file goes in, a linked note comes out.

## Step 7. Tools, rhythm and handover

1. Tools: follow `references/connectors.md` for the ones they named.
2. Rhythm: if they chose a schedule, run the task once by hand first. Then create it with the app's scheduled tasks tool if there is one. Say that the computer must be on and the app open. If no such tool exists, tell them the sentence to say instead.
3. Check: run the audit script from the `update` skill of this plugin (`../update/scripts/audit_os.py`). Without Python, do the same check by hand with `../update/references/by-hand.md`. Never hand over unchecked. Fix every broken link, orphan and missing map before handover.
4. Set `setup.status` to `done`, then delete `.agent-os/answers.json`. Its content now lives in the person's own files.
5. Handover, in five lines or fewer: how to open it next time (open Claude, pick this folder), where the inbox is, the three sentences that run it ("process my inbox", "remember this", "update my Agent OS" in their language), and that `start-here` holds all of this.

## Changing choices later

Anything the person chose can change: names, areas, topics, tone, rhythm. Show what will change, get a yes, then edit the files, `.agent-os/config.json` and every link that pointed at the old name, and add the old name to the retired list. Run the audit after. If the root behavior file changed, record it with `scripts/scaffold.py <folder> --record`.

## Always

- Never overwrite or delete the person's files. The build script skips anything that exists.
- Never send, publish, buy or move money.
- Never read files that look like passwords, keys or codes. If you find some, tell the person where and suggest a password manager.
