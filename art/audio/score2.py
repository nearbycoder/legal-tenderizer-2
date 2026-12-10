"""Records the sequel's soundtrack (Legal Tenderizer 2: Mint Condition) with ElevenLabs Music and cuts each track into a seamless loop.

  ELEVENLABS_API_KEY=... uv run --with numpy --with librosa --with soundfile python art/audio/score2.py record w1 w2   (SEED=2 for a second take)
  uv run --with numpy --with librosa --with soundfile python art/audio/score2.py loop          (the chosen take of every track, see TAKES)
  uv run --with numpy --with librosa --with soundfile python art/audio/score2.py loop w1 w1_2  (newest take of w1, or a particular take)
  uv run --with numpy --with librosa --with soundfile python art/audio/score2.py check        (length, loudness, seams)

Takes are kept in build/score2. The loops go to game/Assets/Score/Resources/Score/<name>.wav, which is not in the repository:
ElevenLabs allows its music in the game, but not as files for other people to reuse. Without them the game plays the
synthesised tracks from music2.py (Resources/Audio/music_<name>.ogg).

Every track quotes the same main-theme motif so the five wings sound like one heist."""
import glob, json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, OUT = os.path.join(ROOT, 'build', 'score2'), os.path.join(ROOT, 'game', 'Assets', 'Score', 'Resources', 'Score')
SR = 44100
STYLE = ['instrumental video game background music', 'big polished heist caper score', 'jazz-funk band with a full modern orchestra',
         'memorable hummable melody', 'rich modern studio production, wide stereo', 'steady tempo throughout', 'leaves space for sound effects']
AVOID = ['vocals', 'lyrics', 'singing', 'spoken word', 'fade out', 'tempo changes', 'harsh', 'distorted guitar', 'dubstep', 'sad', 'lo-fi', 'tape hiss']
CHOIR_AVOID = ['lyrics', 'words', 'solo singer', 'spoken word', 'rap', 'fade out', 'tempo changes', 'harsh', 'distorted guitar', 'dubstep', 'sad', 'lo-fi']
# The shared main theme. Every track states it in its own instruments.
MOTIF = 'the swaggering main theme'
STYLE.append('recurring five-note main theme: two quick pickups, a leap up a fifth, a held note, a cheeky falling bend')

