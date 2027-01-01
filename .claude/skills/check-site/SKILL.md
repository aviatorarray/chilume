---
name: check-site
description: Check the songbook site before a pull request or after a merge. Use for "is the site ok", "check the page", "is it live".
---
Before a pull request:
1. `python tools/build.py --check` and `python tools/test_site.py`.
2. Open http://localhost:8077 (start `python -m http.server 8077` if needed) at phone width (390) and desktop width. Look at the home page, a song with lyrics, a song without, and `shorts/`. Search one Kannada and one English word. Do not press play on the videos.
3. `git diff --stat`: only expected files, and no keys or private details.

After the owner merges: wait for the Pages build (`gh run list --limit 3`), then confirm the live home page shows the same number of songs as `python tools/build.py --check` prints.
