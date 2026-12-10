"""Records the characters with ElevenLabs, picks the best take of each line and gives every character their own sound.

  uv run python art/audio/voices.py check                             does every line the game says have a finished recording?
  uv run python art/audio/voices.py clean                             ...and delete the recordings of lines the game no longer says
  ELEVENLABS_API_KEY=... uv run python art/audio/voices.py record     record whatever is missing
  uv run --python 3.12 --with librosa --with soundfile --with scipy --with mlx-whisper python art/audio/voices.py mix

Takes are kept in build/voice. Finished lines go to game/Assets/Resources/Voice, named after the words they speak."""
import base64, glob, json, os, re, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import LINES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, OUT = f'{ROOT}/build/voice', f'{ROOT}/game/Assets/Resources/Voice'
SR = 44100
# ElevenLabs voices. The first game's: Callum, Brian, Alice and Bill. Sheriff Hoyt is the same sheriff as before, so he keeps Bill.
VOICE = dict(nickel='N2lVS1w4EtoT3dr4eOWO', gus='nPczCjzI2devNBz1zQrb', tannoy='Xb7hH8MSUJpSbSDYk0k2', sheriff='pqHfZKP75CvOlQylNhV4',
             hoyt='pqHfZKP75CvOlQylNhV4',
             penny='FGY2WhTYpPnrIDTdsKH5',      # Laura: sunny, quirky
             dime='HIGUfNOdjuWQwwapnTRW',       # Chuck Miller: deep, raspy old-timer
             audit='7cOBG34AiHrAzs842Rdi',      # Tarquin: posh, pompous RP
             tater='0pkdtmrxitYBWv6q9NJO',      # Potato: earthy, stoic, wooden
             mops='IKne3meq5aSn9XLyUdCD',       # Charlie: confident, energetic
             velvet='pFZP5JQG7iQjIQuC4Bku',     # Lily: velvety
             quill='1riC9LCgsmhq4ZULTvAz',      # Alan Ace: nerdy, eccentric
             bolt='BRruTxiLM2nszrcCIpz1',       # Goofy: nasal, fast, high energy
             pip='rBkiq5ZQ43ogwd6i4uIQ')        # Peanut: tiny and peppy
TAKES = ((0.0, 1), (0.5, 2), (0.5, 3))     # how freely it is acted, and a seed


def line_id(text):
    """The same small hash as Voice.Id in the game."""
    h = 2166136261
    for c in text:
        if c.isalnum() and ord(c) < 128: h = ((h ^ ord(c.lower())) * 16777619) & 0xffffffff
    return f'{h:08x}'


NICKEL_FACES = {'smile', 'wow', 'sly', 'talk', 'sad', 'angry'}
LIT = r'"((?:[^"\\]|\\.)*)"'
unq = lambda s: s.replace('\\"', '"').replace('\\\\', '\\')


def args(code, i):
    """The arguments of the call whose '(' is at code[i], as source text, and where the call ends."""
    out, depth, j, a = [], 0, i, i + 1
    while j < len(code):
        c = code[j]
        if c == '"':
            j += 1
            while code[j] != '"': j += 2 if code[j] == '\\' else 1
        elif c in '([{': depth += 1
        elif c in ')]}':
            depth -= 1
            if depth == 0: out.append(code[a:j].strip()); return out, j
        elif c == ',' and depth == 1: out.append(code[a:j].strip()); a = j + 1
        j += 1
    return out, j


def calls(code, name):
    for m in re.finditer(r'(?<![\w.])' + re.escape(name) + r'\(', code): yield args(code, m.end() - 1)[0]


def strings(expr): return [unq(t) for t in re.findall(LIT, expr)]


def block(code, start):
    """Source text from `start` to the end of the first {...} or (...) after it."""
    i = code.index(start); j = min(k for k in (code.find('{', i), code.find('(', i + len(start))) if k >= 0)
    return code[i:args(code, j)[1] + 1]


