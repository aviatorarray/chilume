"""Build every page of the songbook from data/ and lyrics/, in Kannada and, under en/, in English.

python tools/build.py            write the pages
python tools/build.py --check    change nothing; fail if the pages or the data are wrong
python tools/build.py --missing  list the songs that still need lyrics
"""
import json, re, sys
from urllib.parse import quote
from html import escape
from pathlib import Path

import names
from roman import roman, roman_line, roman_name

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://aviatorarray.github.io/chilume/"
CHANNEL = "https://www.youtube.com/@chilumeKannada"
LANG = "kn"  # the language being written; make() sets it
PHONE, EMAIL = "9481350609", "chilume78@gmail.com"  # public: given by the owner for the site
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
    folders, items, shorts = {c[0]: c[3] for c in cats}, [], []
    for v in read_json("videos.json"):
        own = songs.get(v["id"], {})
        if v["short"]:
            shorts.append({**v, "name": (name := own.get("name") or names.short_name(v["title"])),
                           "en": own.get("en") or ("Chilume Shorts" if name == "ಚಿಲುಮೆ ಶಾರ್ಟ್ಸ್" else roman_name(name))})
            continue
        name = own.get("name") or names.kannada_name(v["title"]) or v["title"]
        cat = own.get("cat") or names.category(v["title"])
        if cat not in folders:
            sys.exit(f"{v['id']}: unknown category {cat}")
        words = ROOT / "lyrics" / f"{v['id']}.txt"
        items.append({**v, "name": name, "en": own.get("en") or roman_name(name), "cat": cat, "url": f"songs/{folders[cat]}/{own.get('slug', v['id'])}/",
                      "lyrics": read_lyrics(words) if words.exists() else None})
    ids = {i["id"] for i in items}
    for f in (ROOT / "lyrics").glob("*.txt"):
        if f.stem not in ids:
            sys.exit(f"lyrics/{f.name}: no public long video has this id")
    if len({i["url"].lower() for i in items}) != len(items):
        sys.exit("Two songs have the same page address")
    every = {i["id"]: i for i in items + shorts}
    plan = read_json("layout.json")
    for part in ("shlokas", "occasions", "days"):  # a video that left the channel drops out
        plan[part] = [[*g[:-1], [every[v] for v in g[-1] if v in every]] for g in plan[part]]
        plan[part] = [g for g in plan[part] if g[-1] or part == "days"]
    return cats, items, shorts, [f for f in feat if f in ids], plan


def clock(s):
    h, m, s = s // 3600, s // 60 % 60, s % 60
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def say(kn, en):
    return en if LANG == "en" else kn


def singer():
    return say("ಚಂದ್ರಕಲಾ ಜೆ ಐಲಿ", "Chandrakala J Ayli")


def name_of(i):
    return escape(say(i["name"], i["en"]))


def kind(cat):
    return say(cat[1], cat[2])


def up(path):
    return "../" * path.count("/")


def assets(path):
    return up(path) + say("", "../") + "assets/"


def page(path, title, about, main, image=SITE + "assets/chilume.jpg", extra="", here=None):
    top, t, a = up(path), escape(title), escape(about)
    menu = [("", "ಮುಖಪುಟ", "Home"), ("songs/", "ಹಾಡುಗಳು", "Songs"), ("shlokas/", "ಶ್ಲೋಕ", "Shlokas"), ("stories/", "ಕಥೆ", "Stories"),
            ("sahitya/", "ಸಾಹಿತ್ಯ", "Lyrics"), ("about/", "ಪರಿಚಯ", "About")]

    def link(to, kn, en, mark=True):
        now = f' aria-current="{"page" if path == to else "true"}"' if mark and here == to else ""
        return f'<a href="{top + to or "./"}"{now}>{say(kn, en)}</a>'
    swap = (f'<a class="swap" lang="{say("en", "kn")}" hreflang="{say("en", "kn")}" '
            f'href="{say(top + "en/", top + "../") + path}">{say("English", "ಕನ್ನಡ")}</a>')
    return f"""<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{a}">
<link rel="canonical" href="{SITE}{say("", "en/")}{path}">
<link rel="alternate" hreflang="kn" href="{SITE}{path}">
<link rel="alternate" hreflang="en" href="{SITE}en/{path}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{a}">
<meta property="og:url" content="{SITE}{say("", "en/")}{path}">
<meta property="og:image" content="{image}">
<meta name="theme-color" content="#140b05">
<link rel="icon" href="{assets(path)}chilume.jpg">
<link rel="stylesheet" href="{assets(path)}site.css">
{extra}</head>
<body>
<div class="band night top"><nav class="in"><a class="brand" href="{top or './'}"><img src="{assets(path)}logo.webp" alt="" width="68" height="68">{say("ಚಿಲುಮೆ", "Chilume")}</a><span>{"".join(link(*m) for m in menu)}</span>{swap}</nav></div>
<main>
{main}
</main>
<footer class="band night"><div class="in foot">
  <div class="sign"><img src="{assets(path)}logo.webp" alt="{say("ಚಿಲುಮೆ ಲೋಗೋ", "Chilume logo")}" width="150" height="150" loading="lazy">
    <p>{singer()}, {say("ಗಂಗಾವತಿ", "Gangavathi")}</p></div>
  <nav aria-label="{say("ಪುಟಗಳು", "Pages")}">{"".join(link(*m, mark=False) for m in [*menu, ("books/", "ಪುಸ್ತಕಗಳು", "Books"), ("shorts/", "ಶಾರ್ಟ್ಸ್", "Shorts")])}<a href="{CHANNEL}">YouTube</a></nav>
</div></footer>
<script src="{assets(path)}site.js"></script>
</body>
</html>
"""


