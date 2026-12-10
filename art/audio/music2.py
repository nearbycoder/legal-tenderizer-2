"""The sequel's fallback score, fully synthesised, played when the recorded score (score2.py, game/Assets/Score) is missing, e.g.
in CI builds. One loop per track name, each in its own style, all quoting the same five-note main-theme motif.

  uv run --with numpy --with scipy --with soundfile python art/audio/music2.py            every track
  uv run --with numpy --with scipy --with soundfile python art/audio/music2.py w1 heat    some of them

Writes game/Assets/Resources/Audio/music_<name>.ogg (stereo Vorbis, 44.1 kHz). Each file loops seamlessly: reverb tails wrap
round into the start."""
import os, sys
import numpy as np
from scipy.signal import sawtooth
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import SR, t, noise, lp, hp, bp, dec, env, sweep, mix, rev, norm, bell, vib, midi

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/Assets/Resources/Audio')
R = np.random.default_rng(7)

# ---------------- instruments (mono arrays) ----------------
def pluck(f, d, bright=1500, keep=.996):
    """Karplus-Strong string."""
    n = max(2, int(SR / f)); N = int(d * SR); b = lp(R.standard_normal(n), bright); b -= b.mean(); y = np.zeros(N + n); y[:n] = b
    for i in range(n, N, n): seg = y[i - n:i]; s = keep * .5 * (seg + np.roll(seg, 1)); y[i:i + n] = s[:min(n, N + n - i)]
    return y[:N]
def bass(m, d, v=1):
    f = midi(m); N = min(d * 1.1, 1.6); y = pluck(f, N); x = t(N)[:len(y)]
    return v * norm(lp(y, 900) + np.sin(2 * np.pi * f * x) * np.exp(-x * 3.2) * .9 * np.abs(y).max(), 1) * env(N, .003, .06)[:len(y)]
def slap(m, d, v=1):
    f = midi(m); x = t(d); y = np.sin(2 * np.pi * f * x + 1.5 * np.exp(-x * 25) * np.sin(4 * np.pi * f * x)) * np.exp(-x * 4)
    return v * (y + .5 * bp(noise(d), 1500, 5000) * dec(d, 90)) * env(d, .002, .04)
def synbass(m, d, v=1):
    f = midi(m); x = t(d); y = sawtooth(2 * np.pi * f * x) + .6 * sawtooth(2 * np.pi * f * 1.005 * x)
    cut = 300 + 2500 * np.exp(-x * 14); out = np.zeros_like(y)   # a filter that closes quickly, in blocks
    for i in range(0, len(y), 1024): out[i:i + 1024] = lp(y[max(0, i - 256):i + 1024], cut[i])[-len(y[i:i + 1024]):]
    return v * .5 * out * env(d, .003, .03)
def rhodes(m, d, v=1):
    f = midi(m); x = t(d + .25)
    return v * np.sin(2 * np.pi * f * x + (1.1 * np.exp(-x * 5)) * np.sin(2 * np.pi * f * x) + .25 * np.exp(-x * 22) * np.sin(2 * np.pi * f * 14 * x)) * np.exp(-x * 1.7) * env(d + .25, .003, .22)
def horn(m, d, v=1, glide=0, bright=3400, buzz=12):
    """Trumpet-like brass. glide bends the note down by that many semitones over its last half."""
    f = midi(m); x = t(d + .05); vb = 1 + .007 * np.sin(2 * np.pi * 5.4 * x) * np.clip((x - .18) * 5, 0, 1)
    bend = 2 ** (glide * np.clip((x / (d + .05) - .5) * 2, 0, 1) ** 2 / 12)
    ph = 2 * np.pi * np.cumsum(f * vb * bend * (1 - .02 * np.exp(-x * 30))) / SR
    y = sum(np.sin(ph * k) / k ** .8 for k in range(1, buzz))
    return v * .28 * bp(y + .12 * noise(d + .05)[:len(y)], 500, bright, 1) * env(d + .05, .03, .07)