def spoken():
    """Every line the game can say: [(who, text, where)] plus the lines it builds at runtime, which can't be recorded.
    Lines come from dialogue tuples ("face", "text"), Game.Say("text", secs, "who") and the places Game.Say reads its text from,
    including the lists Game.Turn takes turns through.
    'radio' is Story.RadioWho: A.U.D.I.T. speaks in capitals, Sheriff Hoyt doesn't."""
    src = {os.path.relpath(f, f'{ROOT}/game/Assets/Scripts'): open(f).read()
           for f in glob.glob(f'{ROOT}/game/Assets/Scripts/**/*.cs', recursive=True) if '/Dev/' not in f}
    mates = {m.group(1): m.group(0) for m in re.finditer(r'new Mate \{ id = "(\w+)".*?barks = new\[\] \{[^}]*\} \}', src['Core/Crew.cs'], re.S)}
    people = {'nickel', 'gus', 'penny', 'dime', 'audit', 'hoyt', 'tannoy', 'sheriff', *mates}
    lines, runtime, unknown = [], [], []
    add = lambda who, texts, where: lines.extend((who, t, where) for t in texts)
    story, talk = src['Core/Story.cs'], src['Core/Talk.cs']
    talk_lists = {m.group(1): strings(m.group(2)) for m in re.finditer(r'string\[\] (\w+) = \{(.*?)\};', talk, re.S)}
    talk_lists |= {m.group(1): [unq(m.group(2))] for m in re.finditer(r'(\w+) = ' + LIT + r'[,;]', block(talk, 'const string'))}
    # where Game.Say gets its words when they aren't written in the call: (file, first argument) -> [(who, texts)]
    indirect = {
        ('Core/Director.cs', 'l[chat++ % l.Length]'): [('nickel', strings(block(story, 'string[] Chat(')))],
        ('Core/Director.cs', 'r'): [('radio', strings(block(story, 'string[] Radio(')))],
        ('Core/Director.cs', 'T[task].say'): [('nickel', [t for a in calls(block(story, 'TaskDef[] Tasks('), 'T') if len(a) > 5 for t in strings(a[5])])],
        ('World/World.cs', 'say'): [('nickel', [unq(t) for t in re.findall(r'\(\s*[\d_]+L,\s*[\d_]+L,\s*' + LIT + r'\s*\)', src['Core/Wing.cs'])])],
        ('Core/Talk.cs', 'l.text'): [('gus', sum((talk_lists[k] for k in ('Eating', 'Golden', 'Bored', 'Patted')), [])),
                                     ('tannoy', sum((talk_lists[k] for k in ('Idle', 'Floors', 'Gold', 'Sale', 'Crate')), []))],
        ('UI/Menus.Crew.cs', 'm.intro'): [(k, strings(re.search(r'intro = ("[^\n]*?"),', v).group(1))) for k, v in mates.items()],
        ('World/CrewWorks.cs', 'd.m.barks'):
            [(k, strings(re.search(r'barks = new\[\] \{([^}]*)\}', v).group(1))) for k, v in mates.items()],
        ('World/Heat.cs', 'calls[(k - 1) % calls.Length]'): [('radio', strings(re.search(r'string\[\] calls = (.*?);', src['World/Heat.cs'], re.S).group(1)))],
        ('Player/Tools.cs', 't'): [('nickel', [t for a in calls(src['Player/Tools.cs'], 'Full') for t in strings(a[0])])],
    }
    for f, code in src.items():
        for m in re.finditer(r'(?<![\w.])\(\s*"(\w+)",\s*' + LIT + r'\s*\)', code):
            face, text = m.group(1), unq(m.group(2))
            who = 'nickel' if face in NICKEL_FACES else face.split('_')[0]
            if who in people and (face in NICKEL_FACES or '_' in face): add(who, [text], f)
        for m in re.finditer(r'Game\.Say\(', code):
            a = args(code, m.end() - 1)[0]
            who = strings(a[2])[0] if len(a) > 2 and a[2].startswith('"') else 'nickel' if len(a) < 3 else \
                  'radio' if a[2] in ('who', 'Story.RadioWho(Wing.Index)') else None
            # Game.Turn(key, list) takes the next line of the list in turn: what is said is the list
            if a[0].startswith('Game.Turn('): a[0] = args(a[0], len('Game.Turn'))[0][1]
            if '$"' in a[0]: runtime.append((f, a[0])); continue
            if a[0].startswith('"') or a[0].count('"') >= 2:
                # a string glued to something with + is built at runtime; any other string (ternary branches too) is a line
                whole = [unq(m.group(1)) for m in re.finditer(LIT, a[0])
                         if not re.search(r'\+\s*$', a[0][:m.start()]) and not re.match(r'\s*\+', a[0][m.end():])]
                if len(whole) < len(strings(a[0])): runtime.append((f, ' '.join(a[0].split())))
                if who: add(who, whole, f)
                else: unknown.append(f'{f}: who is {a[2]}?')
            elif (a[0] == 'l' or a[0].startswith('l[')) and (k := code.rfind('string[] l = {', 0, m.start())) >= 0 and who:
                add(who, strings(block(code[k:], 'string[] l')), f)
            elif (f, a[0]) in indirect:
                for w, texts in indirect.pop((f, a[0])): add(w, texts, f)
            elif not any(f == k[0] and a[0] == k[1] for k in indirect): unknown.append(f'{f}: where does {a[0]} come from?')
    add('sheriff', strings(block(src['Core/Ending.cs'], 'string[] Orders')), 'Core/Ending.cs')   # the mugshot, declared but not played yet
    unknown += [f'{f}: nothing calls Game.Say({a}) any more' for f, a in indirect]
    lines = [('audit' if t == t.upper() else 'hoyt', t, f) if w == 'radio' else (w, t, f) for w, t, f in lines]
    return lines, runtime, unknown