def row(i, top):
    tag = f'<em>{say("ಸಾಹಿತ್ಯ ಸಹಿತ", "With lyrics")}</em>' if i["lyrics"] else ""
    return (f'<li><a href="{top}{i["url"]}">'
            f'<img src="https://i.ytimg.com/vi/{i["id"]}/mqdefault.jpg" alt="" width="320" height="180" loading="lazy">'
            f'<span>{name_of(i)}<small>{clock(i["seconds"])} {tag}</small></span></a></li>')


def card(i):
    words = say(" · ಸಾಹಿತ್ಯ ಸಹಿತ", " · With lyrics") if i.get("lyrics") else ""
    to, note = (f'https://www.youtube.com/shorts/{i["id"]}', say("ಶಾರ್ಟ್ಸ್", "Short")) if i["short"] else (i["url"], clock(i["seconds"]) + words)
    return (f'<li><a href="{to}"><img src="https://i.ytimg.com/vi/{i["id"]}/mqdefault.jpg" alt="" width="320" height="180" loading="lazy">'
            f'<h3>{name_of(i)}</h3><p>{note}</p></a></li>')


def cards(videos):
    return '<ul class="cards">\n' + "\n".join(map(card, videos)) + "\n</ul>"


def rows(videos, path):
    return '<ul class="songs">\n' + "\n".join(row(i, up(path)) for i in videos) + "\n</ul>"


def short_cards(shorts):
    return '<ul class="shorts">\n' + "\n".join(
        f'<li><a href="https://www.youtube.com/shorts/{s["id"]}"><img src="https://i.ytimg.com/vi/{s["id"]}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy">'
        f'<span>{name_of(s)}</span></a></li>' for s in shorts) + "\n</ul>"


def door_of(cat, plan):
    return next(d for d in plan["doors"] if cat in d[5])


def occasions(plan, top, skip=None):
    return '<ul class="index">\n' + "\n".join(
        f'<li><a href="{top}occasions/{slug}/"><span>{say(kn, en)}</span><b>{len(mine)}</b></a></li>'
        for slug, kn, en, mine in plan["occasions"] if slug != skip) + "\n</ul>"


def player(i):
    return (f'<div class="player"><iframe src="https://www.youtube-nocookie.com/embed/{i["id"]}" title="{name_of(i)}" loading="lazy" '
            'referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>')


def portrait(path):
    alt = say(f"ಕೈಮುಗಿದು ನಮಸ್ಕರಿಸುತ್ತಿರುವ {singer()}", f"{singer()} with folded hands")
    return f'<img src="{assets(path)}namaste.webp" alt="{alt}" width="416" height="334">'


def subscribe(style):
    return f'<a class="btn {style}" href="{CHANNEL}?sub_confirmation=1">{say("Subscribe ಮಾಡಿ", "Subscribe")}</a>'


def contact(whatsapp="", email="plain", book=True):
    """WhatsApp and email buttons, with the message already written when it is about a book."""
    text = say("ನಮಸ್ಕಾರ, ನನಗೆ ಚಿಲುಮೆ ಪುಸ್ತಕ ಬೇಕು.", "Hello, I would like a Chilume book.") if book else say("ನಮಸ್ಕಾರ, ಚಿಲುಮೆ ವೆಬ್‌ಸೈಟ್ ನೋಡಿ ಬರೆಯುತ್ತಿದ್ದೇನೆ.", "Hello, I am writing from the Chilume website.")
    return (f'<div class="row"><a class="btn {whatsapp}" href="https://wa.me/91{PHONE}?text={quote(text)}">WhatsApp: {PHONE[:5]} {PHONE[5:]}</a>'
            f'<a class="btn {email}" href="mailto:{EMAIL}?subject={quote(say("ಚಿಲುಮೆ ಪುಸ್ತಕ", "Chilume book") if book else "Chilume")}">{EMAIL}</a></div>')