def muted(m, d, v=1, glide=0): return horn(m, d, v * 1.3, glide, bright=2200, buzz=8)
def sax(m, d, v=1, glide=0):
    f = midi(m); x = t(d + .05); bend = 2 ** (glide * np.clip((x / (d + .05) - .5) * 2, 0, 1) ** 2 / 12)
    ph = 2 * np.pi * np.cumsum(f * bend * (1 + .006 * np.sin(2 * np.pi * 5 * x))) / SR
    y = sum(np.sin(ph * k) * (.9 ** k) for k in range(1, 10)) + .08 * bp(noise(d + .05), 1500, 4000)[:len(x)]
    return v * .3 * lp(y, 2600) * env(d + .05, .02, .06)
def clar(m, d, v=1, glide=0):
    f = midi(m); x = t(d + .05); ph = 2 * np.pi * f * x * 2 ** (glide * np.clip((x / (d + .05) - .5) * 2, 0, 1) ** 2 / 12) + .04 * np.sin(2 * np.pi * 5 * x)
    return v * .5 * (np.sin(ph) + .38 * np.sin(3 * ph) + .16 * np.sin(5 * ph) + .06 * np.sin(7 * ph)) * env(d + .05, .035, .08)
def organ(m, d, v=1):
    f = midi(m); x = t(d); y = sum(a * np.sin(2 * np.pi * f * r * x) for r, a in ((.5, .5), (1, 1), (2, .6), (3, .3), (4, .2)))
    return v * .3 * y * (1 + .25 * np.sin(2 * np.pi * 6.5 * x)) * env(d, .01, .05)
def strings(m, d, v=1, attack=.25):
    f = midi(m); x = t(d + .3); y = sum(sawtooth(2 * np.pi * f * (1 + c) * x + R.random() * 6) for c in (-.004, 0, .005))
    return v * .18 * lp(y, 2800) * (1 + .03 * np.sin(2 * np.pi * 5 * x)) * env(d + .3, attack, .3)
def stab(m, d, v=1): return strings(m, min(d, .14), v * 1.4, .005)
def choir(m, d, v=1):
    f = midi(m); x = t(d + .4); y = sum(sawtooth(2 * np.pi * f * (1 + c) * x * (1 + .006 * np.sin(2 * np.pi * (5 + c * 300) * x))) for c in (-.003, .002, .006))
    y = sum(g * bp(y, a * .9, a * 1.1) for a, g in ((730, 1), (1090, .6), (2440, .3)))   # "aah"
    return v * .5 * y * env(d + .4, .35, .4)
def guitar(m, d, v=1):
    y = pluck(midi(m), d + .3, 4000, .998); x = t(len(y) / SR)
    return v * y * (1 + .35 * np.sin(2 * np.pi * 7 * x)) * env(len(y) / SR, .002, .1)
