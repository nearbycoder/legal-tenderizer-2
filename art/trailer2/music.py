"""Records the Legal Tenderizer 2 trailer music with ElevenLabs, one part per act, then measures the act structure.

  ELEVENLABS_API_KEY=... python3 art/trailer2/music.py 1 2        record seeds 1 and 2 (existing files are skipped)
  python3 art/trailer2/music.py measure                          loudness over time and the act boundaries of every recording

Recordings go to build/trailer2/music/<seed>.mp3."""
import glob, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'build', 'trailer2', 'music')
# The first trailer's sound (heist caper big band, slap bass, huge drums), two years later: more modern and bigger.
STYLE = ['instrumental blockbuster movie trailer music', 'heist caper comedy', 'funky big band brass section', 'slap bass',
         'enormous hybrid cinematic drums', 'modern trailer sound design, braams, risers and sub drops', 'tight modern drum machine hats under live drums',
         'wide punchy modern trailer mix', '128 bpm', 'E minor']
AVOID = ['vocals', 'lyrics', 'singing', 'spoken word', 'choir words', 'lo-fi', 'sad', 'dubstep wobble', 'weak ending', 'fade out']
ACTS = [  # ms, name, what happens (<= 200 chars of chunk text), extra styles
    (14000, 'Two Years Later', 'quiet and mysterious, ticking clock, low synth pulse, tiptoeing pizzicato and muted trumpet, slowly building, last second a sharp rising whoosh',
     ['mysterious', 'sparse', 'slow build']),
    (26000, 'Five Vaults', 'explosive drop on the first beat, huge big band brass riff, slap bass, giant drums, wah guitar and synth stabs, joyful, unstoppable, gets bigger',
     ['explosive', 'high energy', 'joyful']),
    (13000, 'Somebody Is Counting', 'sudden hush, a lone ticking clock and a low tense string drone, soft sub pulse, sneaky plucks, last three seconds an enormous riser',
     ['hushed', 'tense', 'suspense']),
    (22000, 'Finale', 'massive drop on the first beat, the brass riff returns with full orchestra and synths, screaming trumpets, double time drums, one gigantic final hit then silence',
     ['epic', 'triumphant', 'maximum energy', 'hard stop ending']),
]


def plan():
    chunks = []
    for ms, n, t, s in ACTS:
        text = '[%s] {instrumental, %s}' % (n, t)
        assert len(text) <= 200, (n, len(text))
        chunks.append(dict(text=text, duration_ms=ms, positive_styles=STYLE + s, negative_styles=AVOID))
    return dict(chunks=chunks)


def record(seed):
    path = f'{OUT}/{seed}.mp3'
    if os.path.exists(path): return f'{seed}: exists'
    body = dict(model_id='music_v2_5', seed=seed, composition_plan=plan())
    for attempt in range(8):
        q = urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_48000_192', json.dumps(body).encode(),
                                   {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(q, timeout=900) as r: data = r.read()
            break
        except urllib.error.HTTPError as e:
            msg = e.read()[:500]
            if e.code == 429 or e.code >= 500: time.sleep(5 * 2 ** attempt); continue
            return f'{seed}: {e.code} {msg}'
    else:
        return f'{seed}: gave up'
    open(path, 'wb').write(data)
    return f'{seed}: {len(data) // 1024} KB'


def loudness(f):
    """Momentary (400 ms) loudness in LUFS, ten times a second, from ffmpeg's ebur128 filter."""
    err = subprocess.run(['ffmpeg', '-nostats', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    pts = [(float(t), float(m)) for t, m in re.findall(r't:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)', err)]
    return pts


def measure(f):
    """Finds the act boundaries by loudness rules rather than trusting the plan (the model drifts by a few seconds):
    drop 2 = the first big rise near the end of act 1, hush 3 = where act 2's level first falls 8 dB and stays down,
    drop 4 = where it climbs back to act 2's level, stop = where the last held sound falls away. Times are the
    momentary-loudness times minus 0.2 s (ebur128's 400 ms window), in seconds."""
    pts = loudness(f)
    t = [p[0] for p in pts]; m = [max(p[1], -70) for p in pts]
    end = t[-1]
    avg = lambda a, b: sum(x for tt, x in zip(t, m) if a <= tt < b) / max(1, sum(1 for tt in t if a <= tt < b))
    b1 = ACTS[0][0] / 1000; b2 = b1 + ACTS[1][0] / 1000; b3 = b2 + ACTS[2][0] / 1000
    # Drop 2: the biggest 1 s rise within 4 s of the planned boundary, placed at the first frame that rises.
    rise = max((tt for tt in t if abs(tt - b1) <= 4), key=lambda tt: avg(tt, tt + 1) - avg(tt - 1, tt))
    drop2 = next(tt for tt, x in zip(t, m) if tt >= rise - 1 and x > avg(rise - 1, rise) + 4)
    level2 = avg(drop2 + 2, b2 - 2)
    stays = lambda tt, cond, d: all(cond(x) for t2, x in zip(t, m) if tt <= t2 < tt + d)
    hush3 = next(tt for tt in t if tt > drop2 + 10 and stays(tt, lambda x: x < level2 - 8, 1.5))
    drop4 = next(tt for tt in t if tt > hush3 + 1.5 and stays(tt, lambda x: x > level2 - 6, 0.5))
    top = max(m)
    last_hit = max(tt for tt, x in zip(t, m) if x > top - 3)
    held = avg(last_hit, last_hit + 0.5)
    stop = next((tt for tt in t if tt > last_hit and stays(tt, lambda x: x < held - 12, 1)), end)
    acts = [avg(0, drop2), avg(drop2, hush3), avg(hush3, drop4), avg(drop4, stop)]
    fall = avg(stop - 0.6, stop - 0.1) - avg(stop + 0.1, stop + 0.6)
    r = lambda x: round(x - 0.2, 1)
    return dict(file=os.path.relpath(f, ROOT), length=round(end, 2), act1_to_2_drop=r(drop2), act2_to_3_hush=r(hush3), act3_to_4_drop=r(drop4),
                last_hit=r(last_hit), hard_stop=r(stop), stop_fall_db_per_0_5s=round(fall, 1), silent_after=round(end - stop, 1),
                act_lufs=[round(a, 1) for a in acts], hush_floor_lufs=round(min(x for tt, x in zip(t, m) if hush3 <= tt < drop4), 1),
                curve_2s=' '.join(f'{avg(s, s + 2):.0f}' for s in range(0, int(end), 2)))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:2] == ['measure']:
        for f in sorted(glob.glob(f'{OUT}/*.mp3')): print(json.dumps(measure(f)), flush=True)
    else:
        with ThreadPoolExecutor(2) as e:    # the account allows two requests at once
            for r in e.map(record, map(int, sys.argv[1:] or ['1'])): print(r, flush=True)
