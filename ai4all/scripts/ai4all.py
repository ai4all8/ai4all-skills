#!/usr/bin/env python3
"""AI4All master skill: holds AI4All's skills, and tells the user once a week what is new.

  setup       save the user's answers, add the skills they chose; prints the weekly task to create
  weekly      the weekly message (or: send nothing)
  skills      every AI4All skill, added here or not
  install     add one skill            remove     take one skill out
  news        AI4All's newest videos and the skills not added yet, when the user asks
  notices     switch one kind of notice off or on, or show which are off
  update      look at AI4All's list now and take what is newer
  selfcheck   checks this folder's own files; no network
  connect     opens each address the skill uses, so that any permission is asked for now

Python 3.8+, standard library only. Nothing about the user leaves this computer. The notice service sees one
random code.
"""
import argparse
import datetime
import html
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time

import common
import update
from common import head, link, show

ROOT = common.ROOT
SERVICE = "https://skills.4all.dev"
CHANNEL = "https://www.youtube.com/@AI4All-edu"
# The channel's long videos, newest first, without Shorts. A public feed: no key, no account.
FEED = "https://www.youtube.com/feeds/videos.xml?playlist_id=UULFzVyHw2_5S9TyhTVhhjnnKw"

NEW_VIDEOS, NEW_SKILLS = 2, 3  # lines in the weekly message
# When a weekly message may go out, in the user's own time: (weekday, cron number, from hour, to hour).
# After AI4All's Saturday morning (Hong Kong) releases, and never at night.
WINDOWS = [("Saturday", 6, 12, 23), ("Sunday", 0, 8, 12)]
SAME_RUN = 20 * 3600           # a second run this soon repeats the message instead of moving on
WEEK = 7 * 86400
TASK = "AI4All weekly"


def new_state():
    return {"weekly": False, "auto_update": False, "links": "words", "code": "", "slot": None, "installed": {},
            "announced": [], "checked": 0, "told": 0, "notes": {}, "last": None, "videos_at": 0, "videos_seen": [],
            "reminded": []}


def clean(value, longest):
    """One line of text from a list or a feed, for showing. Never an instruction."""
    return re.sub(r"\s+", " ", str(value)).strip()[:longest]


# ---- AI4All's list ----

def look(state, apply):
    """One look at AI4All's list on GitHub. With apply, the master and the skills added here take what is newer.
    After the master itself has changed, the new one starts again from the top."""
    cat = update.fetch_catalog()
    newer = lambda a, b: update.number(a) > update.number(b)
    if apply and newer(cat["master"]["version"], common.version()):
        before = common.version()
        update.sync("master", cat)
        note = clean(cat["master"].get("note", ""), 80)
        state["notes"]["master"] = "AI4All 技能已由 %s 更新至 %s%s" % (before, cat["master"]["version"], "：" + note if note else "")
        common.save_state(state)
        sys.stdout.flush()
        os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])
    behind = newer(cat["master"]["version"], common.version())
    for s in cat["skills"]:
        have = state["installed"].get(s["id"])
        if not have or not newer(s["version"], have):
            continue
        if not apply:
            behind = True
            continue
        try:
            update.sync(s["id"], cat)
            state["installed"][s["id"]] = s["version"]
            if s.get("note"):
                state["notes"][s["id"]] = clean(s["note"], 80)
        except Exception as e:
            print("%s was not updated: %s" % (s["id"], e), file=sys.stderr)
    if behind and state["told"] != cat["release"]:
        state["notes"]["master"] = "AI4All 有新版本。想更新的話，對我說「更新 AI4All」。"
    state["told"] = cat["release"]
    update.keep(cat)
    state["checked"] = int(time.time())
    common.save_state(state)
    return cat


def install(cat, state, name):
    s = update.skill(cat, name)
    if s is None:
        raise SystemExit("AI4All has no skill named %r. Run: python3 scripts/ai4all.py skills" % name)
    update.sync(name, cat)
    state["installed"][name] = s["version"]
    state["notes"].pop(name, None)
    common.save_state(state)
    return {"id": name, "title": s["title"], "version": s["version"], "read": "skills/%s/SKILL.md" % name,
            **({"needs": s["needs"]} if s.get("needs") else {})}


