---
name: check-site
description: Check the songbook site before a pull request or after a merge. Use for "is the site ok", "check the page", "is it live".
---
Before a pull request:
1. `python tools/build.py --check` and `python tools/test_site.py`.
2. Open http://localhost:8077 (start `python -m http.server 8077` if needed) at phone width (390) and desktop width. Look at the home page, `songs/`, one section, a song with lyrics, a song without, `shlokas/`, `stories/`, one occasion, `sahitya/`, `shorts/` and `about/`, in Kannada and under `en/`, and press the language button on one of them. On `songs/`, search one Kannada and one English word. Do not press play on the videos.
3. `git diff --stat`: only expected files, and no keys or private details.

After the owner merges: wait for the Pages build (`gh run list --limit 3`), then confirm the numbers on the live `songs/` page add up to the same number of songs that `python tools/build.py --check` prints.
