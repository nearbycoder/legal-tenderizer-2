# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "scipy", "soundfile", "pillow", "opencv-python-headless"]
# ///
"""Mixes the sequel trailer's sound (voices, the score, the game's own sound, impacts) and joins it to the pictures.

  uv run art/trailer2/mix.py draft
  uv run art/trailer2/mix.py

The score (build/trailer2/music/1.mp3) was written to this cut: drop 14.9, hush 45.5, drop 54.2, last hit 69.6, stop 71.5.
Character lines start when their shot starts, because the mouths were filmed to the same takes (art/trailer2/lips.py)."""
import json, os, re, subprocess, sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit

T, ROOT = edit.T, edit.ROOT
R = 48000
N = int((edit.END + .3) * R)
rng = np.random.default_rng(3)
time = np.arange(N) / R
PICKS = {k: v['file'] for k, v in json.load(open(f'{T}/picks.json')).items()}


def db(x): return 10 ** (x / 20)


def load(f, *filters):
    args = ['-af', ','.join(filters)] if filters else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *args, '-ar', str(R), '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def cut(a, start, stop): return a[int(start * R):int(stop * R)]


def add(bus, a, t, gain=1, fade_in=.004, fade_out=.02):
    i = int(t * R)
    if i < 0: a, i = a[-i:], 0
    a = a[:max(0, N - i)].copy()
    n = len(a)
    if n < 10: return
    f, e = min(n // 2, int(fade_in * R)), min(n // 2, int(fade_out * R))
    a[:f] *= np.linspace(0, 1, f)[:, None]
    a[n - e:] *= np.linspace(1, 0, e)[:, None]
    bus[i:i + n] += a * gain


def loud(a):
    """How loud the loud parts are."""
    return np.percentile(np.sqrt(np.convolve((a ** 2).mean(1), np.ones(4800) / 4800, 'same')), 90) + 1e-6


def curve(points): return db(np.interp(time, [p[0] for p in points], [p[1] for p in points]))[:, None]


# ---------------- music: written to the cut, so it plays straight through ----------------
music = np.zeros((N, 2), np.float32)
add(music, load(f'{T}/music/1.mp3'), 0, fade_out=.3)
music *= curve([(0, 2), (14.7, 2), (14.9, 0), (45.3, 0), (45.6, 3), (54.0, 3), (54.2, 0), (99, 0)])

# ---------------- voices ----------------
voice = np.zeros((N, 2), np.float32)
room = rng.standard_normal((int(.9 * R), 2)) * np.exp(-np.arange(int(.9 * R)) / R * 6.5)[:, None]
room = sosfilt(butter(2, [300, 5200], 'band', fs=R, output='sos'), room, axis=0)
room /= np.sqrt((room ** 2).sum(0))
BROADCAST = ['highpass=f=62', 'equalizer=f=125:t=q:w=1:g=3', 'equalizer=f=320:t=q:w=1.2:g=-2', 'equalizer=f=3600:t=q:w=1:g=2.5',
             'acompressor=threshold=-22dB:ratio=3.2:attack=6:release=110:makeup=3']


def say(line, t, gain=0, start=0, stop=99, wet=.1, extra=()):
    f = PICKS[line]
    v = cut(load(f if os.path.isabs(f) else f'{ROOT}/{f}', *extra, *BROADCAST), start, stop)
    v = v * (.2 / loud(v))
    add(voice, v, t, db(gain))
    add(voice, fftconvolve(v, room, axes=0)[:len(v) + R].astype(np.float32), t + .02, db(gain) * wet, fade_out=.4)


say('01', 1.2, -1, wet=.2)                        # Two years ago... they shredded ONE BILLION bundles of cash.
say('02', 7.2, -2, wet=.12)                       # Nickel, on his shot: Psst. You know what they keep in an evidence room?
say('03', 11.3, 0, wet=.16)                       # This time... there are FIVE vaults.
say('04', 19.4, 0, wet=.1)                        # Penny, on her shot: I built you a bulldozer.
for start, stop, t in ((0, .7, 30.86), (.7, 1.45, 31.80), (1.45, 2.3, 32.63), (2.3, 99, 33.38)):  # DIG / DRIVE / GRAB / HIRE A CREW
    say('05', t, 4, start, stop)
say('06', 39.5, 4, wet=.22)                       # GUS! IS! STILL! HUNGRY!  (39.68, 40.79, 41.54, 42.67)
say('07', 45.8, 0, wet=.3)                        # AUDIT: Excuse me. I am counting that.
say('08', 48.6, 0, wet=.1)                        # Dime, on his shot: Kid, I been counted before. Play dead.
say('09', 51.9, 2, wet=.2)                         # Three point six TRILLION bundles...
say('10', 55.6, 3.5, wet=.16)                     # ...and ONE very hungry shredder!
say('11', 59.49, 4, wet=.24)                      # LEGAL TENDERIZER... TWO!  (59.6, 61.77)
say('12', 62.6, 2, wet=.12)                       # Free on Mac, Windows, Linux, your phone... and right in your browser!

# ---------------- the game, from the list of sounds it made while it was filmed ----------------
game = np.zeros((N, 2), np.float32)
sounds = {}


def sound(name):
    if name not in sounds: sounds[name] = load(f'{ROOT}/game/Assets/Resources/Audio/{name}.wav')
    return sounds[name]


def pitched(a, p): return a if abs(p - 1) < .01 else a[np.arange(0, len(a) - 1, p).astype(int)]


LOUD = dict(T01=.35, T02=.3, T07=.3, T14=.3, T13=.6, T03_1=.4, T03_2=.4, T03_3=.4, T03_4=.4, T03_5=.4, T11=.7, T17=.6)
for (t, clip, skip, _), (after, *_) in zip(edit.CUTS, edit.CUTS[1:]):
    if not clip or not os.path.exists(f'{edit.SRC}/{clip}.txt'): continue
    gain, loops = LOUD.get(clip, 1), {}
    for line in open(f'{edit.SRC}/{clip}.txt'):
        at, name, v, p = line.split()
        at, v, p = float(at) - skip, float(v), float(p)
        if name[0] == '~': loops.setdefault(name[1:], []).append((at, v, p))
        elif -.3 < at < after - t - .02 and os.path.exists(f'{ROOT}/game/Assets/Resources/Audio/{name}.wav'):
            add(game, pitched(sound(name), p), t + at, v * gain * .8, fade_out=.05)
    for name, marks in loops.items():
        if name == 'amb' or not os.path.exists(f'{ROOT}/game/Assets/Resources/Audio/{name}.wav'): continue
        n = int((after - t) * R)
        a = pitched(sound(name), np.mean([m[2] for m in marks]))
        a = np.tile(a, (n // len(a) + 1, 1))[:n] * np.interp(np.arange(n) / R, [m[0] for m in marks], [m[1] for m in marks])[:, None].astype(np.float32)
        add(game, a, t, gain, fade_in=.03, fade_out=.05)

# ---------------- impacts and machinery ----------------
fx = np.zeros((N, 2), np.float32)


def hit(name, t, gain, start=0, stop=99, fade=.06, speed=1):
    if name not in sounds:
        a = load(f'{T}/sfx/{name}.mp3')
        sounds[name] = a * (.9 / np.abs(a).max())
    a = sounds[name]
    if start == 0: a = a[max(0, np.argmax(np.abs(a).max(1) > .06) - 200):]  # so that it lands on time
    add(fx, pitched(cut(a, start, stop), speed), t, gain, fade_out=fade)


def lands(name, t, gain):
    """Ends at this moment instead of starting there."""
    a = load(f'{T}/sfx/{name}.mp3')
    peak = int(np.argmax(np.convolve(np.abs(a).max(1), np.ones(2400) / 2400, 'same')))
    a = a * (.9 / np.abs(a).max())
    add(fx, a[:peak + int(.1 * R)], t - peak / R, gain, fade_in=.3, fade_out=.1)


# act 1: the evidence room, then five halls
hit('cave', 0, .4, 0, 7.4, fade=1.5)
hit('rustle', .6, .2, fade=.5)
hit('counting', 4.2, .22, 0, 1.6, fade=.4)
for t in (11.0, 11.78, 12.56, 13.34, 14.12): hit('whoosh', t - .12, .22, speed=1.2)
hit('stamp', 12.8, .7)
lands('riser', 14.9, .34)
# act 2: the drop
hit('boom', 14.9, .9, fade=1)
hit('hit', 14.9, .7)
hit('rustle', 15.4, .35, 0, 1.4, fade=.3)
hit('whoosh2', 16.4, .3, 0, 1, fade=.2)
hit('hit', 17.0, .5)
hit('thrown', 17.6, .35, 0, 1.5, fade=.3)
hit('engine', 23.9, .5, 0, 3.5, fade=.4)
hit('hit', 23.9, .45)
hit('claw', 27.4, .55, 0, 3.6, fade=.3)
hit('hit', 27.4, .4)
for t in (31.0, 31.86, 32.68, 33.44):
    hit('hit', t, .6)
    hit('whoosh', t - .1, .25, speed=1.3)
hit('boom', 33.44, .45, fade=1)
hit('robot', 35.2, .12, 0, 2.2, fade=.4)   # the belts' machinery
hit('shred', 37.6, .45, 1, 2.9, fade=.3)
hit('rain', 37.8, .35, 0, 1.6, fade=.3)
# GUS IS STILL HUNGRY
hit('braam', 39.5, .4, fade=1)
for t in (39.68, 40.79, 41.54): hit('hit', t, .55)
hit('boom', 42.67, .85, fade=1.2)
hit('hit', 42.67, .7)
hit('coins', 43.7, .45)
hit('bell', 44.2, .3, 0, 1.6, fade=.4)
# act 3: the hush
hit('robot', 45.5, .5, 0, 3, fade=.6)
hit('cave', 45.4, .5, 0, 8.6, fade=1)
hit('counting', 52.0, .3, 0, 2.2, fade=.2)
lands('riser', 54.2, .4)
# act 4: the last drop and the title
hit('boom', 54.2, 1, fade=1)
hit('hit', 54.2, .8)
hit('engine', 54.2, .35, 1, 1.8, fade=.2)
hit('claw', 55.0, .4, .5, 1.3, fade=.2)
hit('shred', 55.8, .5, 1, 2.6, fade=.3)
hit('rain', 56.0, .4, 0, 1.4, fade=.3)
lands('whoosh2', 59.6, .5)
hit('boom', 59.6, .9, fade=1.2)
hit('hit', 59.6, .8)
hit('braam', 59.6, .3, fade=1)
hit('boom', 61.77, .6, fade=1)
hit('hit', 61.77, .6)
hit('stamp', 62.6, .4)
hit('hit', 69.6, .6)
hit('coins', 69.7, .35)
hit('flash', 70.4, .5)

# ---------------- everything makes room for the voices ----------------
envelope = np.convolve(np.abs(voice).max(1), np.ones(int(.09 * R)) / int(.09 * R), 'same')
smooth = np.hanning(int(.16 * R))
talk = np.convolve(np.clip(envelope / .045, 0, 1), smooth / smooth.sum(), 'same')[:, None]
music *= db(-8 * talk)
game *= db(-6 * talk)
fx *= db(-9 * talk)
rest = music * .95 + game * .7 + fx * .45
out = voice + rest
out *= np.clip((edit.END - time) / .7, 0, 1)[:, None]
for name, bus in (('voice', voice), ('music', music), ('game', game), ('fx', fx)):
    print(f'{name:6}', ' '.join(f'{20 * np.log10(np.sqrt((bus[int(x * R):int((x + 4) * R)] ** 2).mean()) + 1e-6):4.0f}' for x in range(0, 76, 4)))
speaking = envelope > .03
for x in range(0, 76, 4):  # how far each voice stands above everything else, in dB
    a, b = int(x * R), int((x + 4) * R)
    if speaking[a:b].sum() > .4 * R:
        over = 20 * np.log10(np.sqrt((voice[a:b][speaking[a:b]] ** 2).mean() / ((rest[a:b][speaking[a:b]] ** 2).mean() + 1e-12)))
        print(f'{x}s {over:+.0f}', end='  ')
print()
os.makedirs(f'{T}/cut', exist_ok=True)
raw = f'{T}/cut/raw.wav'
sf.write(raw, out, R, subtype='FLOAT')
heard = subprocess.run(['ffmpeg', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
gain = -13.8 - float(re.findall(r'I: +(-?[\d.]+) LUFS', heard)[-1])
name = f'{T}/cut/{"draft" if edit.DRAFT else "full"}'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.86:attack=4:release=80:level=0', f'{T}/cut/mix.wav'])
if os.path.exists(f'{name}.mp4'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{name}.mp4', '-i', f'{T}/cut/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest',
                    f'{T}/{"draft" if edit.DRAFT else "trailer"}.mp4'])
print('gain', round(gain, 1))
