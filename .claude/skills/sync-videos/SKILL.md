---
name: sync-videos
description: Bring new YouTube uploads onto the songbook site and give them proper names and categories. Use for "add the new videos", "update the site", "is every video there", or after a new upload.
---
1. Start a branch `chore/sync-videos-<date>` from an up-to-date `main`. If a pull request from the daily job is open, work on its branch instead.
2. Get the list. `tools/sync.py` needs `YOUTUBE_API_KEY` in the environment; never ask for the key in chat or write it to a file. On the owner's PC run `C:\Work\Chilume\00-Channel\playlists\.venv\Scripts\python.exe C:\Work\Chilume\00-Channel\playlists\sync_songbook.py`, which uses the saved sign-in. With neither, say so and stop.
3. For each new long video, add a line to `data/songs.json`: `name` is the song's own first words in Kannada, without "ಸುಂದರ ಹಾಡು", the singer or the channel; `cat` is a code from `data/categories.json`. Take the name from the video's title or description only.
4. For each new song, look for its words with the `add-lyrics` skill.
5. Build, check, test. Report how many videos were added, which went, and which songs need lyrics.