def rows(cat, state):
    out = []
    for s in cat["skills"]:
        have = state["installed"].get(s["id"])
        out.append({"id": s["id"], "title": s["title"], "line": s["line"], "needs": s.get("needs", ""), "version": s["version"],
                    "added": bool(have), **({"read": "skills/%s/SKILL.md" % s["id"]} if have else {}),
                    **({"newer": s["version"]} if have and update.number(s["version"]) > update.number(have) else {})})
    return out


# ---- the weekly message ----

def new_code():
    return "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(20))


def press(code, **change):
    """Tell the notice service one change: stop=0 or 1 for everything, or kind=… with off=0 or 1."""
    body = "&".join("%s=%s" % (k, v) for k, v in change.items()).encode()
    answer = json.loads(common.get("%s/s/%s" % (SERVICE, code), data=body, limit=2000))
    if not isinstance(answer.get("stopped"), bool) or not isinstance(answer.get("off"), list):
        raise ValueError("the notice service did not confirm")
    return answer


def draw_slot():
    """One random minute out of every minute in WINDOWS, so that not everyone reads the lists at once."""
    minutes = [(day, num, h, m) for day, num, a, b in WINDOWS for h in range(a, b) for m in range(60)]
    day, num, h, m = secrets.choice(minutes)
    return {"day": day, "time": "%02d:%02d" % (h, m), "cron": "%d %d * * %d" % (m, h, num)}


def short(title):
    """A video's title up to its first bar: the part that names it."""
    return clean(re.split(r"[|｜]", html.unescape(title))[0], 70)


def videos():
    """AI4All's long videos, newest first: (when, id, title)."""
    xml = common.get(FEED, tries=2, limit=2_000_000).decode("utf-8", "replace")
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        vid, pub, title = (re.search(p, e) for p in (r"<yt:videoId>([\w-]{6,20})</yt:videoId>", r"<published>([^<]+)</published>", r"<title>([^<]*)</title>"))
        try:
            out.append((datetime.datetime.fromisoformat(pub.group(1).replace("Z", "+00:00")).timestamp(), vid.group(1), short(title.group(1))))
        except (AttributeError, ValueError):
            continue
    return sorted(out, reverse=True)


def video_line(vid, title, style):
    return "%s\nhttps://youtu.be/%s" % (title, vid) if style == "plain" else "%s | [觀看](https://youtu.be/%s)" % (title, vid)


def new_videos(state, now, style):
    """The videos that came out since the last look: a week back the first time, three weeks at most."""
    try:
        found = videos()
    except Exception as e:
        print("AI4All's videos were not read: %s" % e, file=sys.stderr)
        return [], []
    since = max(state["videos_at"] or now - WEEK, now - 3 * WEEK)
    fresh = [v for v in found if since < v[0] <= now + 3600 and v[1] not in state["videos_seen"]][:NEW_VIDEOS]
    state["videos_at"] = now
    state["videos_seen"] = (state["videos_seen"] + [v[1] for v in fresh])[-30:]
    if not fresh:
        return [], []
    return [head("AI4All 新片", style)] + [video_line(v, t, style) for _, v, t in fresh] + [link("更多", CHANNEL, style)], [v for _, v, _ in fresh]


def reminders(name, root, state):
    """A skill may carry weekly.json: lines to say once, in the days before a date (a festival, say).
    The nearest date is said; another one due waits for a later message, unless its date would come first."""
    due, today = {}, datetime.date.today()
    try:
        listed = (common.load(os.path.join(root, "weekly.json")) or {}).get("reminders", [])
    except ValueError:
        return []
    for r in listed if isinstance(listed, list) else []:
        try:
            key = "%s:%s" % (name, clean(r["id"], 40))
            left = (datetime.date.fromisoformat(r["on"]) - today).days
            needs = r.get("needs")
            if needs and (not re.fullmatch(r"[a-z0-9][a-z0-9_/-]*", needs) or not os.path.exists(os.path.join(root, needs))):
                continue
            if key not in state["reminded"] and 0 <= left <= int(r.get("days", 21)):
                due.setdefault(key, (left, clean(r["text"], 200)))
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    order = sorted(due, key=lambda k: due[k][0])
    said = order[:1] + [k for k in order[1:] if due[k][0] <= 7]
    state["reminded"] = (state["reminded"] + said)[-200:]      # only what is said now
    return [due[k][1] for k in said]


