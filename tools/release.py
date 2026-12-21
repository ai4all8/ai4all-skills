#!/usr/bin/env python3
"""Prepare a release of AI4All's list (catalog.json), which every installed copy reads once a week.

  python3 tools/release.py
      Show what has changed since the last release. Writes nothing.

  python3 tools/release.py --write [--master 1.0.1 "修正每週訊息"] [--skill greeting-cards 1.1.1 "新增 12 款農曆新年賀卡"] ...
      Every part whose files changed needs a higher version and a note. The note is shown to users: written
      Chinese, 80 characters at most. A part seen for the first time may keep the version in its VERSION file.

A skill is a folder under skills/ with SKILL.md, VERSION and about.json (title, line, needs, entry, master, order).
Adding a greeting card, a drama line or a whole new skill is a release like any other. Installed copies take
nothing until catalog.json is on main, so the tag is pushed first.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "ai4all", "scripts"))
sys.dont_write_bytecode = True
import update  # noqa: E402  the skill's own rules decide what may be released

CATALOG = os.path.join(ROOT, "catalog.json")


def files_of(root, master):
    out = {}
    for d, dirs, names in os.walk(root):
        rel = os.path.relpath(d, root).replace(os.sep, "/")
        dirs[:] = sorted(x for x in dirs if x != "__pycache__" and not x.startswith(".") and not (master and rel == "." and x == "skills"))
        for n in sorted(names):
            path = n if rel == "." else rel + "/" + n
            if path in update.KEPT or n.startswith("."):
                continue
            with open(os.path.join(d, n), "rb") as f:
                data = f.read()
            if not update.most(path, master):
                raise SystemExit("installed copies would refuse this file: %s/%s" % (os.path.basename(root), path))
            if len(data) > update.most(path, master):
                raise SystemExit("too large for installed copies: %s/%s" % (os.path.basename(root), path))
            out[path] = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    return out


def version_of(root):
    with open(os.path.join(root, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def parts():
    """Every part as it is on disk: name -> (folder, about)."""
    out = {"master": (os.path.join(ROOT, "ai4all"), {})}
    base = os.path.join(ROOT, "skills")
    for name in sorted(os.listdir(base)):
        about = os.path.join(base, name, "about.json")
        if os.path.exists(about):
            with open(about, encoding="utf-8") as f:
                out[name] = (os.path.join(base, name), json.load(f))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--write", action="store_true")
    p.add_argument("--master", nargs=2, metavar=("VERSION", "NOTE"))
    p.add_argument("--skill", nargs=3, action="append", default=[], metavar=("ID", "VERSION", "NOTE"))
    args = p.parse_args()
    before = {"release": 0, "master": None, "skills": []}
    if os.path.exists(CATALOG):
        with open(CATALOG, encoding="utf-8") as f:
            before = json.load(f)
    old = {"master": before["master"], **{s["id"]: s for s in before["skills"]}}
    given = {i: (v, n.strip()) for i, v, n in args.skill}
    if args.master:
        given["master"] = (args.master[0], args.master[1].strip())
    found = parts()
    for name in given:
        if name not in found:
            raise SystemExit("no such part: %s" % name)

    plan, changed = {}, []
    for name, (root, about) in found.items():
        was = old.get(name)
        if was is None or files_of(root, name == "master") != was["files"]:
            changed.append(name)
            version, note = given.get(name) or ((version_of(root), "") if was is None else (None, None))
            if version is None:
                plan[name] = "CHANGED since %s: needs a higher version and a note" % was["version"]
                continue
            if was and update.number(version) <= update.number(was["version"]):
                raise SystemExit("%s: %s is not newer than %s" % (name, version, was["version"]))
            if len(note) > 80 or (was and not note):
                raise SystemExit("%s: the note must be 1 to 80 characters" % name)
            plan[name] = (version, note)
        elif name in given:
            raise SystemExit("%s has not changed since %s: it needs no new version" % (name, was["version"]))
        else:
            plan[name] = (was["version"], was.get("note", ""))
    gone = [n for n in old if n not in found and old[n] is not None]

    for name, what in plan.items():
        print("%-16s %s" % (name, what if isinstance(what, str) else "%s%s%s" % (what[0], "  (new files)" if name in changed else "", "  " + what[1] if what[1] else "")))
    for name in gone:
        print("%-16s WITHDRAWN: no longer offered; copies already added keep working" % name)
    if not changed and not gone:
        raise SystemExit("Nothing has changed since release %d." % before["release"])
    if not args.write:
        raise SystemExit("Nothing written. Run again with --write%s." % (" and the versions asked for above" if any(isinstance(w, str) for w in plan.values()) else ""))
    if any(isinstance(w, str) for w in plan.values()):
        raise SystemExit("Nothing written: give every changed part a version and a note.")

    for name in changed:
        with open(os.path.join(found[name][0], "VERSION"), "w", encoding="utf-8") as f:
            f.write(plan[name][0] + "\n")
    subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", os.path.join(ROOT, "tests")], check=True, cwd=ROOT,
                   env={**os.environ, "AI4ALL_RELEASING": "1"})     # catalog.json is written after the tests, not before
    master = {"version": plan["master"][0], "note": plan["master"][1], "files": files_of(found["master"][0], True)}
    skills = []
    for name, (root, about) in found.items():
        if name == "master":
            continue
        s = {"id": name, "version": plan[name][0], "note": plan[name][1], "title": about["title"], "line": about["line"],
             "needs": about.get("needs", ""), "master": about.get("master", "0.0.0"), "added": about.get("added", ""), "files": files_of(root, False)}
        if about.get("entry"):
            s["entry"] = about["entry"]
        skills.append((about.get("order", 100), name, s))
    cat = {"release": before["release"] + 1, "master": master, "skills": [s for _, _, s in sorted(skills, key=lambda x: x[:2])]}
    update.check_catalog(cat)
    with open(CATALOG, "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
        f.write("\n")
    n = cat["release"]
    print("""
Ready: release %d. To publish:
  git add -A && git commit -m "Release r%d" && git tag r%d
  git push origin r%d && git push origin main""" % (n, n, n, n))


if __name__ == "__main__":
    main()
