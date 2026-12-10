# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "pillow", "opencv-python-headless"]
# ///
"""Cuts the Legal Tenderizer 2 trailer together: footage, lettering, logo and grade.

  uv run art/trailer2/edit.py draft           quick version from build/trailer2/draft
  uv run art/trailer2/edit.py                 full version from build/trailer2/film
  uv run art/trailer2/edit.py draft 26 38     only these seconds

Footage comes from the game (Film.Sequel.cs). The cuts follow the music in build/trailer2/music/pick.txt
(drops at 14.9 and 54.2, the hush at 45.5, the last hit at 69.6, the hard stop at 71.5) and the voice timings.
The pictures go to build/trailer2/cut. mix.py makes the sound and joins the two."""
import math, os, subprocess, sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = f'{ROOT}/build/trailer2'
FONTS = f'{ROOT}/game/Assets/Resources/Fonts'
DRAFT = 'draft' in sys.argv
SPAN = [float(a) for a in sys.argv[1:] if a.replace('.', '').isdigit()]
W, H = (1280, 720) if DRAFT else (2560, 1440)
U = H / 1440
FPS = 30
END = 75.0
SRC = f'{T}/{"draft" if DRAFT else "film"}'

# When it starts, which clip, how far into the clip, and extras: z = punch in, flash = white flash, fade = fade in.
CUTS = [
    # two years ago... you know what they keep in an evidence room? this time there are five vaults
    (0, 'T01', 0, {}), (7.2, 'T02', 0, dict(fade=.25)),
    (11.0, 'T03_1', .6, {}), (11.78, 'T03_2', .6, {}), (12.56, 'T03_3', .6, {}), (13.34, 'T03_4', .6, {}), (14.12, 'T03_5', .6, {}),
    # the drop: paws, the cannon, Penny's bulldozer, the claw
    (14.9, 'T04', .4, dict(z=.12, flash=1)), (17.0, 'T05', .8, dict(z=.06)), (19.4, 'T07', 0, {}), (23.9, 'T06', 1, dict(z=.08)),
    (27.4, 'T08', .3, dict(z=.04)),
    # dig it! drive it! grab it! hire a crew for it!
    (31.0, 'T04', 4, dict(z=.12)), (31.86, 'T06', 4.5, dict(z=.12)), (32.68, 'T08', 4.2, dict(z=.12)), (33.44, 'T09', 2, dict(z=.1)),
    (35.2, 'T10', 1, {}), (37.6, 'T12', 1.5, dict(z=.06)),
    # GUS IS STILL HUNGRY
    (39.5, 'T11', 0, dict(flash=.6)), (43.7, 'T16', .6, dict(z=.06)),
    # the hush: AUDIT, Dime, the size of it
    (45.5, 'T13', 0, dict(fade=.3)), (48.6, 'T14', 0, {}), (51.9, 'T15', 0, {}),
    # the last drop and the title
    (54.2, 'T06', 5, dict(z=.12, flash=1)), (55.0, 'T08', 5.4, dict(z=.1)), (55.8, 'T12', 4, dict(z=.06)),
    (57.4, 'T17', 0, {}), (59.6, 'T17', 2.2, dict(flash=1.2)),
    (71.5, None, 0, {}), (END, None, 0, {}),
]
TITLE = 59.6
# Cinema bars: how far closed at this time.
BARS = [(0, 1), (14.8, 1), (15.0, 0), (45.3, 0), (45.8, 1), (54.1, 1), (54.3, 0), (99, 0)]
# Lettering that slams in: from, to, text, size, x, y, tilt
WORDS = [
    (12.8, 14.9, 'FIVE VAULTS', 300, .5, .5, -3),
    (31.0, 31.85, 'DIG IT!', 300, .5, .24, -4), (31.86, 32.67, 'DRIVE IT!', 300, .5, .24, 3),
    (32.68, 33.43, 'GRAB IT!', 300, .5, .24, -3), (33.44, 35.1, 'HIRE A CREW!', 270, .5, .8, 3),
    (41.45, 43.6, 'STILL HUNGRY', 300, .5, .8, -2),
]
# Camera kicks: time, strength
KICKS = [(14.9, 1.2), (17.0, .5), (23.9, .7), (27.4, .5), (31.0, .7), (31.86, .7), (32.68, .7), (33.44, .7), (35.2, .5),
         (39.68, .8), (40.7, .8), (41.45, .8), (42.58, 1.1), (43.7, .6), (54.2, 1.4), (55.0, .6), (55.8, .6), (TITLE, 1.4),
         (61.77, 1), (69.6, 1.2)]