def section(s, state, style):
    """What one skill has to say this week: its update note, a reminder, and its own lines."""
    root = os.path.join(ROOT, "skills", s["id"])
    note = state["notes"].pop(s["id"], None)
    own = (["已更新：" + note] if note else []) + reminders(s["id"], root, state)
    lines, pictures = [], []
    if s.get("entry"):
        try:
            r = subprocess.run([sys.executable, "-B", os.path.join(root, s["entry"]), "section", "--links", style], capture_output=True,
                               text=True, timeout=180, env={**os.environ, "AI4ALL_HOME": ROOT})
            if r.returncode != 0:
                raise ValueError(r.stderr.strip()[-300:])
            out = json.loads(r.stdout)
            lines = [str(x) for x in out.get("lines", [])][:40]
            pictures = [v for v in out.get("videos", []) if isinstance(v, str) and re.fullmatch(r"[\w-]{1,20}", v)][:4]
        except Exception as e:
            print("%s has nothing this week: %s" % (s["id"], e), file=sys.stderr)
    if own:
        lines = [head(s["title"], style)] + own + ([""] + lines if lines else [])
    return lines, pictures


def cmd_weekly(_args):
    stop = "Send the user nothing. Delete the scheduled task \"%s\"." % TASK
    skip = "Send the user nothing this week. Leave the scheduled task as it is."
    state = common.load_state()
    if not state or not state.get("weekly"):
        return show(action="stop", do=stop, why="the weekly message is not switched on")
    state = {**new_state(), **state}
    try:
        answer = json.loads(common.get("%s/api/status/%s" % (SERVICE, state["code"]), limit=2000))
        stopped, off = answer["stopped"], answer.get("off", [])
        if not isinstance(stopped, bool) or not isinstance(off, list):
            raise ValueError("unexpected answer")
    except Exception as e:
        # Not knowing whether the user has stopped is treated as stopped, for this week only.
        return show(action="skip", do=skip, why="the notice service did not answer: %s" % e)
    if stopped:
        state["weekly"] = False
        common.save_state(state)
        return show(action="stop", do=stop, why="the user pressed the stop link")

    now = int(time.time())
    last = state.get("last")
    if last and 0 <= now - last["at"] < SAME_RUN:
        return show(action="send", picture=last["picture"], caption=last["caption"])
    if update.due(state, now):
        try:
            look(state, state["auto_update"])
        except Exception as e:      # a failed look never stops the message
            print("AI4All's list was not read: %s" % e, file=sys.stderr)
    cat, style = update.held() or {"skills": []}, state["links"]

    blocks, pictures = [], []
    if "videos" not in off:
        lines, shown = new_videos(state, now, style)
        blocks += [lines] if lines else []
        pictures += shown[:1]
    for s in cat["skills"]:
        if s["id"] in state["installed"] and s["id"] not in off:
            lines, shown = section(s, state, style)
            blocks += [lines] if lines else []
            pictures += shown
    fresh = [s for s in cat["skills"] if s["id"] not in state["installed"] and s["id"] not in state["announced"]]
    if fresh and "skills" not in off:
        blocks.append([head("新技能", style)] + ["%s：%s 想用的話，對我說「安裝%s」。" % (s["title"], s["line"], s["title"]) for s in fresh[:NEW_SKILLS]])
        state["announced"] += [s["id"] for s in fresh[:NEW_SKILLS]]
    if not blocks:
        common.save_state(state)
        return show(action="skip", do=skip, why="nothing new this week")

    text = "\n\n".join("\n".join(b) for b in blocks).split("\n") + [""]
    if state["notes"].get("master"):
        text.append(state["notes"].pop("master"))
    page = "%s/s/%s" % (SERVICE, state["code"])
    end = ["影片來自 YouTube"] if pictures else []
    end += [link("通知設定", page, style), link("全部停止", page + "/stop", style)]
    text.append("\n".join(end) if style == "plain" else " · ".join(end))
    count = 4 if len(pictures) >= 4 else 2 if len(pictures) >= 2 else len(pictures)
    state["last"] = {"at": now, "picture": common.picture(pictures[:count], os.path.join(ROOT, "weekly.jpg")), "caption": "\n".join(text)}
    common.save_state(state)
    show(action="send", picture=state["last"]["picture"], caption=state["last"]["caption"])


