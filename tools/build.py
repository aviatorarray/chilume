"""Build every page of the songbook from data/ and lyrics/.

python tools/build.py            write the pages
python tools/build.py --check    change nothing; fail if the pages or the data are wrong
python tools/build.py --missing  list the songs that still need lyrics
"""
import json, re, shutil, sys
from html import escape
from pathlib import Path

import names

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://aviatorarray.github.io/chilume-songbook/"
CHANNEL = "https://www.youtube.com/@chilumeKannada"
SINGER = "ಚಂದ್ರಕಲಾ ಜೆ ಐಲಿ"
TALK = {"SP", "CH", "LL"}  # not songs: never listed as needing lyrics


def read_json(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def read_lyrics(path):
    head, _, body = path.read_text(encoding="utf-8").replace("\r\n", "\n").partition("\n\n")
    if not re.match(r"source: \S", head):
        sys.exit(f"{path.name}: the first line must say where the words came from, as 'source: ...'")
    verses = []
    for block in re.split(r"\n\s*\n", body.strip()):
        lines = [x.strip() for x in block.splitlines() if x.strip()]
        label = lines.pop(0)[1:-1] if lines and re.fullmatch(r"\[.*\]", lines[0]) else ""
        if not lines:
            sys.exit(f"{path.name}: a verse has no words")
        verses.append((label, lines))
    return verses


def load():
    cats, songs, feat = read_json("categories.json"), read_json("songs.json"), read_json("featured.json")
    codes, items, shorts = {c[0] for c in cats}, [], []
    for v in read_json("videos.json"):
        own = songs.get(v["id"], {})
        if v["short"]:
            shorts.append({**v, "name": own.get("name") or names.short_name(v["title"])})
            continue
        name = own.get("name") or names.kannada_name(v["title"]) or v["title"]
        cat = own.get("cat") or names.category(v["title"])
        if cat not in codes:
            sys.exit(f"{v['id']}: unknown category {cat}")
        words = ROOT / "lyrics" / f"{v['id']}.txt"
        items.append({**v, "name": name, "cat": cat, "slug": own.get("slug", v["id"]),
                      "lyrics": read_lyrics(words) if words.exists() else None})
    ids = {i["id"] for i in items}
    for f in (ROOT / "lyrics").glob("*.txt"):
        if f.stem not in ids:
            sys.exit(f"lyrics/{f.name}: no public long video has this id")
    if len({i["slug"].lower() for i in items}) != len(items):
        sys.exit("Two songs have the same page address")
    return cats, items, shorts, [f for f in feat if f in ids]


def clock(s):
    h, m, s = s // 3600, s // 60 % 60, s % 60
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def page(up, path, title, about, main, image=SITE + "assets/chilume.jpg", extra="", here=""):
    def link(to, text):
        return f'<a href="{up + to or "./"}"{" aria-current=page" if here == to else ""}>{text}</a>'
    t, a = escape(title), escape(about)
    return f"""<!DOCTYPE html>
<html lang="kn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{a}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{a}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{image}">
<meta name="theme-color" content="#140b05">
<link rel="icon" href="{up}assets/chilume.jpg">
<link rel="stylesheet" href="{up}assets/site.css">
{extra}</head>
<body>
<div class="band night top"><nav class="in"><a class="brand" href="{up or './'}">ಚಿಲುಮೆ</a><span>{link('', 'ಹಾಡುಗಳು')}{link('shorts/', 'ಶಾರ್ಟ್ಸ್')}<a href="{CHANNEL}">YouTube</a></span></nav></div>
<main>
{main}
</main>
<footer class="band night"><div class="in">
  <p>ಚಿಲುಮೆ {SINGER}, ಗಂಗಾವತಿ</p>
  <p lang="en">Songs by Chilume Chandrakala J Ayli. <a href="{CHANNEL}">Chilume on YouTube</a></p>
</div></footer>
<script src="{up}assets/site.js"></script>
</body>
</html>
"""


def row(i, up, en=""):
    tag = '<em>ಸಾಹಿತ್ಯ ಸಹಿತ</em>' if i["lyrics"] else ""
    find = escape(f"{i['name']} {i['title']} {en}".lower())
    return (f'<li data-cat="{i["cat"]}" data-find="{find}"{" data-words" if i["lyrics"] else ""}><a href="{up}songs/{i["slug"]}/">'
            f'<img src="https://i.ytimg.com/vi/{i["id"]}/mqdefault.jpg" alt="" width="320" height="180" loading="lazy">'
            f'<span>{escape(i["name"])}<small>{clock(i["seconds"])} {tag}</small></span></a></li>')


def home(cats, items, shorts, feat):
    by = {i["id"]: i for i in items}
    groups, chips = [], []
    for code, kn, en in cats:
        mine = sorted((i for i in items if i["cat"] == code), key=lambda i: i["lyrics"] is None)
        if not mine:
            continue
        chips.append(f'<a class="chip" href="#{code}">{kn} <small>{len(mine)}</small></a>')
        groups.append(f'<section class="group" id="{code}"><h2>{kn}</h2>\n<p lang="en">{en}</p>\n<ul class="songs">\n'
                      + "\n".join(row(i, "", f"{kn} {en}") for i in mine) + "\n</ul></section>")
    main = f"""<section class="band night hero"><div class="in">
  <div><h1>ಹಾಡು ಕೇಳಿ, ಸಾಹಿತ್ಯ ನೋಡಿ, ಕಲಿತು ಹಾಡಿ</h1>
    <p>{SINGER} ಅವರ ಕನ್ನಡ ಭಕ್ತಿಗೀತೆ ಮತ್ತು ಜಾನಪದ ಹಾಡುಗಳು.</p>
    <p lang="en">Kannada devotional and folk songs to listen to and sing along.</p></div>
  <img class="portrait" src="assets/chilume.jpg" alt="ಚಿಲುಮೆ {SINGER}" width="600" height="600">
</div></section>
<section class="band" id="list"><div class="in">
  <div class="find" hidden><label for="q">ಹಾಡು ಹುಡುಕಿ <span lang="en">(Kannada or English)</span></label>
    <input id="q" type="search" autocomplete="off" placeholder="ಶಿವ, ಜೋಗುಳ, lakshmi">
    <label class="tick"><input id="words" type="checkbox"> ಸಾಹಿತ್ಯ ಇರುವ ಹಾಡುಗಳು ಮಾತ್ರ</label>
    <p id="count" role="status"></p></div>
  <nav class="chips" aria-label="ವಿಭಾಗಗಳು">{''.join(chips)}<a class="chip" href="shorts/">ಶಾರ್ಟ್ಸ್ <small>{len(shorts)}</small></a></nav>
  <section class="group" id="popular"><h2>ಜನಪ್ರಿಯ ಹಾಡುಗಳು</h2>
<ul class="songs">
{chr(10).join(row(by[f], "") for f in feat)}
</ul></section>
{chr(10).join(groups)}
</div></section>"""
    return page("", "", "ಚಿಲುಮೆ ಹಾಡುಗಳು | Chilume Kannada songs with lyrics",
                f"{SINGER} ಅವರ ಕನ್ನಡ ಭಕ್ತಿಗೀತೆ, ಜಾನಪದ ಹಾಡು ಮತ್ತು ಸ್ತೋತ್ರಗಳು: {len(items)} ವಿಡಿಯೋಗಳು.", main)


def song(i, cats, items):
    kn, en = next((c[1], c[2]) for c in cats if c[0] == i["cat"])
    mates = [x for x in items if x["cat"] == i["cat"]]
    at = mates.index(i)
    more = (mates[at + 1:] + mates[:at])[:6]
    name, vid = escape(i["name"]), i["id"]
    if i["lyrics"]:
        verses = "\n".join(f'  <div class="verse"><b>{escape(l)}</b><p>{"<br>".join(map(escape, v))}</p></div>' for l, v in i["lyrics"])
        words = f"""<section class="band lyrics"><div class="in">
  <header><h2>ಸಾಹಿತ್ಯ</h2>
    <div class="row"><button class="btn plain" data-step="-3" aria-label="ಅಕ್ಷರ ಚಿಕ್ಕದು">ಅ−</button><button class="btn plain" data-step="3" aria-label="ಅಕ್ಷರ ದೊಡ್ಡದು">ಅ+</button></div>
  </header>
{verses}
</div></section>
"""
    elif i["cat"] not in TALK:
        words = '<section class="band lyrics"><div class="in"><h2>ಸಾಹಿತ್ಯ</h2><p>ಈ ಹಾಡಿನ ಸಾಹಿತ್ಯವನ್ನು ಇನ್ನೂ ಸೇರಿಸಿಲ್ಲ.</p></div></section>\n'
    else:
        words = ""
    main = f"""<section class="band night hero"><div class="in">
  <div class="player">
    <iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{name}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>
  </div>
  <div>
    <h1>{name}</h1>
    <p><a href="../../#{i['cat']}">{kn}</a></p>
    <p>ಚಿಲುಮೆ {SINGER}</p>
    <p lang="en">{en}, by Chandrakala J Ayli</p>
    <div class="row"><a class="btn" href="https://youtu.be/{vid}">YouTube ನಲ್ಲಿ ನೋಡಿ</a><a class="btn line" id="share" href="https://wa.me/">WhatsApp ನಲ್ಲಿ ಕಳುಹಿಸಿ</a></div>
  </div>
</div></section>
{words}<section class="band"><div class="in"><h2>ಇನ್ನಷ್ಟು: {kn}</h2>
<ul class="songs">
{chr(10).join(row(x, "../../") for x in more)}
</ul></div></section>"""
    title = f"{i['name']} {'ಸಾಹಿತ್ಯ ' if i['lyrics'] else ''}| {en} | Chilume"
    about = f"{i['name']}: {'ವಿಡಿಯೋ ಮತ್ತು ಪೂರ್ಣ ಸಾಹಿತ್ಯ' if i['lyrics'] else 'ವಿಡಿಯೋ'}. {kn}. ಚಿಲುಮೆ {SINGER}."
    image = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    s = i["seconds"]
    data = {"@context": "https://schema.org", "@type": "VideoObject", "name": i["name"], "description": about,
            "thumbnailUrl": image, "uploadDate": i["date"], "duration": f"PT{s // 3600}H{s // 60 % 60}M{s % 60}S",
            "embedUrl": f"https://www.youtube.com/embed/{vid}"}
    extra = '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
    return page("../../", f"songs/{i['slug']}/", title, about, main, image, extra, "song")


def shorts_page(shorts):
    cards = "\n".join(f'<li><a href="https://www.youtube.com/shorts/{s["id"]}"><img src="https://i.ytimg.com/vi/{s["id"]}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><span>{escape(s["name"])}</span></a></li>' for s in shorts)
    return page("../", "shorts/", "ಚಿಲುಮೆ ಶಾರ್ಟ್ಸ್ | Chilume Shorts", f"ಚಿಲುಮೆ ಚಾನೆಲ್‌ನ {len(shorts)} ಶಾರ್ಟ್ಸ್ ವಿಡಿಯೋಗಳು.",
                f'<section class="band"><div class="in"><h1>ಶಾರ್ಟ್ಸ್</h1>\n<p>ಚಿಕ್ಕ ವಿಡಿಯೋಗಳು. ಒತ್ತಿದರೆ YouTube ನಲ್ಲಿ ತೆರೆಯುತ್ತವೆ.</p>\n<ul class="shorts">\n{cards}\n</ul></div></section>', here="shorts/")


def make():
    cats, items, shorts, feat = load()
    out = {"index.html": home(cats, items, shorts, feat), "shorts/index.html": shorts_page(shorts)}
    out.update({f"songs/{i['slug']}/index.html": song(i, cats, items) for i in items})
    urls = ["", "shorts/"] + [f"songs/{i['slug']}/" for i in items]
    out["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                          + "\n".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "\n</urlset>\n")
    return out, items, shorts


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out, items, shorts = make()
    need = [i for i in items if not i["lyrics"] and i["cat"] not in TALK]
    if "--missing" in sys.argv:
        print("\n".join(f"{i['id']}  {i['cat']}  {i['name']}" for i in need))
    old = {p.relative_to(ROOT).as_posix() for p in (ROOT / "songs").glob("*/index.html")}
    stale = old - out.keys()
    if "--check" in sys.argv:
        wrong = [p for p, t in out.items() if not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != t]
        if wrong or stale:
            sys.exit(f"Pages do not match the data: {sorted(wrong + list(stale))[:5]}. Run: python tools/build.py")
    elif "--missing" not in sys.argv:
        for p, t in out.items():
            (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / p).write_text(t, encoding="utf-8", newline="\n")
        for p in stale:
            shutil.rmtree((ROOT / p).parent)
    print(f"{len(items)} song pages, {len(shorts)} Shorts, {sum(bool(i['lyrics']) for i in items)} with lyrics, {len(need)} still need lyrics.")


if __name__ == "__main__":
    main()
