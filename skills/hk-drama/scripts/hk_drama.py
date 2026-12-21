#!/usr/bin/env python3
"""HK Drama 4ALL, a skill inside the AI4All master skill: reads the live list at hk-drama.4all.dev and prints
what to send.

  setup       save what the user likes
  latest      newest episodes, when the user asks
  recommend   the next recommendations, when the user asks
  list        every drama and song list with one line, tags and links
  section     this skill's part of AI4All's weekly message (the master runs it)
  selfcheck   checks this folder's own files; no network
  connect     opens each address this skill uses

Python 3.8+, standard library only. What the user likes stays in state.json in this folder.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.environ.get("AI4ALL_HOME") or os.path.dirname(os.path.dirname(ROOT))      # the master skill's folder
sys.path.insert(0, os.path.join(HOME, "scripts"))
import common  # noqa: E402
from common import head, link, show  # noqa: E402

STATE = os.path.join(ROOT, "state.json")
SITE = "https://hk-drama.4all.dev"

UPDATES, RECS = 3, 2          # lines in the weekly message
PICTURE = (2, 2)              # how many of the updates, then of the recommendations, are offered for the picture
SONGS = ("music", "remakes")
LISTS = SONGS + ("nostalgia",)


# ---- files and network ----

def new_state():
    return {"kind": "both", "likes": [], "recommended": []}


def load_state():
    return {**new_state(), **(common.load(STATE) or {})}


def notes():
    with open(os.path.join(ROOT, "data", "notes.json"), encoding="utf-8") as f:
        return json.load(f)


def catalogue():
    cat = json.loads(common.get(SITE + "/api/catalog"))
    cat["dramas"] = [d for d in cat["dramas"] if d.get("episodes")]
    if not any(d["group"] == "hk" for d in cat["dramas"]):
        raise ValueError("the list came back empty")
    return cat


def picture(videos):
    return common.picture(videos, os.path.join(ROOT, "picture.jpg"))


# ---- names and lines ----

BY_PART = re.compile(r"(?<!電視劇)(?<!電影)《([^》]+)》(?!\s*(?:主題曲|插曲|片尾曲))|「([^」]+)」|〈([^〉]+)〉|Vol\.\d+\s*[｜|]\s*\[([^\]]+)\]")


def title_of(drama, note):
    return note["dramas"].get(drama["id"], {}).get("title") or drama["title"].strip()


def name(drama, ep, note):
    """《title》第N集 for a series; the video's own short name for a list or a film."""
    if ep["videoId"] in note["names"]:
        return "《%s》" % note["names"][ep["videoId"]]
    if drama["kind"] == "series" and drama["group"] not in LISTS:
        return "《%s》%s" % (title_of(drama, note), ep.get("label", ""))
    m = BY_PART.search(ep["title"])
    if m:
        text = next(g for g in m.groups() if g)
    else:
        bare = re.sub(r"\[[^\]]*\]|【[^】]*】", "", ep["title"])
        text = re.split(r"[｜|]|\s-\s", bare)[0]
    return "《%s》" % (text.replace("\ufffc", "").strip() or title_of(drama, note))


def line(drama, ep, note, links):
    page = "%s/drama/%s/%s" % (SITE, drama["id"], ep["videoId"])
    if links == "plain":
        return "%s\n%s" % (name(drama, ep, note), page)
    # The title opens the drama's page. Chats on a phone are about 15 characters wide, so a row holds no more than this.
    return "%s | [觀看](https://youtu.be/%s)" % (link(name(drama, ep, note), page, links), ep["videoId"])


# ---- choosing ----

def is_song(drama):
    return drama["group"] in SONGS


def newest(drama):
    """As on the app's main page: trailers and clips count only when there is nothing else."""
    pool = [e for e in drama["episodes"] if e["type"] != "extra"] or drama["episodes"]
    return max(pool, key=lambda e: e["publishedAt"])


def updates(cat, count):
    """The app's 最新更新 row: each 原創港劇 drama's newest episode, newest first."""
    rows = [(d, newest(d)) for d in cat["dramas"] if d["group"] == "hk"]
    return sorted(rows, key=lambda p: p[1]["publishedAt"], reverse=True)[:count]


def start_of(drama):
    """Where a new viewer starts: a series at its first episode, a list at its most viewed video."""
    pool = [e for e in drama["episodes"] if e["type"] != "extra"]
    if is_list(drama):
        return max(pool, key=lambda e: e.get("views") or 0)
    return next((e for e in pool if e["type"] in ("episode", "part") and not e.get("section")), pool[0])


