"""Records the Legal Tenderizer 2 trailer voices with ElevenLabs, four takes of every line.

  ELEVENLABS_API_KEY=... python3 art/trailer2/voice.py          all lines
  ELEVENLABS_API_KEY=... python3 art/trailer2/voice.py 05 12    some of them
  FRESH=1 ...                                                   record again even if a take exists

Takes go to build/trailer2/takes/<id>_<n>.mp3 (takes that already exist are skipped).
Then listen with:  uv run --python 3.12 --with librosa --with mlx-whisper python art/trailer2/judge.py build/trailer2/takes"""
import base64, json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'art', 'audio'))
from voices import VOICE

OUT = os.path.join(ROOT, 'build', 'trailer2', 'takes')
NARRATOR = '2cW6cjkWenOhW7QrnJbJ'
WHO = dict(VOICE, narrator=NARRATOR)
LINES = {
    # Act 1: Two years later
    '01': ('narrator', '[epic movie trailer voice] [hushed] Two years ago... they shredded ONE BILLION bundles of cash.'),
    '02': ('nickel', '[whispers, scheming] Psst. You know what they keep in an evidence room?'),
    '03': ('narrator', '[epic movie trailer voice] [building] This time... there are FIVE vaults.'),
    # Act 2: Five vaults
    '04': ('penny', '[fast, cocky, unimpressed] Uncle Nickel, I built you a bulldozer. Try not to drive it into Gus.'),
    '05': ('narrator', '[shouting with explosive excitement] DIG it! DRIVE it! GRAB it! HIRE A CREW for it!'),
    '06': ('gus', '[ravenous, booming, monstrous] GUS! IS! STILL! HUNGRY!'),
    # Act 3: Somebody is counting
    '07': ('audit', '[polite, pompous, passive-aggressive] Excuse me. I am counting that.'),
    '08': ('dime', '[raspy old-timer, unbothered] Kid, I been counted before. Play dead.'),
    '09': ('narrator', '[epic movie trailer voice] [hushed, tense, building] Three point six TRILLION bundles...'),
    # Act 4: Finale
    '10': ('narrator', '[epic movie trailer voice] [roaring, triumphant] ...and ONE very hungry shredder!'),
    '11': ('narrator', '[booming, huge title reveal] LEGAL TENDERIZER... TWO!'),
    '12': ('narrator', '[excited, joyful, inviting] Free on Mac, Windows, Linux, your phone... and right in your browser!'),
}
TAKES = ((0.0, 1), (0.0, 2), (0.5, 3), (0.5, 4))    # stability (how freely it is acted) and seed, per take n=1..4


def take(job):
    k, n, stability, seed = job
    path = f'{OUT}/{k}_{n}.mp3'
    if os.path.exists(path) and not os.environ.get('FRESH'): return None
    who, text = LINES[k]
    body = dict(text=text, model_id='eleven_v3', voice_settings=dict(stability=stability, similarity_boost=.75), seed=seed)
    for attempt in range(8):
        q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{WHO[who]}/with-timestamps?output_format=mp3_44100_128',
                                   json.dumps(body).encode(), {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(q, timeout=300) as r: j = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            if e.code == 429 or e.code >= 500: time.sleep(3 * 2 ** attempt); continue
            return f'{k}_{n}: {e.code} {msg}'
        except (urllib.error.URLError, TimeoutError) as e:
            time.sleep(3 * 2 ** attempt)
    else:
        return f'{k}_{n}: gave up'
    open(path, 'wb').write(base64.b64decode(j['audio_base64']))
    return f'{k}_{n}: {len(text)} chars'


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    jobs = [(k, n, s, seed) for k in sys.argv[1:] or LINES for n, (s, seed) in enumerate(TAKES, 1)]
    with ThreadPoolExecutor(2) as e:     # the account allows two requests at once
        for r in e.map(take, jobs):
            if r: print(r, flush=True)
    print(len(os.listdir(OUT)), 'takes')
