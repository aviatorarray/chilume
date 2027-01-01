# Chilume songbook

Every public video of the Kannada channel [Chilume](https://www.youtube.com/@chilumeKannada), with lyrics where the singer has given them: https://aviatorarray.github.io/chilume/

Plain HTML, CSS and JavaScript, built by a small Python script with no packages to install.

- Build: `python tools/build.py`
- Check: `python tools/build.py --check` and `python tools/test_site.py`
- See it locally: `python -m http.server 8077`, then http://localhost:8077

How the files fit together, and the rules for lyrics, are in `CLAUDE.md`.

New videos: a daily GitHub job opens a pull request. It needs a repository secret `YOUTUBE_API_KEY` and, under Settings > Actions > General, "Allow GitHub Actions to create and approve pull requests".

Fonts, for Kannada and English: Noto Serif Kannada (headings) and Noto Sans Kannada (text), SIL Open Font License (`assets/noto-serif-OFL.txt`, `assets/noto-sans-OFL.txt`). Songs, lyrics pages and pictures: all rights reserved.
