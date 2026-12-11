# Site media

The page works with the stills alone; the videos take over when they load.

| File | What | Made from |
|---|---|---|
| `trailer.mp4` | The trailer, 1920×1080 at about 5 Mbps | Not kept in git: `site.yml` downloads it from the `trailer` release. Built by `art/trailer2` (`edit.py` then `mix.py`), from shots filmed in the game with `Film.Begin` (`Dev/Film.Sequel.cs`), then made smaller for the web (below). |
| `trailer.vtt` | English captions for the trailer | The lines in `art/trailer2/voice.py`, at the times `art/trailer2/mix.py` puts them. |
| `trailer.jpg` | Trailer poster, 1280×720 | The title card, 62 s in. |
| `w1.mp4` … `w5.mp4` | One silent loop per wing, 1280×720 with a crossfaded seam, 1.4–2 MB | Site shots S1–S5 in `Dev/Film.Sequel.cs`, filmed at 2560×1440: w1 Gus eating in the Lockup, w2 the Harvester coming at the camera, w3 the Claw in the Lagoon, w4 a crew digger, w5 GUSZILLA's feast. |
| `w1.jpg` … `w5.jpg` | Wing stills and video posters, 1600×900 | A frame from each shot. |
| `play.jpg` | Behind the "Play now" button, 1920×1080 | Shot P1, a play frame with the HUD. |

Images in `../img` are rendered in Blender and composed by `art/brand/site_art.py`: `evo.py` renders Gus's five forms, `bodies.py` the full-body cast shots, `radio.py` Hoyt's police radio, `props.py` the Claw, drone and conveyor, and `art/site/cash.py` the money. `art/brand/site.py` makes GUSZILLA (`gus.webp`), the Paws and Wheels cards, the share card (`card.jpg`) and the pillar icons. The logo is built by `art/brand/logo.py`, the app icons and favicons by `art/brand/icon.py`.

To film the loops: in the editor's play mode, `LT.Film.Begin(folder, "S")`. Each loop's end then fades into the moments just before its start, so it repeats without a jump. For a loop LEN seconds long that starts START seconds into the shot, with a FADE-second seam, the first trim runs from START+FADE to START+FADE+LEN, the second from START to START+FADE, and the fade starts at LEN−FADE. Work the numbers out first, because ffmpeg won't add them up. The shots are 8 s long (S3, in slow motion, 5.83 s), so the loops are START 0 and FADE 0.6, and LEN is the shot less the fade: 7.4 s (S3 5.23 s). For S1:

```sh
ffmpeg -i S1.mp4 -filter_complex "[0]trim=0.6:8,setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,fps=30,settb=1/30[a];[0]trim=0:0.6,setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,fps=30,settb=1/30[b];[a][b]xfade=duration=0.6:offset=6.8,format=yuv420p" -an -c:v libx264 -preset slower -crf 29 -movflags +faststart w1.mp4
```

The loops here use CRF 29. Raise it for a loop that comes out over about 2 MB.

The trailer's web copy is the master scaled to 1080p at about 5 Mbps, in two passes:

```sh
ffmpeg -i build/trailer2/trailer.mp4 -vf scale=1920:-2:flags=lanczos -c:v libx264 -preset slower -b:v 4750k -maxrate 8M -bufsize 16M -pix_fmt yuv420p -pass 1 -an -f null /dev/null
ffmpeg -i build/trailer2/trailer.mp4 -vf scale=1920:-2:flags=lanczos -c:v libx264 -preset slower -b:v 4750k -maxrate 8M -bufsize 16M -pix_fmt yuv420p -pass 2 -c:a copy -movflags +faststart trailer.mp4
```
