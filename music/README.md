# Sublime Games music library

One shared folder of public-domain and CC0 classical recordings for every Sublime Games app (Daily Blocks and Ann's Shelf). John, Dec 12, 2026: "both projects sharing the same music folder so when I add it to one it adds to both"; load music "whichever [way] makes the most sense and takes the least amount of space and makes for the fastest install".

- Master copy: `~/dev/sublime-music/` on the Mac (this folder).
- Published at https://mojo451209.github.io/music/ (the `music/` folder of the mojo451209.github.io repo). The apps read `music.json` there and fetch each piece the first time it comes up, then keep it on the phone, so the apps stay small and a new piece reaches every app without a new build.
- Each app ships only a few short, calm pieces (Ann's Shelf: Satie, Bach's Air, Pachelbel) so music plays on first launch and offline.

## Files
- `music.json`: the list. Per piece: id, title, composer, performer, source (Wikimedia Commons page), license, mood (calm, sweeping, lively, exciting), seconds, and the two files with their sizes.
- `m4a/<id>.m4a`: mono AAC 48 kbps (Ann's Shelf; iOS can't play Ogg).
- `ogg/<id>.ogg`: stereo Ogg Vorbis q2, 44.1 kHz (Daily Blocks / Godot).
- Both: silence trimmed, 0.3 s fade in, 2 s fade out, two-pass loudnorm to -20 LUFS (true peak -1.5 dBTP). Never re-encode the oggs from the m4as.

## Adding a piece
1. Use only recordings whose own license is public domain or CC0 (read it on the Commons page). A public-domain composition is not enough: the recording must be free too. Good sources: the Musopen Kickstarter Project category on Commons, US military band recordings.
2. Make both files with the recipe above (`process.py` in this folder does it), add an entry to `music.json`, and publish the folder to the site.
3. That's it: both apps pick it up from `music.json`.

## Credits
See `music.json` (performer, source and license for every piece). None require credit; we credit anyway in each app's credits.
