#!/usr/bin/env python3
"""Build an Agent OS from .agent-os/config.json and .agent-os/answers.json.

Usage: python scaffold.py <folder>            build. Never overwrites: existing files are skipped and listed.
       python scaffold.py <folder> --record   only save the fingerprint of the root behavior file.
"""
import datetime, hashlib, json, os, re, shutil, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit(__doc__)
ROOT = os.path.abspath(args[0])
STATE = os.path.join(ROOT, ".agent-os")
CONFIG = os.path.join(STATE, "config.json")


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def record(behavior):
    """Fingerprint plus a copy, so a later change can be shown and undone."""
    src = os.path.join(ROOT, behavior)
    with open(src, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    shutil.copyfile(src, os.path.join(STATE, "approved-" + behavior))
    with open(os.path.join(STATE, "integrity.json"), "w", encoding="utf-8") as f:
        json.dump({"file": behavior, "sha256": digest, "recorded": str(datetime.date.today())}, f, indent=2)
    print("fingerprint recorded")


cfg = load(CONFIG)
if cfg is None:
    sys.exit("No .agent-os/config.json in " + ROOT + ". Save the interview answers first.")
BEHAVIOR = cfg.get("behavior_file") or "CLAUDE.md"
if "--record" in sys.argv:
    record(BEHAVIOR)
    sys.exit()

ans = load(os.path.join(STATE, "answers.json"), {})
lang = cfg.get("language", "en")[:2]
tpl_lang = lang if os.path.isdir(os.path.join(ASSETS, lang)) else "en"
S = load(os.path.join(ASSETS, tpl_lang, "strings.json"))
for key in ("user_name", "topics", "areas"):
    if not cfg.get(key):
        sys.exit(f"config.json needs '{key}'. Ask the person, then run again.")

free = cfg.get("naming") == "free"
F = {**S["folders_free" if free else "folders"], **{k: v for k, v in cfg.get("folders", {}).items() if v}}
N = S["files_free" if free else "files"]
topics, areas, private = cfg["topics"], cfg["areas"], cfg.get("private_folders", [])

# Every name becomes a folder. Refuse anything that would escape the root, collide or break on Windows.
names = [F["knowledge"], F["voice"], F["setup"]] + [a["folder"] for a in areas]
inner = [F["inbox"], F["archive"], F["journal"]] + [t["folder"] for t in topics]
for group in (names, inner):
    low = [n.lower() for n in group]
    if len(set(low)) != len(low):
        sys.exit("Two folders share a name: " + ", ".join(group))
    for n in group:
        if re.search(r'[<>:"/\\|?*\[\]()#^]', n) or n != n.strip(" .") or not n:
            sys.exit(f"'{n}' cannot be a folder name. Choose another.")

today = str(datetime.date.today())
rhythm = {"inbox": "on-request", "update": "on-request", **cfg.get("rhythm", {})}
bullets = lambda xs: "\n".join("- " + x for x in xs) if xs else "- " + S["none"]
sentence = lambda s: s if not s or s.rstrip()[-1] in ".!?" else s.rstrip() + "."
about = lambda d: sentence(d.get("about", ""))

base = {
    "os": cfg.get("os_name") or "Agent OS", "user": cfg["user_name"], "assistant": cfg.get("assistant_name") or "Claude",
    "behavior": BEHAVIOR, "date": today, "contents": S["contents"], "root_name": os.path.basename(ROOT),
    **F, **{"f_" + k: v for k, v in N.items()},
    "area_names": ", ".join(f"`{a['folder']}/`" for a in areas),
    "topic_names": ", ".join(f"`{t['folder']}/`" for t in topics),
    "area_links": "\n".join(f"- [{a['label']}]({a['folder']}/INDEX.md): {about(a)}" for a in areas),
    "area_links_up": "\n".join(f"- [{a['label']}](../{a['folder']}/INDEX.md): {about(a)}" for a in areas),
    "topic_links": "\n".join(f"- [{t['label']}]({t['folder']}/INDEX.md): {about(t)}" for t in topics),
    "routing": "\n".join(f"| `{a['folder']}/` | {a.get('when') or a.get('about', '')} |" for a in areas),
    "naming_rule": S["naming_free" if free else "naming_hyphens"],
    "inbox_rhythm": S["inbox_" + rhythm["inbox"]], "update_rhythm": S["update_" + rhythm["update"]],
    "private_note": S["private_note"].format(list=", ".join(f"`{p}/`" for p in private)) if private else "",
    "limits": "\n".join("- " + x for x in ans.get("limits", [])),
    "protocol_line": S["protocol_line"].format(file=N["protocol"]) if ans.get("publishes") else "",
    "voice_traits": bullets(ans.get("voice")),
}
for k in ("about", "goals", "projects", "tools", "avoid", "feedback", "beliefs"):
    base[k] = bullets(ans.get(k))
for k in ("communication", "when_stuck", "locale"):
    base[k] = sentence(ans.get(k) or S[k])

made, skipped = [], []


def fill(text, extra=None):
    values = {**base, **(extra or {})}
    for _ in range(2):  # strings may hold placeholders of their own
        text = re.sub(r"\{\{(\w+)\}\}", lambda m: str(values[m.group(1)]), text)
    return text


def tidy_links(text):
    """Spaces in link targets need %20 to work in every reader."""
    return re.sub(r"\]\(([^)\n]+)\)", lambda m: "](" + (m.group(1) if "://" in m.group(1) else m.group(1).replace(" ", "%20")) + ")", text)


def write(rel, text):
    path = os.path.join(ROOT, *rel.split("/"))
    if os.path.exists(path):
        skipped.append(rel)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    made.append(rel)


def template(name, rel, extra=None):
    source = os.path.join(ASSETS, tpl_lang, name)
    if not os.path.exists(source):
        source = os.path.join(ASSETS, "en", name)
    with open(source, encoding="utf-8") as f:
        text = tidy_links(fill(f.read(), extra))
    write(rel, re.sub(r"\n{3,}", "\n\n", text).rstrip() + "\n")


def folder_index(rel, title, desc, up_label, links=()):
    body = "\n".join(links) or S["empty"]
    write(rel + "/INDEX.md", tidy_links(fill(f"# {title}\n\n{desc}\n\n{S['up']}: [{up_label}](../INDEX.md)\n\n## {S['notes']}\n\n{body}\n")))


# FILES: everything a new Agent OS holds
FILES = [
    ("root-behavior.md", BEHAVIOR), ("root-memory.md", "MEMORY.md"), ("root-index.md", "INDEX.md"),
    ("knowledge-behavior.md", f"{F['knowledge']}/{BEHAVIOR}"), ("knowledge-index.md", f"{F['knowledge']}/INDEX.md"),
    ("knowledge-log.md", f"{F['knowledge']}/LOG.md"),
    ("about-me.md", f"{F['voice']}/{N['about']}.md"), ("working-with-me.md", f"{F['voice']}/{N['working']}.md"),
    ("voice.md", f"{F['voice']}/{N['voice']}.md"),
    ("start-here.md", f"{F['setup']}/{N['start']}.md"), ("retired.md", f"{F['setup']}/{N['retired']}.md"),
]
if ans.get("publishes"):
    FILES.append(("writing-protocol.md", f"{F['voice']}/{N['protocol']}.md"))
for name, rel in FILES:
    template(name, rel)

link = lambda key: f"- [{N[key]}]({N[key]}.md)"
K = F["knowledge"]
folder_index(f"{K}/{F['inbox']}", F["inbox"], S["desc_inbox"], K)
folder_index(f"{K}/{F['archive']}", F["archive"], S["desc_archive"], K)
folder_index(f"{K}/{F['journal']}", F["journal"], S["desc_journal"], K)
for t in topics:
    folder_index(f"{K}/{t['folder']}", t["label"], about(t), K)
folder_index(F["voice"], F["voice"], S["desc_voice"], base["os"],
             [link(k) for k in ("about", "working", "voice")] + ([link("protocol")] if ans.get("publishes") else []))
folder_index(F["setup"], F["setup"], S["desc_setup"], base["os"], [link("start"), link("retired")])

labels = {t["folder"]: t["label"] for t in topics}
for a in areas:
    linked = [t for t in a.get("topics", []) if t in labels]
    extra = {"label": a["label"], "about_area": about(a),
             "area_topics": "\n".join(f"- [{labels[t]}](../{K}/{t}/INDEX.md)" for t in linked) or f"- [{K}](../{K}/INDEX.md)"}
    template("area-behavior.md", f"{a['folder']}/{BEHAVIOR}", extra)
    template("area-memory.md", f"{a['folder']}/MEMORY.md", extra)
    template("area-index.md", f"{a['folder']}/INDEX.md", extra)
    folder_index(f"{a['folder']}/{F['archive']}", F["archive"], S["desc_archive"], a["label"])

if cfg.get("agents_pointer") and BEHAVIOR != "AGENTS.md":
    write("AGENTS.md", f"# {base['os']}\n\nRead [{BEHAVIOR}]({BEHAVIOR}) first, then [MEMORY.md](MEMORY.md) and [INDEX.md](INDEX.md). Its rules apply to you too.\n")

# Real lock on private files, not only a written rule
deny = ["Read(./.env)", "Read(./**/.env)"] + [f"Read(./{p}/**)" for p in private]
write(".claude/settings.json", json.dumps({"permissions": {"deny": deny}}, indent=2, ensure_ascii=False) + "\n")

if cfg.get("obsidian", True):
    start = f"{F['setup']}/{N['start']}.md"
    for name in sorted(os.listdir(os.path.join(ASSETS, "obsidian"))):
        with open(os.path.join(ASSETS, "obsidian", name), encoding="utf-8") as f:
            write(".obsidian/" + name, f.read().replace("{{START}}", start))

cfg["folders"] = F
cfg["files"] = {k: f"{F['setup' if k in ('start', 'retired') else 'voice']}/{v}.md" for k, v in N.items()}
cfg["contents_label"] = S["contents"]
with open(CONFIG, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)
if BEHAVIOR in made:
    record(BEHAVIOR)

print(f"created {len(made)} files in {ROOT}")
if skipped:
    print("already there, left untouched:\n  " + "\n  ".join(skipped))
if tpl_lang != lang:
    print(f"no '{lang}' texts in this plugin: files were written in English, translate them, then run --record")