def glock(m, d=.8, v=1): return v * bell(midi(m), d, 4)
def celesta(m, d=1.2, v=1): return v * bell(midi(m), d, 3, ((1, 1), (4, .2), (8, .05)))
def square(f, d, v=1): x = t(d); return v * .2 * lp(np.sign(np.sin(2 * np.pi * f * x)), 3000) * env(d, .003, .02)
# drums
def kick(v=1): return v * sweep(.25, 110, 40, .4) * dec(.25, 15)
def snare(v=1): return v * (bp(noise(.2), 1200, 7000) * dec(.2, 22) + .6 * np.sin(2 * np.pi * 190 * t(.2)) * dec(.2, 30))
def hat(v=1, d=.06): return v * hp(noise(d), 7000) * dec(d, 60)
def ride(v=1): d = .55; return v * (hp(noise(d), 6500) * dec(d, 9) * .5 + sum(np.sin(2 * np.pi * f * t(d)) for f in (3140, 4270, 5610, 7030)) * dec(d, 12) * .07)
def brush(d, v=1): return v * bp(noise(d), 1600, 7500) * env(d, d * .4, d * .5) * .35
def snap(v=1): return v * rev(bp(noise(.03), 1500, 4200) * dec(.03, 130) + np.sin(2 * np.pi * 1900 * t(.03)) * dec(.03, 140) * .7, .35, .4)
def stick(v=1): return v * (np.sin(2 * np.pi * 820 * t(.05)) + .6 * np.sin(2 * np.pi * 1430 * t(.05))) * dec(.05, 75)
def tom(f, v=1): return v * (sweep(.3, f * 1.4, f, .3) * dec(.3, 10) + .2 * bp(noise(.3), 200, 2000) * dec(.3, 40))
def timp(f, v=1): return v * (sweep(.9, f * 1.05, f, .2) * dec(.9, 3.5) + .4 * np.sin(2 * np.pi * f * 1.5 * t(.9)) * dec(.9, 5))
def clank(v=1): return v * bell(R.uniform(500, 800), .25, 25, ((1, 1), (2.41, .7), (3.93, .5), (5.6, .3)))
def anvil(v=1): return v * bell(1250, .5, 10, ((1, 1), (2.76, .6), (5.1, .3)))
def press(v=1): return v * mix(sweep(.35, 90, 32, .3) * dec(.35, 9), .3 * anvil()[:int(.35 * SR)], .15 * hp(noise(.3), 3000) * dec(.3, 20))   # stamping machine
def bongo(f, v=1): return v * mix(sweep(.15, f * 1.3, f, .2) * dec(.15, 28), .2 * bp(noise(.02), 2000, 6000) * dec(.02, 200))
def shaker(v=1): return v * bp(noise(.08), 5000, 12000) * env(.08, .03, .05) * .6
def tick(v=1): return v * np.sin(2 * np.pi * 3000 * t(.015)) * dec(.015, 300)
def glitch(v=1): d = R.uniform(.02, .06); return v * np.round(bp(noise(d), 800, 9000) * 4) / 4 * dec(d, 40)
def static(d, v=1): y = bp(noise(d), 900, 3200) * (np.abs(lp(noise(d), 8)) * 3) ** 2; return v * .3 * y * env(d, .05, .1)

# ---------------- arranging ----------------
CH = {'m6': (0, 3, 7, 9), 'm7': (0, 3, 7, 10), '7': (0, 4, 7, 10), 'M7': (0, 4, 7, 11), 'ø': (0, 3, 6, 10), '6': (0, 4, 7, 9), '7b9': (0, 4, 10, 13), 'm': (0, 3, 7, 12), 'M': (0, 4, 7, 12), 'sus': (0, 5, 7, 10)}

class Song:
    def __init__(self, bpm, bars, swing=.5, seed=1):
        self.q = 60 / bpm; self.n = int(bars * 4 * self.q * SR); self.swing = swing; self.r = np.random.default_rng(seed)
        self.L = np.zeros(self.n + 4 * SR); self.R = self.L.copy()
    def put(self, x, beat, pan=0, g=1):
        b, f = int(beat), beat % 1
        s = (b + (self.swing if f == .5 else f)) * self.q + self.r.normal(0, .002)
        o = int(max(0, s) * SR) % self.n; x = x[:len(self.L) - o]
        self.L[o:o + len(x)] += x * g * np.sqrt((1 - pan) / 2); self.R[o:o + len(x)] += x * g * np.sqrt((1 + pan) / 2)
    def render(self, name, wet=.12, room=1.1):
        out = []
        for X in (self.L, self.R):
            w = rev(X, room, wet, 3800)[:self.n + 4 * SR]; w[:4 * SR] += w[self.n:self.n + 4 * SR]; out.append(w[:self.n])   # tails wrap round
        y = np.stack(out, 1); y = np.tanh(y / np.abs(y).max() * 1.5) * .72
        import soundfile as sf
        with sf.SoundFile(f'{OUT}/music_{name}.ogg', 'w', SR, 2, format='OGG', subtype='VORBIS') as f:
            for k in range(0, len(y), SR): f.write(y[k:k + SR].astype('float32'))
        print(name, round(self.n / SR, 1), 's', flush=True)

def motif(s, key, third, bar, lead, pan=.1, g=.3, up=0):
    """The shared main theme: two quick pickups, a leap up a fifth, a held note, then a cheeky falling bend."""
    for b, d, m, gl in ((0, .5, 0, 0), (.5, .5, third, 0), (1, 1.5, third + 7, 0), (2.5, .5, third + 5, 0), (3, 1.4, 7, -1.5)):
        s.put(lead(key + m + up, d * s.q, 1, glide=gl) if gl else lead(key + m + up, d * s.q), bar * 4 + b, pan, g)
