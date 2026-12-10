# Site media

The page works with the stills alone; the videos take over when they load.

| File | What | Made from |
|---|---|---|
| `trailer.mp4` | The trailer, 1920×1080 | Not kept in git: `site.yml` downloads it from the `trailer` release. Built by `art/trailer2` (`edit.py` then `mix.py`), from shots filmed in the game with `Film.Begin` (`Dev/Film.Sequel.cs`). |
| `trailer.jpg` | Trailer poster, 1280×720 | The title card, 62 s in. |
| `w1.mp4` … `w5.mp4` | One silent loop per wing, 1600×900, under 1.6 MB | Site shots S1–S5 in `Dev/Film.Sequel.cs`, filmed at 2560×1440: w1 Gus eating in the Lockup, w2 the Harvester coming at the camera, w3 the Claw in the Lagoon, w4 a crew digger, w5 GUSZILLA's feast. |
| `w1.jpg` … `w5.jpg` | Wing stills and video posters, 1600×900 | A frame from each loop. |
| `play.jpg` | Behind the "Play now" button, 1920×1080 | Shot P1, a play frame with the HUD. |

Images in `../img` are rendered in Blender and composed by `art/brand/site_art.py`: `evo.py` renders Gus's five forms, `bodies.py` the full-body cast shots, `radio.py` Hoyt's police radio, `props.py` the Claw, drone and conveyor, and `art/site/cash.py` the money. The logo is built by `art/brand/logo.py`, the app icons by `art/brand/icon.py`.

To film the loops: in the editor's play mode, `LT.Film.Begin(folder, "S")`; then encode each one with `ffmpeg -i S1.mp4 -vf scale=1600:900:flags=lanczos -an -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p -movflags +faststart w1.mp4`.