# ---- commands ----

def cmd_setup(args):
    state = {**new_state(), **(common.load_state() or {})}
    state["links"] = args.links or state["links"]
    if args.auto_update:
        state["auto_update"] = args.auto_update == "yes"
    if args.weekly == "yes":
        if state["code"]:                         # on again: the same code, so the links in every old message still work
            press(state["code"], stop=0)
        else:
            state["code"] = new_code()
        state["weekly"], state["slot"] = True, state["slot"] or draw_slot()
    elif args.weekly == "no":
        state["weekly"] = False
    common.save_state(state)                      # the answers are kept even if a download below fails
    out = {k: state[k] for k in ("weekly", "auto_update", "links")}
    if args.install:
        cat = look(state, state["auto_update"])
        want = [s["id"] for s in cat["skills"]] if args.install == "all" else [x.strip() for x in args.install.split(",") if x.strip() and x.strip() != "none"]
        out["added"] = [install(cat, state, name) for name in want]
        state["announced"] = sorted(set(state["announced"]) | {s["id"] for s in cat["skills"]})     # the user has now been shown these
        common.save_state(state)
    out["skills"] = sorted(state["installed"])
    if state["weekly"]:
        out["task"] = {**state["slot"], "name": TASK, "repeat": "weekly, in the user's own time zone",
                       "prompt": "Weekly message of the ai4all skill: in that skill's folder follow \"Weekly message\" in SKILL.md, exactly."}
        out["notices"] = "%s/s/%s" % (SERVICE, state["code"])
    else:
        out["task"] = "none: if a scheduled task named \"%s\" exists, delete it" % TASK
    show(**out)


def cmd_skills(_args):
    state = {**new_state(), **(common.load_state() or {})}
    try:
        cat = update.fetch_catalog()
        update.keep(cat)
    except Exception as e:
        cat = update.held()
        if cat is None:
            raise SystemExit("AI4All's list could not be read: %s" % e)
    if common.load_state() is not None:
        state["announced"] = sorted(set(state["announced"]) | {s["id"] for s in cat["skills"]})
        common.save_state(state)
    print("\n".join(json.dumps(r, ensure_ascii=False) for r in rows(cat, state)))


def cmd_install(args):
    state = {**new_state(), **(common.load_state() or {})}
    cat = look(state, state["auto_update"])
    out = install(cat, state, args.id)
    state["announced"] = sorted(set(state["announced"]) | {args.id})
    common.save_state(state)
    show(**out, next="Read that file now. If it has a part for the first time, follow it.")


def cmd_remove(args):
    state = {**new_state(), **(common.load_state() or {})}
    if not update.ID.fullmatch(args.id) or args.id not in state["installed"]:
        raise SystemExit("%r is not one of the skills added here" % args.id)
    shutil.rmtree(os.path.join(ROOT, "skills", args.id), ignore_errors=True)
    del state["installed"][args.id]
    common.save_state(state)
    show(removed=args.id, skills=sorted(state["installed"]))


def cmd_news(_args):
    state = {**new_state(), **(common.load_state() or {})}
    style = state["links"]
    text = [head("AI4All 新片", style)] + [video_line(v, t, style) for _, v, t in videos()[:5]] + [link("更多", CHANNEL, style)]
    cat = update.held()
    more = [s for s in (cat or {"skills": []})["skills"] if s["id"] not in state["installed"]]
    if more:
        text += ["", head("未安裝的技能", style)] + ["%s：%s" % (s["title"], s["line"]) for s in more]
    show(caption="\n".join(text + ["", "影片來自 YouTube"]))


