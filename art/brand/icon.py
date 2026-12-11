"""The sequel's app icons: the first game's Gus painting (art/logo/icon.png) with the mint "2" from art/brand/parts.py.
  uv run --with pillow,numpy,scipy python art/brand/icon.py [PREVIEW_DIR]
Writes AppIcon.png (rounded tile), AppIconSquare.png (full bleed), AppIconAndroidFront/Back.png, and the site and WebGL
template favicons and Home Screen icons."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo import stroke, pad, fit, sparkle, ROOT

ART = f'{ROOT}/game/Assets/Art'
OUT = sys.argv[1] if len(sys.argv) > 1 else None
N = 1024
BACK = (71, 1, 34)


def art(cx, cy, h, rot=-8):
    """The painting with the 2 standing at (cx, cy), h tall, all as fractions of the tile."""
    base = Image.open(f'{ROOT}/art/logo/icon.png').convert('RGBA').resize((N, N), Image.LANCZOS)
    base = ImageEnhance.Color(base).enhance(1.06)
    two = fit(Image.open(f'{ROOT}/art/brand/two.png').convert('RGBA'), h=int(h * N))
    two = stroke(pad(two, 40), int(.03 * N), int(.012 * N)).rotate(rot, Image.BICUBIC, expand=True)
    x, y = int(cx * N - two.width / 2), int(cy * N - two.height / 2)
    sh = Image.new('RGBA', two.size, (20, 0, 10, 0))
    sh.putalpha(two.getchannel('A').point(lambda v: int(v * .6)).filter(ImageFilter.GaussianBlur(18)))
    base.alpha_composite(sh, (x + 10, y + 22))
    base.alpha_composite(two, (x, y))
    sparkle(base, int(x + two.width * .66), int(y + two.height * .22), int(.03 * N))
    return base


def rounded(img, tile=840, radius=188):
    a = img.convert('RGB').resize((tile, tile), Image.LANCZOS)
    m = Image.new('L', (tile * 4, tile * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, tile * 4 - 1, tile * 4 - 1), radius * 4, fill=255)
    m = m.resize((tile, tile), Image.LANCZOS)
    at = ((N - tile) // 2, (N - tile) // 2)
    shadow = Image.new('L', (N, N), 0); shadow.paste(m.point(lambda v: v * 90 // 255), (at[0], at[1] + 12))
    icon = Image.new('RGBA', (N, N), (20, 8, 32, 0)); icon.putalpha(shadow.filter(ImageFilter.GaussianBlur(14)))
    icon.paste(a, at, m)
    al = icon.getchannel('A'); al.paste(255, at, m); icon.putalpha(al)
    return icon


full = art(.74, .725, .45)              # the 2 in the bottom-right corner
safe = art(.70, .69, .40, rot=-6)       # pulled in, so Android's round mask never clips it

files = {
    'AppIcon.png': rounded(full),
    'AppIconSquare.png': full.convert('RGB'),
}
front = Image.new('RGBA', (432, 432), (0, 0, 0, 0)); front.paste(safe.resize((296, 296), Image.LANCZOS), (68, 68))
files['AppIconAndroidFront.png'] = front
files['AppIconAndroidBack.png'] = Image.new('RGBA', (432, 432), BACK + (255,))

for name, im in files.items():
    im.save(f'{OUT}/{name}' if OUT else f'{ART}/{name}', optimize=True)
if not OUT:
    fav = rounded(full).resize((64, 64), Image.LANCZOS)
    touch = full.convert('RGB').resize((180, 180), Image.LANCZOS)   # full bleed: iOS rounds the corners itself
    for d in (f'{ROOT}/site/img', f'{ROOT}/game/Assets/WebGLTemplates/LegalTenderizer/TemplateData'):
        fav.save(f'{d}/icon.png', optimize=True)
        touch.save(f'{d}/touch.png', optimize=True)
