# Newest cut of every ad (Dec 25, 2026)

Paths are inside `c/`. Older cuts sit beside these files. Names follow "Ad naming convention (Dec 20)".

| Ad | Newest cut | 9x16 | 4x5 |
|---|---|---|---|
| A01 League meme (winning on Meta) | v1 | video1-league-meme-real.mp4 | video1-league-meme-feed-real.mp4 |
| A01 League meme, first TikTok cut | v4 | video1-league-meme-v4.mp4 | video1-league-meme-feed-v4.mp4 |
| A01 League meme, French film cut (ran on Reddit) | v11 | none | dec24/DB_A01v11_league-meme_4x5.mp4 |
| A01 League meme, "her run" with the logo and a "+ Web" end card (newest League ad; John, Dec 25: the line is "she") | v12 | dec25/DB_A01v12_league-meme_9x16.mp4 | dec25/DB_A01v12_league-meme_4x5.mp4 |
| A01b League meme, "his run" (don't use for new ads: Claude's line change, John wants "she") | v1 | dec24/DB_A01bv1_league-meme-he_9x16.mp4 | dec24/DB_A01bv1_league-meme-he_4x5.mp4 |
| A02 Blatant | v1 | video2-blatant-real.mp4 | video2-blatant-feed-real.mp4 |
| A03 Vibe | v1 | video3-vibe-real.mp4 | video3-vibe-feed-real.mp4 |
| A04 Bach to back | v1 | video4-bach-onlyblocks.mp4 | video4-bach-feed-onlyblocks.mp4 |
| A05 Zero ads, one orchestra | v1 | video5-orchestra-onlyblocks.mp4 | video5-orchestra-feed-onlyblocks.mp4 |
| A06 Do you hate ads | v1 | video6-hate-ads-onlyblocks.mp4 | video6-hate-ads-feed-onlyblocks.mp4 |
| A07 TRIPLE open | v3 | tiktok-triple-open-v3.mp4 | meta-triple-open-feed.mp4 |
| A08 No solution | v2 | video8-no-solution.mp4 | video8-no-solution-feed.mp4 |
| A09 Bach in my day (old cut) | v1 | video10-bach-in-my-day.mp4 | video10-bach-in-my-day-feed.mp4 |
| A10 Bach in my day | v8 | dec22/DB_A10v8_bach_9x16.mp4 | not saved |
| A11 Hype friend | v8 | dec24/DB_A11v8_hype-friend_9x16.mp4 | dec24/DB_A11v8_hype-friend_4x5.mp4 |
| A11b Go legendary... or not | v4 | dec20/a11b-go-legendary-or-not-v4-9x16.mp4 | not saved |
| A12 One away | v5 | dec20/a12-one-away-v5-9x16.mp4 | not saved |
| A13 Skip in 5 | v7 | dec22/DB_A13v7_skip-in-5_9x16.mp4 | not saved |
| A14 Leaderboard | v8 | dec22/DB_A14v8_leaderboard_9x16.mp4 | not saved |
| A15 Happy place | v7 | dec22/DB_A15v7_happy-place_9x16.mp4 | not saved |
| A16 Same pieces | v6 | dec22/DB_A16v6_same-pieces_9x16.mp4 | not saved |
| A17 Cosmetics setup | v4 | dec20/a17-cosmetics-setup-v3-9x16.mp4 (file name says v3; it is the hub's v4) | not saved |
| A18 Legendary setup | v2 | dec20/a18-legendary-setup-v2-9x16.mp4 | not saved |
| A18b Legendary setup, TikTok cut | v2 | dec24/DB_A18bv2_legendary-setup_9x16.mp4 | dec24/DB_A18bv2_legendary-setup_4x5.mp4 |
| A19 Winter Pack free | v2 | dec20/a19-winter-pack-free-v2-9x16.mp4 | not saved |
| A20 Winter Pack: already play? | v2 | dec20/a20-winter-pack-already-play-v2-9x16.mp4 | not saved |
| A21 Rage bait | v4 | dec22/DB_A21v4_rage-bait_9x16.mp4 | dec24/DB_A21v4_rage-bait_4x5.mp4 |
| J1 With the Dev, Ep. 1 | v8 | dec22/DB_J1v8_with-the-dev-ep1_9x16.mp4 | wide (16x9): dec22/DB_J1w1_with-the-dev-ep1-full_16x9.mp4 |
| J2 With the Dev, Endless | v2 | dec23/DB_J2v2_with-the-dev-endless_9x16.mp4 | none |
| J3 How the game makes money (YouTube Short, 42 s) | v2 | dec24/DB_J3v2_how-it-makes-money_9x16.mp4 | none |
| J4 Locker tour (YouTube Short, 49 s) | v1 | dec24/DB_J4v1_locker-tour_9x16.mp4 | none |
| J5 $350,000 quote, "I built my game with AI" (long YouTube video, 5:24, not posted) | v4 | none | wide (16x9), in two pieces, see Notes: dec24/DB_J5v4_350k-quote_16x9.mp4.part1 and .part2 |

## Notes
- J3 and J4 are new cuts from John's Dec 24 recording, not posted yet (hub item c-marketing-youtube-no-ads-video). J3 v2 adds "So far, almost nobody has." after his last line; v1 was only sent in a chat.
- J5 is the original 5:24 file from Dec 23, unchanged (1920x1080, 122,645,415 bytes), with its thumbnail (`dec24/DB_J5v4_350k-quote_thumb.png`) and captions (`dec24/DB_J5v4_350k-quote_captions.srt`). Hub item c-marketing-youtube-ai-dev-video. GitHub refuses files over 100 MB, so the video is stored in two pieces. Download both and join them; never upload one piece alone:
  `cat DB_J5v4_350k-quote_16x9.mp4.part1 DB_J5v4_350k-quote_16x9.mp4.part2 > DB_J5v4_350k-quote_16x9.mp4`
  The joined file's SHA-256 must be `96f284eb2c4679cdb98b5995070d7b1e627c7a1b2c3d4a88553f6975e70c4cc4`.
- Everything else in `dec24/` is a rebuild made Dec 24 from the original scripts, footage and music (`dec24-specs/`), because the first files were only ever sent in a chat.
- "not saved": the 4x5 cuts of A10 to A20 used in the Dec 21 Meta test were uploaded to Meta but never saved here.
- League meme v5 to v10 were drafts replaced by v11 before running, and were never saved.
