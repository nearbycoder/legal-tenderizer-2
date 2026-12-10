"""Records the sequel's sound effects with ElevenLabs (a few are synthesised with numpy instead).

  ELEVENLABS_API_KEY=... uv run --with numpy --with librosa --with soundfile --with scipy python art/audio/sfx2.py                 whatever is missing
  ELEVENLABS_API_KEY=... uv run --with numpy --with librosa --with soundfile --with scipy python art/audio/sfx2.py dozer_hit lockdown   new takes of these
  uv run --with numpy --with librosa --with soundfile --with scipy python art/audio/sfx2.py check                                   levels, lengths and loop seams
  uv run --with numpy --with librosa --with soundfile --with scipy python art/audio/sfx2.py reloop                                  remake the loops from the raw takes

Each sound is: what to ask for, seconds to ask for, longest it may be in the game, loudness in dB, how many variations.
Files go to game/Assets/Resources/Audio as 44.1 kHz mono 16-bit WAV, like the first game's (see sfx.py). A sound with
variations is written as name_1, name_2…, which Sfx.Play(name) picks between at random. Loops have no fades and are made
seamless with an equal-power crossfade of their own end into their start. Raw takes are kept in build/sfx2."""
import glob, io, json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'game', 'Assets', 'Resources', 'Audio')
RAW = os.path.join(ROOT, 'build', 'sfx2')
SR = 44100
GAME = ', polished cartoon video game sound effect, clean, close, no music, no voice'
CROWD = ', polished cartoon video game sound effect, clean, close, no music'
JINGLE = ', short polished video game jingle, big band brass and orchestra, heist caper mood'
ROOM = ', seamless ambient background loop, no music, no voices, no sudden events'

# Loops: (crossfade seconds). Ambience is made of two takes joined into one long loop.
LOOPS = {'dozer_loop': .25, 'harvester_loop': .25, 'claw_move': .25, 'cannon_suck': .25, 'conveyor_loop': .25, 'lift_loop': .3,
         'alarm_loop': .08, 'press_loop': .2, 'magnet_hum': .3, **{f'ambient_w{i}': 2.0 for i in range(1, 6)}}

