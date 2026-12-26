# Building

Contents: the two answer files, run the script, without Python, finish by hand

## The two answer files

`.agent-os/config.json` stays forever. The update skill reads it.

```json
{
  "version": 1,
  "setup": { "status": "interview", "updated": "YYYY-MM-DD" },
  "os_name": "Agent OS",
  "assistant_name": "Claude",
  "user_name": "Ana",
  "language": "es",
  "behavior_file": "CLAUDE.md",
  "agents_pointer": false,
  "naming": "hyphens",
  "folders": { "knowledge": "conocimiento", "inbox": "bandeja", "archive": "archivo", "voice": "voz", "setup": "configuracion", "journal": "diario" },
  "topics": [ { "folder": "nutricion", "label": "Nutrición", "about": "what goes there, one line" } ],
  "areas": [ { "folder": "pacientes", "label": "Pacientes", "about": "what goes there, one line", "when": "asks about visits, plans or follow-up", "topics": ["nutricion"] } ],
  "private_folders": [],
  "rhythm": { "inbox": "on-request", "update": "on-request" },
  "obsidian": true,
  "length_exempt": []
}
```

- `setup.status` moves through `interview`, `building`, `obsidian`, `import`, `tools`, `done`. Change it as each step starts.
- `language` is `en`, `es` or another two-letter code. Rhythm is `on-request`, `nightly` or `weekly`.
- `agents_pointer` true adds a small `AGENTS.md` for people who also use Codex or similar.
- `naming` is `hyphens` or `free`.

`.agent-os/answers.json` is temporary. Every value is written in the chosen language, in finished sentences, because it goes straight into their files.

```json
{
  "about": ["one fact per line"],
  "goals": [], "projects": [], "tools": [],
  "communication": "one sentence: how technical to be, how long, how direct",
  "locale": "language, country, currency, rules that apply",
  "limits": ["extra things never to do without asking"],
  "when_stuck": "one sentence",
  "voice": ["traits taken from their own writing"],
  "avoid": ["words and habits they dislike"],
  "feedback": ["how they want to be corrected and answered"],
  "beliefs": ["what drives their decisions, only if they said it"],
  "publishes": false
}
```

Leave a list empty when the person did not answer. Never invent.

## Run the script

```
python "<this skill>/scripts/scaffold.py" "<their folder>"
```

Try `python3`, then `python`, then `py -3`. On Windows a `python` that opens the Microsoft Store or prints nothing means it is not installed.

It creates folders, rules, maps, voice files, the start guide and the Obsidian settings. It skips anything that already exists and lists it. If it lists an existing behavior file, move that file into the archive folder with their yes, run the script again, and carry its useful rules over.

## Without Python

Most people do not have it. In this order:

1. **Windows.** Ask once: "To build your folders fast and check them later I use a free helper program, Python, from python.org. May I install it? You will never need to open it." After a yes: `winget install -e --id Python.Python.3.13 --scope user --accept-source-agreements --accept-package-agreements`. The new program is not on the path of this session, so call it by its full address: `%LOCALAPPDATA%\Programs\Python\Python313\python.exe`.
2. **Mac.** Run `xcode-select -p` first. If it fails, do not call `python3`: it opens a large download. Go to 3.
3. **By hand**, when they say no or the install fails. Create each file with your file writing tool from `assets/<language>/`, the same files and places as in `scaffold.py`: the `FILES` list, a folder map for every folder, the three files of each area, the private folder rules in `.claude/settings.json`, and `assets/obsidian/` copied into `.obsidian/`. Fill every `{{PLACEHOLDER}}`. Do not write a program of your own to do it. Record the fingerprint as in the update skill's `references/by-hand.md`. Tell them it takes a few minutes longer.

## Finish by hand

1. Languages other than English and Spanish: the script uses the English texts. Translate every created file, keep file names, links and frontmatter keys, then run the script with `--record`.
2. If `publishes` is true, the writing protocol was copied into the voice folder in English. Adapt its word lists to the person's language and to what they said. Their taste wins over the protocol.
3. Read the root behavior file, memory and voice files as the person would. Every line must be true for them. Remove what is not.
4. If you edited the root behavior file, run the script with `--record`.