GOLD, AMBER, PLUM = (255, 246, 214), (255, 190, 62), (74, 10, 44)


def ease(k):
    k = min(1, max(0, k))
    return k * k * (3 - 2 * k)


def out(k, p=3):
    return 1 - (1 - min(1, max(0, k))) ** p


def curve(points, t):
    for (a, x), (b, y) in zip(points, points[1:]):
        if a <= t <= b: return x + (y - x) * ease((t - a) / max(1e-6, b - a))
    return points[-1][1]


# ---------------- lettering ----------------
def big(text, size):
    """Chunky gold letters with a plum edge, to match the logo."""
    s = int(size * U)
    font = ImageFont.truetype(f'{FONTS}/LilitaOne.ttf', s)
    edge, pad = max(2, s // 11), s // 2
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (8, 8))).textbbox((0, 0), text, font=font, stroke_width=edge)
    w, h = x1 - x0 + pad * 2, y1 - y0 + pad * 2

    def mask(stroke, down=0):
        m = Image.new('L', (w, h))
        ImageDraw.Draw(m).text((pad - x0, pad - y0 + down), text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
        return m

    im = Image.new('RGBA', (w, h))
    shadow = mask(edge, s // 9).filter(ImageFilter.GaussianBlur(s / 14))
    im.paste((24, 0, 14, 255), (0, 0), shadow.point(lambda v: int(v * .62)))
    for k in range(s // 12, -1, -1): im.paste((*[int(c * (.6 if k else 1)) for c in PLUM], 255), (0, 0), mask(edge, k))
    im.paste((196, 120, 22, 255), (0, 0), mask(edge // 3))
    y = np.clip((np.arange(h) - pad) / max(1, h - 2 * pad), 0, 1)[:, None, None]
    fill = np.array(GOLD) * (1 - y) + np.array(AMBER) * y
    im.paste(Image.fromarray(np.broadcast_to(fill, (h, w, 3)).astype(np.uint8)), (0, 0), mask(0))
    face = np.array(mask(0)).astype(float)
    shine = np.clip(face - np.roll(face, max(1, s // 40), 0), 0, 255) * .8
    im.paste((255, 255, 255, 255), (0, 0), Image.fromarray(shine.astype(np.uint8)))
    return np.array(im).astype(np.float32) / 255


def small(text, size, colour=(255, 240, 216), track=0):
    font = ImageFont.truetype(f'{FONTS}/Nunito-Black.ttf', int(size * U))
    gap = track * U
    w, h = int(sum(font.getlength(c) + gap for c in text)) + 80, int(size * U * 1.9)
    im, shadow = Image.new('RGBA', (w, h)), Image.new('L', (w, h))

    def write(on, down, fill):
        x = 40
        for c in text:
            ImageDraw.Draw(on).text((x, h * .2 + down), c, font=font, fill=fill)
            x += font.getlength(c) + gap

    write(shadow, 4 * U, 255)
    im.paste((20, 0, 16, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(7 * U)).point(lambda v: min(255, int(v * 1.6))))
    write(im, 0, (*colour, 255))
    return np.array(im).astype(np.float32) / 255


def put(fr, im, x, y, scale=1, tilt=0, a=1):
    """Lays a picture over the frame, centred, scaled and tilted."""
    if a <= 0: return fr
    h, w = im.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), tilt, scale)
    m[0, 2] += x * W - w / 2
    m[1, 2] += y * H - h / 2
    pre = im.copy()
    pre[..., :3] *= pre[..., 3:]
    q = cv2.warpAffine(pre, m, (W, H), flags=cv2.INTER_AREA if scale < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return fr * (1 - q[..., 3:] * a) + q[..., :3] * a


cache = {}


def art(key, make):
    if key not in cache: cache[key] = make()
    return cache[key]


def logo():
    im = Image.open(f'{T}/logo.png').convert('RGBA')  # art/brand/logo.py at full size
    w = int(1560 * U)
    return np.array(im.resize((w, w * im.height // im.width), Image.LANCZOS)).astype(np.float32) / 255


# ---------------- look ----------------
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIGNETTE = np.clip(1.06 - .46 * (((XX / W - .5) * 1.12) ** 2 + ((YY / H - .5) * 1.05) ** 2) * 1.9, 0, 1)[..., None]


def pool(x, y, rx, ry):
    """A soft dark pool behind lettering."""
    return np.exp(-(((XX / W - x) / rx) ** 2 + ((YY / H - y) / ry) ** 2))[..., None]


def look(fr):
    """A little contrast, glow, and a wide streak from the brightest lights."""
    s = cv2.resize(fr, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    b = np.clip(s.max(2, keepdims=True) - .88, 0, 1) * s * 5
    glow = cv2.GaussianBlur(b, (0, 0), 18 * U) * .15
    streak = cv2.GaussianBlur(b, (0, 0), sigmaX=124 * U, sigmaY=.8) * np.array([1, .78, .5], np.float32) * .3
    fr = np.clip(fr + cv2.resize((glow + streak).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
    fr = fr * .84 + (fr * fr * (3 - 2 * fr)) * .16
    grey = fr.mean(2, keepdims=True)
    return (grey + (fr - grey) * 1.05) * VIGNETTE


def counter(fr, t):
    """The bundles being counted, up to 3.6 trillion."""
    if not 52.0 < t < 54.25: return fr
    k = out((t - 52.0) / 1.7, 2)
    n = 3.6 * 10 ** (12 * k) if k < 1 else 3.6e12
    text = f'{int(n):,}'
    a = min(1, (t - 52.0) / .15)
    fr = fr * (1 - .45 * a * pool(.5, .5, .4, .2))
    size = 1 + .14 * math.exp(-(t - 53.7) * 9) if t > 53.7 else 1
    fr = put(fr, art(text, lambda: big(text, 210)), .5, .47, size, 0, a)
    return put(fr, art('bundles', lambda: small('BUNDLES OF CASH', 62, track=16)), .5, .6, 1, 0, a * ease((t - 53.6) / .3))


def title(fr, t):
    """The logo lands, then the 2, then what it costs and where it runs, then where to get it."""
    dt = t - TITLE
    fr = fr * (1 - .5 * ease(dt / .6) * pool(.5, .45, .42, .4))
    mark = art('logo', logo)
    k = out(dt / .22, 4)
    size = 2.6 - 1.6 * k + dt * .006
    y = .4 - .04 * ease((t - 62.4) / .5)
    if dt < .2:
        for q in range(5): fr = put(fr, mark, .5, y, size * (1 + (4 - q) * .05 * (1 - k)), 0, .4)
    else: fr = put(fr, mark, .5, y, size)
    g = (dt - .8) / .9
    if 0 < g < 1:  # a shine runs over the letters
        h, w = mark.shape[:2]
        x = np.linspace(0, 1, w)[None, :] + np.linspace(0, .28, h)[:, None]
        shine = np.zeros_like(mark)
        shine[..., :3] = 1
        shine[..., 3] = np.exp(-((x - g * 1.5) / .045) ** 2) * mark[..., 3] * .6
        fr = put(fr, shine, .5, y, size)
    a = t - 62.6
    if a > 0: fr = put(fr, art('free', lambda: big('FREE FOR EVERYONE', 124)), .5, .76, 1.5 - .5 * out(a / .18, 4), 0, min(1, a / .06))
    a = t - 63.4
    if a > 0: fr = put(fr, art('where', lambda: small('Mac     Windows     Linux     Android     iPhone     Web browser', 50)), .5, .87, 1, 0, ease(a / .25))
    a = t - 69.6
    if a > 0:  # the last hit: where to get it
        fr = fr * (1 - .85 * ease(a / .2))
        fr = put(fr, art('now', lambda: big('PLAY IT NOW', 150)), .5, .45, 1.4 - .4 * out(a / .18, 4), 0, min(1, a / .06))
        fr = put(fr, art('url', lambda: small('nearbycoder.github.io/legal-tenderizer-2', 58)), .5, .62, 1, 0, ease((a - .2) / .3))
    return fr


def frame(fr, t, start, stop, clip, o):
    dt = t - start
    kick = sum(a * math.exp(-(t - k) * 7) for k, a in KICKS if 0 <= t - k < 1)
    zoom = 1 + o.get('z', 0) * (1 - out(dt / .35)) + kick * .012
    if zoom > 1.001:
        n = lambda k: math.sin(t * 71 * (1 + k * .31) + k * 2) * kick * 13 * U
        m = np.float32([[zoom, 0, W / 2 * (1 - zoom) + n(1)], [0, zoom, H / 2 * (1 - zoom) + n(2)]])
        fr = cv2.warpAffine(fr, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if clip: fr = look(fr)
    if t >= TITLE and clip: fr = title(fr, t)
    fr = counter(fr, t)
    for a, b, text, size, x, y, tilt in WORDS:
        if a <= t < b:
            k = out((t - a) / .16, 4)
            scale = 1.9 - .9 * k + (t - a) * .05
            fr = put(fr, art(text, lambda: big(text, size)), x, y, scale, tilt * (.4 + .6 * k), min(1, (t - a) / .05 + .34) * min(1, (b - t) / .06))
    if clip and t < 2: fr = fr * ease((t - .1) / 1.5)
    if 'fade' in o: fr = fr * ease(dt / o['fade'])
    flash = o.get('flash', 0) * math.exp(-dt * 8)
    if flash > .01: fr = fr + flash * np.array([1, .95, .88], np.float32)
    if clip == 'T03_5' and stop - t < .25: fr = fr * (1 - ease(1 - (stop - t) / .25) * .9)
    bar = int(curve(BARS, t) * H * (1 - 16 / 9 / 2.39) / 2)
    if bar > 0: fr[:bar] = fr[H - bar:] = 0
    return np.clip(fr, 0, 1)


def part(i): return f'{T}/cut/{"d" if DRAFT else "f"}{i:02d}.mp4'


def render(i):
    start, clip, skip, o = CUTS[i]
    stop = CUTS[i + 1][0]
    if SPAN and (stop < SPAN[0] or start > SPAN[1]): return
    cv2.setNumThreads(2)
    first, last = round(start * FPS), round(stop * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                           '-preset', 'veryfast', '-crf', '20' if DRAFT else '8', '-pix_fmt', 'yuv420p', part(i)], stdin=subprocess.PIPE)
    tape = cv2.VideoCapture(f'{SRC}/{clip}.mp4') if clip else None
    for _ in range(round(skip * FPS) if tape else 0): tape.grab()
    now = np.zeros((H, W, 3), np.float32)
    for f in range(first, last):
        if tape:
            ok, im = tape.read()
            if ok:
                if im.shape[0] != H: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
                now = im[..., ::-1].astype(np.float32) / 255
            elif f == last - 1: print(f'{clip} is too short for {start}')
        fr = frame(now.copy(), f / FPS, start, stop, clip, o)
        ff.stdin.write((fr[..., ::-1] * 255 + np.random.rand(H, W, 1) * .9).clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == '__main__':
    os.makedirs(f'{T}/cut', exist_ok=True)
    with Pool(6) as p: p.map(render, range(len(CUTS) - 1), chunksize=1)
    name = f'{T}/cut/{"draft" if DRAFT else "full"}'
    open(f'{name}.txt', 'w').write(''.join(f"file '{part(i)}'\n" for i in range(len(CUTS) - 1)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{name}.txt', '-c', 'copy', f'{name}.mp4'])
    print(f'{name}.mp4')
