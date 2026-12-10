"""Composites the Legal Tenderizer 2 logo from the first game's wordmark (art/logo/logo.png) and the pieces that
art/brand/parts.py renders (the mint "2" and the MINT CONDITION ribbon).
  uv run --with pillow,numpy,scipy python art/brand/logo.py [PARTS_DIR [OUT.png]]   (PARTS_DIR defaults to art/brand)
With no OUT it writes the game's title logo, the site logo and the WebGL template logo."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PARTS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'art', 'brand')   # two.png and ribbon.png
W, H = 2560, 1266                     # worked at twice the shipped 1280 x 633
MAROON = (80, 10, 36)


def stroke(piece, r, drop, color=MAROON):
    """A round maroon outline of radius r around a piece, pulled down by `drop` for depth, like the first logo's."""
    a = np.asarray(piece.getchannel('A')).astype(np.float32) / 255
    d = distance_transform_edt(a < .5)
    ring = np.clip(r + .5 - d, 0, 1)
    out = Image.new('RGBA', piece.size, (0, 0, 0, 0))
    m = Image.fromarray((ring * 255).astype(np.uint8))
    for k in range(drop + 1):                       # extrude the outline straight down
        shade = tuple(int(c * (.62 + .38 * (k / max(1, drop)) ** 0)) for c in color)
        layer = Image.new('RGBA', piece.size, shade + (0,)); layer.putalpha(m)
        out.alpha_composite(layer, (0, drop - k))
    top = Image.new('RGBA', piece.size, color + (0,)); top.putalpha(m)
    out.alpha_composite(top)
    out.alpha_composite(piece)
    return out


def pad(im, p):
    o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o


def fit(im, w=None, h=None):
    bb = im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox(); im = im.crop(bb)
    k = (w / im.width) if w else (h / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


def sparkle(c, x, y, s, a=255):
    """A four-point glint."""
    g = Image.new('RGBA', (s * 4, s * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(g); m = s * 2
    for (dx, dy) in ((1, 0), (0, 1)):
        pts = [(m - dx * s * 2, m - dy * s * 2), (m + dy * s * .16, m + dx * s * .16), (m + dx * s * 2, m + dy * s * 2),
               (m - dy * s * .16, m - dx * s * .16)]
        d.polygon(pts, fill=(255, 255, 240, a))
    glow = g.filter(ImageFilter.GaussianBlur(s * .35)); c.alpha_composite(glow, (x - m, y - m)); c.alpha_composite(g, (x - m, y - m))
    d2 = Image.new('RGBA', g.size, (0, 0, 0, 0)); ImageDraw.Draw(d2).ellipse((m - s * .3, m - s * .3, m + s * .3, m + s * .3), fill=(255, 255, 255, a))
    c.alpha_composite(d2.filter(ImageFilter.GaussianBlur(s * .12)), (x - m, y - m))


def bills(word):
    """The bills hanging out of the D, with their maroon edge, so they can be laid back over the ribbon."""
    a = np.asarray(word).astype(int)
    g = (a[..., 1] > a[..., 0] + 25) & (a[..., 1] > a[..., 2]) & (a[..., 3] > 200)
    ys, xs = np.where(g)
    g[:int(ys.min() + (ys.max() - ys.min()) * .45)] = False       # only the part that hangs below the letters
    d = distance_transform_edt(~g)
    m = Image.fromarray((np.clip(9 - d, 0, 1) * 255).astype(np.uint8))
    out = word.copy(); out.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(word.getchannel('A')))))
    return out


def shadow(c, piece, x, y, dy, blur, k=.5):
    s = Image.new('RGBA', piece.size, (30, 0, 12, 0))
    s.putalpha(piece.getchannel('A').point(lambda v: int(v * k)).filter(ImageFilter.GaussianBlur(blur)))
    c.alpha_composite(s, (x, y + dy))


def build():
    c = Image.new('RGBA', (W + 200, H + 200), (0, 0, 0, 0))
    word = fit(Image.open(f'{ROOT}/art/logo/logo.png').convert('RGBA'), w=1800)
    two = fit(Image.open(f'{PARTS}/two.png').convert('RGBA'), h=1000)
    two = stroke(pad(two, 40), 26, 12).rotate(-6, Image.BICUBIC, expand=True)
    rib = fit(Image.open(f'{PARTS}/ribbon.png').convert('RGBA'), w=1880)
    rib = stroke(pad(rib, 40), 22, 10)
    wx, wy = 100, 140
    tx, ty = wx + 1730, 94
    rx, ry = (wx + tx + two.width) // 2 - rib.width // 2 - 40, wy + 790
    shadow(c, two, tx, ty, 26, 22)
    c.alpha_composite(two, (tx, ty))
    shadow(c, word, wx, wy, 14, 16, .35)
    c.alpha_composite(word, (wx, wy))
    shadow(c, rib, rx, ry, 18, 18)
    c.alpha_composite(rib, (rx, ry))
    c.alpha_composite(bills(word), (wx, wy))
    for x, y, s in ((tx + 500, ty + 200, 34), (tx + 640, ty + 630, 22), (tx + 150, ty + 560, 16)):
        sparkle(c, x, y, s)
    bb = c.getchannel('A').point(lambda v: 255 if v > 3 else 0).getbbox()
    c = c.crop(bb)
    k = min((W - 40) / c.width, (H - 40) / c.height)
    c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.alpha_composite(c, ((W - c.width) // 2, (H - c.height) // 2))
    return o, (bb, k)


if __name__ == '__main__':
    c, bb = build()
    print('bbox', bb)
    def at(w, h): return c.resize((w, h), Image.LANCZOS)
    if len(sys.argv) > 2:
        at(1280, 633).save(sys.argv[2])
    else:
        at(1280, 633).save(f'{ROOT}/game/Assets/Resources/UI/logo.png', optimize=True)
        at(1300, 643).save(f'{ROOT}/site/img/logo.webp', quality=86, method=6)
        at(1000, 495).save(f'{ROOT}/game/Assets/WebGLTemplates/LegalTenderizer/TemplateData/logo.webp', quality=86, method=6)