def home(cats, items, shorts, feat, plan):
    by = {i["id"]: i for i in items}
    top = next((by[f] for f in feat if by[f]["lyrics"]), by[feat[0]])
    rest = [by[f] for f in feat if f != top["id"]][:6]
    line = top["lyrics"][0][1][0] if top["lyrics"] else ""
    sizes = {"songs": sum(i["cat"] in plan["doors"][0][5] for i in items),
             **{d: sum(len(g[2]) for g in hall(d, cats, items, plan)) for d in ("shlokas", "stories")}}
    doors = "\n".join(f'''  <li><a href="{d[0]}/"><h2>{say(d[1], d[2])}</h2><p>{say(d[3], d[4])}</p><b>{sizes[d[0]]} {say("ವಿಡಿಯೋಗಳು", "videos")}</b></a></li>''' for d in plan["doors"])
    days = "\n".join(f'<div data-day="{n}" hidden><h2>{say(kn, en)}</h2>\n{cards(mine)}</div>' for n, (kn, en, mine) in enumerate(plan["days"]) if mine)
    main = f"""<section class="stage"><div class="in">
  <div class="say">
    <h1>{singer()}</h1>
    <p class="lead">{say("ಕನ್ನಡ ಭಕ್ತಿಗೀತೆ, ಜಾನಪದ ಹಾಡು ಮತ್ತು ಸ್ತೋತ್ರಗಳ ಗಾಯನ", "Singer of Kannada devotional songs, folk songs and stotras")}</p>
    <p>{say("ಗಂಗಾವತಿ, ಕರ್ನಾಟಕ", "Gangavathi, Karnataka")}</p>
    <div class="row"><a class="btn" href="songs/">{say("ಹಾಡುಗಳನ್ನು ಕೇಳಿ", "Listen to the songs")}</a><a class="btn line" href="{CHANNEL}">{say("YouTube ಚಾನೆಲ್", "YouTube channel")}</a></div>
  </div>
  <img src="{assets("")}singer.webp" alt="{say(f"ಮೈಕ್ ಹಿಡಿದು ಹಾಡುತ್ತಿರುವ {singer()}", f"{singer()} singing into a microphone")}" width="630" height="560">
</div></section>
<section class="band doors"><ul class="in">
{doors}
</ul></section>
<section class="band" id="today" hidden><div class="in">
  <p>{say("ಇಂದಿಗಾಗಿ", "For today")}</p>
{days}
</div></section>
<section class="band"><div class="in feature">
  {player(top)}
  <div><h2>{name_of(top)}</h2>
    <blockquote>{escape(say(line, roman_line(line)))}</blockquote>
    <p>{say("ವಿಡಿಯೋ ನೋಡುತ್ತಾ ಪೂರ್ಣ ಸಾಹಿತ್ಯ ಓದಿ, ಜೊತೆಗೆ ಹಾಡಿ.", "Watch the video, read the full lyrics and sing along.")}</p>
    <a class="btn" href="{top["url"]}">{say("ಸಾಹಿತ್ಯ ನೋಡಿ", "See the lyrics")}</a></div>
</div></section>
<section class="band rule"><div class="in">
  <header class="head"><h2>{say("ಸಂದರ್ಭಕ್ಕೆ ತಕ್ಕ ಹಾಡು", "Songs for the occasion")}</h2></header>
{occasions(plan, "")}
</div></section>
<section class="band soft"><div class="in">
  <header class="head"><h2>{say("ಜನಪ್ರಿಯ ಹಾಡುಗಳು", "Popular songs")}</h2><a href="songs/">{say(f"ಎಲ್ಲಾ {len(items)} ನೋಡಿ", f"See all {len(items)}")}</a></header>
{cards(rest)}
</div></section>
<section class="band" id="latest"><div class="in">
  <header class="head"><h2>{say("ಶಾರ್ಟ್ಸ್", "Shorts")}</h2><a href="shorts/">{say(f"ಎಲ್ಲಾ {len(shorts)} ನೋಡಿ", f"See all {len(shorts)}")}</a></header>
{short_cards([s for s in shorts if s["en"] != "Chilume Shorts"][:6])}
</div></section>
<section class="band soft"><div class="in two">
  <div><h2>{say("ಪುಸ್ತಕಗಳು", "Books")}</h2>
    <p class="lead">{say("“ಹಾಡೊಂದು ನಾ ಹಾಡುವೆನು” ಮತ್ತು “ಚಂದ್ರಕ್ಕನ ವಚನಗಳು”", "“Hadondu Na Haduvenu” and “Chandrakkana Vachanagalu”")}</p></div>
  <div><p>{say("ಪುಸ್ತಕ ಬೇಕಿದ್ದರೆ ನಮ್ಮನ್ನು ಸಂಪರ್ಕಿಸಿ.", "Would you like a copy? Please contact us.")}</p>
    {contact()}
    <p><a href="books/">{say("ಪುಸ್ತಕಗಳ ಬಗ್ಗೆ", "About the books")}</a></p></div>
</div></section>
<section class="band silk"><div class="in about">
  {portrait("")}
  <div><h2>{say("ಪರಿಚಯ", "About")}</h2>
    <p class="lead">{say("ಅಜ್ಜಿ ಹಾಡಿದ ಸಾಂಪ್ರದಾಯಿಕ ಹಾಡುಗಳನ್ನು ಸರಳವಾಗಿ ಕಲಿಯಲು ಚಿಲುಮೆ.", "Chilume is a simple way to learn the traditional songs her grandmother sang.")}</p>
    <div class="row"><a class="btn pale" href="about/">{say("ಇನ್ನಷ್ಟು ಓದಿ", "Read more")}</a>{subscribe("line")}</div></div>
</div></section>"""
    return page("", say(f"{singer()} | Chilume Kannada devotional and folk songs", f"{singer()} | Kannada devotional and folk songs | Chilume"),
                say(f"{singer()} ಅವರ ಕನ್ನಡ ಭಕ್ತಿಗೀತೆ, ಜಾನಪದ ಹಾಡು ಮತ್ತು ಸ್ತೋತ್ರಗಳು: {len(items)} ವಿಡಿಯೋಗಳು, ಸಾಹಿತ್ಯ ಮತ್ತು ಪರಿಚಯ.",
                    f"Kannada devotional songs, folk songs and stotras by {singer()}: {len(items)} videos, with lyrics in English letters."), main, here="")