def is_list(drama):
    return drama["kind"] == "films" or drama["group"] in LISTS


def queue(cat):
    """The app's own picks first, then one from every other drama and list, then the lists' other videos,
    round by round. Most viewed first within each part."""
    ready = [d for d in cat["dramas"] if any(e["type"] != "extra" for e in d["episodes"])]
    by_video = {e["videoId"]: (d, e) for d in ready for e in d["episodes"]}
    by_id = {d["id"]: d for d in ready}
    featured = cat.get("featured") or {}
    picks = [start_of(by_id[i])["videoId"] for i in featured.get("dramaPicks", []) if i in by_id]
    picks += featured.get("special", []) + [p["video"] for p in featured.get("picks", [])]
    out = [by_video[v] for v in dict.fromkeys(picks) if v in by_video]
    views = lambda e: e.get("views") or 0
    used = {d["id"] for d, _ in out}
    rest = sorted((d for d in ready if d["id"] not in used), key=lambda d: -max(views(e) for e in d["episodes"]))
    out += [(d, start_of(d)) for d in rest]
    used = {e["videoId"] for _, e in out}
    more = [sorted((e for e in d["episodes"] if e["type"] != "extra" and e["videoId"] not in used), key=lambda e: -views(e)) if is_list(d) else []
            for d in ready]
    for n in range(max(map(len, more), default=0)):
        out += sorted(((d, left[n]) for d, left in zip(ready, more) if n < len(left)), key=lambda p: -views(p[1]))
    return out


def recommend(cat, state, note, count, busy=(), kind=None, tags=()):
    """The next ones for this user: what they like first, nothing sent before, by different creators where there
    is a choice. A drama and a song in turn, unless they asked for one kind. Dramas and songs each start again
    only when all of them have been sent."""
    kind = kind or state["kind"]
    likes = set(state["likes"])
    tags_of = lambda d: set(note["dramas"].get(d["id"], {}).get("tags", []))
    pool = [p for p in queue(cat) if p[0]["id"] not in busy and (kind == "both" or is_song(p[0]) == (kind == "song"))]
    if tags:
        pool = [p for p in pool if set(tags) & tags_of(p[0])] or pool
    pool.sort(key=lambda p: -len(likes & tags_of(p[0])))      # a stable sort: the queue's order stays within a tie
    out = []
    while len(out) < count:
        left = [p for p in pool if p[0]["id"] not in {d["id"] for d, _ in out}]
        if kind == "both":
            left = [p for p in left if is_song(p[0]) == (len(out) % 2 == 1)] or left
        if not left:
            break
        fresh = [p for p in left if p[1]["videoId"] not in state["recommended"]]
        if not fresh:
            again = {p[1]["videoId"] for p in left}
            state["recommended"] = [v for v in state["recommended"] if v not in again]
            fresh = left
        creators = {d["channelId"] for d, _ in out}
        pick = next((p for p in fresh if p[0]["channelId"] not in creators), fresh[0])
        out.append(pick)
        state["recommended"].append(pick[1]["videoId"])
    return out


def add_likes(state, tags, note):
    """The newest likes first, five at most, only tags this skill knows."""
    known = [t for t in tags if t in note["tags"]]
    state["likes"] = list(dict.fromkeys(known + state["likes"]))[:5]
    return known


# ---- commands ----

def cmd_setup(args):
    note, state = notes(), load_state()
    state["kind"] = args.kind or state["kind"]
    asked = [t.strip() for t in (args.likes or "").split(",") if t.strip()]
    known = add_likes(state, asked, note)
    common.save(STATE, state)
    unknown = [t for t in asked if t not in known]
    show(kind=state["kind"], likes=state["likes"], **({"tags_not_known": unknown, "tags": note["tags"]} if unknown else {}))


def cmd_section(args):
    """For the master's weekly message: this week's lines, and the videos offered for the picture."""
    state, note, links = load_state(), notes(), args.links or common.links()
    cat = catalogue()
    ups = updates(cat, UPDATES)
    recs = recommend(cat, state, note, RECS, busy={d["id"] for d, _ in ups})
    common.save(STATE, state)
    text = [head("最新更新", links)] + [line(d, e, note, links) for d, e in ups]
    text += [link("更多", SITE + "/group/latest", links), "", head("為你推介", links)]
    text += [line(d, e, note, links) for d, e in recs] + [link("更多", SITE + "/", links)]
    show(lines=text, videos=[e["videoId"] for _, e in ups[:PICTURE[0]] + recs[:PICTURE[1]]])


