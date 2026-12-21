#!/usr/bin/env python3
"""What the AI4All master skill and the skills inside it share: reading addresses, settings files, the wording
of links, and the picture. Python 3.8+, standard library only. Pillow joins the thumbnails if it is there."""
import io
import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "state.json")


def version(root=ROOT):
    with open(os.path.join(root, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def get(url, tries=3, limit=5_000_000):
    """The body of a GET, the only kind of request the skills make. Tried up to three times. Our own sites refuse
    Python's default client name, so the skill gives its own."""
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ai4all-skill/" + version(), "Accept": "application/json, */*"})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read(limit + 1)
            if len(body) > limit:
                raise ValueError("too large: " + url)
            return body
        except Exception:
            if n == tries - 1:
                raise
            time.sleep(3 * (n + 1))


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def load_state():
    return load(STATE)


def save_state(state):
    save(STATE, state)


def links():
    """words: [觀看](https://…), for chats that show a word to tap. plain: the address written out."""
    return (load_state() or {}).get("links", "words")


def head(text, style):
    return text if style == "plain" else "**%s**" % text


def link(text, url, style):
    if style == "plain":
        return "%s：%s" % (text, url)
    return "[%s](%s)" % (text.replace("[", "［").replace("]", "］"), url)      # a bracket in a title would end the link early


def thumbnail(video):
    try:
        return get("https://i.ytimg.com/vi/%s/hq720.jpg" % video, tries=1)
    except Exception:
        return get("https://i.ytimg.com/vi/%s/mqdefault.jpg" % video)


def picture(videos, path):
    """The thumbnails side by side, two to a row: made smaller, never cropped or drawn on. Without Pillow,
    the first thumbnail as it is. None when no picture can be had."""
    try:
        if not videos:
            return None
        try:
            from PIL import Image
        except ImportError:
            videos = videos[:1]
        images = [thumbnail(v) for v in videos]
        if len(images) == 1:
            with open(path, "wb") as f:
                f.write(images[0])
            return path
        w, h, gap = 640, 360, 8
        rows = (len(images) + 1) // 2
        sheet = Image.new("RGB", (2 * w + gap, rows * h + (rows - 1) * gap), "white")
        for i, data in enumerate(images):
            img = Image.open(io.BytesIO(data)).convert("RGB").resize((w, h), Image.LANCZOS)
            sheet.paste(img, ((i % 2) * (w + gap), (i // 2) * (h + gap)))
        sheet.save(path, quality=88)
        return path
    except Exception as e:
        print("no picture: %s" % e, file=sys.stderr)
        return None


def show(**out):
    print(json.dumps(out, ensure_ascii=False, indent=1))
