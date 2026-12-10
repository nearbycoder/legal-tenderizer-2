"""The five vault wings of Legal Tenderizer 2: shared layout, kit helpers and the exporter.
Each wing lives in wing<n>.py and registers its pieces with @piece. Run one wing (optionally only some pieces):
  WING=1 [ONLY=WallBay,Riser0] blender -b --factory-startup -P art/blender/wings.py
  WING=all blender -b --factory-startup -P art/blender/wings.py
Exports game/Assets/Art/Models/Env/W<n>/<Piece>.fbx plus layout.json and dressing.json next to them.

Layout (mirrored by VaultLayout.cs / Wing.cs; SceneBuilder places the pieces):
  hall 64 m square (x, z in -32..32), ceiling 13 m, lobby z -48..-32, x -16..16, lobby ceiling 6.5 m.
  Level i floor is at y = -Drop*(i+1), the square |x|,|z| <= LevelHalf[i].
  Riser{l}: 2 m wide module, Drop tall, origin bottom centre on the level edge, front faces the pit. n = LevelHalf[l] per side,
            centres c = -h+1+2i (i < h), yaw 180 at z=+h, 0 at z=-h, -90 at x=+h, 90 at x=-h (exactly as SceneBuilder.Env.cs).
  Floor{l}: square tile, FLOOR metres (2 in W1/W3 where every LevelHalf is even, 1 in W2/W4/W5), top at its origin. Centres
            -h+t/2+t*i; skip a tile when max(|x|,|z|) < LevelHalf[l+1] (it lies wholly inside the next level down).
  Stair{l}: descends Drop over 7 m, 2.5 m wide; origin at the top corner against the riser. Placed per SceneBuilder (side l%4).
  WallBay 8x13 m, Header 4 m (y 6.5..13), Ceiling 4x4 m at y 12.7 alternating 90 degrees, LobbyWall 4x6.5 m, FloorLobby 2 m,
  LobbyCeil 4x4 m, Rail 2 m: same sizes, origins and placement as the original vault (vault.py)."""
import sys, os, json, importlib; sys.path.insert(0, os.path.dirname(__file__))
from deco import *
import pal_wings
from sets import text, width, notch

LAYOUT = {
    1: dict(key='W1', name='Evidence Lockup', half=[32, 24, 16], drop=4.0, floor=2),
    2: dict(key='W2', name='Armored Depot', half=[32, 25, 18, 11], drop=4.0, floor=1),
    3: dict(key='W3', name='The Lucky Lagoon', half=[32, 26, 20, 14, 8], drop=4.0, floor=2),
    4: dict(key='W4', name='The Press Hall', half=[32, 27, 22, 17, 12], drop=4.5, floor=1),
    5: dict(key='W5', name='The Reserve', half=[32, 27, 22, 17, 12, 7], drop=4.0, floor=1),
}
H, CEIL, LZ, LFZ, LX, LC = 32., 13., -48., -32., 16., 6.5
ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
R = random.uniform

# ---------------------------------------------------------------- registry and export
PIECES = []
def piece(name, dist=.6, rays=24, tile=(), **kw):
    """Register a builder returning a list of parts. Baked with neighbours from `tile` so seams shade like the whole."""
    def reg(fn): PIECES.append((name, fn, dist, rays, tile, kw)); return fn
    return reg
DRESS = []
def dressing(fn): DRESS.append(fn); return fn

RT = ((2, 0, 0), (-2, 0, 0))
def FT(t): return ((t, 0, 0), (-t, 0, 0), (0, t, 0), (0, -t, 0))
WT, HT = ((8, 0, 0), (-8, 0, 0)), ((4, 0, 0), (-4, 0, 0))
CT = ((4, 0, 0, 90), (-4, 0, 0, 90), (0, 4, 0, 90), (0, -4, 0, 90))
LCT = ((4, 0, 0), (-4, 0, 0), (0, 4, 0), (0, -4, 0))

