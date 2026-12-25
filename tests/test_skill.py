"""Runs a copy of the AI4All master skill against made-up servers on this computer:
    python3 -m unittest discover tests
The repository, the drama list and the video feed here are invented, so nothing is fetched
from the internet and no video data is stored in the repository."""
import collections
import datetime
import hashlib
import http.server
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(HERE, "ai4all")
DRAMA = os.path.join(HERE, "skills", "hk-drama")
NOT_OURS = ("state.json", "catalog.json", "picture.jpg", "weekly.jpg")
KEEP_OUT = "tests/keep-out.txt"                                 # not in the repository: words that must never be in it
WEEK = 7 * 86400


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ep(vid, day, label="", kind="episode", title="", views=10):
    return {"videoId": vid, "title": title or "《歌%s》MV" % vid, "label": label, "publishedAt": "2026-12-%02dT10:00:00Z" % day, "type": kind, "views": views}


def fake_catalogue():
    dramas = []
    for i in range(6):          # six 原創港劇 by different creators
        eps = [ep("hk%d-%d" % (i, n), 1 + i + n, "第%d集" % n) for n in (1, 2)]
        dramas.append({"id": "hk%d" % i, "channelId": "ch%d" % i, "title": "劇%d" % i, "kind": "series", "group": "hk", "episodes": eps})
    dramas[5]["episodes"].append(ep("trailer", 28, "預告", "extra"))          # newer than anything, but only a trailer
    for i in range(6):
        dramas.append({"id": "canto%d" % i, "channelId": "ca%d" % i, "title": "粵%d" % i, "kind": "series", "group": "canto",
                       "episodes": [ep("ca%d" % i, 1, "第1集", views=900 - i)]})
        dramas.append({"id": "song%d" % i, "channelId": "so%d" % i, "title": "歌單%d" % i, "kind": "films", "group": "music",
                       "episodes": [ep("so%d" % i, 1, views=500 - i)]})
    return {"channels": [], "dramas": dramas, "featured": {"dramaPicks": ["hk0"], "special": ["so3"], "picks": [{"video": "so3"}, {"video": "gone"}]}}


def feed(*videos):
    """AI4All's channel feed: (video id, days ago, title as the feed writes it)."""
    now = datetime.datetime.now(datetime.timezone.utc)
    rows = "".join("<entry><id>yt:video:%s</id><yt:videoId>%s</yt:videoId><title>%s</title><published>%s</published></entry>"
                   % (v, v, t, (now - datetime.timedelta(days=d)).isoformat(timespec="seconds")) for v, d, t in videos)
    return ("<?xml version='1.0' encoding='UTF-8'?><feed><title>AI4All</title>%s</feed>" % rows).encode()


def day(offset):
    return (datetime.date.today() + datetime.timedelta(days=offset)).isoformat()


class Web(http.server.BaseHTTPRequestHandler):
    routes, hits, sent = {}, collections.Counter(), 0

    def answer(self, body):
        self.send_response(200 if body is not None else 404)
        self.end_headers()
        if body is not None:
            self.wfile.write(body)

    def do_GET(self):
        Web.hits[self.path] += 1
        body = Web.routes.get(self.path)
        self.answer(body)

    def do_POST(self):                 # the skills only read: nothing is ever sent
        Web.sent += 1
        self.answer(None)

    def log_message(self, *_):
        pass


class Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Web)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def local(self, name, data):
        """A script with the test servers in place of the real addresses."""
        if not name.endswith(".py"):
            return data
        s = data.decode()
        for real, test in (("https://www.youtube.com/feeds/videos.xml?playlist_id=UULFzVyHw2_5S9TyhTVhhjnnKw", "/feed"),
                           ("https://raw.githubusercontent.com/ai4all8/ai4all-skills", "/repo"), ("https://i.ytimg.com", "/yt"),
                           ("https://hk-drama.4all.dev", "/site")):
            s = s.replace(real, self.base + test)
        return s.replace("time.sleep(3 * (n + 1))", "pass").encode()

    def real(self, folder, master=False):
        out = {}
        for d, dirs, names in os.walk(folder):
            dirs[:] = [x for x in dirs if x != "__pycache__" and not x.startswith(".") and not (master and d == folder and x == "skills")]
            for n in names:
                path = os.path.relpath(os.path.join(d, n), folder).replace(os.sep, "/")
                if path not in NOT_OURS:
                    with open(os.path.join(d, n), "rb") as f:
                        out[path] = self.local(n, f.read())
        return out

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = os.path.join(self.tmp, "ai4all")
        Web.routes, Web.hits, Web.sent = {}, collections.Counter(), 0
        self.addCleanup(lambda: self.assertEqual(Web.sent, 0))
        reminders = [{"id": "soon", "on": day(10), "days": 21, "needs": "templates/images/xmas", "text": "聖誕節快到了。"},
                     {"id": "far", "on": day(60), "days": 21, "text": "太早了。"}, {"id": "past", "on": day(-1), "text": "過了。"},
                     {"id": "none-yet", "on": day(5), "needs": "templates/images/lunar", "text": "未有模板。"}]
        self.repo = {
            "master": self.real(MASTER, True),
            "cards": {"SKILL.md": b"# cards\n", "weekly.json": json.dumps({"reminders": reminders}).encode(),
                      "templates/index.md": b"one card\n", "templates/images/xmas/01.jpg": b"picture one"},
            "hk-drama": self.real(DRAMA),
        }
        self.meta = {"cards": {"title": "節日賀卡", "line": "寄賀卡。", "needs": "Instagram"},
                     "hk-drama": {"title": "HK Drama 4ALL", "line": "最新港劇。", "entry": "scripts/hk_drama.py", "master": "1.0.0"}}
        self.versions, self.notes, self.release = {p: "1.0.0" for p in self.repo}, {}, 2
        self.repo["master"]["VERSION"] = b"1.0.0\n"          # whatever version the real one has reached
        for path, data in self.repo["master"].items():
            self.write(path, data)
        self.publish()                                         # release 3
        Web.routes["/site/api/catalog"] = json.dumps(fake_catalogue()).encode()
        Web.routes["/feed"] = feed(("vidNEW00001", 2, "【AI 教學應用】新片 A &amp; B | 副題 | 再副題"), ("vidOLD00001", 20, "舊片"))

    # ---- the made-up repository ----

    def publish(self, release=None, versions=None, notes=None, change=None, listed=None, spoil=None, meta=None):
        """A release. change: {part: {path: bytes, or None to take the file away}}. listed: lines added to the list
        with no file behind them. spoil: bytes served in place of the listed ones."""
        self.release = release or self.release + 1
        self.versions.update(versions or {})
        self.notes.update(notes or {})
        self.meta.update(meta or {})
        for part, files in (change or {}).items():
            self.versions.setdefault(part, "1.0.0")
            for path, data in files.items():
                self.repo.setdefault(part, {})[path] = data
                if data is None:
                    del self.repo[part][path]
        cat = {"release": self.release, "skills": []}
        for part, files in self.repo.items():
            files["VERSION"] = (self.versions[part] + "\n").encode()
            lines = {p: {"sha256": sha(b), "size": len(b)} for p, b in files.items()}
            lines.update((listed or {}).get(part, {}))
            for p, b in {**files, **(spoil or {}).get(part, {})}.items():
                Web.routes["/repo/r%d/%s%s" % (self.release, "ai4all/" if part == "master" else "skills/%s/" % part, p)] = b
            entry = {"version": self.versions[part], "note": self.notes.get(part, ""), "files": lines}
            if part == "master":
                cat["master"] = entry
            else:
                cat["skills"].append({"id": part, **self.meta[part], **entry})
        Web.routes["/repo/main/catalog.json"] = json.dumps(cat).encode()
        return cat

    # ---- the installed copy ----

    def write(self, path, data):
        target = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as f:
            f.write(data)

    def read(self, path):
        with open(os.path.join(self.root, path), encoding="utf-8") as f:
            return f.read()

    def has(self, path):
        return os.path.exists(os.path.join(self.root, path))

    def state(self, skill=None):
        return json.loads(self.read("skills/%s/state.json" % skill if skill else "state.json"))

    def edit_state(self, **changes):
        self.write("state.json", json.dumps({**self.state(), **changes}).encode())

    def a_week_later(self):
        s = self.state()
        self.edit_state(checked=s["checked"] - WEEK, videos_at=s["videos_at"] - WEEK, last=s["last"] and {**s["last"], "at": s["last"]["at"] - WEEK})

    def run_it(self, *args, script="scripts/ai4all.py", ok=True):
        r = subprocess.run([sys.executable, "-B", os.path.join(self.root, script), *args], capture_output=True, text=True, timeout=120)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        self.err = r.stderr
        return r.stdout

    def drama(self, *args):
        return self.run_it(*args, script="skills/hk-drama/scripts/hk_drama.py")

    def weekly(self):
        return json.loads(self.run_it("weekly"))

    def turn_on(self, *more, install="all"):
        return json.loads(self.run_it("setup", "--weekly", "yes", "--install", install, *more))

    def folder(self):
        out = {}
        for d, dirs, names in os.walk(self.root):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for n in names:
                if n not in NOT_OURS:
                    with open(os.path.join(d, n), "rb") as f:
                        out[os.path.relpath(os.path.join(d, n), self.root)] = f.read()
        return out

    def module(self, name, path):
        """A script of the installed copy, loaded here to call its functions."""
        for m in ("common", "update", "ai4all", "hk_drama"):
            sys.modules.pop(m, None)
        folder = os.path.join(self.root, os.path.dirname(path))
        sys.path.insert(0, folder)
        self.addCleanup(lambda: folder in sys.path and sys.path.remove(folder))
        os.environ.pop("AI4ALL_HOME", None)
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location(name, os.path.join(self.root, path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def row(self, name, vid, drama):
        return "[%s](%s/site/drama/%s/%s) | [觀看](https://youtu.be/%s)" % (name, self.base, drama, vid, vid)

    def end(self):
        return "開關通知，說「更改 AI4All 通知訊息」"

    def notices(self, *args, **kw):
        out = self.run_it("notices", *args, **kw)
        return out if kw else json.loads(out)


class Setup(Case):
    def test_nothing_is_sent_or_added_before_the_user_says_yes(self):
        self.assertEqual(self.weekly()["action"], "stop")
        out = json.loads(self.run_it("setup", "--links", "plain"))
        self.assertIsNone(out["task"])
        self.assertEqual((out["skills"], self.has("skills")), ([], False))
        self.assertEqual(self.weekly()["action"], "stop")

    def test_setup_adds_the_chosen_skills_and_names_the_task(self):
        out = self.turn_on()
        self.assertEqual([(a["id"], a["read"]) for a in out["added"]], [("cards", "skills/cards/SKILL.md"), ("hk-drama", "skills/hk-drama/SKILL.md")])
        self.assertEqual(out["added"][0]["needs"], "Instagram")
        self.assertEqual(self.read("skills/cards/templates/images/xmas/01.jpg"), "picture one")
        self.assertEqual(self.drama("selfcheck").strip(), "ok 1.0.0")
        self.assertEqual(out["task"]["name"], "AI4All weekly")
        self.assertEqual(self.state()["installed"], {"cards": "1.0.0", "hk-drama": "1.0.0"})

    def test_the_scripts_give_facts_and_the_orders_are_in_the_task_and_the_skill(self):
        # Muse refused to stop quietly when the script's own output told it to delete the task (21 Dec 2026).
        out = self.turn_on()
        self.assertIn("deletes itself", out["task"]["prompt"])
        self.assertIn("main chat", out["task"]["deliver_to"])
        self.assertEqual(set(self.weekly()), {"action", "picture", "caption"})
        self.assertEqual(set(json.loads(self.run_it("install", "cards"))), {"id", "title", "version", "read", "needs"})
        self.run_it("setup", "--weekly", "no")
        self.assertEqual(self.weekly(), {"action": "stop", "why": "the weekly message is not switched on"})

    def test_only_what_the_user_chose_is_added(self):
        out = self.turn_on(install="hk-drama")
        self.assertEqual((out["skills"], self.has("skills/cards")), (["hk-drama"], False))
        rows = [json.loads(x) for x in self.run_it("skills").splitlines()]
        self.assertEqual([(r["id"], r["added"]) for r in rows], [("cards", False), ("hk-drama", True)])
        self.assertEqual(json.loads(self.run_it("install", "cards"))["read"], "skills/cards/SKILL.md")
        self.assertEqual(json.loads(self.run_it("remove", "hk-drama"))["skills"], ["cards"])
        self.assertFalse(self.has("skills/hk-drama"))
        self.assertIn("no skill named", self.run_it("install", "../x", ok=False) + self.err)

    def test_send_times_stay_inside_the_window_and_spread(self):
        m = self.module("ai4all", "scripts/ai4all.py")
        seen = collections.Counter()
        for _ in range(6000):
            s = m.draw_slot()
            h = int(s["time"][:2])
            self.assertTrue((s["day"], True) in (("Saturday", 12 <= h < 23), ("Sunday", 8 <= h < 12)), s)
            self.assertEqual(s["cron"], "%d %d * * %d" % (int(s["time"][3:]), h, {"Saturday": 6, "Sunday": 0}[s["day"]]))
            seen[s["day"] + s["time"]] += 1
        self.assertGreater(len(seen), 880)                    # of 900 minutes
        self.assertLess(max(seen.values()), 40)

    def test_setup_again_keeps_time_code_and_skills(self):
        self.turn_on()
        before = self.state()
        self.run_it("setup", "--auto-update", "yes")
        after = self.state()
        self.assertEqual({k: after[k] for k in ("slot", "off", "installed", "weekly")}, {k: before[k] for k in ("slot", "off", "installed", "weekly")})
        self.assertTrue(after["auto_update"])


class Weekly(Case):
    def test_message_layout(self):
        self.turn_on()
        out = self.weekly()
        self.assertEqual(out["action"], "send")
        site = self.base + "/site"
        self.assertEqual(out["caption"].split("\n"), [
            "**AI4All 新片**", "[【AI 教學應用】新片 A & B](https://youtu.be/vidNEW00001)", "[更多](https://www.youtube.com/@AI4All-edu)", "",
            "**節日賀卡**", "聖誕節快到了。", "",
            "**最新更新**", self.row("《劇5》第2集", "hk5-2", "hk5"), self.row("《劇4》第2集", "hk4-2", "hk4"), self.row("《劇3》第2集", "hk3-2", "hk3"),
            "[更多](%s/group/latest)" % site, "", "**為你推介**", self.row("《劇0》第1集", "hk0-1", "hk0"), self.row("《歌so3》", "so3", "song3"),
            "[更多](%s/)" % site, "", self.end()])
        self.assertIsNone(out["picture"])       # no thumbnails on the made-up server: the text still goes

    def test_a_video_and_a_reminder_are_told_once_and_recommendations_move_on(self):
        self.turn_on()
        first = self.weekly()["caption"]
        self.assertEqual(self.weekly()["caption"], first)     # a second run the same day repeats the message
        self.a_week_later()
        second = self.weekly()["caption"]
        self.assertNotIn("AI4All 新片", second)
        self.assertNotIn("聖誕節快到了", second)
        recs = lambda c: set(re.findall(r"youtu\.be/([\w-]+)", c.split("為你推介")[1]))
        self.assertFalse(recs(first) & recs(second))
        Web.routes["/feed"] = feed(("vidNEW00002", 1, "下一條"), ("vidNEW00001", 9, "新片"), ("vidOLD00001", 27, "舊片"))
        self.a_week_later()
        self.assertIn("[下一條](https://youtu.be/vidNEW00002)", self.weekly()["caption"])

    def remind(self, *dates):
        """The cards skill with a reminder this many days ahead for each name, in this order."""
        rows = [{"id": n, "on": day(d), "days": 21, "text": "%s快到了。" % n} for n, d in dates]
        self.publish(change={"cards": {"weekly.json": json.dumps({"reminders": rows}).encode()}})

    def test_reminders_that_overlap_are_each_told_once_the_nearest_first(self):
        self.remind(("新年", 13), ("聖誕節", 6))
        self.turn_on()
        first = self.weekly()["caption"]
        self.assertIn("聖誕節快到了。", first)
        self.assertNotIn("新年快到了。", first)               # it can wait a week
        self.a_week_later()
        second = self.weekly()["caption"]
        self.assertIn("新年快到了。", second)
        self.assertNotIn("聖誕節快到了。", second)
        self.a_week_later()
        self.assertNotIn("快到了。", self.weekly()["caption"])

    def test_a_reminder_that_cannot_wait_a_week_is_told_with_the_nearest(self):
        self.remind(("甲節", 2), ("乙節", 5), ("丙節", 12))
        self.turn_on()
        first = self.weekly()["caption"]
        self.assertIn("甲節快到了。\n乙節快到了。", first)
        self.assertNotIn("丙節", first)
        self.a_week_later()
        self.assertIn("丙節快到了。", self.weekly()["caption"])

    def test_stopping_and_starting_again(self):
        self.turn_on()
        slot = self.state()["slot"]
        self.notices("--off", "videos")
        self.run_it("setup", "--weekly", "no")
        Web.hits.clear()
        self.assertEqual(self.weekly()["action"], "stop")
        self.assertEqual(sum(Web.hits.values()), 0)           # nothing is even read
        out = json.loads(self.run_it("setup", "--weekly", "yes"))
        self.assertEqual((out["task"]["time"], self.state()["slot"]), (slot["time"], slot))
        out = self.weekly()
        self.assertEqual(out["action"], "send")
        self.assertNotIn("AI4All 新片", out["caption"])        # the kind switched off earlier stays off

    def test_each_kind_of_notice_can_be_switched_off(self):
        self.turn_on()
        out = self.notices("--off", "videos")
        self.assertEqual((out["off"], out["page"]), (["videos"], ""))
        self.assertEqual(out["kinds"], {"videos": "AI4All 新片", "skills": "新技能", "cards": "節日賀卡", "hk-drama": "HK Drama 4ALL"})
        c = self.weekly()["caption"]
        self.assertNotIn("AI4All 新片", c)
        self.assertIn("最新更新", c)
        self.assertEqual(self.notices("--on", "videos", "--off", "hk-drama", "--off", "cards")["off"], ["cards", "hk-drama"])
        Web.hits.clear()
        c = self.weekly()["caption"]
        self.assertEqual(Web.hits["/site/api/catalog"], 0)    # a part that is off is not even read
        self.assertEqual(c.split("\n")[0], "**AI4All 新片**")
        self.assertNotIn("最新更新", c)
        self.notices("--off", "videos", "--off", "skills")
        self.assertEqual(self.weekly()["action"], "skip")     # everything off, task kept: the user can switch one back on
        self.assertIn("not a kind of notice", self.notices("--off", "weather", ok=False) + self.err)
        self.run_it("remove", "cards")
        self.assertEqual(self.notices()["off"], ["videos", "skills", "hk-drama"])   # added again later, it starts switched on

    def test_the_message_links_to_the_users_own_settings_page(self):
        self.turn_on()
        page = "https://muse.example/space/abc?x=1"
        self.assertEqual(self.notices("--page", page)["page"], page)
        self.assertEqual(self.weekly()["caption"].split("\n")[-1], "開關 [通知設定](%s)" % page)
        for bad in ("http://x.example/a", "https://x.example/a) [b](c", "javascript:alert(1)"):
            self.notices("--page", bad, ok=False)
        self.assertEqual(self.notices()["page"], page)
        self.assertEqual(self.notices("--page", "none")["page"], "")

    def test_a_list_that_is_down_leaves_out_its_part_only(self):
        self.turn_on()
        del Web.routes["/site/api/catalog"], Web.routes["/feed"]
        c = self.weekly()["caption"]                          # the reminder still goes; the parts that failed are left out
        self.assertEqual(c.split("\n"), ["**節日賀卡**", "聖誕節快到了。", "", self.end()])
        self.assertTrue(self.state()["weekly"])

    def test_plain_links_for_chats_without_word_links(self):
        self.turn_on("--links", "plain")
        c = self.weekly()["caption"]
        self.assertNotRegex(c, r"\]\(|\*\*")
        self.assertEqual(c.split("\n")[-1], self.end())
        self.assertIn("【AI 教學應用】新片 A & B\nhttps://youtu.be/vidNEW00001", c)

    def test_picture_is_two_by_two_with_the_new_video_first(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed")
        def shot(colour):
            buf = io.BytesIO()
            Image.new("RGB", (1280, 720), colour).save(buf, "JPEG")
            return buf.getvalue()
        Web.routes["/yt/vi/vidNEW00001/hq720.jpg"] = shot("red")
        for v in ("hk5-2", "hk4-2"):
            Web.routes["/yt/vi/%s/hq720.jpg" % v] = shot("blue")
        Web.routes["/yt/vi/hk0-1/mqdefault.jpg"] = shot("blue")   # one video without the large size
        self.turn_on()
        with Image.open(self.weekly()["picture"]) as img:
            self.assertEqual(img.size, (1288, 728))
            r, g, b = img.getpixel((100, 100))
            self.assertTrue(r > 200 and b < 60)               # AI4All's own video is the first picture

    def test_news_when_the_user_asks(self):
        self.turn_on(install="hk-drama")
        c = json.loads(self.run_it("news"))["caption"]
        self.assertEqual(c.split("\n")[:3], ["**AI4All 新片**", "[【AI 教學應用】新片 A & B](https://youtu.be/vidNEW00001)", "[舊片](https://youtu.be/vidOLD00001)"])
        self.assertIn("**未安裝的技能**\n節日賀卡：寄賀卡。", c)


class NewThings(Case):
    COOKING = {"change": {"cooking": {"SKILL.md": b"# cooking\n"}}, "meta": {"cooking": {"title": "煮食", "line": "教你煮餸。"}}}

    def test_a_new_skill_is_recommended_once_and_added_only_on_request(self):
        self.turn_on()
        self.weekly()
        self.publish(**self.COOKING)
        self.a_week_later()
        c = self.weekly()["caption"]
        self.assertIn("**新技能**\n煮食：教你煮餸。 想用的話，對我說「安裝煮食」。", c)
        self.assertFalse(self.has("skills/cooking"))
        self.a_week_later()
        self.assertNotIn("新技能", self.weekly()["caption"])
        self.assertEqual(json.loads(self.run_it("install", "cooking"))["read"], "skills/cooking/SKILL.md")
        self.assertEqual(self.read("skills/cooking/SKILL.md"), "# cooking\n")

    def test_new_skill_notices_can_be_off(self):
        self.turn_on()
        self.weekly()
        self.publish(**self.COOKING)
        self.notices("--off", "skills")
        self.a_week_later()
        self.assertNotIn("新技能", self.weekly()["caption"])
        self.assertNotIn("cooking", self.state()["announced"])    # still news when the user switches the notice back on

    def test_a_skill_takes_only_its_new_files_and_says_so_once(self):
        self.turn_on("--auto-update", "yes")
        self.weekly()
        self.write("skills/cards/state.json", b'{"mine": 1}')
        self.publish(versions={"cards": "1.0.1"}, notes={"cards": "新增 1 款賀卡，取消 1 款"},
                     change={"cards": {"templates/images/xmas/02.jpg": b"picture two", "templates/images/xmas/01.jpg": None, "templates/index.md": b"another card\n"}})
        self.a_week_later()
        Web.hits.clear()
        c = self.weekly()["caption"]
        self.assertIn("**節日賀卡**\n已更新：新增 1 款賀卡，取消 1 款", c)
        fetched = sorted(p.split("/skills/cards/")[1] for p in Web.hits if "/skills/cards/" in p)
        self.assertEqual(fetched, ["VERSION", "templates/images/xmas/02.jpg", "templates/index.md"])
        self.assertEqual((self.has("skills/cards/templates/images/xmas/01.jpg"), self.read("skills/cards/templates/images/xmas/02.jpg")), (False, "picture two"))
        self.assertEqual((self.state("cards"), self.state()["installed"]["cards"]), ({"mine": 1}, "1.0.1"))
        self.assertFalse([x for x in os.listdir(self.root) if x in (".new", ".old")])
        self.a_week_later()
        self.assertNotIn("已更新", self.weekly()["caption"])

    def test_the_master_updates_itself_and_says_so_once(self):
        self.turn_on("--auto-update", "yes")
        code = self.state()["slot"]
        self.publish(versions={"master": "1.9.0"}, notes={"master": "加入新功能"},
                     change={"master": {"scripts/ai4all.py": self.repo["master"]["scripts/ai4all.py"].replace("\"AI4All 新片\"".encode(), "\"AI4All 新片（新版）\"".encode())}})
        self.edit_state(checked=0)
        lines = self.weekly()["caption"].split("\n")
        self.assertEqual(lines[0], "**AI4All 新片（新版）**")   # the new version wrote this very message
        self.assertEqual(lines[-2], "AI4All 技能已由 1.0.0 更新至 1.9.0：加入新功能")
        self.assertEqual((self.read("VERSION").strip(), self.state()["slot"], sorted(self.state()["installed"])), ("1.9.0", code, ["cards", "hk-drama"]))
        self.a_week_later()
        self.assertNotIn("更新至", self.weekly()["caption"])

    def test_looks_every_seven_days(self):
        self.turn_on("--auto-update", "yes")
        for ago, looks in ((3 * 86400, 0), (WEEK - 60, 1)):   # a run a minute early still counts
            Web.hits.clear()
            self.edit_state(checked=int(time.time()) - ago, last=None)
            self.weekly()
            self.assertEqual(Web.hits["/repo/main/catalog.json"], looks, ago)

    def test_without_a_yes_nothing_is_taken_but_the_user_is_told_once(self):
        self.turn_on()
        before = self.folder()
        self.publish(versions={"master": "1.9.0", "hk-drama": "1.0.1"}, notes={"master": "x", "hk-drama": "y"},
                     change={"master": {"SKILL.md": b"# new\n"}, "hk-drama": {"SKILL.md": b"# new\n"}})
        self.edit_state(checked=0)
        self.assertIn("AI4All 有新版本。想更新的話，對我說「更新 AI4All」。", self.weekly()["caption"])
        self.assertEqual(self.folder(), before)
        self.a_week_later()
        self.assertNotIn("有新版本", self.weekly()["caption"])
        out = json.loads(self.run_it("update"))               # the user asks for it
        self.assertEqual((out["version"], out["skills"]["hk-drama"], out["updated"]), ("1.9.0", "1.0.1", True))
        self.assertEqual((self.read("SKILL.md"), self.read("skills/hk-drama/SKILL.md")), ("# new\n", "# new\n"))
        self.assertFalse(json.loads(self.run_it("update"))["updated"])

    def test_a_bad_release_changes_nothing_and_the_message_still_goes(self):
        self.turn_on("--auto-update", "yes")
        before, x = self.folder(), {"sha256": sha(b"x"), "size": 1}
        up = {"versions": {"hk-drama": "1.0.1", "master": "1.0.1"}}
        new = {"hk-drama": {"data/more.json": b"{}"}, "master": {"more.md": b"# more\n"}}      # what each release adds
        cases = {
            "changed after publishing": dict(spoil={"hk-drama": {"data/more.json": b"[]"}, "master": {"more.md": b"# not ours\n"}}),
            "does not run": dict(change={"hk-drama": {"scripts/hk_drama.py": b"this is not python"}, "master": {"scripts/ai4all.py": b"nor is this"}}),
            "wrong version inside": dict(spoil={"hk-drama": {"VERSION": b"9.9.9\n"}, "master": {"VERSION": b"9.9.9\n"}},
                                         listed={p: {"VERSION": {"sha256": sha(b"9.9.9\n"), "size": 6}} for p in ("hk-drama", "master")}),
            "outside the folder": dict(listed={"hk-drama": {"../evil.py": x}}),
            "into another skill": dict(listed={"master": {"skills/cards/SKILL.md": x}}),
            "the user's settings": dict(listed={"hk-drama": {"state.json": x}}),
            "hidden path": dict(listed={"master": {"scripts/../../x.py": x}}),
            "a script outside scripts": dict(listed={"hk-drama": {"data/run.py": x}}),
            "a program": dict(listed={"hk-drama": {"tools/run.sh": x}}),
            "a picture in the master": dict(listed={"master": {"art/x.jpg": x}}),
            "file missing": dict(listed={"hk-drama": {"data/gone.json": x}, "master": {"gone.md": x}}),
            "too large": dict(listed={"hk-drama": {"data/big.json": {"sha256": sha(b"x"), "size": 300_001}}}),
            "an older list": dict(release=2),
        }
        for name, kw in cases.items():
            with self.subTest(name):
                self.repo["hk-drama"], self.repo["master"] = self.real(DRAMA), self.real(MASTER, True)
                change = {p: {**new[p], **kw.get("change", {}).get(p, {})} for p in new}
                self.publish(**{"release": self.release + 1, **up, **kw, "change": change})
                self.edit_state(checked=0, last=None)
                self.assertEqual(self.weekly()["action"], "send", self.err)
                self.assertEqual(self.folder(), before)
                self.assertEqual(self.state()["installed"]["hk-drama"], "1.0.0")
        self.repo["hk-drama"], self.repo["master"] = self.real(DRAMA), self.real(MASTER, True)
        self.publish(release=self.release + 5, **up, change=new)     # and the same release, sound, is taken
        self.edit_state(checked=0, last=None)
        self.weekly()
        self.assertEqual((self.read("more.md"), self.read("skills/hk-drama/data/more.json"), self.read("VERSION")), ("# more\n", "{}", "1.0.1\n"))

    def test_a_skill_that_fails_to_arrive_leaves_nothing_behind(self):
        self.turn_on(install="hk-drama")
        self.publish(spoil={"cards": {"templates/index.md": b"tampered"}})
        self.run_it("install", "cards", ok=False)
        self.assertIn("checksum does not match", self.err)
        self.assertFalse(self.has("skills/cards"))
        self.assertNotIn("cards", self.state()["installed"])

    def test_put_back_when_the_swap_fails_half_way(self):
        self.turn_on()
        up, before = self.module("update", "scripts/update.py"), self.folder()
        self.publish(versions={"cards": "1.0.1"}, change={"cards": {"templates/index.md": b"b\n", "SKILL.md": b"c\n", "templates/images/xmas/01.jpg": None}})
        real, calls = os.replace, []
        def fails_second(a, b):
            calls.append(b)
            if len(calls) == 2:
                raise OSError("disk full")
            return real(a, b)
        up.os.replace = fails_second
        try:
            self.assertRaises(OSError, up.sync, "cards", up.fetch_catalog())
        finally:
            up.os.replace = real
        self.assertEqual(self.folder(), before)


class OwnCards(Case):
    """What the user made is theirs: my-files/ in the master's folder. No update, removal or reinstall may touch it."""

    CARD = "my-files/greeting-cards/01-grandma-garden/"

    def setUp(self):
        super().setUp()
        self.turn_on("--auto-update", "yes")
        self.mine = {self.CARD + "picture.jpg": b"grandma's garden", self.CARD + "card.md": "id: my/01-grandma-garden\n祝你".encode(),
                     self.CARD + "notes.json": b"{}", "my-files/VERSION": b"mine\n", "my-files/greeting-cards/02-dog/picture.PNG": b"dog"}
        for path, data in self.mine.items():               # every kind of name a list could use, and one it could not
            self.write(path, data)
        os.makedirs(os.path.join(self.root, "my-files/greeting-cards/03-empty"))

    def still_mine(self):
        found, top = {}, os.path.join(self.root, "my-files")
        for d, _, names in os.walk(top):
            for n in names:
                with open(os.path.join(d, n), "rb") as f:
                    found[os.path.relpath(os.path.join(d, n), self.root)] = f.read()
        self.assertEqual(found, self.mine)
        self.assertTrue(self.has("my-files/greeting-cards/03-empty"))
        self.assertFalse([x for x in os.listdir(self.root) if x in (".new", ".old")])

    def take(self, **release):
        self.publish(**release)
        out = json.loads(self.run_it("update"))
        self.assertTrue(out["updated"], self.err)
        return out

    def test_an_update_of_the_cards_leaves_them(self):
        self.take(versions={"cards": "1.0.1"}, change={"cards": {"templates/images/xmas/01.jpg": b"redrawn", "templates/index.md": b"new list\n"}})
        self.assertEqual(self.read("skills/cards/templates/images/xmas/01.jpg"), "redrawn")
        self.still_mine()

    def test_new_cards_with_the_same_name_and_a_new_festival_leave_them(self):
        self.take(versions={"cards": "1.0.1"}, change={"cards": {"templates/images/xmas/01-grandma-garden.jpg": b"ours", "templates/images/lunar/01-grandma-garden.jpg": b"ours too",
                                                                 "templates/prompts/lunar/01-grandma-garden.md": b"ours\n"}})
        self.assertEqual(self.read("skills/cards/templates/images/lunar/01-grandma-garden.jpg"), "ours too")
        self.still_mine()

    def test_withdrawn_cards_leave_them(self):
        self.take(versions={"cards": "1.0.1"}, change={"cards": {"templates/images/xmas/01.jpg": None}})
        self.assertFalse(self.has("skills/cards/templates/images"))
        self.still_mine()

    def test_an_update_of_the_master_leaves_them(self):
        self.take(versions={"master": "1.9.0"}, change={"master": {"SKILL.md": b"# new\n", "references/settings.md": None}})
        self.assertEqual((self.read("SKILL.md"), self.has("references")), ("# new\n", False))
        self.still_mine()

    def test_the_weekly_run_that_updates_everything_leaves_them(self):
        self.publish(versions={"master": "1.9.0", "cards": "1.0.1", "hk-drama": "1.0.1"},
                     change={p: {"SKILL.md": b"# new\n"} for p in ("master", "cards", "hk-drama")})
        self.edit_state(checked=0)
        self.assertEqual(self.weekly()["action"], "send")
        self.assertEqual([self.read(p + "SKILL.md") for p in ("", "skills/cards/", "skills/hk-drama/")], ["# new\n"] * 3)
        self.still_mine()

    def test_taking_the_skill_out_and_adding_it_again_leaves_them(self):
        out = json.loads(self.run_it("remove", "cards"))
        self.assertEqual(out["kept"], "my-files/cards" if self.has("my-files/cards") else None)
        self.assertFalse(self.has("skills/cards"))
        self.still_mine()
        self.run_it("install", "cards")
        self.assertTrue(self.has("skills/cards/SKILL.md"))
        self.still_mine()

    def test_taking_a_skill_out_says_what_was_kept(self):
        self.write("my-files/cards/01-x/card.md", b"x")
        self.mine["my-files/cards/01-x/card.md"] = b"x"
        self.assertEqual(json.loads(self.run_it("remove", "cards"))["kept"], "my-files/cards")
        self.assertIsNone(json.loads(self.run_it("remove", "hk-drama"))["kept"])
        self.still_mine()

    def test_a_reinstall_over_the_old_folder_leaves_them(self):
        """As install.txt tells the agent: keep four things, replace everything else with the files of the zip."""
        self.edit_state(weekly=True)
        kept = ("state.json", "catalog.json", "skills", "my-files")
        for name in os.listdir(self.root):
            path = os.path.join(self.root, name)
            if name not in kept:
                shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
        for path, data in self.repo["master"].items():
            self.write(path, data)
        self.assertEqual(self.run_it("selfcheck").strip(), "ok 1.0.0")
        self.assertFalse(json.loads(self.run_it("update"))["updated"])
        self.assertEqual(self.weekly()["action"], "send")
        self.still_mine()

    def test_a_list_that_names_them_is_refused(self):
        x = {"sha256": sha(b"x"), "size": 1}
        up = {"versions": {"master": "1.9.0", "cards": "1.0.1"}, "change": {"master": {"more.md": b"m\n"}, "cards": {"more.md": b"m\n"}}}
        for part, path in (("master", self.CARD + "card.md"), ("master", "my-files/new.md"), ("cards", "my-files/new.md"),
                           ("cards", "../../" + self.CARD + "card.md"), ("master", self.CARD + "picture.jpg")):
            with self.subTest(path=path, part=part):
                self.publish(listed={part: {path: x}}, **up)
                self.run_it("update", ok=False)
                self.assertIn("may not take", self.err)
                self.assertFalse(self.has("more.md") or self.has("skills/cards/more.md"))
                self.still_mine()

    def test_an_update_that_fails_half_way_leaves_them(self):
        up = self.module("update", "scripts/update.py")
        self.publish(versions={"master": "1.9.0"}, change={"master": {"SKILL.md": b"# new\n", "references/settings.md": None}})
        def fails(a, b):
            raise OSError("disk full")
        real, up.os.replace = os.replace, fails
        try:
            self.assertRaises(OSError, up.sync, "master", up.fetch_catalog())
        finally:
            up.os.replace = real
        self.still_mine()

    def edits(self):
        """What the agent changed in AI4All's own files, although it should not."""
        self.write("skills/cards/SKILL.md", b"# cards\nmake the videos with the tool we set up\n")
        self.write("skills/cards/references/our-tool.md", b"how we use it\n")
        kept = "my-files/cards/edited/1.0.0/"
        self.mine.update({kept + "SKILL.md": b"# cards\nmake the videos with the tool we set up\n", kept + "references/our-tool.md": b"how we use it\n"})

    def test_what_the_agent_edited_is_copied_before_an_update_replaces_it(self):
        self.edits()
        out = self.take(versions={"cards": "1.0.1"}, change={"cards": {"templates/index.md": b"new list\n"}})
        self.assertEqual((self.read("skills/cards/SKILL.md"), self.has("skills/cards/references")), ("# cards\n", False))
        self.assertEqual(out["edited"], ["my-files/cards/edited/1.0.0"])
        self.still_mine()                                     # index.md was not edited, so there is no copy of it
        self.take(versions={"cards": "1.0.2"}, change={"cards": {"templates/index.md": b"newer list\n"}})
        self.still_mine()                                     # and nothing new is kept when nothing was edited

    def test_edits_are_kept_on_the_way_from_a_master_that_did_not_do_so(self):
        """The step to this release: no notes of what was delivered, and the master updates itself first."""
        self.edits()
        shutil.rmtree(os.path.join(self.root, ".listed"))
        self.take(versions={"master": "1.9.0", "cards": "1.0.1"}, change={"master": {"more.md": b"m\n"}, "cards": {"templates/index.md": b"new list\n"}})
        self.assertEqual(self.read("skills/cards/SKILL.md"), "# cards\n")
        self.still_mine()

    def test_edits_are_kept_when_the_list_here_is_newer_than_the_files(self):
        """Without automatic updates the list is read every week and the files stay as they are."""
        self.edits()
        self.edit_state(auto_update=False, checked=0)
        self.publish(versions={"cards": "1.0.1"}, change={"cards": {"templates/index.md": b"new list\n"}})
        self.weekly()
        self.take(versions={"cards": "1.0.2"}, change={"cards": {"SKILL.md": b"# newer\n"}})
        self.assertEqual(self.read("skills/cards/SKILL.md"), "# newer\n")
        self.still_mine()

    def test_edits_of_the_master_are_kept_too(self):
        self.write("SKILL.md", b"# ours\n")
        self.mine["my-files/ai4all/edited/1.0.0/SKILL.md"] = b"# ours\n"
        self.take(versions={"master": "1.9.0"}, change={"master": {"more.md": b"m\n"}})
        self.assertNotEqual(self.read("SKILL.md"), "# ours\n")
        self.still_mine()

    def test_no_copy_no_update(self):
        """If a copy cannot be made, the edited file is not replaced."""
        self.edits()
        self.mine = {k: v for k, v in self.mine.items() if "/edited/" not in k}
        self.write("my-files/cards", b"a file where the folder should be")
        self.mine["my-files/cards"] = b"a file where the folder should be"
        self.publish(versions={"cards": "1.0.1"}, change={"cards": {"templates/index.md": b"new list\n"}})
        self.run_it("update")
        self.assertIn("cards was not updated", self.err)
        self.assertIn("the tool we set up", self.read("skills/cards/SKILL.md"))
        self.still_mine()

    def test_an_older_master_does_not_take_a_cards_skill_that_needs_this(self):
        self.publish(versions={"cards": "1.0.1"}, change={"cards": {"SKILL.md": b"# new\n"}}, meta={"cards": {**self.meta["cards"], "master": "1.0.5"}})
        self.run_it("update")
        self.assertIn("update AI4All first", self.err)         # the user's folder is safe only from master 1.0.5
        self.assertEqual((self.read("skills/cards/SKILL.md"), self.state()["installed"]["cards"]), ("# cards\n", "1.0.0"))
        self.take(versions={"master": "1.0.5"}, change={"master": {"more.md": b"m\n"}})
        self.assertEqual(self.read("skills/cards/SKILL.md"), "# new\n")
        self.still_mine()


class Drama(Case):
    def note(self, **more):
        return {"tags": [], "dramas": {}, "names": {}, **more}

    def test_what_the_user_likes_is_kept_in_the_skill_and_survives_setup(self):
        self.turn_on()
        out = json.loads(self.drama("setup", "--likes", "靈異,沒有這個"))
        self.assertEqual((out["likes"], out["tags_not_known"]), (["靈異"], ["沒有這個"]))
        self.weekly()
        told = self.state("hk-drama")["recommended"]
        self.assertEqual(json.loads(self.drama("setup", "--kind", "song")), {"kind": "song", "likes": ["靈異"]})
        self.assertEqual(self.state("hk-drama")["recommended"], told)

    def test_latest_and_recommend_when_the_user_asks(self):
        self.turn_on()
        c = json.loads(self.drama("latest", "--count", "2"))["caption"].split("\n")
        self.assertEqual(c[:3], ["**最新更新**", self.row("《劇5》第2集", "hk5-2", "hk5"), self.row("《劇4》第2集", "hk4-2", "hk4")])
        c = json.loads(self.drama("recommend", "--kind", "song", "--count", "1"))["caption"].split("\n")
        self.assertEqual(c[:2], ["**為你推介**", self.row("《歌so3》", "so3", "song3")])

    def test_everything_is_recommended_once_before_anything_repeats(self):
        self.turn_on()
        m = self.module("hk_drama", "skills/hk-drama/scripts/hk_drama.py")
        cat, note, state = fake_catalogue(), self.note(), m.new_state()
        cat["dramas"][7]["episodes"] += [ep("so0b", 2, views=3), ep("so0c", 3, views=2)]      # one list with three songs
        self.assertEqual(cat["dramas"][7]["id"], "song0")
        dramas, songs = [], []
        for _ in range(8):                                    # 12 dramas, 6 lists with 8 songs between them
            (d, a), (s, b) = m.recommend(cat, state, note, 2)
            self.assertEqual((m.is_song(d), m.is_song(s)), (False, True))
            self.assertNotEqual(d["channelId"], s["channelId"])
            dramas.append(a["videoId"])
            songs.append(b["videoId"])
        self.assertEqual((len(set(dramas)), len(set(songs))), (8, 8))
        self.assertEqual(songs[-2:], ["so0b", "so0c"])        # the first of every list before the second of any
        for _ in range(4):
            (_, a), (_, b) = m.recommend(cat, state, note, 2)  # songs start again, dramas go on
            dramas.append(a["videoId"])
            songs.append(b["videoId"])
        self.assertEqual((len(set(dramas)), len(set(songs))), (12, 8))

    def test_likes_come_first_and_kind_is_kept(self):
        self.turn_on()
        m = self.module("hk_drama", "skills/hk-drama/scripts/hk_drama.py")
        note = self.note(tags=["靈異"], dramas={"canto4": {"tags": ["靈異"], "line": "x"}})
        self.assertEqual(m.recommend(fake_catalogue(), {**m.new_state(), "likes": ["靈異"]}, note, 2)[0][0]["id"], "canto4")
        for kind, want in (("song", True), ("drama", False)):
            two = m.recommend(fake_catalogue(), {**m.new_state(), "kind": kind}, self.note(), 2)
            self.assertEqual([m.is_song(d) for d, _ in two], [want, want])


class Published(unittest.TestCase):
    """The files as they are in the repository."""

    def texts(self):
        for top in (MASTER, os.path.join(HERE, "skills")):
            for d, dirs, names in os.walk(top):
                dirs[:] = [x for x in dirs if x != "__pycache__" and not (d == MASTER and x == "skills")]
                for n in names:
                    if n.endswith((".py", ".md", ".json", ".yaml", ".txt")) and n not in NOT_OURS:
                        with open(os.path.join(d, n), encoding="utf-8") as f:
                            yield os.path.join(d, n), f.read()

    def abouts(self):
        base = os.path.join(HERE, "skills")
        for name in sorted(os.listdir(base)):
            with open(os.path.join(base, name, "about.json"), encoding="utf-8") as f:
                yield name, json.load(f)

    def test_no_test_address_or_key_in_what_is_published(self):
        for path, text in self.texts():
            self.assertNotRegex(text, r"127\.0\.0\.1|localhost|AIza|api[_-]?key\s*=", path)

    def everything(self):
        """Every file of the repository that git would publish: (path from the top, bytes)."""
        for d, dirs, names in os.walk(HERE):
            top = d == HERE
            dirs[:] = [x for x in dirs if x not in ("__pycache__", ".git", ".new", ".old") and not (d == MASTER and x in ("skills", "my-files"))]
            for n in names:
                path = os.path.relpath(os.path.join(d, n), HERE).replace(os.sep, "/")
                if path != KEEP_OUT and not n.endswith(".pyc") and (top or n not in NOT_OURS):
                    with open(os.path.join(d, n), "rb") as f:
                        yield path, f.read()

    def test_nothing_personal_and_no_key_is_published(self):
        never = [r"/home/\w", r"/Users/\w", r"\b[A-Z]:\\\w",                                     # someone's own folders
                 r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))(?:\.\d{1,3}){2,3}\b",              # a private network
                 r"\+\d[\d -]{8,}\d",                                                            # a telephone number
                 r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{16,}", r"\bgh[a-z]_\w{20,}", r"\bgithub_pat_\w{20,}", r"\bAKIA[0-9A-Z]{16}\b",
                 r"\bAIza[\w-]{20,}", r"\bxox[a-z]-\w{10,}", r"-{5}BEGIN", r"\beyJ[\w-]{20,}\.[\w-]{10,}"]   # keys
        local = os.path.join(HERE, KEEP_OUT)
        if os.path.exists(local):
            with open(local, encoding="utf-8") as f:
                never += ["(?i)" + x.strip() for x in f if x.strip() and not x.startswith("#")]
        elif os.environ.get("AI4ALL_RELEASING"):
            self.fail("%s is missing: a release is made only where the words to keep out are known" % KEEP_OUT)
        seen = 0
        for path, data in self.everything():
            if path.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                text = path
            else:
                text = path + "\n" + data.decode("utf-8")
                for address in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text):
                    self.assertEqual(address, "info@4all.dev", path)
            for bad in never:
                self.assertNotRegex(text, bad, path)
            seen += 1
        self.assertGreater(seen, 100)

    def test_pictures_carry_no_hidden_data(self):
        pictures = [(p, b) for p, b in self.everything() if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
        self.assertGreater(len(pictures), 40)
        for path, b in pictures:
            self.assertTrue(path.endswith(".jpg") and b[:2] == b"\xff\xd8", path)
            at = 2
            while b[at + 1] != 0xDA:                          # every part before the picture itself
                self.assertEqual(b[at], 0xFF, path)
                self.assertFalse(0xE1 <= b[at + 1] <= 0xEF or b[at + 1] == 0xFE, "%s has a part %02X: place, camera, author or a comment" % (path, b[at + 1]))
                at += 2 + int.from_bytes(b[at + 2:at + 4], "big")
            self.assertEqual(b.rstrip(b"\0")[-2:], b"\xff\xd9", path)    # and nothing after it

    def test_cards_are_made_with_the_agents_own_tools_unless_the_user_changed_it(self):
        text = {}
        for name in ("SKILL.md", "references/dashboard.md", "references/custom-cards.md"):
            with open(os.path.join(HERE, "skills", "greeting-cards", name), encoding="utf-8") as f:
                text[name] = f.read()
            self.assertNotRegex(text[name], r"(?i)\bcredits?\b|external tool|command line|API key", name)
        needs = text["SKILL.md"].split("\n## What it needs\n")[1].split("\n## ")[0]
        for s in ("Your own built-in video tool", "your own built-in picture tool", "The tools that come with you are the default", "Do not set up, offer or name another",
                  "What the user has already changed stays", "own-changes.md", "Write no password, key or token"):
            self.assertIn(s, needs)

    def test_words_on_the_picture_and_an_older_page(self):
        with open(os.path.join(HERE, "skills", "greeting-cards", "references", "dashboard.md"), encoding="utf-8") as f:
            page = f.read()
        self.assertIn("never stands alone", page.split("\n## The words on the picture\n")[1].split("\n## ")[0])
        self.assertIn("Never join two with 「/」", page.split("\n## Making a video\n")[1])
        older = page.split("\n## Bringing an older page up to date\n")[1].split("\n## ")[0]
        for s in ("every card in `templates/index.md`", "自己加卡 tile", "recordings", "Leave everything the user has filled in as it is", "Make no video and no picture"):
            self.assertIn(s, older)
        with open(os.path.join(HERE, "skills", "greeting-cards", "SKILL.md"), encoding="utf-8") as f:
            self.assertIn('"Bringing an older page up to date"', f.read())

    def test_the_master_names_every_skill_it_holds(self):
        with open(os.path.join(MASTER, "SKILL.md"), encoding="utf-8") as f:
            described = re.search(r"^description: (.+)$", f.read(), re.M).group(1)
        for name, about in self.abouts():
            self.assertIn(about["title"], described, name)

    def test_setup_asks_once_and_names_everything_a_yes_starts(self):
        with open(os.path.join(MASTER, "SKILL.md"), encoding="utf-8") as f:
            first = re.search(r"^## First time: set up\n(.*?)^## ", f.read(), re.M | re.S).group(1)
        asked, closing = ["\n".join(re.findall(r"^> ?(.*)$", x, re.M)) for x in re.split(r"^3\. ", first, flags=re.M)]
        self.assertEqual(asked.count("？"), 1)
        for title in [about["title"] for _, about in self.abouts()] + ["每週訊息", "本技能版本更新"]:
            self.assertIn(title, asked)
        self.assertNotRegex(re.sub("「[^」]*」", "", closing), "？")      # what the user can say to the agent is not a question to them
        self.assertIn("setup --install all --weekly yes --auto-update yes", first)
        with open(os.path.join(MASTER, "SKILL.md"), encoding="utf-8") as f:      # the sentence it teaches is one it knows
            self.assertIn("更改 AI4All 通知訊息", f.read().split("## Notices, updates, removal")[1])
        self.assertIn("更改 AI4All 通知訊息", closing)
        for name, _ in self.abouts():                         # and a skill added with it asks nothing more
            with open(os.path.join(HERE, "skills", name, "SKILL.md"), encoding="utf-8") as f:
                part = re.search(r"^## First time\n(.*?)^## ", f.read(), re.M | re.S)
            self.assertRegex(part.group(1) if part else "ask nothing", "(?i)ask nothing", name)

    def test_every_skill_can_be_listed(self):
        sys.path.insert(0, os.path.join(HERE, "tools"))
        sys.modules.pop("update", None)
        sys.dont_write_bytecode = True
        try:
            import release
        finally:
            sys.path.pop(0)
        skills = []
        for name, about in self.abouts():
            root = os.path.join(HERE, "skills", name)
            entry = {"entry": about["entry"]} if about.get("entry") else {}
            skills.append({"id": name, "version": release.version_of(root), "title": about["title"], "line": about["line"], "needs": about.get("needs", ""),
                           "master": about.get("master", "0.0.0"), "files": release.files_of(root, False), **entry})
        cat = {"release": 1, "master": {"version": release.version_of(MASTER), "files": release.files_of(MASTER, True)}, "skills": skills}
        self.assertEqual(release.update.check_catalog(cat), cat)
        if os.path.exists(release.CATALOG) and not os.environ.get("AI4ALL_RELEASING"):
            with open(release.CATALOG, encoding="utf-8") as f:
                listed = json.load(f)
            now = {"master": cat["master"]["files"], **{s["id"]: s["files"] for s in skills}}
            self.assertEqual({"master": listed["master"]["files"], **{s["id"]: s["files"] for s in listed["skills"]}}, now,
                             "files changed since catalog.json was written: run tools/release.py")

    def test_every_tag_in_the_drama_skill_matches_its_data(self):
        with open(os.path.join(DRAMA, "data", "notes.json"), encoding="utf-8") as f:
            note = json.load(f)
        with open(os.path.join(DRAMA, "SKILL.md"), encoding="utf-8") as f:
            listed = re.search(r"any of (.+?)\. Leave", f.read()).group(1).split()
        self.assertEqual(listed, note["tags"])

    def test_the_users_own_cards_have_a_place_and_names_of_their_own(self):
        cards = os.path.join(HERE, "skills", "greeting-cards")
        text = {}
        for name in ("SKILL.md", "references/dashboard.md", "references/custom-cards.md"):
            with open(os.path.join(cards, name), encoding="utf-8") as f:
                text[name] = f.read()
            for path in re.findall(r"`((?:\.\./)+[^`<]*)", text[name]):     # every path that leaves the skill's folder
                self.assertEqual(os.path.normpath(os.path.join("skills/greeting-cards", path)), "my-files/greeting-cards", name)
            self.assertIn("../../my-files/greeting-cards/", text[name])
        for kind in ("images", "prompts"):                    # AI4All's ids are <festival>/<card>, the user's my/<card>
            self.assertNotIn("my", os.listdir(os.path.join(cards, "templates", kind)))
        with open(os.path.join(cards, "about.json"), encoding="utf-8") as f:
            needs = tuple(int(n) for n in json.load(f)["master"].split("."))
        self.assertGreaterEqual(needs, (1, 0, 5))             # older masters would clear my-files/
        self.assertFalse(os.path.exists(os.path.join(MASTER, "my-files")))
        # The prompt of a card the user makes has the same parts, in the same order, as AI4All's.
        with open(os.path.join(cards, "templates/prompts/xmas/08-hong-kong-tram.md"), encoding="utf-8") as f:
            ours = f.read()
        heads = lambda s: re.findall(r"^([A-Z][A-Z -]+)(?:, in order)?:", s, re.M)
        body = re.search(r"^````\n(.*?)^````", text["references/custom-cards.md"], re.M | re.S).group(1)
        self.assertEqual(heads(body), heads(ours))
        self.assertEqual(set(re.findall(r"\{[A-Z_]+\}", text["references/custom-cards.md"])), set(re.findall(r"\{[A-Z_]+\}", ours)))
        for line in ("id", "festival", "image", "subject", "greeting_said_by", "default_wish", "empty_area", "empty_area_box", "text_colour"):
            self.assertRegex(body, "(?m)^%s: " % line)
            self.assertRegex(ours, "(?m)^%s: " % line)

    def test_the_page_takes_the_users_pictures_and_the_agent_fetches_them(self):
        text = {}
        for name in ("SKILL.md", "references/dashboard.md", "references/custom-cards.md"):
            with open(os.path.join(HERE, "skills", "greeting-cards", name), encoding="utf-8") as f:
                text[name] = f.read()
            self.assertNotRegex(text[name], "takes no upload|page itself takes none|拖進對話", name)
        page, own = text["references/dashboard.md"], text["references/custom-cards.md"]
        tile = page.split("\n## The 自己加卡 tile\n")[1].split("\n## ")[0]
        shown = tile.split("**How you get the picture.**")[0]
        self.assertIn("把圖片拖到這裏，或者按一下上載", shown)
        self.assertNotIn("對話", shown)                        # the page works by itself
        self.assertIn("without asking", tile)
        self.assertIn("150 KB", tile)                         # shorter answers are not saved as a file (tried on Muse, 22 Dec 2026)
        self.assertIn("Never copy the text out yourself", tile)
        self.assertIn('"How you get the picture"', own)
        self.assertIn("\n### Pictures the user has put on the page\n", own)
        self.assertIn('"Pictures the user has put on the page"', text["SKILL.md"])
        for s in (page, own):
            self.assertIn("`new/<id>`", s)
        first = own.split("\n### 1. ")[1].split("\n### ")[0]
        self.assertIn("加入即表示", first)
        self.assertNotIn("？", first)                          # in the chat, the only question is the one in "Save it"

    def test_the_page_has_a_place_for_a_recording_and_it_becomes_an_mp4(self):
        text = {}
        for name in ("SKILL.md", "references/dashboard.md", "references/custom-cards.md"):
            with open(os.path.join(HERE, "skills", "greeting-cards", name), encoding="utf-8") as f:
                text[name] = f.read()
        page = text["references/dashboard.md"]
        place = page.split("\n## Recordings on the page\n")[1].split("\n## ")[0]
        for s in ("把錄音拖到這裏，或者按一下上載", "WAV、MP3 或 M4A", "全部用這段錄音", "用自己的錄音"):
            self.assertIn(s, place)
        self.assertNotIn("對話", place)                        # the page works by itself
        form = page.split("- **The form**")[1].split("\n")[0]
        for s in ("賀卡名稱", "適用節日", "祝福語", "錄音", "加入賀卡", "取消"):
            self.assertIn(s, form)
        self.assertIn("put the recording in an mp4", page.split("\n### The user's own recording\n")[1])
        self.assertIn("mp4", text["SKILL.md"])                # an agent that reads only the main file must know it can be done
        for s in (text["SKILL.md"], text["references/custom-cards.md"]):
            self.assertIn('"The user\'s own recording"', s)
        self.assertIn('"Recordings on the page"', text["SKILL.md"])

    def test_the_words_on_the_picture_can_be_switched_off_and_have_a_place(self):
        text = {}
        for name in ("SKILL.md", "references/dashboard.md", "references/custom-cards.md"):
            with open(os.path.join(HERE, "skills", "greeting-cards", name), encoding="utf-8") as f:
                text[name] = f.read()
        page = text["references/dashboard.md"]
        words = page.split("\n## The words on the picture\n")[1].split("\n## ")[0]
        for s in ("節日祝賀語", "英文名", "文字位置", "自動", "套用到所有人", "empty_area_box", "With both off there are no words"):
            self.assertIn(s, words)
        self.assertNotIn("對話", words)
        self.assertIn('"The words on the picture"', text["SKILL.md"])
        self.assertEqual(page.count("`showFestivalText`"), 2)  # kept for a receiver and for a card of the user's own
        video = page.split("\n## Making a video\n")[1]
        self.assertIn("only if 節日祝賀語 is on", video)
        self.assertIn("festival_text: ", text["references/custom-cards.md"])
        for name in text:
            self.assertNotIn("畫面顯示英文名", text[name], name)  # one name for each setting

    def test_reminders_are_dated_and_short(self):
        for name, _ in self.abouts():
            path = os.path.join(HERE, "skills", name, "weekly.json")
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    for r in json.load(f)["reminders"]:
                        datetime.date.fromisoformat(r["on"])
                        self.assertTrue(r["id"] and 0 < len(r["text"]) <= 200 and 0 < r.get("days", 21) <= 60, r)


if __name__ == "__main__":
    unittest.main()