def about():
    main = f"""<section class="band silk"><div class="in about">
  {portrait("about/")}
  <div><h1>{singer()}</h1>
    <p class="lead">{say("ಗಂಗಾವತಿ, ಕರ್ನಾಟಕ", "Gangavathi, Karnataka")}</p></div>
</div></section>
<section class="band"><div class="in two">
  <div><h2>{say("ಚಿಲುಮೆ ಬಗ್ಗೆ", "About Chilume")}</h2>
    <p>{say(f"ಹಾಡುಗಳನ್ನು ಸರಳವಾಗಿ ಕಲಿಯಲು ಬಯಸುವವರಿಗಾಗಿ ಚಿಲುಮೆ ಚಾನೆಲ್ ಇದೆ. ಅಜ್ಜಿ ಹಾಡಿದ ಸಾಂಪ್ರದಾಯಿಕ ಹಾಡುಗಳು, ಜಾನಪದ, ಭಕ್ತಿಗೀತೆ, ಭಾವಗೀತೆ ಮತ್ತು ಸಹಸ್ರನಾಮಗಳನ್ನು {singer()} ಇಲ್ಲಿ ಹಾಡಿ ಕಲಿಸುತ್ತಾರೆ.",
           f"Chilume is for anyone who wants to learn traditional Kannada songs in a simple way. {singer()} sings and teaches the songs her grandmother sang, folk and devotional songs, bhavageethe and the sahasranamas.")}</p></div>
  <div><h2>{say("ಪುಸ್ತಕ", "The book")}</h2>
    <p>{say("ಅವರು ಸಂಗ್ರಹಿಸಿದ “ಹಾಡೊಂದು ನಾ ಹಾಡುವೆನು” ಪುಸ್ತಕದ ಹಾಡುಗಳೂ ಇಲ್ಲಿವೆ.", "The channel also has songs from “Hadondu Na Haduvenu”, the book she compiled.")}</p>
    <p><a href="../books/">{say("ಪುಸ್ತಕ ಬೇಕಿದ್ದರೆ ಇಲ್ಲಿ ನೋಡಿ", "How to get a copy")}</a></p></div>
</div></section>
<section class="band soft"><div class="in">
  <h2>{say("ಸಂಪರ್ಕ", "Contact")}</h2>
  <p>{say("ಹೊಸ ಹಾಡುಗಳಿಗಾಗಿ ಚಾನೆಲ್‌ಗೆ Subscribe ಆಗಿ. ಪುಸ್ತಕ ಅಥವಾ ಬೇರೆ ವಿಷಯಕ್ಕೆ WhatsApp ಅಥವಾ ಇಮೇಲ್ ಮಾಡಿ.", "Subscribe to the channel for new songs. For the books or anything else, send a WhatsApp message or an email.")}</p>
  {contact(book=False)}
  <div class="row">{subscribe("plain")}</div>
</div></section>"""
    return page("about/", say(f"{singer()} ಪರಿಚಯ | About Chandrakala J Ayli", f"About {singer()} | Chilume"),
                say(f"ಚಿಲುಮೆ ಚಾನೆಲ್ ಮತ್ತು {singer()} ಅವರ ಪರಿಚಯ.", f"About {singer()} and the Chilume channel."), main, here="about/")