def sub(n): return f'Env/W{n}'
def flatten(P):
    out = []
    for o in P:
        if isinstance(o, (list, tuple)): out += flatten(o)
        elif o is not None and len(o.data.polygons): out.append(o)
    return out
def run(n):
    L = LAYOUT[n]; mod = importlib.import_module(f'wing{n}'); PIECES.clear(); DRESS.clear(); mod.register(L)
    for name, fn, dist, rays, tile, kw in PIECES:
        if ONLY and name not in ONLY: continue
        reset(); random.seed(hash(name) % 9973); P = flatten(fn()); o = join(P, name)
        bake([o], dist, rays, tile=tile, **kw); export(name, [o], sub(n)); print('PIECE', n, name, tris(o))
    if (not ONLY or 'Dressing' in ONLY) and DRESS:
        reset(); random.seed(11); props, lights = {}, []
        for fn in DRESS:
            p, l = fn(); props.update(p); lights += l
        objs = []; spots = []
        for name, d in props.items():
            P = flatten(d['parts']); o = join(P, name); bake([o], d.get('dist', .35), d.get('rays', 20), ground=d.get('ground', 0)); objs.append(o); print('DRESS', n, name, tris(o))
            for s in d['at']: spots.append({'name': name, 'pos': [round(v, 3) for v in s[0]], 'yaw': s[1], **({'box': d['box']} if 'box' in d else {}), **({'boxCenter': d['boxc']} if 'boxc' in d else {}), 'shadows': d.get('shadows', True), **({'note': d['note']} if 'note' in d else {})})
            for k, (rp, off, rate) in enumerate(d.get('rollers', [])):   # separate spinning parts, origin on their axis (local X)
                rn = f'Roller_{name}{k}'; ro = join(flatten(rp), rn); bake([ro], .3, 16); objs.append(ro); print('DRESS', n, rn, tris(ro))
                for s in d['at']:
                    y = math.radians(s[1]); u = (-off[0], off[2], -off[1]); w = (u[0]*math.cos(y)+u[2]*math.sin(y), u[1], -u[0]*math.sin(y)+u[2]*math.cos(y))
                    spots.append({'name': rn, 'pos': [round(s[0][i]+w[i], 3) for i in range(3)], 'yaw': s[1], 'parent': name, 'spin': {'axis': 'x', 'rpm': rate}, 'shadows': True})
        export('Dressing', objs, sub(n))
        with open(os.path.join(MODELS, sub(n), 'dressing.json'), 'w') as f: json.dump({'model': sub(n)+'/Dressing', 'props': spots, 'lights': lights}, f, indent=1)
    write_layout(n, L, mod)

def write_layout(n, L, mod):
    lv = len(L['half']); d = {'wing': n, 'key': L['key'], 'name': L['name'], 'levels': lv, 'half': L['half'], 'drop': L['drop'], 'riserWidth': 2, 'floorTile': L['floor'],
        'pieces': ['WallBay', 'Header', 'Ceiling', 'LobbyWall', 'LobbyCeil', 'FloorLobby', 'Rail'] + [f'{k}{l}' for k in ('Riser', 'Floor', 'Stair') for l in range(lv)] + ['Dressing'],
        'rules': {'riser': 'n=LevelHalf[l] modules per side, centre c=-h+1+2i, y=LevelY(l); yaw 180 at z=+h, 0 at z=-h, -90 at x=+h, 90 at x=-h',
                  'floor': 'tile t=floorTile; centres -h+t/2+t*i for i < 2h/t on both axes, y=LevelY(l); skip when max(|x|,|z|) < LevelHalf[l+1]',
                  'stair': 'Stair{l} at k=l%4, s0 = 15 if l==0 else h-1: k0 (-s0, y+Drop, -h) yaw 0; k1 (h, y+Drop, -(h-1)) yaw -90; k2 (h-1, y+Drop, h) yaw 180; k3 (-h, y+Drop, h-1) yaw 90',
                  'walls': 'as LT1: WallBay every 8 m (c=-28+8i) on +z (yaw 180), +x (-90), -x (90) and -z where |c|>16 (yaw 0); Header at x=-14+4i, z=-32',
                  'ceiling': 'Ceiling at (-30+4x, 12.7, -30+4z), yaw ((x+z)%2)*90' + (getattr(mod, 'CEIL_NOTE', '')),
                  'lobby': 'LobbyWall back x=-14+4i z=-48 yaw 0; sides z=-46+4i at x=-16 yaw 90 / x=16 yaw -90; FloorLobby (-15+2x, 0, -47+2z) 16x8; LobbyCeil (-14+4x, 6.5, -46+4z) 8x4; Rail x=9..15 and -7..-5 step 2 at z=-32.25'},
        'lamps': getattr(mod, 'LAMPS', {}), **({'ceilingSkip': mod.CEIL_SKIP} if hasattr(mod, 'CEIL_SKIP') else {})}
    with open(os.path.join(MODELS, sub(n), 'layout.json'), 'w') as f: json.dump(d, f, indent=1)