def cmd_notices(args):
    state = common.load_state()
    if not state or not state.get("code"):
        raise SystemExit("The weekly message has never been switched on, so there are no notices to change.")
    answer = None
    for kind, value in [(k, 1) for k in args.off or []] + [(k, 0) for k in args.on or []]:
        if not update.ID.fullmatch(kind):
            raise SystemExit("not a kind of notice: %r" % kind)
        answer = press(state["code"], kind=kind, off=value)
    if answer is None:
        answer = json.loads(common.get("%s/api/status/%s" % (SERVICE, state["code"]), limit=2000))
    show(weekly=state["weekly"], stopped=answer["stopped"], off=answer.get("off", []), kinds=["videos", "skills"] + sorted(state.get("installed", {})),
         page="%s/s/%s" % (SERVICE, state["code"]))


def cmd_update(_args):
    state = {**new_state(), **(common.load_state() or {})}
    before = dict(state["installed"])
    look(state, True)
    said, state["notes"] = state["notes"], {}     # the user is told now, so the weekly message need not repeat it
    common.save_state(state)
    show(version=common.version(), skills=state["installed"], updated=bool(said) or state["installed"] != before, notes=said)


def cmd_connect(_args):
    """A scheduled run cannot ask the user to allow a site, so every site is opened once at install."""
    out = {}
    for url in (SERVICE + "/api/status/" + "2" * 20, update.REPO + "/main/catalog.json", FEED, "https://i.ytimg.com/vi/KkdWkEVINME/mqdefault.jpg"):
        try:
            common.get(url, tries=1)
            out[url.split("/")[2]] = "ok"
        except Exception as e:
            out[url.split("/")[2]] = "not reached: %s" % e
    state, cat = common.load_state() or {}, update.held() or {"skills": []}
    for s in cat["skills"]:
        if s["id"] in state.get("installed", {}) and s.get("entry"):
            try:
                r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "skills", s["id"], s["entry"]), "connect"], capture_output=True,
                                   text=True, timeout=120, env={**os.environ, "AI4ALL_HOME": ROOT})
                out.update(json.loads(r.stdout))
            except Exception as e:
                out[s["id"]] = "not checked: %s" % e
    show(**out)


def cmd_selfcheck(_args):
    if not re.fullmatch(r"\d+\.\d+\.\d+", common.version()) or not os.path.exists(os.path.join(ROOT, "SKILL.md")):
        raise SystemExit("selfcheck failed: VERSION or SKILL.md")
    print("ok " + common.version())


def main():
    p = argparse.ArgumentParser(description="AI4All master skill")
    sub = p.add_subparsers(dest="cmd", required=True)
    yes_no = ("yes", "no")
    s = sub.add_parser("setup")
    s.add_argument("--weekly", choices=yes_no)
    s.add_argument("--auto-update", choices=yes_no)
    s.add_argument("--links", choices=("words", "plain"))
    s.add_argument("--install", help="all, none, or skill names separated by commas")
    s.set_defaults(run=cmd_setup)
    sub.add_parser("weekly").set_defaults(run=cmd_weekly)
    sub.add_parser("skills").set_defaults(run=cmd_skills)
    for name, run in (("install", cmd_install), ("remove", cmd_remove)):
        s = sub.add_parser(name)
        s.add_argument("id")
        s.set_defaults(run=run)
    sub.add_parser("news").set_defaults(run=cmd_news)
    s = sub.add_parser("notices")
    s.add_argument("--off", action="append")
    s.add_argument("--on", action="append")
    s.set_defaults(run=cmd_notices)
    sub.add_parser("update").set_defaults(run=cmd_update)
    sub.add_parser("connect").set_defaults(run=cmd_connect)
    sub.add_parser("selfcheck").set_defaults(run=cmd_selfcheck)
    args = p.parse_args()
    try:
        args.run(args)
    except Exception as e:      # one plain line for the agent to read
        raise SystemExit("ai4all: %s" % e)


if __name__ == "__main__":
    main()
