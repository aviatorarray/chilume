"""python tools/test_site.py"""
import json, re, subprocess, sys, tempfile, unittest
from html.parser import HTMLParser
from pathlib import Path

import build, names, sync

ROOT = build.ROOT


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.links += [a[k] for k in ("href", "src") if a.get(k)]
        if a.get("id"):
            self.ids.add(a["id"])


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out, cls.items, cls.shorts = build.make()

    def test_every_public_video_is_on_the_site(self):
        home, shorts = self.out["index.html"], self.out["shorts/index.html"]
        for i in self.items:
            self.assertIn(f'href="songs/{i["slug"]}/"', home)
            self.assertIn(f"youtu.be/{i['id']}", self.out[f"songs/{i['slug']}/index.html"])
        for s in self.shorts:
            self.assertIn(f"/shorts/{s['id']}", shorts)
        self.assertEqual(len(self.items) + len(self.shorts), len(build.read_json("videos.json")))

    def test_links_inside_the_site_lead_somewhere(self):
        pages = {}
        for path, text in self.out.items():
            if path.endswith(".html"):
                pages[path] = Links()
                pages[path].feed(text)
        for path, page in pages.items():
            for link in page.links:
                if re.match(r"https?:", link):
                    continue
                file, _, mark = link.partition("#")
                target = (ROOT / path).parent.joinpath(file).resolve() if file else ROOT / path
                rel = target.relative_to(ROOT).as_posix()
                if not file or file.endswith("/"):
                    rel = path if not file else ("index.html" if rel == "." else rel + "/index.html")
                self.assertTrue(rel in self.out or (ROOT / rel).is_file(), f"{path}: {link}")
                if mark:
                    self.assertIn(mark, pages[rel].ids, f"{path}: {link}")

    def test_old_address_still_works(self):
        self.assertIn("songs/karpuraarati/index.html", self.out)

    def test_no_autoplay_and_no_ai_line(self):
        for path, text in self.out.items():
            self.assertNotIn("autoplay", text, path)
            self.assertNotRegex(text, r"\bAI\b.{0,40}(ರಚಿಸ|created|generated)", path)

    def test_lyrics_need_a_source(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.txt"
            f.write_text("ಹಾಡು\n\nಪದ", encoding="utf-8")
            with self.assertRaises(SystemExit):
                build.read_lyrics(f)
            f.write_text("source: singer\n\n[ಪ]\nಒಂದು\nಎರಡು\n\nಮೂರು\n", encoding="utf-8")
            self.assertEqual(build.read_lyrics(f), [("ಪ", ["ಒಂದು", "ಎರಡು"]), ("", ["ಮೂರು"])])

    def test_new_video_gets_a_name_and_category(self):
        t = "Chilume | ಶಿವನ ಹೊಸ ಹಾಡು | Shiva Song | ಚಂದ್ರಕಲಾ ಜೆ ಐಲಿ"
        self.assertEqual((names.kannada_name(t), names.category(t)), ("ಶಿವನ ಹೊಸ ಹಾಡು", "SH"))

    def test_sync_keeps_a_video_the_lists_skipped_and_drops_a_private_one(self):
        def video(i, privacy="public"):
            return {"id": i, "status": {"privacyStatus": privacy}, "contentDetails": {"duration": "PT1M5S"},
                    "snippet": {"title": i, "publishedAt": "2026-01-01T00:00:00Z", "liveBroadcastContent": "none"}}
        real = sync.playlist, sync.get
        sync.playlist = lambda p: {"UU": ["a", "a"], "UUSH": ["s"]}.get(p, [])
        sync.get = lambda path, **k: {"items": [video(i, "private" if i == "gone" else "public") for i in k["id"].split(",")]}
        try:
            got = {v["id"]: v for v in sync.fetch([{"id": "skipped"}, {"id": "gone"}])}
        finally:
            sync.playlist, sync.get = real
        self.assertEqual(set(got), {"a", "s", "skipped"})
        self.assertTrue(got["s"]["short"])
        self.assertEqual(got["a"]["seconds"], 65)

    def test_hook(self):
        def run(event, path):
            return subprocess.run([sys.executable, str(ROOT / ".claude/hooks/pages.py")], capture_output=True, text=True, encoding="utf-8",
                                  input=json.dumps({"hook_event_name": event, "tool_input": {"file_path": str(ROOT / path)}})).returncode
        self.assertEqual(run("PreToolUse", "songs/karpuraarati/index.html"), 2)
        self.assertEqual(run("PreToolUse", "lyrics/abc.txt"), 0)
        self.assertEqual(run("PostToolUse", "README.md"), 0)


if __name__ == "__main__":
    unittest.main()
