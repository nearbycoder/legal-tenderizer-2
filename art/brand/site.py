"""Builds the website's GUSZILLA (gus.webp), the Paws and Wheels cards, the share card (card.jpg) and the four pillar
icons, from prop renders, the portraits, the logo and an editor shot of the Reserve. site_art.py makes the rest.
  blender -b -P art/brand/props.py -- RENDERS Gus5Front Bucket Shovel Cannon Harvester Dozer
  uv run --with pillow,numpy,scipy python art/brand/site.py RENDERS SHOTS
SHOTS holds the editor render w5_pit.png, behind the share card. Writes into site/img."""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo import ROOT

RENDERS, SHOTS = sys.argv[1], sys.argv[2]
SITE = f'{ROOT}/site'
PORTRAITS = f'{ROOT}/game/Assets/Resources/Portraits'


def trim(im, pad=0):
    bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(bb)
    if pad:
        o = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); o.alpha_composite(im, (pad, pad)); im = o
    return im


def width(im, w):
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def height(im, h):
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def render(name):
    return trim(Image.open(f'{RENDERS}/{name}.png').convert('RGBA'))


def webp(im, path, q=82):
    im.save(f'{SITE}/{path}', quality=q, method=6)


def shadow(c, piece, x, y, blur=14, k=.45, dy=12):
    s = Image.new('RGBA', piece.size, (10, 0, 8, 0))
    s.putalpha(piece.getchannel('A').point(lambda v: int(v * k)).filter(ImageFilter.GaussianBlur(blur)))
    c.alpha_composite(s, (x, y + dy))
    c.alpha_composite(piece, (x, y))


# ---------------------------------------------------------------- GUSZILLA for the hero
gus = render('Gus5Front')
webp(width(gus, 820), 'img/gus.webp', 86)

# ---------------------------------------------------------------- the Paws and Wheels cards (site_art.py makes Claw and Crew)
c = Image.new('RGBA', (900, 640), (0, 0, 0, 0))
shadow(c, height(render('Bucket'), 300), 40, 250)
sh = render('Shovel').rotate(40, Image.BICUBIC, expand=True); shadow(c, width(trim(sh), 470), 130, 40)
shadow(c, width(render('Cannon'), 600), 230, 250)
webp(trim(c, 6), 'img/paws.webp')

c = Image.new('RGBA', (980, 700), (0, 0, 0, 0))
shadow(c, width(render('Harvester'), 560), 400, 20)
shadow(c, width(render('Dozer'), 600), 20, 220)
webp(trim(c, 6), 'img/wheels.webp')


# ---------------------------------------------------------------- key art: the social card
def keyart(W, H, logo_w, gus_h, face, seed=3):
    bg = Image.open(f'{SHOTS}/w5_pit.png').convert('RGB')
    k = max(W / bg.width, H / bg.height) * 1.15
    bg = bg.resize((round(bg.width * k), round(bg.height * k)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(W / 260))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2 - int(H * .05), (bg.width - W) // 2 + W, (bg.height - H) // 2 + H - int(H * .05)))
    c = Image.new('RGBA', (W, H)); c.paste(bg)
    # deco sunburst and a deep plum vignette
    rays = Image.new('L', (W, H), 0); d = ImageDraw.Draw(rays); cx, cy = W / 2, H * .62
    for i in range(36):
        a0, a1 = (i - .22) * math.tau / 36, (i + .22) * math.tau / 36
        d.polygon([(cx, cy), (cx + math.cos(a0) * W * 2, cy + math.sin(a0) * W * 2), (cx + math.cos(a1) * W * 2, cy + math.sin(a1) * W * 2)], fill=60)
    gold = Image.new('RGBA', (W, H), (255, 205, 110, 0)); gold.putalpha(rays.filter(ImageFilter.GaussianBlur(3)))
    c.alpha_composite(gold)
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-W * .15, -H * .35, W * 1.15, H * 1.25), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(W / 10))
    dark = Image.new('RGBA', (W, H), (26, 6, 24, 255)); dark.putalpha(v.point(lambda x: int((255 - x) * .92)))
    c.alpha_composite(dark)
    tint = Image.new('RGBA', (W, H), (40, 8, 34, 90)); c.alpha_composite(tint)
    glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse((W * .3, H * .38, W * .7, H * 1.02), fill=200)
    g = Image.new('RGBA', (W, H), (255, 214, 140, 0)); g.putalpha(glow.filter(ImageFilter.GaussianBlur(W / 14)).point(lambda x: int(x * .55)))
    c.alpha_composite(g)
    # the crew: Nickel and Penny peeking in, GUSZILLA in the middle
    for who, x, flip in ((face[0], -.03, False), (face[1], .70, False)):
        p = Image.open(f'{PORTRAITS}/{who}.png').convert('RGBA')
        p = p.resize((int(H * .7), int(H * .7)), Image.LANCZOS)
        if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT)
        shadow(c, p, int(W * x + (0 if x < .5 else W * .33 - p.width)), H - p.height + int(H * .04), blur=20, k=.5)
    gz = height(gus, int(H * gus_h))
    shadow(c, gz, (W - gz.width) // 2, H - gz.height - int(H * .02), blur=24, k=.6, dy=18)
    # bundles spilling across the front
    rnd = random.Random(seed)
    for i in range(16):
        b = Image.open(f'{SITE}/img/cash{rnd.choice([0, 1, 2])}.webp').convert('RGBA')
        b = width(b, int(W * rnd.uniform(.08, .12))).rotate(rnd.uniform(-14, 14), Image.BICUBIC, expand=True)
        x = rnd.choice([rnd.uniform(-.04, .3), rnd.uniform(.66, .98)]) * W
        shadow(c, b, int(x - b.width / 2), int(H - b.height * rnd.uniform(.45, .8)), blur=8, k=.5, dy=6)
    lg = width(Image.open(f'{ROOT}/game/Assets/Resources/UI/logo.png').convert('RGBA'), logo_w)
    shadow(c, lg, (W - lg.width) // 2, int(H * .035), blur=18, k=.55, dy=10)
    return c.convert('RGB')


keyart(1200, 630, 620, .54, ('nickel_wow', 'penny_smile'), seed=5).save(f'{SITE}/img/card.jpg', quality=84, optimize=True, progressive=True)

# ---------------------------------------------------------------- pillar icons
os.makedirs(f'{SITE}/img/ico', exist_ok=True)
for n in ('paw-print', 'tractor', 'hand-grabbing', 'users-three'):   # Phosphor icons (MIT), white on transparent
    Image.open(f'{ROOT}/game/Assets/Resources/Icons/{n}.png').convert('RGBA').resize((96, 96), Image.LANCZOS).save(f'{SITE}/img/ico/{n}.webp', quality=90, method=6)
print('done')