def check(clean=False):
    lines, runtime, unknown = spoken()
    said, bad = {}, list(unknown)
    for who, text, f in lines:
        if any(c.isalnum() for c in text): said.setdefault(text, set()).add(who)
    known = {t: w for w, t, _ in LINES}
    bad += [f'said by {"/".join(sorted(w))}, one clip cannot be both: {t}' for t, w in said.items() if len(w) > 1]
    bad += [f'not in the game: {t}' for t in known if t not in said]
    bad += [f'never recorded ({"/".join(sorted(w))}): {t}' for t, w in said.items() if t not in known]
    bad += [f'recorded as {known[t]}, said by {"/".join(sorted(w))}: {t}' for t, w in said.items() if t in known and known[t] not in w]
    bad += [f'not mixed: {t}' for t in known if t in said and not os.path.exists(f'{OUT}/{line_id(t)}.ogg')]
    ids = {line_id(t) for t in said}
    stale = sorted(f for f in glob.glob(f'{OUT}/*.ogg') if os.path.basename(f)[:-4] not in ids)
    if clean:
        for f in stale:
            for g in (f, f + '.meta'):
                if os.path.exists(g): os.remove(g)
        print(f'removed {len(stale)} clips that the game no longer says')
    else: bad += [f'no longer in the game: {os.path.basename(f)}' for f in stale]
    print('\n'.join(bad) or f'{len(said)} lines, all recorded and mixed')
    if runtime: print('\nbuilt at runtime, so they stay silent:\n' + '\n'.join(f'  {f}: {a}' for f, a in runtime))
    silent = sorted({t for _, t, _ in lines if not any(c.isalnum() for c in t)})
    if silent: print('nothing to say:', ' '.join(repr(t) for t in silent))
    return not bad