def books(items, shorts):
    have = {v["id"]: v for v in items + shorts}

    def videos(*ids):
        return "".join(f'<li><a href="{"https://www.youtube.com/shorts/" + i if have[i]["short"] else "../" + have[i]["url"]}">{say(kn, en)}</a></li>'
                       for i, kn, en in ids if i in have)
    main = f"""<section class="band silk title"><div class="in">
  <h1>{say("ಪುಸ್ತಕಗಳು", "Books")}</h1>
  <p>{say("ಪುಸ್ತಕ ಬೇಕಿದ್ದರೆ ನಮ್ಮನ್ನು ಸಂಪರ್ಕಿಸಿ.", "Would you like a copy? Please contact us.")}</p>
  {contact("pale", "line")}
</div></section>
<section class="band"><div class="in two">
  <div><h2>{say("ಹಾಡೊಂದು ನಾ ಹಾಡುವೆನು", "Hadondu Na Haduvenu")}</h2>
    <p>{say(f"{singer()} ಸಂಗ್ರಹಿಸಿದ ಹಾಡುಗಳ ಪುಸ್ತಕ. ಇದರ ಹಾಡುಗಳು ಚಿಲುಮೆ ಚಾನೆಲ್‌ನಲ್ಲಿವೆ.", f"A book of songs compiled by {singer()}. Songs from it are on the Chilume channel.")}</p>
    <ul>{videos(("TG0t1wTxs74", "ಪುಸ್ತಕ ಲೋಕಾರ್ಪಣೆ ವಿಡಿಯೋ", "Video of the book launch"))}</ul></div>
  <div><h2>{say("ಚಂದ್ರಕ್ಕನ ವಚನಗಳು", "Chandrakkana Vachanagalu")}</h2>
    <p>{say("ಕನ್ನಡ ವಚನಗಳ ಪುಸ್ತಕ.", "A book of vachanas in Kannada.")}</p>
    <ul>{videos(("T9eBsK4I0DY", "ಪುಸ್ತಕದ ವಿಮರ್ಶೆ: ಬಸವರಾಜ ಡಂಕನಕಲ್", "Book review by Basavaraj Dankanakal"))}</ul></div>
</div></section>"""
    return page("books/", say(f"ಪುಸ್ತಕಗಳು | Chandrakala J Ayli Books | Chilume", f"Books | {singer()} | Chilume"),
                say("“ಹಾಡೊಂದು ನಾ ಹಾಡುವೆನು” ಮತ್ತು “ಚಂದ್ರಕ್ಕನ ವಚನಗಳು” ಪುಸ್ತಕಗಳು. ಬೇಕಿದ್ದರೆ ಸಂಪರ್ಕಿಸಿ.", "“Hadondu Na Haduvenu” and “Chandrakkana Vachanagalu”. Contact us for a copy."), main, here="books/")


def in_section(code, items):
    return sorted((i for i in items if i["cat"] == code), key=lambda i: i["lyrics"] is None)


def sections(cats, items, top, skip=None):
    return '<ul class="index">\n' + "\n".join(
        f'<li><a href="{top}songs/{c[3]}/"><span>{kind(c)}</span><b>{len(in_section(c[0], items))}</b></a></li>'
        for c in cats if c[0] != skip and in_section(c[0], items)) + "\n</ul>"


def songs_page(cats, items, plan):
    main = f"""<section class="band"><div class="in">
  <h1>{say("ಹಾಡುಗಳು", "Songs")}</h1>
  <div class="find" hidden><label for="q">{say("ಹಾಡು ಹುಡುಕಿ (ಕನ್ನಡ ಅಥವಾ English)", "Find a song (Kannada or English)")}</label>
    <input id="q" type="search" autocomplete="off" placeholder="{say("ಶಿವ, ಜೋಗುಳ, lakshmi", "shiva, lakshmi, arati")}">
    <p id="count" role="status"></p></div>
  <ul class="songs" id="found" hidden></ul>
  <div id="sections"><h2>{say("ವಿಭಾಗಗಳು", "Sections")}</h2>
{sections([c for c in cats if c[0] in plan["doors"][0][5]], items, "../")}
<h2>{say("ಸಂದರ್ಭಕ್ಕೆ ತಕ್ಕ ಹಾಡು", "Songs for the occasion")}</h2>
{occasions(plan, "../")}</div>
</div></section>"""
    return page("songs/", say("ಹಾಡುಗಳು | Chilume Kannada songs by section", "Kannada songs by section | Chilume"),
                say(f"{singer()} ಅವರ {len(items)} ಕನ್ನಡ ಹಾಡು ಮತ್ತು ವಿಡಿಯೋಗಳು, ವಿಭಾಗವಾರು.", f"{len(items)} Kannada songs and videos by {singer()}, by section."), main, here="songs/")


