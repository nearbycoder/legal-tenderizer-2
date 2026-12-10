"""Builds the website's images from the portraits, the logo, prop renders and editor shots of the wings.
  blender -b -P art/brand/props.py -- RENDERS
  uv run --with pillow,numpy,scipy python art/brand/site.py RENDERS SHOTS
SHOTS holds the editor renders w1_pit.png ... w5_pit.png and p1_a.png. Writes into site/img and site/media."""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo import ROOT

RENDERS, SHOTS = sys.argv[1], sys.argv[2]
SITE = f'{ROOT}/site'
PORTRAITS = f'{ROOT}/game/Assets/Resources/Portraits'
os.makedirs(f'{SITE}/img/cast', exist_ok=True)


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

# ---------------------------------------------------------------- the four pillars
c = Image.new('RGBA', (900, 640), (0, 0, 0, 0))
shadow(c, height(render('Bucket'), 300), 40, 250)
sh = render('Shovel').rotate(40, Image.BICUBIC, expand=True); shadow(c, width(trim(sh), 470), 130, 40)
shadow(c, width(render('Cannon'), 600), 230, 250)
webp(trim(c, 6), 'img/paws.webp')

c = Image.new('RGBA', (980, 700), (0, 0, 0, 0))
shadow(c, width(render('Harvester'), 560), 400, 20)
shadow(c, width(render('Dozer'), 600), 20, 220)
webp(trim(c, 6), 'img/wheels.webp')

webp(height(render('Claw'), 640), 'img/claw.webp')

c = Image.new('RGBA', (900, 700), (0, 0, 0, 0))
shadow(c, width(render('Conveyor'), 760), 60, 300)
shadow(c, width(render('Drone'), 420), 420, 10, blur=26, k=.35, dy=60)
webp(trim(c, 6), 'img/crew.webp')

# ---------------------------------------------------------------- the cast, two faces each
FACES = {'nickel': ('smile', 'wow'), 'gus': ('happy', 'hungry'), 'penny': ('smile', 'wow'), 'dime': ('sly', 'wow'),
         'audit': ('smile', 'angry'), 'tater': ('smile', 'wow'), 'mops': ('smile', 'wow'), 'velvet': ('smile', 'wow'),
         'quill': ('smile', 'wow'), 'bolt': ('smile', 'wow'), 'pip': ('smile', 'wow')}
for who, (a, b) in FACES.items():
    for suffix, face in (('', a), ('-2', b)):
        im = Image.open(f'{PORTRAITS}/{who}_{face}.png').convert('RGBA').resize((400, 400), Image.LANCZOS)
        webp(im, f'img/cast/{who}{suffix}.webp', 80)
for i, who in enumerate(['gus', 'gus2', 'gus3', 'gus4', 'gus5']):
    im = Image.open(f'{PORTRAITS}/{who}_happy.png').convert('RGBA').resize((360, 360), Image.LANCZOS)
    webp(im, f'img/cast/evo{i + 1}.webp', 80)

# ---------------------------------------------------------------- wing stills (placeholders for the wing loops)
for w in range(1, 6):
    im = Image.open(f'{SHOTS}/w{w}_pit.png').convert('RGB')
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.05)
    im.save(f'{SITE}/media/w{w}.jpg', quality=80, optimize=True, progressive=True)
im = Image.open(f'{SHOTS}/p1_a.png').convert('RGB').resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
im.save(f'{SITE}/media/play.jpg', quality=80, optimize=True, progressive=True)


# ---------------------------------------------------------------- key art: the trailer poster and the social card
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




def montage(W, H):
    """The trailer's placeholder poster: the five wings in slanted slices, the logo and a play button."""
    c = Image.new('RGBA', (W, H), (20, 6, 20, 255))
    n, slant = 5, W * .09
    for i in range(n):
        shot = Image.open(f'{SHOTS}/w{i + 1}_pit.png').convert('RGB')
        k = H / shot.height * 1.08; shot = shot.resize((round(shot.width * k), round(shot.height * k)), Image.LANCZOS)
        x0 = i * W / n
        strip = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        strip.paste(shot, (int(x0 + W / n / 2 - shot.width / 2), (H - shot.height) // 2))
        m = Image.new('L', (W, H), 0)
        l, r = (-W if i == 0 else 0), (W if i == n - 1 else 0)
        ImageDraw.Draw(m).polygon([(x0 + slant + l, 0), (x0 + W / n + slant + r, 0), (x0 + W / n - slant + r, H), (x0 - slant + l, H)], fill=255)
        strip.putalpha(m); c.alpha_composite(strip)
    d = ImageDraw.Draw(c)
    for i in range(1, n):   # brass seams between the wings
        x0 = i * W / n
        d.line([(x0 + slant, 0), (x0 - slant, H)], fill=(232, 168, 58, 255), width=max(4, W // 220))
    shade = Image.new('L', (W, H), 0); ImageDraw.Draw(shade).ellipse((W * .12, H * .02, W * .88, H * .98), fill=255)
    shade = shade.filter(ImageFilter.GaussianBlur(W / 12))
    dk = Image.new('RGBA', (W, H), (24, 6, 24, 0)); dk.putalpha(shade.point(lambda v: int(v * .72)))
    c.alpha_composite(Image.new('RGBA', (W, H), (24, 6, 24, 70))); c.alpha_composite(dk)
    lg = width(Image.open(f'{ROOT}/game/Assets/Resources/UI/logo.png').convert('RGBA'), int(W * .56))
    shadow(c, lg, (W - lg.width) // 2, int(H * .1), blur=20, k=.6, dy=12)
    r = int(H * .085); cx, cy = W // 2, int(H * .78)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse((cx - r - 10, cy - r - 4, cx + r + 10, cy + r + 16), fill=(15, 116, 67, 255))
    gd.ellipse((cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10), fill=(79, 227, 154, 255))
    gd.polygon([(cx - r * .32, cy - r * .5), (cx - r * .32, cy + r * .5), (cx + r * .52, cy)], fill=(6, 48, 28, 255))
    shadow(c, g, 0, 0, blur=16, k=.5, dy=10)
    return c.convert('RGB')


montage(1280, 720).save(f'{SITE}/media/trailer.jpg', quality=82, optimize=True, progressive=True)
keyart(1200, 630, 620, .54, ('nickel_wow', 'penny_smile'), seed=5).save(f'{SITE}/img/card.jpg', quality=84, optimize=True, progressive=True)
print('done')

# ---------------------------------------------------------------- hero faces and pillar icons
for who, face in (('nickel', 'sly'), ('penny', 'smile')):
    Image.open(f'{PORTRAITS}/{who}_{face}.png').convert('RGBA').resize((600, 600), Image.LANCZOS).save(f'{SITE}/img/hero-{who}.webp', quality=82, method=6)
os.makedirs(f'{SITE}/img/ico', exist_ok=True)
for n in ('paw-print', 'tractor', 'hand-grabbing', 'users-three', 'radio'):   # Phosphor icons (MIT), white on transparent
    Image.open(f'{ROOT}/game/Assets/Resources/Icons/{n}.png').convert('RGBA').resize((96, 96), Image.LANCZOS).save(f'{SITE}/img/ico/{n}.webp', quality=90, method=6)
print('faces and icons')