SOUNDS = {
    # Wheels: the Dozer and the Harvester
    'dozer_start': ('small diesel mini bulldozer engine cranks, sputters, then catches into a chugging idle', 2.6, 2.4, -14, 1),
    'dozer_loop': ('small diesel mini bulldozer engine running at a steady chugging idle with rattling metal tracks, perfectly constant, no start, no stop', 6, 6, -19, 1),
    'dozer_dump': ('bulldozer hopper tips up and dumps a huge load of paper money, hydraulic whine, metal clank, avalanche of paper', 2.6, 2.4, -13, 1),
    'dozer_hit': ('small bulldozer blade shoves into a heap of paper money bricks, one heavy crunchy thump', .8, .6, -14, 3),
    'harvester_loop': ('spinning combine harvester reel chewing through paper money, steady whirling blades and papery shredding, perfectly constant', 6, 6, -19, 1),
    # Claw
    'claw_move': ('overhead gantry crane trolley rolling along a steel rail, steady electric motor whine, perfectly constant', 5, 5, -21, 1),
    'claw_drop': ('giant arcade claw drops on its cable, fast whirring winch unspooling, then a metal clunk', 1.4, 1.2, -15, 1),
    'claw_grab': ('giant metal claw snaps shut on a big bundle of paper money, mechanical clamp and papery crunch', .9, .7, -14, 2),
    'claw_release': ('giant metal claw springs open and drops a load of paper money, pneumatic hiss and papery cascade', 1.4, 1.2, -15, 1),
    'claw_motor_stop': ('electric crane motor winds down and stops, falling whine and a soft brake clunk', 1, .8, -18, 1),
    # Paws: the Money Cannon
    'cannon_suck': ('powerful air cannon inhaling a stream of paper banknotes, steady roaring suction and fluttering paper, perfectly constant', 5, 5, -19, 1),
    'cannon_fire': ('pneumatic cannon fires a burst of banknotes, punchy air blast thoomp and paper flurry', 1.1, .9, -12, 1),
    'cannon_charge': ('air cannon charging up, rising pneumatic whine and pressure hiss building to full', 1.6, 1.5, -16, 1),
    # Crew and conveyors
    'conveyor_loop': ('industrial conveyor belt running steadily, rolling rollers and soft rhythmic clatter, perfectly constant', 6, 6, -22, 1),
    'tube_whoosh': ('pneumatic tube shoots a capsule through a long pipe, fast whoosh then a thunk', 1, .8, -16, 2),
    'crew_hire': ('new crew member hired, cheeky brass stinger with a finger snap' + JINGLE, 1.8, 1.7, -16, 1),
    'crew_dig': ('small animal digs furiously with its claws into a pile of paper money, quick scrabbling rustle', .8, .6, -19, 3),
    'crew_cheer': ('a small group of squeaky cartoon critters cheer hooray together, short and happy', 1.6, 1.5, -16, 1),
    # The freight lift
    'lift_start': ('heavy freight elevator lurches into motion, metal clunk, chains tighten, motor whirs up', 2, 1.8, -15, 1),
    'lift_loop': ('old freight elevator moving steadily, low motor hum, humming cables, slightly rattling metal cage, perfectly constant', 6, 6, -21, 1),
    'lift_arrive': ('freight elevator arrives and stops with a heavy clunk and a bright bell ding', 1.8, 1.6, -15, 1),
    # Heat and AUDIT
    'alarm_loop': ('bank security alarm, electric bell ringing continuously with a pulsing klaxon, perfectly constant', 4, 4, -20, 1),
    'lockdown': ('security lockdown, heavy steel shutters slam down one after another, warning buzzer', 3, 2.8, -12, 1),
    'siren_far': ('distant police siren wailing far away outside, muffled through thick walls', 5, 4.8, -24, 1),
    'audit_beep': None,   # synthesised below
    'audit_scan': ('sci-fi scanning laser sweep, smooth electronic hum rising then falling, polite computer', 2, 1.8, -18, 1),
    'audit_alarm': ('robotic computer alarm, cold synthesized warning tone repeating three times, urgent', 2.2, 2, -14, 1),
    # Gus
    'gus_evolve': ('giant friendly machine transforms and upgrades, whirring gears, hydraulic clanks, metal plates locking into place, then a triumphant brass fanfare', 5, 4.8, -11, 1),
    'gus_burp': ('big cartoon machine burps, deep rumbly metallic belch with a little paper flutter', 1.2, 1, -14, 1),
    # Contracts, Black Market and money
    'contract_new': ('paper notice pinned to a cork board with a short cheeky vibraphone sting', 1.2, 1.1, -18, 1),
    'contract_done': ('job complete, rubber stamp thump and a happy rising brass flourish' + JINGLE, 1.8, 1.7, -15, 1),
    'contract_fail': ('job failed, short comedic sad trombone wah wah', 1.6, 1.5, -17, 1),
    'market_buy': ('shady back-alley deal, coins slid across a wooden table, a cash drawer shuts, one sly low clarinet note', 1.4, 1.3, -16, 1),
    'coin_launder': ('coins tumbling in a washing machine drum, sloshing water and jingling coins', 1.8, 1.6, -17, 1),
    'press_thump': ('giant printing press stamps down once, heavy hydraulic thump and metal clang', 1, .8, -13, 3),
    'press_loop': ('giant money printing press running steadily, rhythmic mechanical thumping and rolling paper, perfectly constant', 6, 6, -20, 1),
    'slot_jackpot': ('casino slot machine jackpot, reels clunk to a stop, bells ring, a cascade of tokens pours out', 3.5, 3.3, -13, 1),
    'chips_spill': ('stack of plastic casino chips topples and clatters onto a felt table', 1.2, 1, -17, 2),
    'evidence_bag': ('plastic evidence bag full of cash torn open, crisp plastic rip and crinkle', .8, .6, -18, 3),
    'cash_rain': ('shower of paper banknotes raining down from above, fluttering and rustling', 3, 2.8, -17, 1),
    'magnet_hum': ('powerful electromagnet humming, deep steady electric buzz with a slight warble, perfectly constant', 4, 4, -22, 1),
    # Wings
    'wing_clear': ('huge celebratory victory stinger, full brass fanfare, cymbal crash and a shower of coins' + JINGLE, 5, 4.8, -10, 1),
    'wing_open': ('enormous round vault door grinding open, deep rumbling metal, turning gears, heavy bolts retracting', 6, 5.8, -13, 1),
    # Stingers and menus
    'combo_1': ('one quick bright brass stab with a cymbal tick, punchy combo hit' + JINGLE, 1, .8, -16, 1),   # combo_2 and combo_3 are made from it
    'prestige': ('grand prestige reset, whooshing time rewind into a shimmering golden chord rising' + JINGLE, 4, 3.8, -13, 1),
    'offline_payout': ('welcome back payout, a cash register counts up rapidly then coins pour out with a cheerful ding', 2.5, 2.3, -15, 1),
    'ui_tab': ('soft paper tab flip, short interface tick', .5, .12, -22, 1),
    'ui_hover': ('very soft tiny paper tick, interface hover', .5, .07, -30, 1),
    'ui_open': ('quick soft upward swoosh with a leather book flap, interface panel opens', .6, .4, -21, 1),
    'ui_close': ('quick soft downward swoosh and a soft thump, interface panel closes', .6, .35, -21, 1),
    'notify': ('gentle two-note bell notification, bright and friendly', .9, .8, -19, 1),
    'level_up2': ('level up, rising brass arpeggio with a cymbal swell and finger snaps' + JINGLE, 2, 1.9, -15, 1),
    'achieve2': ('achievement unlocked, bold big band brass hit and a sparkle' + JINGLE, 2.4, 2.3, -15, 1),
    'confetti_burst': ('party popper confetti burst, pop and a fluttering paper shower', 1.4, 1.2, -15, 1),
    # Footsteps
    'footstep_metal': ('single footstep on a metal grate floor, light clank', .5, .22, -23, 4),
    'footstep_carpet': ('single soft footstep on thick casino carpet, muffled', .5, .2, -27, 4),
    'footstep_concrete': ('single footstep on a concrete warehouse floor, gritty scuff', .5, .2, -24, 4),
    # Room tone for each wing
    'ambient_w1': ('room tone of a quiet police station basement evidence room, buzzing fluorescent lights, pipes ticking, faint police radio static far away' + ROOM, 30, 60, -34, 2),
    'ambient_w2': ('room tone of a big cash depot warehouse at night, ventilation, distant forklift hum, occasional metal creak' + ROOM, 30, 60, -34, 2),
    'ambient_w3': ('room tone of a casino count room, air conditioning, faint muffled slot machine chimes through thick walls' + ROOM, 30, 60, -34, 2),
    'ambient_w4': ('room tone of a money printing factory floor, distant rhythmic machinery, steam hiss, steady industrial hum' + ROOM, 30, 60, -33, 2),
    'ambient_w5': ('room tone of a vast underground marble vault like a cathedral, deep reverberant air, distant water drip, faint low drone' + ROOM, 30, 60, -34, 2),
}
DERIVED = {'combo_2': ('combo_1', 4, -15), 'combo_3': ('combo_1', 7, -14)}   # semitones up, loudness


