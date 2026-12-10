# Site media

The page works with the stills alone; the videos take over when they load.

| File | What | Made from |
|---|---|---|
| `trailer.mp4` | The trailer, 1920×1080 | Not kept in git: `site.yml` downloads it from the `trailer` release. Built by `art/trailer2` (`edit.py` then `mix.py`), from shots filmed in the game with `Film.Begin` (`Dev/Film.Sequel.cs`). |
| `trailer.jpg` | Trailer poster, 1280×720 | The title card, 62 s in. |
| `w1.mp4` … `w5.mp4` | One silent loop per wing, 1280×720, under 1.5 MB | Trailer shots: w1 paws (T04), w2 the Harvester (T06), w3 the Claw (T08), w4 the belts (T10), w5 GUSZILLA's feast (T12). |
| `w1.jpg` … `w5.jpg` | Wing stills and video posters, 960×540 | The first frame of each loop. |
| `play.jpg` | Behind the "Play now" button, 1280×720 | Shot P1, a play frame with the HUD. |

Images in `../img` are built by `art/brand/site.py`; the logo by `art/brand/logo.py`, the app icons by `art/brand/icon.py`.