# name: (styles for the whole track, [(section, what it does, seconds)], minimum loop seconds, negative styles)
TRACKS = {
    'menu': (['C minor', '104 bpm', 'swaggering big band caper', 'full big band brass section', 'upright bass', 'tight swing drums', 'hammond organ', 'string stabs', 'baritone sax'], [
        ('Theme', f'confident walking bass and finger snaps, then the full brass section states {MOTIF}, swaggering and cool', 36),
        ('Variation', 'saxophone section answers the theme with a slick soli line, strings swell behind, hammond organ comps', 36),
        ('Breakdown', 'sneaky breakdown: just upright bass, vibraphone and hi-hat, the motif whispered on muted trumpet', 30),
        ('Shout Chorus', 'full band shout chorus, trumpets high, big and swaggering, string stabs, still the same tempo', 30),
        ('Theme Return', f'the walking bass, finger snaps and brass statement of {MOTIF} return exactly as at the start', 36)], 120, AVOID),
    'w1': (['F minor', '88 bpm', 'sneaky film noir jazz', 'walking upright bass', 'brushed drums', 'muted trumpet', 'smoky tenor saxophone', 'late-night piano',
            'crackly police radio static and squelch texture without voices'], [
        ('Theme', f'tiptoeing upright bass and brushed drums in a dim basement, muted trumpet plays {MOTIF} slowly and sneakily', 36),
        ('Variation', 'smoky tenor saxophone takes the melody, late-night piano chords, crackly police radio static squelches in the background', 36),
        ('Interlude', 'tense quiet interlude, bass and brushes only, a vibraphone tiptoes, radio static crackles, someone might be watching', 30),
        ('Theme Return', f'the tiptoeing bass, brushes and muted trumpet {MOTIF} return exactly as at the start', 36)], 120, AVOID),
    'w2': (['E minor', '112 bpm', 'driving industrial funk', 'gritty baritone saxophone riff', 'slap bass', 'clavinet', 'clanky metal percussion like toolboxes and chains',
            'tight breakbeat drums', 'brass stabs', 'warehouse reverb'], [
        ('Theme', f'driving breakbeat with clanky metal percussion, a gritty baritone sax riff built on {MOTIF}', 36),
        ('Variation', 'brass section stabs answer the baritone sax, funky clavinet and slap bass lock in, forklift-like clanks on the backbeat', 36),
        ('Breakdown', 'stripped back to drums, clanky percussion and slap bass, a wah clavinet solo, still driving', 30),
        ('Shout', 'full band shout section, baritone sax and brass in unison over the clanking groove, big and heavy, same tempo', 30),
        ('Theme Return', f'the driving breakbeat, clanks and baritone sax riff on {MOTIF} return exactly as at the start', 36)], 120, AVOID),
    'w3': (['G major', '100 bpm', 'lounge exotica surf casino', 'vibraphone', 'reverb-drenched twangy surf guitar', 'bongos and congas', 'marimba', 'lush strings',
            'glockenspiel twinkles like slot machines', 'neon nightclub glamour'], [
        ('Theme', f'breezy bongo and bass groove, the vibraphone plays {MOTIF} with a wink, glockenspiel twinkles like distant slot machines', 36),
        ('Variation', 'twangy surf guitar takes the melody over marimba and lush strings, neon casino glamour', 36),
        ('Lounge', 'dreamy lounge interlude, vibraphone chords, soft strings, gentle congas, cocktail hour', 30),
        ('Showtime', 'casino floor showtime, brass section and surf guitar together, strings sweep, glamorous, same tempo', 30),
        ('Theme Return', f'the breezy bongo groove and vibraphone {MOTIF} return exactly as at the start', 36)], 120, AVOID),
    'w4': (['D minor', '120 bpm', 'relentless mechanical orchestral funk', 'driving sixteenth-note string ostinato', 'rhythmic printing press machine percussion',
            'hydraulic stamping thumps on the beat', 'anvil hits', 'funk bass', 'horn section stabs', 'timpani'], [
        ('Theme', f'relentless printing press rhythm of stamps and clanks, string ostinato drives, horns punch out {MOTIF}', 36),
        ('Variation', 'funk bass and timpani lock with the press rhythm, low brass and strings trade the motif, machine-like precision', 36),
        ('Machine Break', 'breakdown to just the mechanical press percussion and pizzicato strings, then the ostinato rebuilds', 30),
        ('Theme Return', f'the relentless press rhythm, string ostinato and horn statement of {MOTIF} return exactly as at the start', 36)], 120, AVOID),
    'w5': (['C minor', '96 bpm', 'grand art deco orchestral heist finale', 'full symphony orchestra', 'wordless choir aahs', 'big band brass', 'harp glissandos',
            'timpani', 'golden shimmering celesta', 'cathedral reverb'], [
        ('Theme', f'grand cathedral of gold: low strings and timpani pulse, the full brass states {MOTIF}, majestic and sly', 36),
        ('Variation', 'wordless choir aahs soar over the orchestra, harp glissandos and celesta shimmer like gold', 36),
        ('Interlude', 'hushed vast interlude, celesta and harp over sustained choir, the motif on a lone french horn', 30),
        ('Climb', 'orchestra and big band brass build together, choir swells, triumphant and daring, same tempo', 30),
        ('Theme Return', f'the low string pulse, timpani and brass statement of {MOTIF} return exactly as at the start', 36)], 120, CHOIR_AVOID),
    'boss': (['A minor', '132 bpm', 'tense boss battle', 'pulsing analog synth bass', 'glitchy electronic percussion', 'full orchestra', 'aggressive brass ostinato',
              'ticking clock', 'cold computer bleeps', 'staccato strings'], [
        ('Confrontation', f'pulsing synth bass and glitchy drums, cold computer bleeps, low brass plays {MOTIF} as a menacing threat', 36),
        ('Escalation', 'staccato strings and aggressive brass ostinato, ticking clock, orchestra and electronics battle', 36),
        ('Calculation', 'tense quieter section, synth arpeggios counting like a machine, string tremolo, the threat is still there', 30),
        ('Overdrive', 'full orchestra and electronics at full force, brass ostinato and choir-less string stabs, relentless, same tempo', 30),
        ('Confrontation Return', f'the pulsing synth bass, glitchy drums and menacing brass {MOTIF} return exactly as at the start', 36)], 120, AVOID),
    'finale': (['D major', '108 bpm', 'triumphant credits victory lap', 'full big band', 'full orchestra', 'wordless choir', 'soaring strings', 'glockenspiel',
                'driving drums', 'high trumpets'], [
        ('Overture', f'warm hopeful piano and strings slowly introduce {MOTIF}, then the drums kick in', 30),
        ('Victory', 'full big band and orchestra play the main theme, trumpets high and joyful, choir aahs', 36),
        ('Family', 'tender strings and vibraphone remember the theme, grateful and cosy, a family of misfits', 30),
        ('Variation', 'saxophone solo over swinging big band, strings answer, joyful', 30),
        ('Grand Finale', 'everyone together: big band, orchestra and choir play the main theme one last time, huge and joyful', 36)], 0, CHOIR_AVOID),
    'heat': (['A minor', '140 bpm', 'high tension security alarm chase', 'urgent staccato strings', 'driving tom drums', 'brass hits', 'pulsing synth alarm stabs',
              'racing bass'], [
        ('Alarm', f'urgent racing bass and tom drums, staccato strings, brass hits fire {MOTIF} fast and panicked', 30),
        ('Chase', 'the chase continues, racing bass and toms, string ostinato climbs, synth alarm stabs, same tempo and intensity', 24),
        ('Alarm Return', 'the urgent racing bass, tom drums and staccato strings continue exactly as at the start, same intensity', 30)], 40, AVOID),
    'shop': (['F major', '84 bpm', 'mellow cozy lounge', 'warm rhodes electric piano', 'soft brushed drums', 'flugelhorn', 'upright bass', 'gentle vibraphone',
              'late-night hideout comfort'], [
        ('Theme', f'cozy rhodes chords and brushed drums, the flugelhorn plays {MOTIF} softly and lazily', 36),
        ('Variation', 'gentle vibraphone takes the melody, upright bass walks slowly, relaxed and warm', 36),
        ('Interlude', 'rhodes solo over soft brushes, cosy hideout after the job', 30),
        ('Theme Return', f'the cozy rhodes chords, brushes and flugelhorn {MOTIF} return exactly as at the start', 36)], 120, AVOID),
}