def ask(name, text, seconds, loop):
    body = dict(text=text, duration_seconds=min(30, max(.5, seconds)), prompt_influence=.5, model_id='eleven_text_to_sound_v2', loop=loop)
    q = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=wav_44100', json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    for _ in range(60):   # the account allows two requests at a time, shared with score2.py
        try:
            with urllib.request.urlopen(q, timeout=300) as r: data = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code != 429: raise RuntimeError(f'{e.code} {e.read()[:200]}')
            time.sleep(10)
    else: raise RuntimeError('still busy')
    os.makedirs(RAW, exist_ok=True); open(f'{RAW}/{name}.wav', 'wb').write(data)
    y, sr = sf.read(io.BytesIO(data), always_2d=True)
    assert sr == SR, sr
    return y.mean(1)


def loudness(y):
    w = int(SR * .05); return np.sqrt(np.convolve(y ** 2, np.ones(w) / w, 'same').max()) + 1e-9


def finish(y, db, longest=None):
    """Trim the silence before and after a one-shot, keep it under its longest length and fade its tail (as sfx.py does)."""
    if longest:
        env = np.abs(y); y = y[max(0, int(np.argmax(env > env.max() * .07)) - 120):][:int(longest * SR)]
        env = np.abs(y); y = y[:len(y) - int(np.argmax(env[::-1] > env.max() * .006))]
        k = min(len(y) // 3, int(SR * .25)); y = y.copy(); y[-k:] *= np.linspace(1, 0, k) ** 1.6
    return y * min(10 ** ((db + 5) / 20) / loudness(y), .93 / (np.abs(y).max() + 1e-9))


EDGE = .4   # ElevenLabs' own loops dip by 2-3 dB at both ends, so that much is cut off before making the seam


def fold(head, tail):
    """Crossfade tail into head. Alike (correlated) sounds take an equal-gain fade, unlike ones an equal-power fade, so the level stays put."""
    w = np.linspace(0, 1, len(head)); rho = np.dot(head, tail) / (np.linalg.norm(head) * np.linalg.norm(tail) + 1e-9)
    p = np.clip(rho, 0, 1)
    fin, fout = (1 - p) * np.sin(w * np.pi / 2) + p * w, (1 - p) * np.cos(w * np.pi / 2) + p * (1 - w)
    return head * fin + tail * fout


def seamless(y, fade):
    """Fold the end into the start, so the last sample leads straight into the first. The cut is placed where the end looks most
    like the start (so engines and alarms stay in step) and the crossfade keeps the level steady."""
    e = int(EDGE * SR); y = y[e:-e]; n = int(fade * SR); look = int(.15 * SR); head = y[:n]
    score = [np.dot(head, y[b - n:b]) / (np.linalg.norm(y[b - n:b]) + 1e-9) for b in range(len(y) - look, len(y), 8)]
    b = len(y) - look + int(np.argmax(score)) * 8
    out = y[:b - n].copy(); out[:n] = fold(head, y[b - n:b])
    return out


def join(a, b, fade):
    """Two takes into one longer loop: a, crossfade, b, and b's end folds into a's start."""
    e = int(EDGE * SR); a, b = a[e:-e], b[e:-e]; n = int(fade * SR)
    mid = fold(b[:n], a[-n:])
    return seamless(np.concatenate([np.zeros(e), a[:-n], mid, b[n:], np.zeros(e)]), fade)


def write(name, y):
    f = f'{OUT}/{name}.wav'; sf.write(f, y, SR, subtype='PCM_16'); return f'{name}.wav {len(y) / SR:.2f}s'


def record(name, n):
    text, seconds, longest, db, count = SOUNDS[name]
    suffix = '' if any(s in text for s in (JINGLE, ROOM)) else CROWD if name == 'crew_cheer' else GAME
    loop = name in LOOPS
    try:
        if name.startswith('ambient_'):
            a, b = (ask(f'{name}_{k}', text + suffix, seconds, True) for k in (1, 2))
            return write(name, finish(join(a, b, LOOPS[name]), db))
        y = ask(f'{name}_{n}', text + suffix, seconds, loop)
    except RuntimeError as e:
        return f'{name}: {e}'
    y = finish(seamless(y, LOOPS[name]), db) if loop else finish(y, db, longest)
    return write(name if count == 1 else f'{name}_{n}', y)


def audit_beep():
    """AUDIT's polite chirp: two soft sine tones a fifth apart, with a little shimmer."""
    t = np.arange(int(.32 * SR)) / SR; y = np.zeros_like(t)
    for start, f in ((0, 1046.5), (.12, 1568)):
        k = (t >= start) & (t < start + .2); x = t[k] - start
        y[k] += (np.sin(2 * np.pi * f * x + .4 * np.sin(2 * np.pi * f * 2 * x) * np.exp(-x * 30)) * np.minimum(1, x / .004) * np.exp(-x * 14))
    return finish(y, -18)


def derived(name):
    import librosa
    src, steps, db = DERIVED[name]
    y = sf.read(f'{OUT}/{src}.wav')[0]
    y = librosa.effects.pitch_shift(y, sr=SR, n_steps=steps)
    if name == 'combo_3':   # the top of the combo gets a rising sparkle on top
        t = np.arange(int(.6 * SR)) / SR; sp = np.zeros_like(t)
        for i, f in enumerate((2093, 2637, 3136, 4186)):
            o = int(i * .06 * SR); x = t[:len(t) - o]; sp[o:] += np.sin(2 * np.pi * f * x) * np.exp(-x * 9) * .25
        y = np.concatenate([y, np.zeros(max(0, len(sp) - len(y)))]); y[:len(sp)] += sp * np.abs(y).max()
    return write(name, finish(y, db, len(y) / SR))


def check():
    rows = []
    for f in sorted(glob.glob(f'{OUT}/*.wav')):
        name = os.path.basename(f)[:-4]; base = name if name in SOUNDS or name in DERIVED else name.rsplit('_', 1)[0]
        if base not in SOUNDS and base not in DERIVED: continue
        y, sr = sf.read(f); info = sf.info(f)
        seam = ''
        if base in LOOPS:   # a jump at the seam no bigger than the usual sample-to-sample step means no click
            d = np.abs(np.diff(y)); seam = f'seam {abs(y[0] - y[-1]) / (np.percentile(d, 99) + 1e-9):.2f}x p99 step'
        rows.append(f'{name:22s} {sr} {info.channels}ch {len(y) / sr:6.2f}s  peak {np.abs(y).max():.2f}  loud {20 * np.log10(loudness(y)):6.1f} dB  {"loop" if base in LOOPS else "one-shot"} {seam}')
    print('\n'.join(rows))


def reloop():
    """Remake every loop from the raw takes in build/sfx2, without asking ElevenLabs again."""
    for name in LOOPS:
        db = SOUNDS[name][3]; raw = lambda k: sf.read(f'{RAW}/{name}_{k}.wav', always_2d=True)[0].mean(1)
        y = join(raw(1), raw(2), LOOPS[name]) if name.startswith('ambient_') else seamless(raw(0), LOOPS[name])
        print(write(name, finish(y, db)))


if __name__ == '__main__':
    if sys.argv[1:] == ['check']: check(); sys.exit()
    if sys.argv[1:] == ['reloop']: reloop(); sys.exit()
    jobs = []
    for name in sys.argv[1:] or SOUNDS:
        have = glob.glob(f'{OUT}/{name}.wav') + glob.glob(f'{OUT}/{name}_[0-9].wav')
        if have and not sys.argv[1:]: continue
        if name in DERIVED or SOUNDS.get(name) is None: continue
        for f in have: os.remove(f)
        n = SOUNDS[name][4] if not name.startswith('ambient_') else 1
        jobs += [(name, i) for i in (range(1, n + 1) if n > 1 else [0])]
    with ThreadPoolExecutor(2) as e:
        for r in e.map(lambda j: record(*j), jobs): print(r, flush=True)
    print(write('audit_beep', audit_beep()))
    for name in DERIVED:
        if os.path.exists(f'{OUT}/{DERIVED[name][0]}.wav'): print(derived(name))
