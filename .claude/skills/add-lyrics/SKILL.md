---
name: add-lyrics
description: Add or correct the lyrics of a song on the songbook site. Use for "add lyrics", "here are the words", a photo of a lyrics page, "fix this line", or "which songs need lyrics".
---
1. Find the video id by name in `data/songs.json`. If two songs fit, ask which one.
2. Allowed sources: words the owner or singer gives, or words in that video's own description. Nothing else. If a modern writer may have written the song, ask about permission first.
3. Write `lyrics/<id>.txt`:

   ```
   source: given by the singer, 2027-01-05

   [ಪ]
   first line
   second line

   [1]
   first line
   ```
   Keep every word and spelling as given. Drop only verse marks such as `//1//` or `॥ ೧ ॥`, which become the `[1]` line.
4. From a photo, type what is printed. List the words you could not read and ask; do not guess.
5. Build, check, and compare the page with the source line by line.

To choose what to ask the singer for next: `python tools/build.py --missing`, with songs in `data/featured.json` first.