def take(job):
    """One take of one line. The account allows two requests at once, so a busy answer (429) waits and tries again."""
    import time
    (who, text, say), (freedom, seed) = job
    f = f'{RAW}/{line_id(text)}_{seed}.mp3'
    if os.path.exists(f): return
    body = dict(text=say, model_id='eleven_v3', voice_settings=dict(stability=freedom, similarity_boost=.75), seed=seed)
    for attempt in range(8):
        q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE[who]}?output_format=mp3_44100_128', json.dumps(body).encode(),
                                   {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(q, timeout=300) as r: data = r.read()
            open(f + '.part', 'wb').write(data); os.replace(f + '.part', f)
            CHARS.append(len(say))
            return
        except urllib.error.HTTPError as e:
            msg = e.read()[:200]
            if e.code not in (429, 500, 502, 503, 504) or attempt == 7: return f'{text[:40]}: {e.code} {msg}'
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == 7: return f'{text[:40]}: {e}'
        time.sleep(min(60, 2 ** attempt + seed))
CHARS = []


def mix(only):
    import difflib
    import librosa, mlx_whisper, numpy as np, soundfile as sf
    from scipy.signal import butter, fftconvolve, sosfilt
    os.makedirs(OUT, exist_ok=True)
    words = lambda s: re.sub(r'[^a-z ]', '', s.lower().replace('-', ' ')).split()
    band = lambda y, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), y)
    speed = lambda y, k: librosa.resample(y, orig_sr=int(SR * k), target_sr=SR)      # slower is also deeper

    def room(y, seconds, amount, seed=1):
        n = int(SR * seconds); ir = np.random.default_rng(seed).standard_normal(n) * np.exp(-np.linspace(0, 6.5, n))
        ir = band(ir, 250, 5000); ir /= np.sqrt((ir ** 2).sum()); y = np.pad(y, (0, n))
        return y + fftconvolve(y, ir)[:len(y)] * amount

    def sound(who, y):
        if who == 'nickel': return sosfilt(butter(2, 90, 'high', fs=SR, output='sos'), speed(y, 1.07))
        if who == 'gus':        # a big machine talking through a brass horn
            y = speed(y, .83); horn = band(np.tanh(y * 5), 280, 2600)
            ring = np.zeros(len(y) + 2000); ring[:len(y)] = y
            for d, a in ((331, .34), (557, .24), (911, .16)): ring[d:d + len(y)] += y * a
            return room(ring * .8 + np.pad(horn, (0, 2000)) * .16, .35, .10)
        if who == 'tannoy':     # two chimes, then a tinny speaker in an enormous room
            t = np.arange(int(SR * 1.0)) / SR
            def bell(f): return sum(np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * d) for h, a, d in ((1, 1, 3.2), (2, .35, 5), (3.01, .12, 8))) * np.minimum(1, t * 200)
            chime = np.zeros(int(SR * 1.15)); chime[:len(t)] += bell(659); k = int(SR * .42); chime[k:] += bell(523)[:len(chime) - k]
            y = np.tanh(band(y, 380, 3300) * 5) * .30; y = np.concatenate([chime * .075, y])
            return room(y, 1.1, .30)
        if who == 'hoyt':       # a cheap police radio: thin and crunchy, a little static, a squelch either side
            rng = np.random.default_rng(len(y))
            def squelch(sec, amp): n = int(SR * sec); return band(rng.standard_normal(n), 900, 5500) * amp * np.exp(-np.linspace(0, 3, n))
            y = np.tanh(band(y, 380, 3200) * 6) * .32 + band(rng.standard_normal(len(y)), 1200, 4500) * .006
            return np.concatenate([squelch(.07, .07), np.zeros(int(SR * .06)), y, np.zeros(int(SR * .05)), squelch(.18, .08)])
        if who == 'audit':      # a pompous printing press: a tin-can comb, a faint mains-hum ring modulation and a big hall
            y = speed(y, .96); t = np.arange(len(y)) / SR; tin = y.copy()
            for d, a in ((.0042, .5), (.0089, .3)): k = int(SR * d); tin[k:] += y[:-k] * a
            y = tin * (.72 + .28 * np.sin(2 * np.pi * 60 * t))
            return room(sosfilt(butter(2, 140, 'high', fs=SR, output='sos'), y), .9, .20, 4)
        lift, wet = dict(penny=(1.05, .12), dime=(.97, .14), tater=(.93, .12), mops=(1.06, .12), velvet=(1.0, .18),
                         quill=(1.02, .12), bolt=(1.12, .12), pip=(1.24, .10)).get(who, (1.0, .16))   # pitch (and pace), and how much room
        return room(sosfilt(butter(2, 90, 'high', fs=SR, output='sos'), speed(y, lift)) if lift != 1 else y, .5, wet)

    for who, text, _ in LINES:
        i = line_id(text)
        if only and i not in only and who not in only: continue
        best = None
        for f in sorted(glob.glob(f'{RAW}/{i}_*.mp3')):
            y = librosa.load(f, sr=SR)[0]; y = librosa.effects.trim(y, top_db=38)[0]
            heard = mlx_whisper.transcribe(f, path_or_hf_repo='mlx-community/whisper-small.en-mlx')['text']
            match = difflib.SequenceMatcher(None, words(text), words(heard)).ratio()
            f0, v, _ = librosa.pyin(librosa.resample(y, orig_sr=SR, target_sr=16000), fmin=60, fmax=500, sr=16000); f0 = f0[v]
            move = 0 if len(f0) < 5 else float(np.subtract(*np.percentile(12 * np.log2(f0), [92, 8])))
            pace = len(text) / (len(y) / SR)
            score = min(match, .93) * 10 + min(move, 14) * .12 - max(0, 8 - pace) * .25 - max(0, pace - 22) * .2
            if not best or score > best[0]: best = (score, match, move, len(y) / SR, heard.strip(), y, f[-5])
        if not best: print('no takes:', text); continue
        score, match, move, secs, heard, y, n = best
        y = y / (np.abs(y).max() + 1e-9) * .7; y = sound(who, y)
        loud = np.sqrt(np.convolve(y ** 2, np.ones(4410) / 4410, 'same')); rms = np.sqrt((y[loud > loud.max() * .2] ** 2).mean())
        y = y * ({'tannoy': .085, 'gus': .15, 'hoyt': .10}.get(who, .13) / rms); y = np.where(np.abs(y) > .8, np.sign(y) * (.8 + .18 * np.tanh((np.abs(y) - .8) / .18)), y)
        k = int(SR * .02); y[-k:] *= np.linspace(1, 0, k)
        sf.write(f'{OUT}/{i}.ogg', y.astype('float32'), SR, format='OGG', subtype='VORBIS')
        print(f'{who:7s}{n} match {match:.2f} range {move:4.1f} {len(y) / SR:4.1f}s  {text[:46]:46s} | {heard if match < .97 else ""}', flush=True)


if __name__ == '__main__':
    if sys.argv[1] in ('check', 'clean'): sys.exit(not check(sys.argv[1] == 'clean'))
    if sys.argv[1] == 'record':
        os.makedirs(RAW, exist_ok=True)
        with ThreadPoolExecutor(2) as e:
            for r in e.map(take, [(l, t) for l in LINES if not sys.argv[2:] or l[0] in sys.argv[2:] for t in TAKES]):
                if r: print(r, flush=True)
        print(len(os.listdir(RAW)), 'takes,', sum(CHARS), 'characters sent this run')
    if sys.argv[1] == 'mix': mix(sys.argv[2:])
