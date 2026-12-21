#!/usr/bin/env python3
"""Keeps the AI4All master skill, and the skills inside it, in step with AI4All's public list on GitHub.

The list (catalog.json on main) names a release, the master's files and every skill's files, each with its size
and SHA-256. A file is fetched only from that release's tag, only when it differs from the copy here, and only
into this folder. Every file must match its size and SHA-256. The settings files (state.json) and everything in
my-files/, which is what the user made, are never read, changed or removed.
New scripts must pass their own check before the swap, and the old files are put back if the swap fails.
"""
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import common

ROOT = common.ROOT
REPO = "https://raw.githubusercontent.com/ai4all8/ai4all-skills"
CATALOG = os.path.join(ROOT, "catalog.json")        # the list as it was at the last look
ENTRY = "scripts/ai4all.py"
CHECK_DAYS = 7                 # how often to look at the list
SLACK = 6 * 3600               # a weekly run a little early still counts as seven days

ID = re.compile(r"[a-z][a-z0-9-]{1,29}")
NOT_A_SKILL = ("master", "videos", "skills")        # names the notice switches use
FOLDER, NAME = r"(?:[a-z0-9][a-z0-9_-]*/)", r"[A-Za-z0-9][A-Za-z0-9_.-]*"
TEXT = re.compile(r"VERSION|%s{0,4}%s\.(?:md|json|yaml|txt)" % (FOLDER, NAME))
CODE = re.compile(r"scripts/[a-z0-9_]+\.py")
ASSET = re.compile(r"%s{1,4}%s\.(?:jpg|jpeg|png|webp)" % (FOLDER, NAME))
KEPT = ("state.json", "catalog.json", "picture.jpg", "weekly.jpg")      # made here: never listed, never removed
MINE = "my-files"              # the user's own folder, beside skills/: no list may name it, no update or removal touches it
MAX_TEXT, MAX_ASSET, MAX_FILES, MAX_TOTAL = 300_000, 3_000_000, 600, 100_000_000


def number(version):
    if not isinstance(version, str) or not re.fullmatch(r"\d{1,4}\.\d{1,4}\.\d{1,4}", version):
        raise ValueError("not a version: %r" % (version,))
    return tuple(int(n) for n in version.split("."))


def most(path, master=False):
    """The largest size this file may have here. 0: the skill does not take such a file."""
    if path in KEPT or path.split("/")[0] == MINE or (master and path.startswith("skills/")):
        return 0
    if TEXT.fullmatch(path) or CODE.fullmatch(path):
        return MAX_TEXT
    return MAX_ASSET if ASSET.fullmatch(path) and not master else 0


def text(value, longest, least=0):
    if not isinstance(value, str) or not least <= len(value) <= longest:
        raise ValueError("the list has a line that is missing or too long")
    return value


def check_files(files, master):
    if not isinstance(files, dict) or not 0 < len(files) <= MAX_FILES or "VERSION" not in files or "SKILL.md" not in files:
        raise ValueError("the list does not name a skill's files")
    total = 0
    for path, f in files.items():
        size = f.get("size") if isinstance(f, dict) else None
        if (not isinstance(path, str) or not most(path, master) or type(size) is not int or not 0 <= size <= most(path, master)
                or not re.fullmatch(r"[0-9a-f]{64}", str(f.get("sha256")))):
            raise ValueError("the list names a file this skill may not take: %r" % (path,))
        total += size
    if total > MAX_TOTAL:
        raise ValueError("the list is too large")


def check_catalog(cat):
    """The list, if every line of it is what this skill expects. Raises otherwise."""
    if not isinstance(cat, dict) or type(cat.get("release")) is not int or not 0 < cat["release"] < 10_000_000:
        raise ValueError("not AI4All's list")
    master = cat.get("master")
    if not isinstance(master, dict):
        raise ValueError("the list has no master")
    number(master.get("version"))
    text(master.get("note", ""), 200)
    check_files(master.get("files"), True)
    if ENTRY not in master["files"]:
        raise ValueError("the list's master cannot run")
    skills, seen = cat.get("skills"), set()
    if not isinstance(skills, list) or len(skills) > 50:
        raise ValueError("the list has no skills")
    for s in skills:
        if not isinstance(s, dict) or not ID.fullmatch(str(s.get("id"))) or s["id"] in seen or s["id"] in NOT_A_SKILL:
            raise ValueError("the list has a skill with a name this skill may not take")
        seen.add(s["id"])
        number(s.get("version"))
        number(s.get("master", "0.0.0"))
        text(s.get("title"), 40, 1)
        text(s.get("line"), 200, 1)
        text(s.get("needs", ""), 300)
        text(s.get("note", ""), 200)
        check_files(s.get("files"), False)
        if s.get("entry") is not None and (not isinstance(s["entry"], str) or not CODE.fullmatch(s["entry"]) or s["entry"] not in s["files"]):
            raise ValueError("the list names a script that is not one of the skill's files")
    return cat