# ---------------------------------------------------------------- small helpers
def turn(P, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    for o in P:
        if o: xform(o, loc, rot, scale)
    return P
def both(f): return [p for s in (-1, 1) for p in f(s)]
def flat(o, z=0): return xform(o, (0, 0, z), (-90, 0, 0))               # stand a -Y piece on its back, face up
def down(o, z=0): return xform(o, (0, 0, z), (90, 0, 0))                # lay a -Y piece face down (for ceilings)
def tile(x, y, w, h, m, up=0, c=.012, d=.03): return flat(plate(rect(w, h, x, y), d, m, c=c, side=False), up-d)
def inlay(o, m, up=.004, c=.004, d=.02): return flat(plate(o, d, m, c=c, side=False), up-d)
def clip_poly(P, x0, x1, z0, z1):
    """Sutherland-Hodgman against an axis-aligned rectangle (XZ)."""
    for ax, v, keep in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
        Q = []
        for i in range(len(P)):
            a, b = P[i-1], P[i]; ia, ib = (a[ax]-v)*keep >= 0, (b[ax]-v)*keep >= 0
            if ib:
                if not ia: t = (v-a[ax])/(b[ax]-a[ax]); Q.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
                Q.append(b)
            elif ia: t = (v-a[ax])/(b[ax]-a[ax]); Q.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
        P = Q
        if not P: return []
    return P
def stripes(w, h, d, m_bg, m_st, loc=(0, 0, 0), k=.22, slope=1.0, c=.012, rot=(0, 0, 0), bg=True):
    """Hazard stripes: a w x h panel standing d proud, diagonal bands of m_st slightly prouder."""
    P = [panel(w, h, d, m_bg, c=c)] if bg else []; x = -w/2-h*slope-k
    while x < w/2:
        q = clip_poly([(x, -h/2), (x+k, -h/2), (x+k+h*slope, h/2), (x+h*slope, h/2)], -w/2+.004, w/2-.004, -h/2+.004, h/2-.004); x += 2*k
        if len(q) >= 3: P.append(plate(q, d+.004, m_st, c=min(c, .006), side=False))
    return turn(P, loc, rot)
def ibeam(h, d, b, m, loc=(0, 0, 0), rot=(0, 0, 0), tf=.03, tw=.022, c=.006, back=True):
    """Steel I-section up Z, flanges parallel to the wall (front flange at y=-d)."""
    P = [cb((b, tf, h), m, (0, -d+tf/2, h/2), c=c, hide='-z +z'), cb((tw, d-tf*(2 if back else 1), h), m, (0, -d/2+(0 if back else tf/2), h/2), c=0, hide='-z +z +y' if not back else '-z +z')]
    if back: P.append(cb((b, tf, h), m, (0, -tf/2, h/2), c=c, hide='-z +z +y'))
    return turn(P, loc, rot)
def lattice(w, h, pitch, wire, m, y=0, cx=0, z0=0, ang=55, sides=2, depth=.006):
    """Chain-link style diamond mesh: two families of straight flat wires crossing a w x h rectangle. Very few triangles."""
    V, F = [], []
    for fam in (1, -1):
        a = math.radians(ang); d = Vector((math.cos(a)*fam, math.sin(a))); nrm = Vector((-d.y, d.x)); C = [Vector((cx+sx*w/2, z0+h*sz)) for sx in (-1, 1) for sz in (0, 1)]; lo, hi = min(c.dot(nrm) for c in C), max(c.dot(nrm) for c in C)
        o = lo+pitch*.5; yy = y-fam*depth/2
        while o < hi:
            p0 = nrm*o; t0, t1 = -1e9, 1e9
            for ax, mn, mx in ((0, cx-w/2, cx+w/2), (1, z0, z0+h)):
                if abs(d[ax]) < 1e-9: continue
                ta, tb = (mn-p0[ax])/d[ax], (mx-p0[ax])/d[ax]; t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
            if t1 > t0:
                A, B = p0+d*t0, p0+d*t1; e = nrm*wire/2; b = len(V); V += [(A.x-e.x, yy, A.y-e.y), (B.x-e.x, yy, B.y-e.y), (B.x+e.x, yy, B.y+e.y), (A.x+e.x, yy, A.y+e.y)]
                F.append((b, b+1, b+2, b+3))
                if sides == 2: b2 = len(V); V += [(x, yy+.0015, z) for x, _, z in V[b:b+4]]; F.append((b2+3, b2+2, b2+1, b2))
            o += pitch
    o = raw(V, F, m, 0)
    for p in o.data.polygons: p.use_smooth = False
    return o
def corr_prof(w, pitch=.2, depth=.035, x0=None):
    """Trapezoidal corrugation (x, y) for post(): y<0 is proud of the wall."""
    x0 = -w/2 if x0 is None else x0; n = max(1, round(w/pitch)); p = w/n; P = []
    for i in range(n): a = x0+i*p; P += [(a, 0), (a+p*.18, -depth), (a+p*.50, -depth), (a+p*.68, 0)]
    return P+[(x0+w, 0)]
def bolt_row(xs, z, r, m, y=0, n=6): return [stud(r, m, (x, y, z), n=n) for x in xs]
def pipe(pts, r, m, n=12, flange=None, fl=1.5, k=0):
    """Pipe through pts with optional flange collars at each interior point and the ends."""
    P = [tube('pp', pts, r, m, n, smooth_pts=k)]
    if flange:
        for i, p in enumerate(pts):
            a = Vector(pts[max(0, i-1)]); b = Vector(pts[min(len(pts)-1, i+1)]); d = (b-a).normalized(); o = cyl('fl', r*fl, r*.9, flange, bv=.004, n=n)
            o.data.transform(Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); P.append(o)
    return P
def bulbs(xs, z, r, m='Glow_Bulb', y=0, n=8): return [stud(r, m, (x, y, z), n=n, h=1, rings=1) for x in xs]
def label(s, h, m, loc, depth=.01, bv=.002, sp=1.04): return text(s, h, depth, m, loc, bv, sp)
def neon(pts, r, m, n=8, k=4): return tube('neon', pts, r, m, n, smooth_pts=k)
def coping(D, prof, mats, w=2):
    """Riser cap: list of (y, z-from-top) profiles, each a mould; the last one should lap back onto the floor above to y=.16."""
    return [mould([(y, D+z) for y, z in p], w, m) for p, m in zip(prof, mats)]

# ---------------------------------------------------------------- stair (shared by every wing)
def stair(D, tread='Stone_Concrete', nose='Steel_Galv', riser='Stone_ConcreteDark', edge=None, runner=None, side='Stone_ConcreteDark', rail='pipe', rail_m='Enamel_Safety', post_m='Steel_Galv', newel=None, trim=None, W=2.46, extra=None):
    """Descends D over 7 m along +X (game), wall on the y=0 side, handrail on the open side. Origin top corner, as LT1's Stair."""
    P = []; n = max(12, round(D/.2)); run = 7/n; rise = D/(n+1); es = .3 if edge else 0
    def across(pts, m, y0=0, y1=-W, ang=30):
        V = [(x, y, z) for x, z in pts for y in (y0, y1)]; P.append(raw(V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(pts)-1)], m, ang))
    for i in range(n):
        x, z = i*run, -rise*(i+1); zt = -rise*i
        if es: across([(x, zt), (x, z)], riser, -es, -W+es); across([(x, zt), (x, z)], edge, 0, -es); across([(x, zt), (x, z)], edge, -W+es, -W)
        else: across([(x, zt), (x, z)], riser)
        if runner: across([(x, z), (x+run-.04, z)], runner, -.36, -W+.36); across([(x, z), (x+run-.04, z)], tread, 0, -.36); across([(x, z), (x+run-.04, z)], tread, -W+.36, -W)
        else: across([(x, z), (x+run-.04, z)], tread)
        if nose: across([(x+run-.05, z+.004), (x+run-.04, z+.012), (x+run+.02, z+.012), (x+run+.03, z-.005), (x+run+.02, z-.03), (x+run, z-.03)], nose, ang=60)
    across([(7, -D+rise), (7, -D)], riser)
    P.append(raw([(0, -W, 0), (0, -W, -D), (7.06, -W, -D), (7.06, -W, -D+rise)], [(0, 1, 2, 3)], side))      # open side plate
    P.append(raw([(0, 0, 0), (0, 0, -D), (0, -W, -D), (0, -W, 0)], [(0, 1, 2, 3)], side))                   # high end
    sl = math.degrees(math.atan2(D, 7.0)); L = math.hypot(7.06, D)
    if trim: P.append(cb((L, .05, .14), trim, (3.53, -W-.02, -D/2+.05), (0, sl, 0), .015, '+y'))
    yr = -W+.04
    if rail == 'pipe':     # industrial: two rails and square posts
        for h in (1.0, .55): P += pipe([(0, yr, h), (7, yr, -D+h)], .028 if h > .9 else .022, rail_m, 10)
        P += [cyl('po', .03, 1.0, rail_m, (7*k/4, yr, -D*k/4+.5), bv=0, n=8) for k in range(5)] + [cyl('ft', .07, .02, post_m, (7*k/4, yr, -D*k/4+.01), bv=.004, n=10) for k in range(5)]
    elif rail == 'deco':   # balusters and a capped rail, like LT1
        P.append(tube('h', [(0, yr, 1.02), (7, yr, -D+1.02), (7.16, yr, -D+.98)], .045, rail_m, 8)); P += [cyl('b', .018, .9, post_m, (7*(k+.5)/15, yr, -D*(k+.5)/15+.55), bv=0, n=6) for k in range(15)]
        for x, z in ((.0, 0), (7.1, -D)): P += [cb((.20, .20, 1.16), newel or side, (x, yr, z+.58), c=.025, hide='-z'), cb((.25, .25, .08), post_m, (x, yr, z+1.18), c=.02), sphere('nk', .11, post_m, (x, yr, z+1.31), u=12, v=8)]
    elif callable(rail): P += rail(D, yr, W)
    if extra: P += extra(D, W, n, run, rise)
    o = join(P, 'Stair'); o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals(); return [o]

def main():
    w = os.environ.get('WING', 'all'); ws = list(LAYOUT) if w == 'all' else [int(x) for x in w.split(',')]
    for n in ws: run(n)
if __name__ == '__main__':
    import wings; wings.main()     # run through the importable module so wing<n>.py registers into the same PIECES
