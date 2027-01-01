# Chilume songbook

Public website for the Kannada channel Chilume, sung by Chandrakala J Ayli: https://aviatorarray.github.io/chilume/
Goal: every public video of the channel is here, and every song has its lyrics.

This repository is public. Keep out keys, private addresses, personal details and notes about the channel's income. The one exception is the WhatsApp number and email in `tools/build.py`, which the owner gave for the site on 2027-01-01.

## How it works
| Path | What |
|---|---|
| `data/videos.json` | Every public video. Written by `tools/sync.py` only |
| `data/songs.json` | Our tidy name and category (`cat`) per video; `slug` sets the last part of the page address |
| `data/categories.json`, `data/featured.json` | Sections in order, each with its folder name; the popular songs on the home page: the first one with lyrics gets the large player |
| `lyrics/<video id>.txt` | The words. First line `source: ...`, blank line, then verses, each with an optional `[ಪ]` or `[1]` line |
| `tools/build.py` | Writes `index.html`, `songs/`, `sahitya/`, `about/`, `shlokas/`, `stories/`, `occasions/`, `books/`, `en/`, `sitemap.xml`. Never edit those by hand |
| `data/layout.json` | The three main pages (songs, shlokas, stories) and their sections; shlokas by deity; occasions; the videos shown for each weekday, Sunday first. A video can be in several groups |
| `data/redirects.json` | Old page address to video id, for pages that moved; an empty id sends people to the home page |
| `assets/` | Style, search script, font, the two portraits (`singer.webp`, `namaste.webp`) and the logo |

- Build: `python tools/build.py`. Songs without lyrics: `python tools/build.py --missing`.
- Check: `python tools/build.py --check` and `python tools/test_site.py`. Only Python's standard library is used.
- See it: `python -m http.server 8077`, then http://localhost:8077.

## Rules
- **Lyrics** come only from the singer, or from text the channel itself published for that video, word for word. Never from memory, a lyrics website or speech recognition. No source, no lyrics: the page then says they are not added yet.
- Songs by modern writers need the writer's permission before the words go up, even if the words are in the video's description. Traditional, folk and old songs are fine.
- Player: the standard click-to-play YouTube embed. No autoplay and no script that starts it.
- Write the singer as ಚಂದ್ರಕಲಾ ಜೆ ಐಲಿ / Chandrakala J Ayli. Never write that pictures were made with AI.
- Two languages: Kannada at the main address, English under `en/` with the same paths. Both come from the same templates: every text on a page is `say(kannada, english)`.
- English song names come from `en` in `data/songs.json`; without it `tools/roman.py` spells the Kannada name in English letters. Lyrics in English letters are made the same way, never typed.
- No Shorts on the site (owner, 2027-01-01). `data/videos.json` still lists them, so the sync can tell them apart; the only one linked is the book launch video on `books/`.
- One folder per section: `songs/<section>/<song>/`. Keep pages short: a long list gets split, not added to the home page.
- Page addresses are permanent. Changing a live song's `slug` or `cat` moves its page, so add the old address to `data/redirects.json`.
- Work on a branch. Open a pull request after the owner has checked the page. The owner merges, and merging publishes the site.

## Decisions
- Built pages are committed, because GitHub Pages serves the files as they are.
- YouTube's paged lists repeat and skip videos, so the sync joins four lists with the saved ids, and drops a video only when YouTube no longer shows it as public.
- `ಮನಸಾ ಸತತಂ ಸ್ಮರಣೀಯಂ` (`s1LLs1MO3sI`) has words in its description but is left without lyrics until its writer and permission are checked.
