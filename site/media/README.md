# Site media

The page works with the stills alone; drop the videos in with these names and they take over.

| File | What | Notes |
|---|---|---|
| `trailer.mp4` | The trailer | 16:9, H.264 + AAC, 1920×1080 or 1280×720. Plays with controls, nothing preloads until it's clicked. The site workflow currently downloads `trailer.mp4` from the `trailer` release into `site/`; the page tries `media/trailer.mp4` first and then `trailer.mp4`, so either place works. |
| `trailer.jpg` | Trailer poster | 1280×720. The current one is a placeholder key art (logo, Nickel, GUSZILLA, Penny). Replace it with a frame from the trailer if you like. |
| `w1.mp4` … `w5.mp4` | One short silent loop per wing | 16:9, about 6–10 s, muted, H.264, 1280×720 at most, under ~1.5 MB each. Wing 1 Evidence Lockup, 2 Armored Depot, 3 The Lucky Lagoon, 4 The Press Hall, 5 The Reserve. They load only when scrolled into view; if a file is missing the still stays up. Show the money piles and the wing's new toy (paws, the Dozer, the Claw, the belts, GUSZILLA). |
| `w1.jpg` … `w5.jpg` | Wing stills and video posters | 16:9, about 960×540. Now editor renders of each pit; swap in the first frame of each loop. |
| `play.jpg` | Behind the "Play now" button | 1280×720, a gameplay frame from the start of wing 1. |

Images in `../img` are built by `art/brand/site.py`; the logo by `art/brand/logo.py`, the app icons by `art/brand/icon.py`.