def hall(name, cats, items, plan):
    """The groups on the shlokas or stories page: (Kannada, English, videos)."""
    if name == "stories":
        return [(c[1], c[2], in_section(c[0], items)) for c in cats if c[0] in plan["doors"][2][5]]
    used = {v["id"] for g in plan["shlokas"] for v in g[2]}
    rest = [i for i in in_section("ST", items) if i["id"] not in used]
    groups = [*map(tuple, plan["shlokas"]), ("ಇತರ ಸ್ತೋತ್ರಗಳು", "Other stotras", rest),
              ("ಸಹಸ್ರನಾಮ ಕಲಿಕೆ", "Learn the Sahasranama", sorted(in_section("LL", items), key=lambda i: i["name"]))]
    return [g for g in groups if g[2]]


def hall_page(name, cats, items, plan):
    d, path, groups = next(d for d in plan["doors"] if d[0] == name), f"{name}/", hall(name, cats, items, plan)
    title, about = say(d[1], d[2]), say(d[3], d[4])
    jump = "".join(f'<a class="chip" href="#g{n}">{say(kn, en)}</a>' for n, (kn, en, _) in enumerate(groups, 1))
    main = f"""<section class="band silk title"><div class="in">
  <h1>{title}</h1>
  <p>{about}</p>
</div></section>
<section class="band groups"><div class="in">
<nav class="chips" aria-label="{title}">{jump}</nav>
""" + "\n".join(f'<h2 id="g{n}">{say(kn, en)}</h2>\n{rows(mine, path)}' for n, (kn, en, mine) in enumerate(groups, 1)) + "\n</div></section>"
    return page(path, say(f"{d[1]} | {d[2]} | Chilume", f"{d[2]} in Kannada | Chilume"), f"{about}. {singer()}.", main, here=path)


def occasion_page(o, plan):
    slug, kn, en, mine = o
    path = f"occasions/{slug}/"
    main = f"""<section class="band silk title"><div class="in">
  <p><a href="{up(path)}songs/">{say("ಹಾಡುಗಳು", "Songs")}</a></p>
  <h1>{say(kn, en)}</h1>
</div></section>
<section class="band"><div class="in">
{rows(mine, path)}
</div></section>
<section class="band soft"><div class="in"><h2>{say("ಇತರ ಸಂದರ್ಭಗಳು", "Other occasions")}</h2>
{occasions(plan, up(path), slug)}
</div></section>"""
    return page(path, say(f"{kn} ಹಾಡುಗಳು | Kannada {en.lower()} songs | Chilume", f"Kannada songs: {en} | Chilume"),
                say(f"{singer()} ಅವರ {kn} ಹಾಡುಗಳು: {len(mine)} ವಿಡಿಯೋಗಳು.", f"{en}: {len(mine)} Kannada songs by {singer()}."), main, here="songs/")


def section_page(cat, cats, items, plan):
    door = door_of(cat[0], plan)
    cats = [c for c in cats if c[0] in door[5]]
    mine, path = in_section(cat[0], items), f"songs/{cat[3]}/"
    main = f"""<section class="band silk title"><div class="in">
  <p><a href="{up(path)}{door[0]}/">{say(door[1], door[2])}</a></p>
  <h1>{kind(cat)}</h1>
</div></section>
<section class="band"><div class="in">{rows(mine, path)}</div></section>
<section class="band soft"><div class="in"><h2>{say("ಇತರ ವಿಭಾಗಗಳು", "Other sections")}</h2>
{sections(cats, items, up(path), cat[0])}
</div></section>"""
    return page(path, say(f"{cat[1]} | {cat[2]} | Chilume", f"{cat[2]} | Chilume"),
                say(f"{singer()} ಅವರ {cat[1]}: {len(mine)} ವಿಡಿಯೋಗಳು.", f"{cat[2]}, by {singer()}: {len(mine)} videos."), main, here=f"{door[0]}/")


