"""The website's character and machine art at twice its display size, so it stays sharp on high-density screens.
  blender -b -P art/brand/evo.py -- RENDERS
  blender -b -P art/brand/bodies.py -- RENDERS 900 900 160 tater:smile mops:smile bolt:smile pip:smile nickel:wow
  blender -b -P art/brand/props.py -- RENDERS Claw Drone Conveyor
  blender -b -P art/brand/radio.py -- RENDERS
  CASH_SCALE=2 blender -b -P art/site/cash.py -- RENDERS .
  uv run --with pillow python art/brand/site_art.py RENDERS
Writes Gus's evolution row, the cast faces, the hero faces, the Claw and Crew cards, footer Nickel and the bundles
into site/img. site.py makes GUSZILLA, the Paws and Wheels cards, the share card and the pillar icons."""
import os, sys, random
from PIL import Image, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

RENDERS = sys.argv[1]
SITE = f'{ROOT}/site'
PORTRAITS = f'{ROOT}/game/Assets/Resources/Portraits'


def load(name): return Image.open(f'{RENDERS}/{name}.png').convert('RGBA')
def trim(im, pad=0):
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox())
    if pad:
        o = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad)); o.alpha_composite(im, (pad, pad)); im = o
    return im
def width(im, w): return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
def height(im, h): return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
def webp(im, path, q=86): im.save(f'{SITE}/{path}', quality=q, method=6); print(path, im.size)


def put(c, piece, x, y, blur=14, k=.45, dy=12):
    """Paste with a soft contact shadow, x/y being the piece's top-left."""
    s = Image.new('RGBA', piece.size, (12, 0, 10, 0))
    s.putalpha(piece.getchannel('A').point(lambda v: int(v * k)).filter(ImageFilter.GaussianBlur(blur)))
    c.alpha_composite(s, (int(x), int(y + dy))); c.alpha_composite(piece, (int(x), int(y)))


# ------------------------------------------------------------ Gus's five forms: one crop for all, so he visibly grows
evo = [load(f'evo{i}') for i in range(1, 6)]
boxes = [e.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox() for e in evo]
box = (min(b[0] for b in boxes) - 8, min(b[1] for b in boxes) - 8, max(b[2] for b in boxes) + 8, max(b[3] for b in boxes) + 8)
for i, e in enumerate(evo): webp(width(e.crop(box), 560), f'img/cast/evo{i + 1}.webp')

# ------------------------------------------------------------ the cast: two faces each, at 640 px
FACES = {'nickel': ('smile', 'wow'), 'gus': ('hungry', 'angry'), 'penny': ('smile', 'wow'), 'dime': ('sly', 'wow'),
         'audit': ('smile', 'angry'), 'tater': ('smile', 'wow'), 'mops': ('smile', 'wow'), 'velvet': ('smile', 'wow'),
         'quill': ('smile', 'wow'), 'bolt': ('smile', 'wow'), 'pip': ('smile', 'wow')}
for who, faces in FACES.items():
    for suffix, face in zip(('', '-2'), faces):
        im = Image.open(f'{PORTRAITS}/{who}_{face}.png').convert('RGBA')
        if who == 'pip':      # the twins stand far apart in their portrait: move them together so both faces fill the circle
            c = Image.new('RGBA', im.size)
            c.alpha_composite(im.crop((0, 0, 362, 720)), (70, 40)); c.alpha_composite(im.crop((362, 0, 720, 720)), (290, 40))
            im = c.crop((30, 0, 690, 660)).resize((720, 720), Image.LANCZOS)
        if who == 'audit':    # AUDIT's gear ring is wider than anyone's head: give it room inside the circle
            c = Image.new('RGBA', im.size); s = height(im, int(im.height * .84)); c.alpha_composite(s, ((im.width - s.width) // 2, int(im.height * .12))); im = c
        webp(im.resize((640, 640), Image.LANCZOS), f'img/cast/{who}{suffix}.webp', 84)

# Sheriff Hoyt is only ever a voice, so his card shows his radio (art/brand/radio.py)
r = load('radio'); c = Image.new('RGBA', r.size); s_ = height(r, int(r.height * .92)); c.alpha_composite(s_, ((r.width - s_.width) // 2 + 20, int(r.height * .10)))
webp(c.resize((640, 640), Image.LANCZOS), 'img/cast/hoyt.webp', 84)

# ------------------------------------------------------------ hero faces
for who, face in (('nickel', 'sly'), ('penny', 'smile')):
    webp(Image.open(f'{PORTRAITS}/{who}_{face}.png').convert('RGBA'), f'img/hero-{who}.webp', 86)

# ------------------------------------------------------------ bundles: hero rain and the props below
cash = [trim(load(f'cash{i}')) for i in range(7)]
for i in range(3): webp(width(cash[i], 560), f'img/cash{i}.webp', 88)
rnd = random.Random(7)


def heap(c, cx, base, wide, n, size, seed):
    """A loose pile of bundles, back rows first."""
    r = random.Random(seed)
    spots = sorted(((r.uniform(-1, 1) * wide * (1 - abs(t) * .35), t) for t in [r.uniform(0, 1) for _ in range(n)]), key=lambda p: -p[1])
    for x, t in spots:
        b = width(cash[r.randrange(7)], int(size * r.uniform(.85, 1.15))).rotate(r.uniform(-18, 18), Image.BICUBIC, expand=True)
        put(c, b, cx + x - b.width / 2, base - b.height - t * size * .55, blur=8, k=.5, dy=6)


# ------------------------------------------------------------ the Claw card: the claw coming down on a heap of cash
claw = trim(load('Claw'))
c = Image.new('RGBA', (1000, 1000))
heap(c, 500, 990, 380, 18, 220, 3)
cl = height(claw, 860); put(c, cl, 500 - cl.width / 2 - 20, 0, blur=26, k=.35, dy=40)
heap(c, 500, 1000, 400, 7, 240, 11)      # a front row, in front of the claw's shadow
webp(trim(c, 6), 'img/claw.webp')

# ------------------------------------------------------------ the Crew card: the critters, a belt and a Magpie
c = Image.new('RGBA', (1500, 900))
belt = width(trim(load('Conveyor')), 860); put(c, belt, 420, 260, blur=22, k=.4, dy=24)
drone = width(trim(load('Drone')), 470); put(c, drone, 760, 0, blur=30, k=.28, dy=140)
b = width(cash[0], 170).rotate(8, Image.BICUBIC, expand=True); put(c, b, 905, 205, blur=10, k=.4, dy=60)   # in the Magpie's talons
tater = height(trim(load('body_tater_smile')), 600); put(c, tater, 20, 280, blur=18, k=.5)
bolt = height(trim(load('body_bolt_smile')), 520); put(c, bolt, 330, 360, blur=18, k=.5)
pip = height(trim(load('body_pip_smile')), 330); put(c, pip, 640, 560, blur=14, k=.5)
mops = height(trim(load('body_mops_smile')), 640); put(c, mops, 1060, 240, blur=18, k=.5)
webp(trim(c, 6), 'img/crew.webp')

# ------------------------------------------------------------ footer Nickel, all of him
webp(height(trim(load('body_nickel_wow'), 4), 760), 'img/nickel-body.webp')
print('site art done')
