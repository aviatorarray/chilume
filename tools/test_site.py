"""python tools/test_site.py"""
import json, re, subprocess, sys, tempfile, unittest
from html.parser import HTMLParser
from pathlib import Path

import build, names, sync
from roman import roman_line, roman_name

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

    def test_every_long_video_is_on_the_site_and_no_shorts_page(self):
        folders = {c[0]: c[3] for c in build.read_json("categories.json")}
        for i in self.items:
            self.assertIn(f'href="../../{i["url"]}"', self.out[f"songs/{folders[i['cat']]}/index.html"])
            self.assertIn(f"youtu.be/{i['id']}", self.out[f"{i['url']}index.html"])
        self.assertEqual([u for p, u in self.out.items() if 'href="shorts/"' in u or 'class="shorts"' in u], [])
        self.assertNotIn("shorts/", self.out["sitemap.xml"])
        self.assertEqual(len(self.items) + len(self.shorts), len(build.read_json("videos.json")))

    def test_links_inside_the_site_lead_somewhere(self):
        pages = {}
        for path, text in self.out.items():
            if path.endswith(".html"):
                pages[path] = Links()
                pages[path].feed(text)
        for path, page in pages.items():
            for link in page.links:
                if re.match(r"https?:|mailto:", link):
                    continue
                file, _, mark = link.partition("#")
                target = (ROOT / path).parent.joinpath(file).resolve() if file else ROOT / path
                rel = target.relative_to(ROOT).as_posix()
                if not file or file.endswith("/"):
                    rel = path if not file else ("index.html" if rel == "." else rel + "/index.html")
                self.assertTrue(rel in self.out or (ROOT / rel).is_file(), f"{path}: {link}")
                if mark:
                    self.assertIn(mark, pages[rel].ids, f"{path}: {link}")

    def test_every_page_has_both_languages(self):
        real = {p for p, t in self.out.items() if p.endswith(".html") and 'http-equiv="refresh"' not in t}
        english = {p for p in real if p.startswith("en/")}
        self.assertEqual({p[3:] for p in english}, real - english)
        for p in english:
            text = re.sub(r'<(\w+)[^>]*lang="kn"[^>]*>.*?</\1>', "", self.out[p])
            self.assertIsNone(re.search("[\u0C80-\u0CFF]+", text), p)

    def test_layout_reaches_every_section(self):
        plan = build.read_json("layout.json")
        self.assertEqual(len(plan["days"]), 7)
        self.assertEqual(sorted(c for d in plan["doors"] for c in d[5]), sorted(c[0] for c in build.read_json("categories.json")))
        halls = self.out["shlokas/index.html"] + self.out["stories/index.html"]
        for i in self.items:
            if i["cat"] in plan["doors"][1][5] + plan["doors"][2][5]:
                self.assertIn(f'href="../{i["url"]}"', halls)

    def test_book_contact(self):
        for p in ("index.html", "books/index.html", "about/index.html"):
            for lang in ("", "en/"):
                self.assertIn(f"https://wa.me/91{build.PHONE}?text=", self.out[lang + p])
                self.assertIn(f"mailto:{build.EMAIL}", self.out[lang + p])

    def test_kannada_in_english_letters(self):
        self.assertEqual(roman_name("ಶ್ರೀ ವಿಶ್ವನಾಥ ಬಂದ"), "Sri Vishvanatha Banda")
        self.assertEqual(roman_line("ಅಂಬಾ ಜ್ಞಾನ ೧"), "Amba jnana 1")

    def test_old_address_still_works(self):
        self.assertIn("url=https://aviatorarray.github.io/chilume/songs/shiva/karpuraarati/", self.out["songs/karpuraarati/index.html"])

    def test_search_finds_every_song(self):
        rows = json.loads(self.out["songs/search.json"])
        self.assertEqual(len(rows), len(self.items))
        for r in rows:
            self.assertIn(f"songs/{r[1]}index.html", self.out)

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
        self.assertEqual(run("PreToolUse", "en/index.html"), 2)
        self.assertEqual(run("PreToolUse", "books/index.html"), 2)
        self.assertEqual(run("PreToolUse", "lyrics/abc.txt"), 0)
        self.assertEqual(run("PostToolUse", "README.md"), 0)


if __name__ == "__main__":
    unittest.main()