def held():
    """The list as it was at the last look, or None."""
    try:
        return check_catalog(common.load(CATALOG))
    except Exception:
        return None


def fetch_catalog():
    cat = check_catalog(json.loads(common.get(REPO + "/main/catalog.json", limit=2_000_000)))
    if cat["release"] < (held() or {}).get("release", 0):
        raise ValueError("the list on GitHub is older than the one here")
    return cat


def keep(cat):
    common.save(CATALOG, cat)


def skill(cat, name):
    return next((s for s in cat["skills"] if s["id"] == name), None)


def due(state, now):
    return now - state.get("checked", 0) >= CHECK_DAYS * 86400 - SLACK


def digest(path):
    try:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        return h.hexdigest()
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
        return None


def not_ours(top, master):
    """Folders at the top of a part that an update leaves alone: hidden ones, the user's own and, in the master, the skills."""
    return top.startswith(".") or top == MINE or (master and top == "skills")


def here(root, master):
    """The files in this folder that a list could have put there."""
    out = []
    for d, dirs, names in os.walk(root):
        rel = os.path.relpath(d, root).replace(os.sep, "/")
        dirs[:] = [x for x in dirs if not x.startswith(".") and x != "__pycache__" and not (rel == "." and not_ours(x, master))]
        out += [p for p in (n if rel == "." else rel + "/" + n for n in names) if most(p, master)]
    return out


def inside(root, path):
    return os.path.realpath(path).startswith(os.path.realpath(root) + os.sep)


def sync(part, cat):
    """Make the master ("master") or one skill match the list. True when files changed. Raises, with the old
    files still in place, if anything is wrong."""
    master = part == "master"
    info = cat["master"] if master else skill(cat, part)
    if info is None:
        raise ValueError("AI4All has no skill named %r" % (part,))
    if not master and number(info.get("master", "0.0.0")) > number(common.version()):
        raise ValueError("this skill needs AI4All %s or later: update AI4All first" % info["master"])
    root = ROOT if master else os.path.join(ROOT, "skills", part)
    files = info["files"]
    need = sorted(p for p in files if digest(os.path.join(root, p)) != files[p]["sha256"])
    gone = sorted(p for p in here(root, master) if p not in files) if os.path.isdir(root) else []
    if not need and not gone:
        return False
    made = not os.path.isdir(root)
    new, old = os.path.join(ROOT, ".new", part), os.path.join(ROOT, ".old", part)
    base = "%s/r%d/%s" % (REPO, cat["release"], "ai4all/" if master else "skills/%s/" % part)
    for d in (new, old):
        shutil.rmtree(d, ignore_errors=True)

    def fetch(path):
        data = common.get(base + path, limit=files[path]["size"])
        if len(data) != files[path]["size"] or hashlib.sha256(data).hexdigest() != files[path]["sha256"]:
            raise ValueError("checksum does not match: " + path)
        target = os.path.join(new, path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as out:
            out.write(data)

    try:
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(fetch, need))
        with open(os.path.join(new if "VERSION" in need else root, "VERSION"), encoding="utf-8") as f:
            if f.read().strip() != info["version"]:
                raise ValueError("VERSION does not match the list")
        entry = ENTRY if master else info.get("entry")
        if entry:                                   # try the new scripts out, beside the files they will run with
            for path in files:
                if path not in need and not ASSET.fullmatch(path):
                    os.makedirs(os.path.dirname(os.path.join(new, path)), exist_ok=True)
                    shutil.copy2(os.path.join(root, path), os.path.join(new, path))
            subprocess.run([sys.executable, "-B", os.path.join(new, entry), "selfcheck"], check=True, capture_output=True,
                           timeout=60, env={**os.environ, "AI4ALL_HOME": ROOT})
        done = []
        try:
            for path in need + gone:
                target, kept = os.path.join(root, path), os.path.join(old, path)
                if not inside(root, target):
                    raise ValueError("outside this skill's folder: " + path)
                if os.path.exists(target):
                    os.makedirs(os.path.dirname(kept), exist_ok=True)
                    shutil.copy2(target, kept)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                done.append(path)
                if path in files:
                    os.replace(os.path.join(new, path), target)
                else:
                    os.remove(target)
        except Exception:
            for path in done:
                target, kept = os.path.join(root, path), os.path.join(old, path)
                if os.path.exists(kept):
                    shutil.copy2(kept, target)
                elif os.path.exists(target):
                    os.remove(target)
            raise
    except Exception:
        if made:
            shutil.rmtree(root, ignore_errors=True)
        raise
    finally:
        for d in (new, old):
            shutil.rmtree(d, ignore_errors=True)
            try:
                os.rmdir(os.path.dirname(d))
            except OSError:
                pass
    for d, _, _ in os.walk(root, topdown=False):                # folders the removed files left empty
        top = os.path.relpath(d, root).split(os.sep)[0]
        if d != root and not not_ours(top, master) and not os.listdir(d):
            os.rmdir(d)
    return True