def lyrics_page(items):
    mine = [i for i in items if i["lyrics"]]
    main = f"""<section class="band"><div class="in"><h1>{say("ಸಾಹಿತ್ಯ ಸಹಿತ ಹಾಡುಗಳು", "Songs with lyrics")}</h1>
<p>{say("ಪೂರ್ಣ ಸಾಹಿತ್ಯ ಇರುವ ಹಾಡುಗಳು. ಓದುತ್ತಾ ಜೊತೆಗೆ ಹಾಡಿ.", "Songs with their full lyrics, written in English letters. Read and sing along.")}</p>
{rows(mine, "sahitya/")}</div></section>"""
    return page("sahitya/", say("ಸಾಹಿತ್ಯ ಸಹಿತ ಹಾಡುಗಳು | Kannada songs with lyrics | Chilume", "Kannada songs with lyrics in English | Chilume"),
                say(f"{singer()} ಅವರ ಹಾಡುಗಳ ಪೂರ್ಣ ಸಾಹಿತ್ಯ ಕನ್ನಡದಲ್ಲಿ.", f"Full lyrics of Kannada songs by {singer()}, in English letters."), main, here="sahitya/")


def moved(i):
    to = SITE + i["url"]
    return f"""<!DOCTYPE html>
<html lang="kn"><head><meta charset="utf-8"><title>{escape(i["name"])}</title>
<link rel="canonical" href="{to}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={to}"></head>
<body><p><a href="{to}">{escape(i["name"])}</a></p></body></html>
"""


def song(i, cats, items, plan):
    cat = next(c for c in cats if c[0] == i["cat"])
    mates = [x for x in items if x["cat"] == i["cat"]]
    at = mates.index(i)
    more = (mates[at + 1:] + mates[:at])[:6]
    name, vid, path = say(i["name"], i["en"]), i["id"], i["url"]
    title_kn = say("", f'\n    <p lang="kn">{escape(i["name"])}</p>')
    heading = say("ಸಾಹಿತ್ಯ", "Lyrics")
    if i["lyrics"]:
        verses = "\n".join(f'  <div class="verse"><b>{escape(say(l, "P" if l == "ಪ" else roman(l)))}</b>'
                           f'<p>{"<br>".join(escape(say(x, roman_line(x))) for x in v)}</p></div>' for l, v in i["lyrics"])
        script = say("", f'\n  <p><a href="{up(path)}../{path}" hreflang="kn">Read these lyrics in Kannada script</a></p>')
        words = f"""<section class="band lyrics"><div class="in">
  <header><h2>{heading}</h2>
    <div class="row"><button class="btn plain" data-step="-3" aria-label="{say("ಅಕ್ಷರ ಚಿಕ್ಕದು", "Smaller text")}">{say("ಅ", "A")}−</button><button class="btn plain" data-step="3" aria-label="{say("ಅಕ್ಷರ ದೊಡ್ಡದು", "Larger text")}">{say("ಅ", "A")}+</button></div>
  </header>
{verses}{script}
</div></section>
"""
    elif i["cat"] not in TALK:
        words = f'<section class="band lyrics"><div class="in"><h2>{heading}</h2><p>{say("ಈ ಹಾಡಿನ ಸಾಹಿತ್ಯವನ್ನು ಇನ್ನೂ ಸೇರಿಸಿಲ್ಲ.", "The lyrics of this song have not been added yet.")}</p></div></section>\n'
    else:
        words = ""
    main = f"""<section class="band night hero"><div class="in">
  {player(i)}
  <div>
    <h1>{escape(name)}</h1>{title_kn}
    <p><a href="../">{kind(cat)}</a></p>
    <p>{say(f"ಚಿಲುಮೆ {singer()}", f"Sung by {singer()}") if i["cat"] not in TALK else singer()}</p>
    <div class="row"><a class="btn" href="https://youtu.be/{vid}">{say("YouTube ನಲ್ಲಿ ನೋಡಿ", "Watch on YouTube")}</a><a class="btn line" id="share" href="https://wa.me/">{say("WhatsApp ನಲ್ಲಿ ಕಳುಹಿಸಿ", "Share on WhatsApp")}</a></div>
  </div>
</div></section>
{words}<section class="band"><div class="in"><h2>{say("ಇನ್ನಷ್ಟು: ", "More: ")}{kind(cat)}</h2>
{rows(more, path)}</div></section>"""
    title = say(f"{name} {'ಸಾಹಿತ್ಯ ' if i['lyrics'] else ''}| {cat[2]} | Chilume", f"{name} {'lyrics ' if i['lyrics'] else ''}| {cat[2]} | Chilume")
    about = say(f"{name}: {'ವಿಡಿಯೋ ಮತ್ತು ಪೂರ್ಣ ಸಾಹಿತ್ಯ' if i['lyrics'] else 'ವಿಡಿಯೋ'}. {cat[1]}. ಚಿಲುಮೆ {singer()}.",
                f"{name}: {'video and full lyrics in English letters' if i['lyrics'] else 'video'}. {cat[2]}. {singer()}, Chilume.")
    image = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    s = i["seconds"]
    data = {"@context": "https://schema.org", "@type": "VideoObject", "name": name, "description": about,
            "thumbnailUrl": image, "uploadDate": i["date"], "duration": f"PT{s // 3600}H{s // 60 % 60}M{s % 60}S",
            "embedUrl": f"https://www.youtube.com/embed/{vid}"}
    extra = '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"
    return page(path, title, about, main, image, extra, f"{door_of(i['cat'], plan)[0]}/")


