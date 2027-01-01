# Chilume songbook

Static site: one page per song, with the YouTube video and the lyrics. Plain HTML, CSS and JavaScript; nothing to build.

- See it locally: `python -m http.server 8077` in this folder, then open http://localhost:8077 (the YouTube player does not work when a file is opened by double-click).
- New song: copy `songs/karpuraarati/`, change the video id, text and lyrics, and add a line to `index.html`.
- Use the standard YouTube embed: no autoplay and no script that starts it. Autoplayed embeds do not add views, and ads need click-to-play (YouTube Help 171780, 132596).
- Lyrics come only from the singer or a trusted source, word for word.

Font: Tiro Kannada, SIL Open Font License (`assets/tiro-kannada-OFL.txt`). Songs, lyrics pages and pictures: all rights reserved.
