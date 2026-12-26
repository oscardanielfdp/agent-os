#!/usr/bin/env python3
"""Read-only check of an Agent OS. Changes nothing.

Usage: python audit_os.py <folder> [--days N]     N: files edited in the last N days count as recent (default 7)
"""
import hashlib, json, os, re, sys, time
from collections import defaultdict
from urllib.parse import unquote

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
argv = sys.argv[1:]
days = 7
if "--days" in argv:
    i = argv.index("--days")
    days = int(argv[i + 1])
    del argv[i:i + 2]
ROOT = os.path.abspath(argv[0] if argv else ".")
STATE = os.path.join(ROOT, ".agent-os")


def load(name):
    p = os.path.join(STATE, name)
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)


def read(p):
    with open(p, encoding="utf-8", errors="ignore") as f:
        return f.read()


cfg = load("config.json")
if not cfg:
    sys.exit("No .agent-os/config.json here. Is this the right folder? If the system was never built, use the setup skill.")
BEHAVIOR = cfg.get("behavior_file", "CLAUDE.md")
D = {k: k for k in ("knowledge", "inbox", "archive", "voice", "setup", "journal")}
D.update(cfg.get("folders", {}))
AREAS = [a["folder"] for a in cfg.get("areas", [])]
PRIVATE = {p.strip("/\\").replace("\\", "/") for p in cfg.get("private_folders", [])}
LABEL = cfg.get("contents_label", "Contents:")
EXEMPT = tuple(cfg.get("length_exempt", []))
GOV = {BEHAVIOR, "CLAUDE.md", "AGENTS.md", "MEMORY.md", "INDEX.md", "LOG.md"}
problems = 0


def section(title, items, note=""):
    global problems
    problems += len(items)
    print(f"\n== {title}: {len(items) or 'OK'} ==")
    for it in items[:60]:
        print("  - " + it)
    if len(items) > 60:
        print(f"  ... and {len(items) - 60} more")
    if items and note:
        print("  " + note)


# 1. Main rules changed without approval?
integ = load("integrity.json")
main = os.path.join(ROOT, BEHAVIOR)
if not os.path.exists(main):
    section("MAIN RULES", [BEHAVIOR + " is missing"], "Offer to restore it from .agent-os/approved-" + BEHAVIOR)
elif not integ:
    section("MAIN RULES", ["no fingerprint recorded"], "Show the person the rules, then record them with scaffold.py --record")
else:
    with open(main, "rb") as f:
        same = hashlib.sha256(f.read()).hexdigest() == integ.get("sha256")
    section("MAIN RULES", [] if same else [f"{BEHAVIOR} changed since {integ.get('recorded')}"],
            f"STOP. Compare with .agent-os/approved-{BEHAVIOR}, show the difference in plain words, ask if it was intended.")

# 2. Walk. Hidden and private folders are never opened.
rel = lambda p: os.path.relpath(p, ROOT).replace(os.sep, "/")
folders, files = [], []
for dp, dn, fn in os.walk(ROOT):
    dn[:] = sorted(d for d in dn if not d.startswith(".") and d not in ("node_modules", "__pycache__")
                   and rel(os.path.join(dp, d)) not in PRIVATE)
    if ".git" in os.listdir(dp) and dp != ROOT:  # a self-contained project keeps its own order
        dn[:] = []
        continue
    folders.append(dp)
    files += [os.path.join(dp, f) for f in fn if not f.startswith(".") and f not in ("desktop.ini", "Thumbs.db")]
notes = [p for p in files if p.lower().endswith(".md")]
in_archive = lambda p: D["archive"] in rel(p).split("/")[:-1]
INBOX = f"{D['knowledge']}/{D['inbox']}/"
text = {p: read(p) for p in notes}

# 3. Links, orphans, maps
targets, broken = set(), []
for p in notes:
    body = re.sub(r"```.*?```|`[^`\n]*`", "", text[p], flags=re.S)
    for m in re.finditer(r"\[[^\]]*\]\((<[^>]+>|(?:[^()\s]|\([^()]*\))+)", body):
        t = unquote(m.group(1).strip("<>").split("#")[0])
        if not t or re.match(r"[a-z][a-z0-9+.-]*:", t, re.I):
            continue
        full = os.path.normpath(os.path.join(os.path.dirname(p), t))
        if os.path.exists(full):
            targets.add(os.path.normcase(full))
            if os.path.isdir(full):
                targets.add(os.path.normcase(os.path.join(full, "INDEX.md")))
        elif not in_archive(p):
            broken.append(f"{rel(p)} -> {t}")
section("BROKEN LINKS", broken)
section("FILES NOTHING LINKS TO", [rel(p) for p in files if os.path.basename(p) not in GOV and not in_archive(p)
        and not rel(p).startswith(INBOX) and os.path.normcase(os.path.normpath(p)) not in targets])
section("FOLDERS WITHOUT A MAP", [rel(d) for d in folders if not os.path.exists(os.path.join(d, "INDEX.md"))])
section("MAPS NOTHING LINKS TO", [rel(p) for p in notes if os.path.basename(p) == "INDEX.md" and os.path.dirname(p) != ROOT
        and os.path.normcase(os.path.normpath(p)) not in targets])