# The take (seed) of each track that is in the game. `loop` with no names cuts these.
TAKES = {'menu': 1, 'w1': 1, 'w2': 2, 'w3': 2, 'w4': 1, 'w5': 2, 'boss': 2, 'finale': 1, 'heat': 2, 'shop': 1}


def record(name, seed):
    styles, parts, _, avoid = TRACKS[name]
    body = dict(model_id='music_v2_5', seed=seed, composition_plan=dict(chunks=[
        dict(text='[%s] {instrumental, %s}' % (n, p), duration_ms=int(s * 1000), positive_styles=STYLE + styles, negative_styles=avoid) for n, p, s in parts]))
    q = urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_48000_192', json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    for attempt in range(30):   # the account allows two requests at a time, shared with sfx2.py
        try:
            with urllib.request.urlopen(q, timeout=900) as r: data = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code != 429: return f'{name} {seed}: {e.code} {e.read()[:500]}'
            time.sleep(20)
        except Exception as e:
            return f'{name} {seed}: {e}'
    else: return f'{name} {seed}: still busy'
    open(f'{RAW}/{name}_{seed}.mp3', 'wb').write(data)
    return f'{name} {seed}: {len(data) // 1024} KB'


def level(out):
    """Same loudness as the first game's score: about -20 dBFS RMS, peaks under -0.5 dBFS."""
    import numpy as np
    return out * min(.1 / np.sqrt((out ** 2).mean()), .95 / np.abs(out).max())