def shorts_pages(shorts, size=30):
    last = -(-len(shorts) // size)
    for n in range(1, last + 1):
        path = "shorts/" if n == 1 else f"shorts/{n}/"
        pages = "".join(f'<a class="chip" href="{up(path)}shorts/{"" if k == 1 else f"{k}/"}"{" aria-current=page" if k == n else ""}>{k}</a>' for k in range(1, last + 1))
        main = f"""<section class="band"><div class="in"><h1>{say("ಶಾರ್ಟ್ಸ್", "Shorts")}</h1>
<p>{say("ಚಿಕ್ಕ ವಿಡಿಯೋಗಳು. ಒತ್ತಿದರೆ YouTube ನಲ್ಲಿ ತೆರೆಯುತ್ತವೆ.", "Short videos. They open on YouTube.")}</p>
{short_cards(shorts[(n - 1) * size:n * size])}
<nav class="chips" aria-label="{say("ಪುಟಗಳು", "Pages")}">{pages}</nav></div></section>"""
        yield path, page(path, say(f"ಚಿಲುಮೆ ಶಾರ್ಟ್ಸ್ {n} | Chilume Shorts", f"Chilume Shorts, page {n}"),
                         say(f"ಚಿಲುಮೆ ಚಾನೆಲ್‌ನ ಶಾರ್ಟ್ಸ್ ವಿಡಿಯೋಗಳು, ಪುಟ {n}.", f"Short videos from the Chilume channel, page {n}."), main, here="shorts/")


def search(cats, items):
    kinds = {c[0]: f"{c[1]} {c[2]}" for c in cats}
    return "[\n" + ",\n".join(json.dumps(
        [say(i["name"], i["en"]), i["url"][len("songs/"):], i["id"], clock(i["seconds"]), int(bool(i["lyrics"])),
         f"{i['name']} {i['en']} {roman(i['name'])} {i['title']} {kinds[i['cat']]}".lower()],
        ensure_ascii=False) for i in items) + "\n]\n"


def make():
    global LANG
    cats, items, shorts, feat, plan = load()
    out, urls = {}, []
    for LANG in ("en", "kn"):
        pages = {"": home(cats, items, shorts, feat, plan), "about/": about(), "books/": books(items, shorts), "songs/": songs_page(cats, items, plan), "sahitya/": lyrics_page(items),
                 **{f"{d}/": hall_page(d, cats, items, plan) for d in ("shlokas", "stories")},
                 **{f"occasions/{o[0]}/": occasion_page(o, plan) for o in plan["occasions"]},
                 **dict(shorts_pages(shorts)),
                 **{f"songs/{c[3]}/": section_page(c, cats, items, plan) for c in cats if in_section(c[0], items)},
                 **{i["url"]: song(i, cats, items, plan) for i in items}}
        base = say("", "en/")
        out.update({f"{base}{p}index.html": text for p, text in pages.items()})
        out[f"{base}songs/search.json"] = search(cats, items)
        urls += [base + p for p in pages]
    by = {i["id"]: i for i in items}
    for old, vid in read_json("redirects.json").items():
        if f"{old}index.html" in out:
            sys.exit(f"redirects.json: {old} is a real page")
        out[f"{old}index.html"] = moved(by[vid])
    out["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                          + "\n".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "\n</urlset>\n")
    return out, items, shorts


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out, items, shorts = make()
    need = [i for i in items if not i["lyrics"] and i["cat"] not in TALK]
    if "--missing" in sys.argv:
        print("\n".join(f"{i['id']}  {i['cat']}  {i['name']}" for i in need))
    old = {p.relative_to(ROOT).as_posix() for d in ("songs", "shorts", "about", "sahitya", "shlokas", "stories", "occasions", "books", "en")
           for p in (ROOT / d).rglob("index.html")}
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
            (ROOT / p).unlink()
            if not any((ROOT / p).parent.iterdir()):
                (ROOT / p).parent.rmdir()
    print(f"{len(items)} song pages, {len(shorts)} Shorts, {sum(bool(i['lyrics']) for i in items)} with lyrics, {len(need)} still need lyrics.")


if __name__ == "__main__":
    main()