waiting = [rel(p) for p in files if rel(p).startswith(INBOX) and os.path.basename(p) != "INDEX.md"]
section("WAITING IN THE INBOX", waiting)

# 4. Shape
known = {D["knowledge"], D["voice"], D["setup"], D["archive"], *AREAS, *PRIVATE} | GOV
section("LOOSE AT THE TOP", [e for e in sorted(os.listdir(ROOT)) if not e.startswith(".") and e not in known and e not in ("desktop.ini", "Thumbs.db")])
section("MISSING SPACES", [a for a in [D["knowledge"], D["voice"], D["setup"], *AREAS] if not os.path.isdir(os.path.join(ROOT, a))])
section("LOOSE AT THE TOP OF A WORK AREA", [rel(p) for p in files if rel(p).count("/") == 1 and rel(p).split("/")[0] in AREAS and os.path.basename(p) not in GOV])
section("EXTRA ARCHIVE FOLDERS", [rel(d) for d in folders if os.path.basename(d) == D["archive"] and rel(d).count("/") > 1
        and D["archive"] not in rel(d).split("/")[:-1]], "One archive per main folder.")

# 5. Note format and length
cutoff, off, backlog, long_ = time.time() - days * 86400, [], 0, []
for p in notes:
    if in_archive(p) or rel(p).startswith(INBOX):
        continue
    n = text[p].count("\n")
    if n > (200 if os.path.basename(p) in (BEHAVIOR, "MEMORY.md") else 300) and os.path.basename(p) != "LOG.md" and not rel(p).startswith(EXEMPT or ("\0",)):
        long_.append(f"{rel(p)} ({n} lines)")
    if os.path.basename(p) in GOV:
        continue
    head = re.match(r"---\s*\n(.*?)\n---", text[p], re.S)
    miss = []
    if not head or not re.search(r"^name:\s*\S", head.group(1), re.M) or not re.search(r"^description:\s*\S", head.group(1), re.M):
        miss.append("header")
    if not re.search(r"^\**" + re.escape(LABEL), text[p][:3000], re.M):
        miss.append(f"'{LABEL}' line")
    if miss and os.path.getmtime(p) >= cutoff:
        off.append(f"{rel(p)}: missing {', '.join(miss)}")
    elif miss:
        backlog += 1
section("RECENT NOTES WITHOUT THE STANDARD OPENING", off)
if backlog:
    print(f"  older notes without it: {backlog}. Fix each when next edited.")
section("TOO LONG", long_)

# 6. Repeated text
where = defaultdict(set)
for p in notes:
    if in_archive(p) or rel(p).startswith(INBOX) or os.path.basename(p) in GOV:
        continue
    for s in re.split(r"(?<=[.!?])\s+", re.sub(r"[`*_>#]", "", text[p])):
        s = " ".join(s.split()).lower()
        if len(s) >= 80:
            where[s].add(rel(p))
pairs = defaultdict(int)
for group in where.values():
    g = sorted(group)
    for i, a in enumerate(g):
        for b in g[i + 1:]:
            pairs[a, b] += 1
section("SAME TEXT IN TWO NOTES", [f"{a} and {b} ({n} sentences)" for (a, b), n in sorted(pairs.items()) if n >= 3], "Keep it in one, link from the other.")

# 7. Retired names still in use
retired_file = cfg.get("files", {}).get("retired", f"{D['setup']}/retired.md")
rp = os.path.join(ROOT, *retired_file.split("/"))
old = re.findall(r"^\s*-\s*`([^`]+)`", read(rp), re.M) if os.path.exists(rp) else []
hits = []
for p in notes:
    if in_archive(p) or rel(p) == retired_file or os.path.basename(p) == "LOG.md" or rel(p).startswith((INBOX, f"{D['knowledge']}/{D['journal']}/")):
        continue
    for i, line in enumerate(text[p].split("\n"), 1):
        if re.match(r"\s*-\s*\d{4}-\d\d-\d\d", line):  # dated decisions are history
            continue
        hits += [f"{rel(p)}:{i} mentions '{o}'" for o in old if o.lower() in line.lower()]
section("OLD NAMES STILL IN USE", hits)

# 8. Damaged files, monthly review
damaged = []
for p in notes:
    with open(p, "rb") as f:
        if b"\0" in f.read():
            damaged.append(rel(p))
section("DAMAGED FILES", damaged)
log = os.path.join(ROOT, D["knowledge"], "LOG.md")
done = re.findall(r"^## \[(\d{4}-\d\d-\d\d)\] (?:review|start|inicio)\b", read(log), re.M) if os.path.exists(log) else []
age = int((time.time() - time.mktime(time.strptime(max(done), "%Y-%m-%d"))) // 86400) if done else 999
print(f"\n== MONTHLY REVIEW: {'DUE' if age >= 30 else 'not due'} ==")
print(f"\n{len(notes)} notes, {problems} things to look at")