def loop(path):
    """Find two moments, far apart, that sound the same for a few seconds either side, and join the second to the first."""
    import librosa, numpy as np, soundfile as sf
    name = os.path.basename(path)[:-4].rsplit('_', 1)[0]
    shortest = TRACKS[name][2]
    y = librosa.load(path, sr=SR, mono=False)[0]
    if name == 'finale':   # the credits keep their slow opening and play out once
        out = level(librosa.effects.trim(y, top_db=45)[0]); out[:, -3 * SR:] *= np.linspace(1, 0, 3 * SR)
        os.makedirs(OUT, exist_ok=True); sf.write(f'{OUT}/{name}.wav', out.T, SR, subtype='PCM_16')
        return f'{name}: plays once, {out.shape[1] / SR:.1f}s'
    m = y.mean(0); hop = 512; fps = SR / hop
    f = np.vstack([librosa.util.normalize(librosa.feature.chroma_cqt(y=m, sr=SR, hop_length=hop), axis=0) * 1.5,
                   librosa.util.normalize(librosa.power_to_db(librosa.feature.melspectrogram(y=m, sr=SR, hop_length=hop, n_mels=40)) + 80, axis=0)])
    f = (f - f.mean(1, keepdims=True)); f /= np.linalg.norm(f, axis=0) + 1e-9
    tempo, beats = librosa.beat.beat_track(y=m, sr=SR, hop_length=hop); n = f.shape[1]
    back, fwd = int(2.5 * fps), int(5 * fps); fade = int(1.2 * SR); best = []
    for a in beats[(beats > back) & (beats < n * .3)]:
        for b in beats[(beats > n * .62) & (beats < n - fwd)]:
            s = (f[:, a - back:a + fwd] * f[:, b - back:b + fwd]).sum(0).mean()
            best.append((s + .5 * min(0, (b - a) / fps - shortest) / shortest, s, a, b))   # shorter loops get repetitive
    _, s, a, b = max(best); a, b = int(a * hop), int(b * hop)
    w = int(.4 * SR); k = int(.04 * SR); ref = m[a - w:a + w]                      # line the two up to the sample
    c = [np.dot(ref, m[b + d - w:b + d + w]) / (np.linalg.norm(ref) * np.linalg.norm(m[b + d - w:b + d + w]) + 1e-9) for d in range(-k, k, 2)]
    b += int(np.argmax(c)) * 2 - k
    out = y[:, a:b].copy(); t = np.linspace(0, 1, fade)
    out[:, -fade:] = out[:, -fade:] * np.cos(t * np.pi / 2) + y[:, a - fade:a] * np.sin(t * np.pi / 2)
    out = level(out)
    os.makedirs(OUT, exist_ok=True); sf.write(f'{OUT}/{name}.wav', out.T, SR, subtype='PCM_16')
    return f'{name}: {float(np.atleast_1d(tempo)[0]):.0f} bpm, loops {a / SR:.1f}s to {b / SR:.1f}s ({(b - a) / SR:.0f}s), match {s:.2f}, wave {max(c):.2f}'


def check(name):
    """Listen-check a finished loop by numbers: length, loudness, and whether the beat carries on steadily across the seam."""
    import librosa, numpy as np, soundfile as sf
    y, sr = sf.read(f'{OUT}/{name}.wav'); m = y.mean(1); n = len(m); hop = 512
    rms = 20 * np.log10(np.sqrt((m ** 2).mean())); peak = np.abs(y).max()
    def steady(x):   # worst gap between beats around the middle of x, compared with the usual gap
        o = librosa.onset.onset_strength(y=x, sr=sr, hop_length=hop); _, b = librosa.beat.beat_track(onset_envelope=o, sr=sr, hop_length=hop)
        t = b * hop / sr; mid = len(x) / sr / 2; ibi = np.diff(t); c = (t[1:] + t[:-1]) / 2; k = np.abs(c - mid) < 4
        return float(np.abs(ibi[k] / np.median(ibi) - 1).max()) if k.any() else float('nan')
    w = 10 * sr; seam = steady(np.concatenate([m[-w:], m[:w]])); inside = steady(m[n // 2 - w:n // 2 + w])
    jump = abs(m[0] - m[-1]) / (np.percentile(np.abs(np.diff(m)), 99) + 1e-9)
    loud = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    return (f'{name:7s} {n / sr:6.1f}s  rms {rms:5.1f} dB  peak {peak:.2f}  beat wobble at seam {seam:.2f} (inside {inside:.2f})  '
            f'level step {loud(m[:3 * sr]) - loud(m[-3 * sr:]):+.1f} dB  sample jump {jump:.2f}x')


if __name__ == '__main__':
    os.makedirs(RAW, exist_ok=True)
    if sys.argv[1] == 'record':
        seed = int(os.environ.get('SEED', 1))
        with ThreadPoolExecutor(2) as e:
            for r in e.map(lambda n: record(n, seed), sys.argv[2:] or TRACKS): print(r, flush=True)
    elif sys.argv[1] == 'check':
        for n in sys.argv[2:] or TRACKS: print(check(n), flush=True)
    else:
        for n in sys.argv[2:] or [f'{k}_{v}' for k, v in TAKES.items()]:   # a take such as w1_2, or the newest take of a track
            takes = sorted(glob.glob(f'{RAW}/{n}.mp3') or glob.glob(f'{RAW}/{n}_*.mp3'), key=os.path.getmtime)
            if takes: print(loop(takes[-1]), flush=True)
            else: print(f'{n}: no take', flush=True)
