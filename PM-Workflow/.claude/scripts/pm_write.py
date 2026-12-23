#!/usr/bin/env python3
"""The only writer of log.md, gate lines, lessons and STALE marks. Stdlib only.

Usage:
  pm_write.py [--project NAME] log "<event>"
  pm_write.py [--project NAME] gate <0-3> approved|revoked "<note>"
  pm_write.py [--project NAME] redesign <N> approved "<note>"
  pm_write.py lesson "<tag>" "<text>"
  pm_write.py [--project NAME] stale <file>
  pm_write.py [--project NAME] check <file>    fails if the file has [open question]
  pm_write.py [--project NAME] later <0-9>     fails if a question was moved to that stage

A gate cannot be approved while its file has [open question].

Without --project, the project named in .active-project is used.
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # PM-Workflow/
PROJECTS = ROOT / "projects"
AGENTS_DIR = ROOT / ".claude" / "agents"
LESSONS_MAX_LINES = 30
GATE_FILES = {0: "02-context.md", 1: "03-options.md", 2: "04-prd.md", 3: "08-qa.md"}
OPEN_QUESTION = r"\[open question[^\]]*\]"


def die(msg):
    print(f"pm_write error: {msg}", file=sys.stderr)
    sys.exit(1)


def project_dir(name):
    if not name:
        f = ROOT / ".active-project"
        if not f.exists():
            die("no project given and .active-project is missing")
        name = f.read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name or ""):
        die(f"bad project name: {name!r}")
    d = PROJECTS / name
    if not d.is_dir():
        die(f"unknown project: {name}")
    return d


def clean(text, field):
    text = " ".join(text.split())  # one line only
    if not text:
        die(f"{field} must not be empty")
    if "—" in text:
        die(f"{field} must not contain the long dash '—' (it separates the fields)")
    return text


def append(path, line):
    if not path.exists():
        die(f"missing file: {path}")
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(line + "\n")


def marked(path, pattern):
    """Lines of a stage file that match pattern. Template comments do not count."""
    if not path.is_file():
        die(f"no such file: {path.name}")
    body = path.read_text(encoding="utf-8-sig")
    body = re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), body, flags=re.DOTALL)
    return [f"  {path.name}:{i}: {line.strip()}"
            for i, line in enumerate(body.split("\n"), 1)
            if re.search(pattern, line, re.IGNORECASE)]


def require_settled(path):
    found = marked(path, OPEN_QUESTION)
    if found:
        die("open questions must be settled first:\n" + "\n".join(found))


def cmd_check(a):
    d = project_dir(a.project)
    require_settled(d / a.file)


def cmd_later(a):
    d = project_dir(a.project)
    found = []
    for f in sorted(d.glob("*.md")):
        # STALE files get rewritten, and log.md only records history
        if f.name == "log.md" or f.read_text(encoding="utf-8-sig").startswith("STALE"):
            continue
        found += marked(f, rf"\[later:\s*stage {a.n}\]")
    if found:
        die(f"questions moved to stage {a.n} must be settled first:\n" + "\n".join(found))


def cmd_log(a):
    d = project_dir(a.project)
    event = " ".join(a.event.split())
    if not event:
        die("event must not be empty")
    append(d / "log.md", f"{datetime.now():%Y-%m-%d %H:%M} — {event}")


def cmd_gate(a):
    d = project_dir(a.project)
    if a.n not in range(0, 4):
        die("gate must be 0, 1, 2 or 3")
    note = clean(a.note, "note")
    if a.n == 1 and a.state == "approved" and not re.search(r"\boption \d+\b", note):
        die("GATE 1 note must name the option, e.g. 'option 2'")
    if a.state == "approved":
        f = d / GATE_FILES[a.n]
        require_settled(f)
        if f.read_text(encoding="utf-8-sig").startswith("STALE"):
            die(f"{f.name} is STALE, rerun its stage first")
    line = f"GATE {a.n}: {a.state.upper()} — {note} — {datetime.now():%Y-%m-%d}"
    append(d / "log.md", line)


def cmd_redesign(a):
    d = project_dir(a.project)
    if a.n < 1:
        die("redesign number must be 1 or more")
    note = clean(a.note, "note")
    append(d / "log.md", f"REDESIGN {a.n}: APPROVED — {note} — {datetime.now():%Y-%m-%d}")


def cmd_lesson(a):
    tag = a.tag.strip("[] ")
    valid = {"general"} | {p.stem for p in AGENTS_DIR.glob("*.md")}
    if tag not in valid:
        die(f"unknown tag {tag!r}. Use one of: {', '.join(sorted(valid))}")
    text = clean(a.text, "text")
    f = PROJECTS / "lessons.md"
    if not f.exists():
        die("projects/lessons.md is missing (run /pm-start first)")
    n = len(f.read_text(encoding="utf-8").splitlines())
    if n >= LESSONS_MAX_LINES:
        die(f"lessons.md has {n} lines (max ~{LESSONS_MAX_LINES}). Merge or roll up old lessons first.")
    append(f, f"- [{tag}] {text}")


def cmd_stale(a):
    d = project_dir(a.project)
    target = (d / a.file).resolve()
    if d.resolve() not in target.parents:
        die("file must be inside the project folder")
    if not target.is_file():
        die(f"no such file: {a.file}")
    body = target.read_text(encoding="utf-8")
    if body.startswith("STALE\n"):
        return  # already marked
    target.write_text("STALE\n" + body, encoding="utf-8", newline="\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--project")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("log")
    s.add_argument("event")
    s.set_defaults(fn=cmd_log)

    s = sub.add_parser("gate")
    s.add_argument("n", type=int)
    s.add_argument("state", choices=["approved", "revoked"])
    s.add_argument("note")
    s.set_defaults(fn=cmd_gate)

    s = sub.add_parser("redesign")
    s.add_argument("n", type=int)
    s.add_argument("state", choices=["approved"])
    s.add_argument("note")
    s.set_defaults(fn=cmd_redesign)

    s = sub.add_parser("lesson")
    s.add_argument("tag")
    s.add_argument("text")
    s.set_defaults(fn=cmd_lesson)

    s = sub.add_parser("stale")
    s.add_argument("file")
    s.set_defaults(fn=cmd_stale)

    s = sub.add_parser("check")
    s.add_argument("file")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("later")
    s.add_argument("n", type=int, choices=range(10))
    s.set_defaults(fn=cmd_later)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