def cmd_latest(args):
    note, links = notes(), args.links or common.links()
    ups = updates(catalogue(), max(1, min(args.count, 10)))
    text = [head("最新更新", links)] + [line(d, e, note, links) for d, e in ups]
    text += [link("更多", SITE + "/group/latest", links), "", "影片來自 YouTube"]
    show(picture=picture([e["videoId"] for _, e in ups[:4]] if len(ups) >= 4 else [ups[0][1]["videoId"]]), caption="\n".join(text))


def cmd_recommend(args):
    state, note, links = load_state(), notes(), args.links or common.links()
    asked = [t.strip() for t in (args.tag or "").split(",") if t.strip()]
    known = add_likes(state, asked, note)
    recs = recommend(catalogue(), state, note, max(1, min(args.count, 4)), kind=args.kind, tags=known)
    common.save(STATE, state)
    text = [head("為你推介", links)]
    for d, e in recs:
        text += [line(d, e, note, links)] + [x for x in [note["dramas"].get(d["id"], {}).get("line")] if x]
    text += [link("更多", SITE + "/", links), "", "影片來自 YouTube"]
    unknown = [t for t in asked if t not in known]
    show(picture=picture([e["videoId"] for _, e in recs]), caption="\n".join(text),
         **({"tags_not_known": unknown, "tags": note["tags"]} if unknown else {}))


def cmd_list(_args):
    cat, note = catalogue(), notes()
    creators = {c["id"]: c["title"] for c in cat["channels"]}
    rows = []
    for d in cat["dramas"]:
        new, info = newest(d), note["dramas"].get(d["id"], {})
        rows.append({"title": title_of(d, note), "kind": "song" if is_song(d) else "drama", "by": creators.get(d["channelId"], ""),
                     "line": info.get("line", ""), "tags": info.get("tags", []), "newest": name(d, new, note),
                     "date": new["publishedAt"][:10], "page": "%s/drama/%s" % (SITE, d["id"])})
    print("\n".join(json.dumps(r, ensure_ascii=False) for r in rows))


def cmd_connect(_args):
    out = {}
    for url in (SITE + "/api/health", "https://i.ytimg.com/vi/cMSXewLxJCs/mqdefault.jpg"):
        try:
            common.get(url, tries=1)
            out[url.split("/")[2]] = "ok"
        except Exception as e:
            out[url.split("/")[2]] = "not reached: %s" % e
    show(**out)


def cmd_selfcheck(_args):
    note = notes()
    known = set(note["tags"])
    bad = [i for i, x in note["dramas"].items() if not x.get("line") or not set(x.get("tags", [])) <= known]
    if bad or not re.fullmatch(r"\d+\.\d+\.\d+", common.version(ROOT)) or not os.path.exists(os.path.join(ROOT, "SKILL.md")):
        raise SystemExit("selfcheck failed: %s" % (bad or "VERSION or SKILL.md"))
    print("ok " + common.version(ROOT))


def main():
    p = argparse.ArgumentParser(description="HK Drama 4ALL, inside the AI4All skill")
    sub = p.add_subparsers(dest="cmd", required=True)
    kinds, styles = ("drama", "song", "both"), ("words", "plain")
    s = sub.add_parser("setup")
    s.add_argument("--kind", choices=kinds)
    s.add_argument("--likes", help="tags, separated by commas")
    s.set_defaults(run=cmd_setup)
    s = sub.add_parser("section")
    s.add_argument("--links", choices=styles)
    s.set_defaults(run=cmd_section)
    s = sub.add_parser("latest")
    s.add_argument("--count", type=int, default=5)
    s.add_argument("--links", choices=styles)
    s.set_defaults(run=cmd_latest)
    s = sub.add_parser("recommend")
    s.add_argument("--count", type=int, default=2)
    s.add_argument("--kind", choices=kinds)
    s.add_argument("--tag", help="tags, separated by commas")
    s.add_argument("--links", choices=styles)
    s.set_defaults(run=cmd_recommend)
    sub.add_parser("list").set_defaults(run=cmd_list)
    sub.add_parser("connect").set_defaults(run=cmd_connect)
    sub.add_parser("selfcheck").set_defaults(run=cmd_selfcheck)
    args = p.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