def answer(s, key, third, bar, lead, pan=.1, g=.3, up=0):
    for b, d, m in ((0, .5, third + 7), (.5, .5, third + 5), (1, .5, 5), (1.5, .5, third), (2, 1.8, 0)):
        s.put(lead(key + m + up, d * s.q), bar * 4 + b, pan, g)
def melody(s, key, third, bars, lead, every=4, **k):
    """Motif and answer, every four bars (or every two), moving up a fourth in the third phrase of each 16 bars."""
    for b in range(0, bars, every):
        up = 5 if (b // every) % 4 == 2 else 0
        (motif if (b // every) % 2 == 0 else answer)(s, key, third, b, lead, up=up, **k)
def voicing(root, ty, low=58):
    return [low + (root + i - low) % 12 for i in CH[ty][1:]] + [low + (root - low) % 12 + 12]

def walk(s, b, root, ty, nroot, g=.6):
    c = CH[ty]; lo = 36 + (root - 36) % 12; nlo = 36 + (nroot - 36) % 12
    for k, m in enumerate([lo, lo + c[1], lo + c[2], nlo + s.r.choice([-1, 1]) if nlo != lo else lo + c[3] - 12]): s.put(bass(m, s.q * 1.05), b * 4 + k, -.05, g)
def swing_kit(s, b, g=1, brushes=False):
    for k in range(4):
        s.put(ride(.9 if k % 2 else .7), b * 4 + k, .35, .16 * g)
        if brushes: s.put(brush(s.q * .9), b * 4 + k, -.3, .16 * g)
    for k in (1, 3): s.put(ride(.5), b * 4 + k + .5, .35, .14 * g); s.put(snap() if brushes else hat(1, .05), b * 4 + k, -.15, .3 * g)
    if b % 2 == 0: s.put(kick(), b * 4, 0, .35 * g)
def funk_kit(s, b, g=1):
    for k in (0, 1.5, 2.75): s.put(kick(), b * 4 + k, 0, .5 * g)
    for k in (1, 3): s.put(snare(), b * 4 + k, .05, .3 * g)
    for k in range(16): s.put(hat(.8 if k % 2 else 1), b * 4 + k / 4, .3, .07 * g)
def straight_kit(s, b, g=1, four=True):
    for k in range(4):
        if four or k % 2 == 0: s.put(kick(), b * 4 + k, 0, .45 * g)
        s.put(hat(), b * 4 + k + .5, .3, .09 * g)
    for k in (1, 3): s.put(snare(), b * 4 + k, .05, .25 * g)

def song_menu():   # swaggering big band caper
    key, bpm = 60, 104; form = [(48, 'm6'), (48, 'm6'), (53, '7'), (53, '7'), (48, 'm6'), (56, '7'), (55, '7b9'), (48, 'm6')] * 4
    s = Song(bpm, len(form), .64, 1)
    for b, (root, ty) in enumerate(form):
        walk(s, b, root, ty, form[(b + 1) % len(form)][0]); swing_kit(s, b)
        for st, d in ((0, .4), (1.5, .4), (3, .3)):
            for i, m in enumerate(voicing(root, ty, 62)): s.put(horn(m, d * s.q, .5) if b % 8 in (2, 3, 6) else organ(m - 12, d * s.q * 2), b * 4 + st, -.4 + i * .2, .09)
        if b % 8 == 7: s.put(snare(), b * 4 + 3.5, 0, .3)
    melody(s, key, 3, len(form), horn); melody(s, key - 12, 3, len(form), sax, pan=-.2, g=.2)
    s.render('menu')

def song_w1():   # sneaky noir: brushes, walking bass, muted trumpet, piano, radio static
    key = 65; form = [(53, 'm7'), (53, 'm6'), (58, 'm7'), (60, '7b9')] * 6
    s = Song(88, len(form), .66, 2)
    for b, (root, ty) in enumerate(form):
        walk(s, b, root, ty, form[(b + 1) % len(form)][0], .65); swing_kit(s, b, .8, True)
        for i, m in enumerate(voicing(root, ty, 57)): s.put(rhodes(m, 1.4 * s.q), b * 4 + (0 if b % 2 else 2.5), -.3 + i * .1, .08)
        if b % 4 == 1: s.put(static(R.uniform(.6, 1.4)), b * 4 + R.uniform(1, 3), R.uniform(-.7, .7), .25)
        if b % 8 == 5: s.put(np.concatenate([square(1800, .08), square(1500, .08)]), b * 4 + 3, .6, .06)   # radio squelch
    melody(s, key - 12, 3, len(form), muted, pan=.15)
    for b in range(2, len(form), 8): s.put(vib(midi(key + 10), 2 * s.q), b * 4 + 2.5, .4, .12)
    s.render('w1', wet=.18, room=1.4)

def song_w2():   # industrial funk: clanks, slap bass, bari sax
    key = 52; form = [(40, 'm7'), (40, 'm7'), (43, '7'), (45, '7')] * 8
    s = Song(112, len(form), .5, 3)
    for b, (root, ty) in enumerate(form):
        funk_kit(s, b)
        for k in (.5, 1.25, 2.5, 3.5): s.put(clank(), b * 4 + k, s.r.uniform(-.6, .6), .18)
        lo = 28 + (root - 28) % 12
        for st, m, d in ((0, lo, .4), (.75, lo + 12, .2), (1.5, lo + 10, .3), (2, lo, .3), (2.75, lo + 7, .2), (3.25, lo + 12, .2), (3.5, lo + 10, .3)): s.put(slap(m, d * s.q * 2), b * 4 + st, -.05, .5)
        if b % 2 == 1:
            for i, m in enumerate(voicing(root, ty, 60)): s.put(horn(m, .3 * s.q, .6), b * 4 + 3.5, -.3 + i * .2, .1)
    melody(s, key - 12, 3, len(form), sax, g=.42)
    for b in range(16, len(form), 4):
        for i, m in enumerate(voicing(form[b][0], form[b][1], 64)): s.put(horn(m, .25 * s.q), b * 4 + 1.5, -.3 + i * .2, .08)
    s.render('w2', wet=.15, room=1.6)

def song_w3():   # lounge exotica: bossa, bongos, vibraphone, surf guitar, glockenspiel
    key = 67; form = [(55, 'M7'), (55, '6'), (57, 'm7'), (50, '7'), (52, 'm7'), (45, '7'), (57, 'm7'), (50, '7')] * 4
    s = Song(100, len(form), .5, 4)
    for b, (root, ty) in enumerate(form):
        lo = 36 + (root - 36) % 12
        for st, m in ((0, lo), (1.5, lo + 7), (2, lo + 7), (3.5, lo)): s.put(bass(m, .9 * s.q), b * 4 + st, -.05, .55)
        for k in range(8): s.put(shaker(), b * 4 + k / 2, .4, .12); s.put(bongo(330 if k % 3 else 240), b * 4 + k / 2 + .25, -.4, .12 if k % 2 else .2)
        s.put(stick(), b * 4 + (1 if b % 2 else 2.5), .2, .12)
        for st in (0, 1.5, 2.5) if b % 2 else (.5, 2, 3):
            for i, m in enumerate(voicing(root, ty, 55)): s.put(guitar(m, .2 * s.q, .5), b * 4 + st, -.2 + i * .1, .07)
        if b % 4 == 3: [s.put(glock(key + 24 + d), b * 4 + 2 + i * .25, .5, .06) for i, d in enumerate((0, 4, 7, 11))]
    melody(s, key, 4, len(form), lambda m, d, *a, **k: vib(midi(m), d + .6), g=.35)
    for b in range(16, len(form), 8):
        for st, m in ((0, key - 5), (.5, key - 3), (1, key + 2), (2, key - 1)): s.put(guitar(m, .4 * s.q), b * 4 + st + 2, -.3, .25)
    s.render('w3', wet=.2, room=1.8)

def song_w4():   # mechanical orchestral funk: press thumps, string ostinato, horn stabs
    key = 62; form = [(50, 'm'), (50, 'm'), (46, 'M'), (45, 'M')] * 8
    s = Song(120, len(form), .5, 5)
    for b, (root, ty) in enumerate(form):
        for k in (0, 2): s.put(press(), b * 4 + k, 0, .55)
        for k in (1, 3): s.put(anvil(), b * 4 + k, .3, .12); s.put(snare(), b * 4 + k, -.1, .18)
        for k in range(8): s.put(hat(), b * 4 + k / 2 + .25, .35, .06); s.put(synbass(36 + (root - 36) % 12 + (12 if k % 4 == 3 else 0), .2 * s.q * 2), b * 4 + k / 2, -.05, .35)
        tones = voicing(root, ty, 62)
        for k in range(16): s.put(stab(tones[(k * 3) % len(tones)], .1), b * 4 + k / 4, -.4 + (k % 4) * .25, .07)
        if b % 4 == 3: s.put(timp(midi(38)), b * 4 + 3, 0, .35)
    melody(s, key, 3, len(form), horn, g=.38); melody(s, key - 24, 3, len(form), horn, g=.25, pan=-.2)
    s.render('w4', wet=.14, room=1.6)

def song_w5():   # grand art-deco orchestral finale: strings, choir, timpani, harp, celesta, brass
    key = 60; form = [(48, 'm'), (44, 'M'), (41, 'm'), (43, 'M'), (48, 'm'), (44, 'M'), (46, 'M'), (43, 'M')] * 3
    s = Song(96, len(form), .5, 6)
    for b, (root, ty) in enumerate(form):
        tones = voicing(root, ty, 55)
        for i, m in enumerate(tones): s.put(strings(m, 4 * s.q), b * 4, -.5 + i * .3, .1)
        for i, m in enumerate(tones[:3]): s.put(choir(m + 12, 4 * s.q), b * 4, .4 - i * .3, .06 if b >= 8 else .03)
        s.put(strings(36 + (root - 36) % 12, 4 * s.q, 1.5), b * 4, 0, .15)
        s.put(timp(midi(36 + (root - 36) % 12)), b * 4, 0, .35); s.put(timp(midi(36 + (root - 36) % 12)), b * 4 + 2.5, 0, .18)
        if b % 2 == 1: [s.put(pluck(midi(m + 12), 1.5, 5000), b * 4 + i * .25, .5 - i * .1, .12) for i, m in enumerate(tones)]   # harp
        if b % 4 == 2: [s.put(celesta(key + 24 + d), b * 4 + 1 + i * .5, -.5, .07) for i, d in enumerate((0, 3, 7, 10))]
    melody(s, key, 3, len(form), horn, g=.35); melody(s, key - 12, 3, len(form), horn, g=.25, pan=-.2)
    s.render('w5', wet=.3, room=2.6)

def song_boss():   # AUDIT: synth bass pulse, glitches, clock, staccato strings, menacing low brass
    key = 57; form = [(45, 'm'), (45, 'm'), (41, 'M'), (40, 'M'), (45, 'm'), (45, 'm'), (38, 'm'), (40, 'M')] * 4
    s = Song(132, len(form), .5, 7)
    for b, (root, ty) in enumerate(form):
        straight_kit(s, b, 1)
        lo = 33 + (root - 33) % 12
        for k in range(8): s.put(synbass(lo + (12 if k in (3, 6) else 0), .45 * s.q), b * 4 + k / 2, 0, .4)
        for k in range(4): s.put(tick(), b * 4 + k, .7, .1)
        if s.r.random() < .6: s.put(glitch(), b * 4 + s.r.choice([1.75, 2.25, 3.75]), s.r.uniform(-.8, .8), .15)
        for st in (.5, 1.5, 2.5, 3.25):
            for i, m in enumerate(voicing(root, ty, 60)): s.put(stab(m, .1), b * 4 + st, -.3 + i * .2, .06)
        if b % 2 == 0: [s.put(square(midi(key + 24 + d), .08), b * 4 + 3 + i * .25, .5, .08) for i, d in enumerate((0, 7, 12, 7))]   # computer bleeps
    melody(s, key - 24, 3, len(form), horn, g=.4); melody(s, key - 12, 3, len(form), stab_lead, g=.2)
    s.render('boss', wet=.12, room=1.2)
def stab_lead(m, d, *a, **k): return strings(m, d, 1, .02)

def song_finale():   # triumphant credits
    key = 62; form = [(50, '6'), (47, 'm7'), (52, 'm7'), (45, '7'), (50, '6'), (54, 'm7'), (55, 'M7'), (45, '7')] * 4
    s = Song(108, len(form), .62, 8)
    for b, (root, ty) in enumerate(form):
        walk(s, b, root, ty, form[(b + 1) % len(form)][0]); swing_kit(s, b, 1.1)
        for i, m in enumerate(voicing(root, ty, 62)): s.put(strings(m, 4 * s.q), b * 4, -.5 + i * .3, .07)
        for st in (1.5, 3):
            for i, m in enumerate(voicing(root, ty, 65)): s.put(horn(m, .3 * s.q, .6), b * 4 + st, -.3 + i * .2, .07)
        if b % 4 == 3: [s.put(glock(key + 24 + d), b * 4 + 2 + i * .25, .5, .07) for i, d in enumerate((0, 4, 7, 12))]
    melody(s, key + 12, 4, len(form), horn, g=.33); melody(s, key, 4, len(form), horn, g=.22, pan=-.2)
    s.render('finale', wet=.18, room=1.6)

def song_heat():   # alarm: racing bass, toms, staccato strings, alarm stabs
    key = 57; form = [(45, 'm'), (45, 'm'), (41, 'M'), (43, 'M')] * 4
    s = Song(140, len(form), .5, 9)
    for b, (root, ty) in enumerate(form):
        straight_kit(s, b, 1, four=False)
        for k, f in ((0, 110), (.75, 110), (1.5, 146), (2.5, 98), (3, 82), (3.5, 82)): s.put(tom(f), b * 4 + k, s.r.uniform(-.4, .4), .3)
        lo = 33 + (root - 33) % 12
        for k in range(16): s.put(synbass(lo + (12 if k % 4 == 2 else 0), .2 * s.q), b * 4 + k / 4, 0, .3)
        for k in range(8):
            for m in voicing(root, ty, 64)[:3]: s.put(stab(m, .08), b * 4 + k / 2, .2, .05)
        if b % 2 == 0: s.put(square(988, .3 * s.q), b * 4, .6, .08); s.put(square(784, .3 * s.q), b * 4 + .5, .6, .08)
    melody(s, key, 3, len(form), horn, every=2, g=.35)
    s.render('heat', wet=.1, room=1)

def song_shop():   # cozy lounge: rhodes, brushes, flugelhorn, vibes
    key = 65; form = [(53, 'M7'), (50, 'm7'), (55, 'm7'), (48, '7')] * 6
    s = Song(84, len(form), .64, 10)
    for b, (root, ty) in enumerate(form):
        walk(s, b, root, ty, form[(b + 1) % len(form)][0], .5); swing_kit(s, b, .6, True)
        for st, d in ((0, 1.6), (2.5, 1.2)) if b % 2 == 0 else ((.5, 1.2), (2, 1.8)):
            for i, m in enumerate(voicing(root, ty, 57)): s.put(rhodes(m, d * s.q), b * 4 + st, -.3 + i * .12, .09)
    melody(s, key - 12, 4, len(form), lambda m, d, *a, **k: lp(horn(m, d, *a, **k), 1800), g=.4)
    for b in range(4, len(form), 8): [s.put(vib(midi(key + 12 + d), 1.5 * s.q), b * 4 + i * .5, .4, .1) for i, d in enumerate((4, 7, 11, 14))]
    s.render('shop', wet=.18, room=1.4)

SONGS = {'menu': song_menu, 'w1': song_w1, 'w2': song_w2, 'w3': song_w3, 'w4': song_w4, 'w5': song_w5, 'boss': song_boss,
         'finale': song_finale, 'heat': song_heat, 'shop': song_shop}

if __name__ == '__main__':
    for n in sys.argv[1:] or SONGS: SONGS[n]()
