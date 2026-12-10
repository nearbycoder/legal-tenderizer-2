"""W1 Evidence Lockup: the Gilded County Sheriff's basement. Board-formed concrete, institutional teal block, galvanised
steel, chain-link cages and fluorescent tubes; red-and-blue patrol lights are the only warm-blooded colour in the room.
Levels: EXHIBIT A (evidence lockers), EXHIBIT B (chain-link property cages), COLD CASES (walk-in freezer)."""
from wings import *

LAMPS = {'bay': {'color': '#DCEFFF', 'intensity': 5.5, 'range': 6, 'note': 'caged fluorescent wall packs at (+-1.8, 7.8, .75) in each bay'},
         'hall': {'color': '#CFE6FF', 'note': 'cool fill; patrol beacons in dressing.json add red and blue'}, 'lobby': {'color': '#E8F4FF'}}

def duct(r, w, m, y=-.95, z=11.25):
    """Round duct along X, profile clockwise in (y, z) so its faces point outwards."""
    return mould([(y+r*math.cos(math.radians(a)), z+r*math.sin(math.radians(a))) for a in range(270, -91, -15)], w, m, ang=40)
def blocks(x0, x1, z0, z1, m, y=.0, bw=.40, bh=.20, d=.035, c=.012, off=0):
    """Running-bond painted block between x0..x1, z0..z1, clipped at the ends so it tiles."""
    P = []; rows = round((z1-z0)/bh); bh = (z1-z0)/rows
    for j in range(rows):
        o = (j % 2)*bw/2+off; x = x0-bw+o
        while x < x1:
            a, b = max(x, x0), min(x+bw, x1)
            if b-a > .02: P.append(panel(b-a-.012, bh-.012, d, m, ((a+b)/2, y, z0+bh*(j+.5)), c=min(c, (b-a)*.3)))
            x += bw
    return P
def boardform(w, z0, z1, y=0, m='Stone_Concrete', lines=.30, ties=True, tx=1.0, edge=.25):
    """Board-formed concrete: a field with fine proud form lines and tie holes."""
    P = [field(w, z1-z0, m, (0, y, z0), edge=edge)]; z = z0+lines
    while z < z1-.05: P.append(panel(w, .014, .004, 'Stone_ConcreteDark', (0, y, z), c=.002)); z += lines
    if ties:
        k = round(w/tx)
        for i in range(k):
            for zz in (z0+(z1-z0)*.25, z0+(z1-z0)*.75): P.append(disc(.028, .006, 'Stone_ConcreteDark', (-w/2+tx*(i+.5), y, zz), n=8, c=.003, side=False))
    return P
def cage_fixture(L=.9, r=.05, house='Steel_Galv'):
    """Vandal-proof fluorescent wall pack, vertical, centred on its origin, back on y=0."""
    P = [cb((.24, .10, L+.10), house, (0, -.05, 0), c=.02, hide='+y'), cb((.16, .03, L), 'Glow_Fluoro', (0, -.115, 0), c=.012)]
    for x in (-.11, .11): P.append(cyl('cg', .008, L+.02, house, (x, -.16, 0), bv=0, n=5))
    P += [cyl('cg', .008, .26, house, (0, -.16, z), (0, 90, 0), bv=0, n=5) for z in (-L*.33, 0, L*.33)] + [tube('cg', [(-.11, -.16, s*(L/2+.01)), (-.11, -.08, s*(L/2+.05)), (.11, -.08, s*(L/2+.05)), (.11, -.16, s*(L/2+.01))], .008, house, 5) for s in (-1, 1)]
    return P
def box_(w, d, h, loc, rz=0, m='Cardboard', lab=True):
    P = [cb((w, d, h), m, (0, 0, h/2), c=.008)]
    if lab: P += [panel(w*.45, h*.32, .004, 'Paper_Manila', (0, -d/2, h*.55), c=.002), panel(w*.30, .008, .002, 'Ink', (0, -d/2-.004, h*.60), c=0), panel(w*.22, .008, .002, 'Ink', (0, -d/2-.004, h*.50), c=0)]
    if random.random() < .5: P.append(panel(w+.004, .045, .004, 'Plastic_Tape' if random.random() < .5 else 'Tape', (0, 0, h+.001), (-90, 0, 0), c=0))
    return turn(P, loc, (0, 0, rz))
def bag_(loc, rz=0, s=1.0):
    """Evidence bag: clear film over a green brick of cash, red tag."""
    P = [cb((.26*s, .14*s, .05*s), 'Money', (0, 0, .03*s), c=.006), cb((.30*s, .17*s, .07*s), 'Glass', (0, 0, .035*s), c=.02), cb((.05*s, .08*s, .004), 'Plastic_Red', (.10*s, 0, .072*s), c=.002)]
    return turn(P, loc, (0, 0, rz))
def shelves(w, d, h, tiers, loc=(0, 0, 0), rz=0, back=False, fill=.8):
    """Galvanised boltless shelving loaded with labelled evidence boxes and bags."""
    P = []
    for x in (-w/2+.02, w/2-.02):
        for y in (-d/2+.02, d/2-.02): P.append(cb((.035, .035, h), 'Steel_Galv', (x, y, h/2), c=.004))
    for i in range(tiers):
        z = .10+(h-.18)*i/(tiers-1); P += [cb((w, d, .025), 'Steel_Galv', (0, 0, z), c=.004), cb((w, .02, .045), 'Steel_Galv', (0, -d/2+.01, z-.01), c=.004)]
        if i < tiers-1:
            x = -w/2+.06; top = (h-.18)/(tiers-1)-.06
            while x < w/2-.12:
                bw = R(.28, .46)
                if x+bw > w/2-.04: break
                if random.random() < fill:
                    if random.random() < .22: P += bag_((x+bw/2, R(-.05, .05), z+.0125), R(-8, 8), 1.0)
                    else:
                        bh = min(top, R(.22, .34)); P += box_(bw-.02, min(d-.06, R(.30, .40)), bh, (x+bw/2, R(-.02, .02), z+.0125), R(-3, 3), random.choice(('Cardboard', 'Cardboard', 'Paper_Manila')))
                        if random.random() < .3 and bh+.2 < top: P += box_(bw*.7, .26, .16, (x+bw/2+R(-.04, .04), 0, z+.0125+bh), R(-6, 6))
                x += bw
    if back: P.append(cb((w, .02, h), 'Steel_Galv', (0, d/2, h/2), c=0))
    return turn(P, loc, (0, 0, rz))

def register(L):
    D = L['drop']; F = L['floor']

    @piece('WallBay', .8, 22, WT)
    def wallbay():
        """WPA-moderne civic concrete: fluted pilasters with a sheriff's star at the capital, a deep-teal block dado, speed-line
        bands, and between the pilasters an evidence cage set into the wall behind chain-link."""
        P = [mould([(.10, 0), (-.18, 0), (-.18, .80), (-.12, .88), (-.04, .92), (.0, .95)], 8, 'Stone_ConcreteDeep')]
        P += [field(8, 2.3, 'Enamel_InstitutionDark', (0, .03, .95), edge=.2)] + blocks(-4, 4, .95, 3.25, 'Enamel_InstitutionDark', d=.03)
        P += [mould([(.0, 3.25), (-.07, 3.25), (-.07, 3.55), (0, 3.55)], 8, 'Enamel_PoliceBlue')] + [mould([(-.07, z-.018), (-.088, z-.012), (-.095, z), (-.088, z+.012), (-.07, z+.018)], 8, 'Steel_Galv', ang=60) for z in (3.32, 3.40, 3.48)]
        ax, az0, az1 = 1.30, 4.25, 8.15
        P += boardform(8, 3.55, az0, m='Stone_ConcreteDark', lines=.6) + boardform(8, az1, 8.7, m='Stone_ConcreteDark', lines=.6, ties=False)
        for s in (-1, 1): P += turn(boardform(4-ax, az0, az1, m='Stone_ConcreteDark', lines=.6, ties=True, tx=1.2), (s*(ax+(4-ax)/2), 0, 0))
        dp = .62     # the alcove: reveals, back wall, shelves of evidence behind chain-link
        P += [raw([(-ax, 0, az0), (ax, 0, az0), (ax, dp, az0), (-ax, dp, az0)], [(0, 1, 2, 3)], 'Stone_ConcreteDeep'), raw([(-ax, dp, az1), (ax, dp, az1), (ax, 0, az1), (-ax, 0, az1)], [(0, 1, 2, 3)], 'Stone_ConcreteDeep')]
        P += [raw([(s*ax, 0, az0), (s*ax, dp, az0), (s*ax, dp, az1), (s*ax, 0, az1)], [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], 'Stone_ConcreteDeep') for s in (-1, 1)]
        P.append(field(2*ax, az1-az0, 'Enamel_InstitutionDark', (0, dp, az0), edge=.2)); P += shelves(2*ax-.12, .44, az1-az0-.25, 4, (0, dp-.25, az0+.02), fill=.9)
        P += [lattice(2*ax, az1-az0, .085, .005, 'Steel_Wire', -.03, 0, az0)] + [cb((2*ax+.1, .06, .06), 'Steel_Galv', (0, -.03, z), c=.008) for z in (az0+.03, az1-.03, (az0+az1)/2)] + [cb((.06, .06, az1-az0), 'Steel_Galv', (s*(ax+.02), -.03, (az0+az1)/2), c=.008) for s in (-1, 1)]
        P += [cb((.10, .05, .16), 'Steel_Galv', (.5, -.07, (az0+az1)/2-.2), c=.01), cb((.07, .05, .09), 'Brass', (.5, -.10, (az0+az1)/2-.32), c=.012)]
        # stepped moderne surround and crown carrying the stencil plate and the strobes
        o = [(-ax-.22, az0-.22), (ax+.22, az0-.22), (ax+.22, az1+.22), (-ax-.22, az1+.22)]; i_ = [(-ax, az0), (ax, az0), (ax, az1), (-ax, az1)]
        for k, (a, b) in enumerate(zip(o, o[1:]+o[:1])):
            c_, d_ = i_[(k+1) % 4], i_[k]; P.append(plate([a, b, c_, d_], .07, 'Stone_Concrete', c=.02))
        zc = az1+.22
        P += [plate([(-1.3, zc), (1.3, zc), (1.3, zc+.28), (.9, zc+.28), (.9, zc+.52), (-.9, zc+.52), (-.9, zc+.28), (-1.3, zc+.28)], .11, 'Stone_Concrete', c=.03)]
        P += [panel(1.5, .30, .03, 'Enamel_PoliceBlue', (0, -.11, zc+.25), c=.02), text('EVIDENCE', .15, .012, 'Enamel_Cream', (0, -.14, zc+.25), .002)]
        P += [cb((.16, .10, .10), 'SteelDark', (s*1.1, -.16, zc+.16), c=.015, hide='+y') for s in (-1, 1)] + [sphere('st', .075, 'Glow_PatrolRed' if s < 0 else 'Glow_PatrolBlue', (s*1.1, -.23, zc+.21), (1, .9, 1.1), u=12, v=8) for s in (-1, 1)]
        # fluted pilasters, stepped base and capital, the sheriff's star across the seam
        for s in (-1, 1):
            sh = '+x' if s > 0 else '-x'
            blk = lambda w, d, z0, z1, m, c=.03: cb((w, d+.1, z1-z0), m, (s*(4-w/2), .1-(d+.1)/2, (z0+z1)/2), c=c, hide='+y', sharp=sh)
            P += [blk(.62, .46, 0, .75, 'Stone_ConcreteDeep', .04), blk(.58, .43, .75, 1.0, 'Stone_Concrete', .03), blk(.52, .38, 1.0, 8.7, 'Stone_Concrete', .05)]
            P += [blk(.56, .42, 3.25, 3.55, 'Enamel_PoliceBlue', .02)] + [cb((.045, .03, 7.4), 'Stone_ConcreteDark', (s*(4-x), -.385, 5.15), c=.012) for x in (.10, .26, .42)]
            P += [blk(.56, .42, 8.7, 8.95, 'Stone_Concrete'), blk(.60, .47, 8.95, 9.15, 'Stone_ConcreteDark'), blk(.66, .52, 9.15, 9.62, 'Stone_Concrete', .04)]
            star = [(math.cos(math.radians(90+i*36))*(.30 if i % 2 == 0 else .14), 9.39+math.sin(math.radians(90+i*36))*(.30 if i % 2 == 0 else .14)) for i in range(10)]
            P += [clip(disc(.24, .035, 'Enamel_PoliceBlue', (s*4, -.52, 9.39), n=20, c=.01), 'x4' if s > 0 else 'x-4'), clip(plate([(s*4+x, z) for x, z in star], .07, 'Gold', (0, -.52, 0), c=.02), 'x4' if s > 0 else 'x-4')]
            P += [clip(plate([(s*4+x*.4, 9.39+z*.4) for x, z in [(0, -1), (.08, -.08), (1, 0), (.08, .08), (0, 1), (-.08, .08), (-1, 0), (-.08, -.08)]], .05, 'Steel_Galv', (0, -.47, 0), c=.01), 'x4' if s > 0 else 'x-4')]
        # frieze with speed lines, cable tray, round duct
        P += [mould([(.1, 9.62), (-.50, 9.62), (-.52, 9.66), (-.52, 10.20), (-.46, 10.26), (.1, 10.26)], 8, 'Stone_Concrete'), mould([(-.46, 10.26), (-.30, 10.26), (-.30, 13.0)], 8, 'Stone_ConcreteDeep')]
        P += [mould([(-.52, z-.018), (-.54, z-.012), (-.547, z), (-.54, z+.012), (-.52, z+.018)], 8, 'Steel_Galv', ang=60) for z in (9.78, 9.94, 10.10)]
        P.append(duct(.42, 8, 'Steel_Galv', z=11.4))
        for x in (-2, 2): P += [xform(duct(.445, .08, 'SteelDark', z=11.4), (x, 0, 0)), cb((.04, .04, .7), 'SteelDark', (x, -.95, 12.2), c=.005), cb((.05, .65, .05), 'SteelDark', (x, -.65, 12.55), c=.005)]
        P += [cb((8, .36, .015), 'Steel_Galv', (0, -.48, 10.66), c=0), mould([(-.30, 10.66), (-.30, 10.75)], 8, 'Steel_Galv'), mould([(-.66, 10.75), (-.66, 10.66)], 8, 'Steel_Galv')]
        P += [tube('cab', [(-4, -.36-.05*k, 10.70+.02*(k % 2)), (4, -.36-.05*k, 10.70+.02*(k % 2))], .022, ('Rubber', 'Enamel_PoliceBlue', 'Rubber', 'Plastic_Red', 'Rubber', 'Plastic_Tape')[k], 6) for k in range(6)]
        P += pipe([(-4, -.10, 3.75), (4, -.10, 3.75)], .028, 'Steel_Galv', 8) + [cb((.06, .10, .05), 'Steel_Galv', (x, -.06, 3.75), c=.008, hide='+y') for x in (-3, -1, 1, 3)]
        P += [cb((.26, .12, .30), 'Steel_Galv', (-2.7, -.06, 3.98), c=.02, hide='+y')] + pipe([(-2.7, -.10, 4.13), (-2.7, -.10, 6.9)], .022, 'Steel_Galv', 8)
        for s in (-1.8, 1.8): P += turn(cage_fixture(), (s, 0, 7.8))
        return P

    @piece('Header', .8, 22, HT)
    def header():
        P = [mould([(.70, 7.30), (.70, 6.50), (-.30, 6.50), (-.30, 7.30)], 4, 'Stone_ConcreteDark')]
        P += stripes(4, .22, .02, 'Hazard_Black', 'Enamel_Safety', (0, -.30, 6.76), k=.24)
        P += [mould([(-.30, 7.30), (-.62, 7.30), (-.66, 7.36), (-.66, 8.06), (-.62, 8.12), (-.20, 8.12), (-.20, 8.2)], 4, 'Steel_Galv')] + [cb((.03, .05, .76), 'SteelDark', (x, -.67, 7.71), c=.006) for x in (-1.5, -.5, .5, 1.5)]
        P += [mould([(-.66, 7.42), (-.68, 7.42), (-.68, 7.46), (-.66, 7.46)], 4, 'SteelDark')]
        # patrol light bar: red half, blue half, chrome body, so the whole header runs red-blue-red-blue
        P += [cb((3.7, .34, .12), 'Chrome', (0, -.45, 8.20), c=.03), cb((1.68, .28, .14), 'Glow_PatrolRed', (-.92, -.45, 8.30), c=.05), cb((1.68, .28, .14), 'Glow_PatrolBlue', (.92, -.45, 8.30), c=.05), cb((.16, .30, .16), 'Chrome', (0, -.45, 8.30), c=.04)]
        P += boardform(4, 8.2, 9.62, m='Stone_ConcreteDark', lines=.6, ties=False)
        P += [plate([(-1.6, 8.5), (1.6, 8.5), (1.6, 8.9), (1.1, 8.9), (1.1, 9.2), (.5, 9.2), (.5, 9.45), (-.5, 9.45), (-.5, 9.2), (-1.1, 9.2), (-1.1, 8.9), (-1.6, 8.9)], .06, 'Stone_Concrete', c=.02)]
        P += [mould([(-.06, z-.018), (-.08, z-.012), (-.087, z), (-.08, z+.012), (-.06, z+.018)], 3.0, 'Steel_Galv', (0, 0, 0), ang=60) for z in (8.62, 8.70, 8.78)]
        P += [mould([(.1, 9.62), (-.50, 9.62), (-.52, 9.66), (-.52, 10.20), (-.46, 10.26), (.1, 10.26)], 4, 'Stone_Concrete'), mould([(-.46, 10.26), (-.30, 10.26), (-.30, 13.0)], 4, 'Stone_ConcreteDeep')]
        P += [mould([(-.52, z-.018), (-.54, z-.012), (-.547, z), (-.54, z+.012), (-.52, z+.018)], 4, 'Steel_Galv', ang=60) for z in (9.78, 9.94, 10.10)]
        P.append(duct(.42, 4, 'Steel_Galv', z=11.4)); P += [duct(.445, .08, 'SteelDark', z=11.4), cb((.04, .04, .7), 'SteelDark', (0, -.95, 12.2), c=.005), cb((.05, .65, .05), 'SteelDark', (0, -.65, 12.55), c=.005)]
        P += [cb((4, .36, .015), 'Steel_Galv', (0, -.48, 10.66), c=0), mould([(-.30, 10.66), (-.30, 10.75)], 4, 'Steel_Galv'), mould([(-.66, 10.75), (-.66, 10.66)], 4, 'Steel_Galv')]
        P += [tube('cab', [(-2, -.36-.05*k, 10.70+.02*(k % 2)), (2, -.36-.05*k, 10.70+.02*(k % 2))], .022, ('Rubber', 'Enamel_PoliceBlue', 'Rubber', 'Plastic_Red', 'Rubber', 'Plastic_Tape')[k], 6) for k in range(6)]
        return P

    @piece('Ceiling', .5, 18, CT)
    def ceiling():
        """Concrete waffle slab: half-beams on every edge make 0.5 m beams on a 4 m grid; a fluorescent tube hangs in each coffer."""
        P = []; b = .25; z0, z1 = -.12, .32
        for k in range(4):
            q = [mould([(-2+b+.07, z1), (-2+b+.07, z0+.07), (-2+b, z0), (-2, z0)], 4.0, 'Stone_ConcreteDeep', ang=30), mould([(-2+b+.075, z0+.20), (-2+b+.085, z0+.20), (-2+b+.085, z0+.24), (-2+b+.075, z0+.24)], 3.5, 'Steel_Galv', ang=60)]
            for o in q: o.data.transform(Matrix.Rotation(math.radians(90*k+90), 4, 'Z'))
            P += q
        P += [square_([(1.68, z1), (0, z1)], 'Stone_ConcreteDark')]
        for s in (-1, 1): P += [cyl('rod', .01, .40, 'Steel_Galv', (s*.9, 0, .12), bv=0, n=5)]
        P += [cb((2.3, .30, .10), 'Steel_Galv', (0, 0, -.07), c=.025), cb((2.18, .07, .03), 'Glow_Fluoro', (0, -.06, -.13), c=.012), cb((2.18, .07, .03), 'Glow_Fluoro', (0, .06, -.13), c=.012)]
        return P

    @piece('LobbyWall', .6, 24, HT, ground=0)
    def lobbywall():
        P = [mould([(.1, 0), (-.10, 0), (-.10, .14), (-.06, .18), (0, .18)], 4, 'Rubber')]
        P += [field(4, 1.2, 'Enamel_InstitutionDark', (0, .03, .18), edge=.15)] + blocks(-2, 2, .18, 1.38, 'Enamel_InstitutionDark', d=.03)
        P += [mould([(0, 1.38), (-.05, 1.38), (-.05, 1.58), (0, 1.58)], 4, 'Enamel_PoliceBlue')] + [mould([(-.05, z-.014), (-.065, z-.01), (-.07, z), (-.065, z+.01), (-.05, z+.014)], 4, 'Steel_Galv', ang=60) for z in (1.43, 1.48, 1.53)]
        P += [field(4, 3.52, 'Enamel_Bone', (0, .03, 1.58), edge=.15)] + blocks(-2, 2, 1.58, 5.1, 'Enamel_Bone', d=.03)
        P += [mould([(.0, 5.1), (-.06, 5.1), (-.06, 5.36), (0, 5.36)], 4, 'Enamel_PoliceBlue'), mould([(0, 5.36), (-.02, 5.36), (-.02, 6.5)], 4, 'Stone_ConcreteDark'), mould([(-.02, 5.9), (-.36, 5.9), (-.36, 6.5)], 4, 'Stone_ConcreteDark')]
        P += [mould([(-.06, z-.014), (-.075, z-.01), (-.08, z), (-.075, z+.01), (-.06, z+.014)], 4, 'Steel_Galv', ang=60) for z in (5.17, 5.23, 5.29)]
        P += pipe([(-2, -.10, 5.62), (2, -.10, 5.62)], .025, 'Steel_Galv', 8) + pipe([(-2, -.17, 5.72), (2, -.17, 5.72)], .035, 'Enamel_PoliceBlue', 8) + [cb((.06, .16, .05), 'Steel_Galv', (x, -.09, 5.67), c=.008, hide='+y') for x in (-1, 1)]
        P += [cb((.10, .04, .12), 'Plastic_White', (1.4, -.02, 1.1), c=.01), cb((.03, .02, .05), 'Plastic_White', (1.4, -.045, 1.1), c=.004)]
        for s in (-1, 1): P += [cb((.22, .16, 6.5), 'Stone_Concrete', (s*1.89, -.05, 3.25), c=.03, hide='+y', sharp='+x' if s > 0 else '-x'), cb((.24, .18, .5), 'Stone_ConcreteDeep', (s*1.88, -.06, .25), c=.03, hide='+y -z', sharp='+x' if s > 0 else '-x')]
        return P

    @piece('LobbyCeil', .4, 16, LCT)
    def lobbyceil():
        """Drop ceiling: acoustic tiles in a T-bar grid with a two-tube troffer in the middle."""
        P = []; n = 6; s = 4/n
        for i in range(n):
            for j in range(n):
                x, y = -2+s*(i+.5), -2+s*(j+.5)
                if abs(x) < .7 and abs(y) < .7: continue
                P.append(down(plate(rect(s-.03, s-.03, x, -y), .02, 'Enamel_Bone', c=.006, side=False), .04))
        for i in range(n+1): P += [cb((4, .025, .03), 'Steel_Galv', (0, -2+s*i, .02), c=0), cb((.025, 4, .03), 'Steel_Galv', (-2+s*i, 0, .02), c=0)]
        P += [cb((1.34, 1.34, .05), 'Steel_Galv', (0, 0, .02), c=.01), cb((1.22, 1.22, .02), 'Glow_Fluoro', (0, 0, -.005), c=.01)] + [cb((1.22, .016, .03), 'Steel_Galv', (0, y, -.016), c=0) for y in (-.3, 0, .3)] + [cb((.016, 1.22, .03), 'Steel_Galv', (x, 0, -.016), c=0) for x in (-.3, 0, .3)]
        return P

    @piece('FloorLobby', .25, 16, FT(2), floor=.7)
    def floorlobby():
        """1930s station-house terrazzo: galvanised divider strips on a 2 m grid, a police-blue diamond where they cross, a smaller
        pale diamond in each square."""
        P = [tile(0, 0, 2, 2, 'Steel_Galv', -.004, .004), inlay(rect(1.975, 1.975), 'Stone_Terrazzo', .0, .006, .03)]
        P += [inlay([(sx*a, sy*b) for a, b in ((1, .74), (1, 1), (.74, 1))], 'Enamel_PoliceBlue', .002, .004) for sx in (-1, 1) for sy in (-1, 1)]
        P += [inlay([(0, -.28), (.28, 0), (0, .28), (-.28, 0)], 'Steel_Galv', .002, .004), inlay([(0, -.22), (.22, 0), (0, .22), (-.22, 0)], 'Stone_ConcreteWarm', .003, .004)]
        return P

    @piece('Rail', .25, 22, ((2, 0, 0), (-2, 0, 0)))
    def rail():
        P = []
        for s in (-1, 1): P += [cyl('p', .035, 1.02, 'Enamel_Safety', (s*.95, 0, .51), bv=.004, n=12), cyl('b', .09, .02, 'Steel_Galv', (s*.95, 0, .01), bv=.004, n=12), sphere('c', .04, 'Enamel_Safety', (s*.95, 0, 1.02), u=12, v=6)]
        P += pipe([(-1, 0, .98), (1, 0, .98)], .028, 'Enamel_Safety', 10) + pipe([(-1, 0, .52), (1, 0, .52)], .022, 'Enamel_Safety', 10)
        P += stripes(1.8, .14, .012, 'Hazard_Black', 'Enamel_Safety', (0, 0, .09), k=.12) + turn(stripes(1.8, .14, .012, 'Hazard_Black', 'Enamel_Safety', k=.12), (0, 0, .09), (0, 0, 180))
        pts = [(-1+2*i/12, -.03, .80-.05*math.sin(math.pi*i/12)) for i in range(13)]; V = []; Fc = []
        for i, p in enumerate(pts): V += [(p[0], p[1]+.004*math.sin(i), p[2]+.035), (p[0], p[1]-.004*math.sin(i), p[2]-.035)]
        P += [raw(V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(12)], 'Plastic_Tape', 0), raw([(x, y+.002, z) for x, y, z in V], [(2*i+1, 2*i+3, 2*i+2, 2*i) for i in range(12)], 'Plastic_Tape', 0)]
        for i in range(0, 12, 2): a, b = pts[i], pts[i+1]; P.append(raw([(a[0]+.03, -.034, a[2]+.012), (b[0]-.03, -.034, b[2]+.012), (b[0]-.03, -.034, b[2]-.012), (a[0]+.03, -.034, a[2]-.012)], [(0, 3, 2, 1)], 'Ink', 0))
        return P

    # ------------------------------------------------------------ levels
    @piece('Riser0', .4, 24, RT)     # EXHIBIT A: banks of evidence lockers
    def riser0():
        P = [mould([(.05, 0), (-.10, 0), (-.10, .26), (-.06, .30), (.04, .30)], 2, 'Stone_ConcreteDark'), field(2, D-.3, 'Enamel_PoliceBlue', (0, .06, .3), edge=.2)]
        t = (D-.75)/2; zs = (.36, .36+t+.06)
        for z0 in zs:
            for i in range(4):
                x = -.75+i*.5; h = t
                P += [panel(.47, h, .05, 'Enamel_Locker', (x, .06, z0+h/2), c=.022), panel(.40, h-.12, .012, 'Enamel_Locker', (x, .01, z0+h/2), c=.008)]
                P += [panel(.26, .012, .006, 'SteelDark', (x, -.002, z0+h-.12-k*.04), c=0) for k in range(4)] + [panel(.26, .012, .006, 'SteelDark', (x, -.002, z0+.12+k*.04), c=0) for k in range(3)]
                P += [cb((.035, .05, .16), 'Steel_Galv', (x+.15, -.02, z0+h*.55), c=.01), panel(.13, .07, .006, 'Paper_Manila', (x-.08, -.002, z0+h*.72), c=.003), cb((.05, .03, .06), 'Brass', (x+.15, -.03, z0+h*.45), c=.01)]
        P += [plate([(-.75-.18, .9), (-.75+.18, 1.6), (-.75+.16, 1.64), (-.75-.20, .94)], .065, 'Plastic_Tape', (0, .0, zs[1]-.4), c=.003), plate([(-.75+.18, .9), (-.75-.18, 1.6), (-.75-.20, 1.56), (-.75+.16, .86)], .07, 'Plastic_Tape', (0, .0, zs[1]-.4), c=.003)]
        P += [mould([(0, D-.36), (-.06, D-.36), (-.06, D-.24), (0, D-.24)], 2, 'Enamel_Institution')]
        P += coping(D, [[(.0, -.24), (-.10, -.22), (-.12, -.16), (-.12, -.01), (-.10, .012), (.16, .012)], [(-.122, -.13), (-.124, -.13), (-.124, -.05), (-.122, -.05)]], ['Steel_Galv', 'Plastic_Tape'])
        return P

    @piece('Riser1', .45, 24, RT)    # EXHIBIT B: chain-link property cages, shelves of evidence behind the wire
    def riser1():
        dp = .55; P = [mould([(.05, 0), (-.10, 0), (-.10, .22), (-.06, .26), (dp, .26)], 2, 'Stone_ConcreteDark'), field(2, D-.26, 'Stone_Concrete', (0, dp, .26), edge=.2)]
        P += shelves(1.9, .44, D-.85, 4, (0, dp-.26, .27), fill=.86)
        P += [lattice(2, D-.92, .085, .005, 'Steel_Wire', -.04, 0, .3)]
        for s in (-1, 1): P += [cb((.05, .06, D-.6), 'Steel_Galv', (s*.975, -.04, .3+(D-.6)/2), c=.006, hide='+x' if s > 0 else '-x')]
        P += [cb((.05, .06, D-.6), 'Steel_Galv', (0, -.04, .3+(D-.6)/2), c=.008)] + [cb((2, .05, .05), 'Steel_Galv', (0, -.045, z), c=.008, hide='+x -x') for z in (.32, D-.64, (D-.3)/2+.15)]
        P += [cb((.12, .05, .14), 'Steel_Galv', (.5, -.08, 1.6), c=.01), cb((.07, .04, .08), 'Brass', (.5, -.11, 1.48), c=.012), panel(.34, .22, .01, 'Paper_Manila', (-.5, -.075, 1.85), c=.004), panel(.20, .02, .003, 'Ink', (-.5, -.087, 1.9), c=0), panel(.12, .02, .003, 'Ink', (-.5, -.087, 1.82), c=0)]
        P += [mould([(dp, D-.6), (-.08, D-.6), (-.08, D-.3), (.0, D-.24)], 2, 'Stone_Concrete'), mould([(-.081, D-.52), (-.083, D-.52), (-.083, D-.38), (-.081, D-.38)], 2, 'Enamel_PoliceBlue')]
        pts = [(-1+2*i/10, -.09, 1.15+.02*math.sin(i*1.3)) for i in range(11)]; V = []
        for i, p in enumerate(pts): V += [(p[0], p[1], p[2]+.04), (p[0], p[1], p[2]-.04)]
        P.append(raw(V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(10)], 'Plastic_Tape', 0))
        for i in range(0, 10, 2): a, b = pts[i], pts[i+1]; P.append(raw([(a[0]+.03, -.092, a[2]+.014), (b[0]-.03, -.092, b[2]+.014), (b[0]-.03, -.092, b[2]-.014), (a[0]+.03, -.092, a[2]-.014)], [(0, 3, 2, 1)], 'Ink', 0))
        P += coping(D, [[(.0, -.24), (-.12, -.22), (-.14, -.16), (-.14, -.01), (-.12, .012), (.16, .012)]], ['Stone_ConcreteDark'])
        return P

    @piece('Riser2', .4, 24, RT)     # COLD CASES: the walk-in freezer
    def riser2():
        P = [field(2, D, 'Enamel_Freezer', (0, .05, 0), edge=.2), cb((2, .06, .42), 'Steel_Tread', (0, .02, .21), c=.01, hide='+y +x -x')]
        for z in (1.0, 1.04, 2.6, 2.64): P.append(panel(2, .012, .005, 'SteelDark', (0, -.01, z), c=0))
        for s in (-1, 1): P += [cb((.10, .05, D-.5), 'Enamel_Freezer', (s*.975, -.01, (D-.5)/2+.42), c=.012, hide='+x' if s > 0 else '-x')]
        dw, dh = 1.18, 2.7; P += [plate(cut(dw+.16, dh+.12, .06, 0, dh/2+.06), .07, 'Rubber', (0, .0, .42), c=.02), plate(cut(dw, dh, .05, 0, dh/2+.12), .13, 'Enamel_Freezer', (0, .0, .42), c=.03)]
        P += [panel(dw-.2, .012, .004, 'Enamel_Locker', (0, -.13, .42+.12+dh*k/5), c=0) for k in range(1, 5)]
        P += [cb((.12, .14, .30), 'Chrome', (-dw/2+.02, -.12, .42+z), c=.03) for z in (.5, dh-.3)] + [cb((.10, .10, .36), 'Chrome', (dw/2-.16, -.17, .42+dh*.52), c=.03), cb((.36, .06, .09), 'Chrome', (dw/2-.30, -.24, .42+dh*.52), c=.03), cb((.06, .06, .18), 'Plastic_Red', (dw/2-.48, -.24, .42+dh*.52), c=.02)]
        P += [panel(.44, .22, .05, 'Screen_Dark', (0, -.02, D-.62), c=.02), text('-18°', .11, .01, 'Glow_Blue', (0, -.072, D-.62), .002), panel(.56, .30, .02, 'Steel_Galv', (0, .02, D-.62), c=.01)]
        P += [text('COLD CASES', .13, .012, 'Enamel_PoliceBlue', (0, -.135, .42+dh*.8), .002)]
        P += [cb((1.5, .16, .10), 'Steel_Galv', (0, -.08, D-.22), c=.02, hide='+y'), cb((1.38, .05, .05), 'Glow_Fluoro', (0, -.165, D-.24), c=.015)]
        random.seed(5)
        for i in range(26):   # frost creeping up from the kick plate
            x = -1+2*i/25; h = R(.05, .30); w = R(.10, .22)
            P.append(clip(plate([(-w/2, 0), (w/2, 0), (w*.3, h*.7), (0, h), (-w*.35, h*.6)], R(.01, .03), 'Plastic_White', (x, -.045, .42), c=.008), 'x1', 'x-1'))
        P += coping(D, [[(.0, -.12), (-.10, -.10), (-.12, -.06), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Enamel_Locker'])
        return P

    @piece('Floor0', .25, 16, FT(F), floor=.7)    # EXHIBIT A: sealed concrete slabs with saw cuts
    def floor0():
        P = [tile(0, 0, 2, 2, 'Stone_ConcreteDeep', -.006, .004)] + [tile(x, y, .985, .985, m, 0, .01) for (x, y), m in zip(((-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5)), ('Stone_ConcreteDark', 'Stone_ConcreteWarm', 'Stone_ConcreteDark', 'Stone_ConcreteDark'))]
        return P

    @piece('Floor1', .25, 16, FT(F), floor=.7)    # EXHIBIT B: institutional vinyl
    def floor1():
        P = [tile(0, 0, 2, 2, 'Stone_ConcreteDeep', -.004, .004)]
        for i in range(4):
            for j in range(4): x, y = -.75+i*.5, -.75+j*.5; P.append(tile(x, y, .49, .49, 'Enamel_Locker' if (i+j) % 2 else 'Plastic_VCTDark', 0, .006))
        return P

    @piece('Floor2', .25, 16, FT(F), floor=.7)    # COLD CASES: frosted steel tread plate
    def floor2():
        P = [tile(0, 0, 2, 2, 'SteelDark', -.004, .004)]
        for x in (-.5, .5):
            for y in (-.5, .5):
                P.append(tile(x, y, .97, .97, 'Steel_Tread', 0, .008))
                for i in range(4):
                    for j in range(4):
                        cx, cy = x-.375+i*.25, y-.375+j*.25; a = 45 if (i+j) % 2 else -45; r_ = math.radians(a)
                        q = [(cx+u*math.cos(r_)-v*math.sin(r_), cy+u*math.sin(r_)+v*math.cos(r_)) for u, v in ((-.075, 0), (0, -.018), (.075, 0), (0, .018))]
                        P.append(inlay(q, 'Steel_Tread', .006, .003, .01))
        return P

    @piece('Stair0', .4, 24)
    def stair0(): return stair(D, 'Stone_Concrete', 'Enamel_Safety', 'Stone_ConcreteDark', None, None, 'Stone_ConcreteDark', 'pipe', 'Enamel_Safety')
    @piece('Stair1', .4, 24)
    def stair1(): return stair(D, 'Steel_Tread', 'Enamel_Safety', 'Enamel_PoliceBlue', None, None, 'Enamel_PoliceBlue', 'pipe', 'Steel_Galv')
    @piece('Stair2', .4, 24)
    def stair2(): return stair(D, 'Steel_Galv', 'Enamel_Safety', 'Steel_Galv', None, None, 'Steel_Galv', 'pipe', 'Enamel_PoliceBlue')

    dressing_w1(L)

def square_(prof, m):
    V = []; F = []
    for h, z in prof: V += [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    for i in range(len(prof)-1): F += [(4*i+k, 4*i+4+k, 4*i+4+(k+1) % 4, 4*i+(k+1) % 4) for k in range(4)]
    if len(prof) == 2 and prof[1][0] == 0: V = V[:4]; F = [(3, 2, 1, 0)]
    return raw(V, F, m, 30)

def dressing_w1(L):
    D = L['drop']; HL = L['half']

    @dressing
    def props():
        S = {}
        def add(name, parts, at, box=None, note=None, **kw):
            S[name] = dict(parts=parts, at=at, **({'box': box} if box else {}), **({'note': note} if note else {}), **kw)
        # the wing sign over the far wall
        t = text('EVIDENCE LOCKUP', 1.3, .16, 'Enamel_Cream', (0, -.17, 0), .03); w = width(t)+2.4
        P = [t, plate(notch(w, 2.1, .2), .30, 'Steel_Galv', (0, .30, 0), c=.04), plate(notch(w-.2, 1.9, .18), .05, 'Enamel_PoliceBlue', (0, -.02, 0), c=.03, side=False)]
        P += [panel(w-.6, .06, .01, 'Plastic_Tape', (0, -.07, s*.78), c=.004) for s in (-1, 1)]
        for s in (-1, 1): P += [cb((.9, .44, .40), 'Chrome', (s*(w/2+.42), -.05, 0), c=.08), cb((.78, .40, .32), 'Glow_PatrolRed' if s < 0 else 'Glow_PatrolBlue', (s*(w/2+.42), -.12, 0), c=.1)]
        star = [(math.cos(math.radians(90+i*36))*(.62 if i % 2 == 0 else .30), math.sin(math.radians(90+i*36))*(.62 if i % 2 == 0 else .30)) for i in range(10)]
        P += [plate(star, .10, 'Gold', (0, -.04, 1.45), c=.03)] + [sphere('pt', .06, 'Gold', (math.cos(math.radians(90+i*72))*.62, -.10, 1.45+math.sin(math.radians(90+i*72))*.62), u=10, v=6) for i in range(5)] + [disc(.22, .04, 'Enamel_PoliceBlue', (0, -.14, 1.45), n=16, c=.01)]
        add('Sign_Wing', P, [((0, 9.7, H-.86), 180)], note='hangs on the +z wall above the money, in front of the frieze')
        # level boards
        for l, n in enumerate(('EXHIBIT A', 'EXHIBIT B', 'COLD CASES')):
            t = text(n, .62, .08, 'Enamel_Cream', (0, -.09, 0), .015); w = width(t)+1.0
            P = [t, plate(notch(w, 1.1, .12), .18, 'Steel_Galv', (0, .16, 0), c=.03), plate(notch(w-.14, .96, .1), .03, 'Enamel_PoliceBlue' if l < 2 else 'Enamel_InstitutionDark', (0, -.01, 0), c=.02, side=False)]
            P += [stripes(w-.3, .08, .004, 'Hazard_Black', 'Enamel_Safety', (0, -.03, -.40), k=.10)] + [stud(.04, 'Steel_Galv', (s*(w/2-.12), -.05, z), n=6) for s in (-1, 1) for z in (-.36, .36)]
            h = HL[l]; y = -D*(l+1)
            add(f'Sign_L{l}', P, [((0, y+D*.6, h-.3), 180)] if l < len(HL)-1 else [((h-.3, y+D*.6, 0), -90)], note='on the riser of its level')
        # booking desk
        P = [cb((2.6, .8, 1.05), 'Enamel_PoliceBlue', (0, 0, .525), c=.03), cb((2.7, .9, .05), 'Steel_Galv', (0, .02, 1.075), c=.015), cb((2.6, .3, .18), 'Steel_Galv', (0, -.30, 1.19), c=.02), cb((2.7, .4, .04), 'Plastic_VCT', (0, -.30, 1.30), c=.01)]
        P += [stripes(2.5, .12, .01, 'Hazard_Black', 'Enamel_Safety', (0, -.40, .08), k=.10), text('BOOKING', .18, .015, 'Enamel_Cream', (0, -.40, .72), .003)]
        P += [cb((.44, .40, .36), 'Plastic_White', (.6, .12, 1.28), c=.05), cb((.36, .02, .26), 'Screen_Dark', (.6, -.09, 1.30), c=.03), cb((.30, .01, .20), 'Glow_Mint', (.6, -.10, 1.30), c=.02), cb((.40, .16, .03), 'Plastic_White', (.6, -.12, 1.115), c=.01)]
        P += [cb((.20, .14, .02), 'Ink', (-.5, -.05, 1.11), c=.005), cb((.24, .18, .005), 'Paper', (-.15, -.1, 1.103), (0, 0, 8), c=0), cyl('bell', .05, .03, 'Brass', (-.9, -.1, 1.115), bv=.005, n=12), sphere('bl', .045, 'Brass', (-.9, -.1, 1.13), (1, 1, .6), u=12, v=6), cyl('st', .03, .09, 'Wood_Walnut', (-.7, .1, 1.145), bv=.005, n=10)]
        P += [cyl('lp', .012, .4, 'Steel_Galv', (1.15, .2, 1.3), bv=0, n=6), cb((.28, .12, .08), 'Enamel_Locker', (1.05, .2, 1.52), (0, 20, 0), c=.02)]
        add('BookingDesk', P, [((12.6, 0, -37.6), -90)], box=[2.7, 1.35, 1.0], boxc=[0, .68, 0], note='replaces LT1 GuardDesk spot')
        # height chart
        P = [panel(1.4, 2.4, .02, 'Enamel_Cream', (0, 0, 1.2), c=.01)]
        for k in range(25):
            z = .1*k; big = k % 5 == 0; P.append(panel(1.4 if big else .9, .012 if big else .006, .025, 'Ink', (0 if big else -.25, 0, z), c=0))
        for k, s in ((10, '1.0'), (15, '1.5'), (20, '2.0')): P.append(text(s, .10, .01, 'Ink', (.5, -.03, .1*k+.08), .002))
        P += [text('GILDED CO. SHERIFF', .07, .006, 'Enamel_PoliceBlue', (0, -.022, 2.34), .001)]
        add('HeightChart', P, [((-15.96, 0, -35.2), 90)], note='flat on the lobby side wall')
        # shelving units, a cage and a cart
        add('EvidenceShelf', shelves(2.0, .6, 2.2, 5, (0, 0, 0), back=False), [((-13.2, 0, -47.5), 0), ((-HL[1]+.6, -D*2, 6), 90), ((HL[2]-.6, -D*3, -4), -90), ((14.0, 0, -47.5), 0)], box=[2.0, 2.2, .6])
        cage = [lattice(3, 2.3, .09, .006, 'Steel_Wire', -1.0, 0, .05), lattice(3, 2.3, .09, .006, 'Steel_Wire', 1.0, 0, .05)]
        cage += [xform(lattice(2, 2.3, .09, .006, 'Steel_Wire', 0, 0, .05), (s*1.5, 0, 0), (0, 0, 90)) for s in (-1, 1)]
        for x in (-1.5, 1.5):
            for y in (-1, 1): cage.append(cb((.05, .05, 2.4), 'Steel_Galv', (x, y, 1.2), c=.008))
        cage += [cb((3, .05, .05), 'Steel_Galv', (0, y, z), c=.008) for y in (-1, 1) for z in (.05, 1.2, 2.38)] + [cb((.05, 2, .05), 'Steel_Galv', (x, 0, z), c=.008) for x in (-1.5, 1.5) for z in (.05, 2.38)]
        cage += [cb((.14, .05, .18), 'Steel_Galv', (.3, -1.04, 1.2), c=.01), cb((.08, .05, .1), 'Brass', (.3, -1.07, 1.06), c=.015)]
        cage += [cb((1.2, 1.0, .14), 'Wood_Pallet', (-.5, .2, .07), c=.01)] + [p for k in range(14) for p in bag_((-.95+(k % 4)*.3, -.15+(k // 4 % 3)*.2, .14+(k // 12)*.06), R(-10, 10), 1.0)]
        cage += box_(.5, .4, .4, (.8, .4, 0), 8) + box_(.45, .35, .3, (.8, .4, .4), -4)
        add('EvidenceCage', cage, [((-HL[1]+2, -D*2, -10), 90), ((HL[1]-2.2, -D*2, 12), -90)], box=[3, 2.4, 2], note='pit reveal on EXHIBIT B, hugging the riser')
        P = [cb((1.0, .55, .04), 'Steel_Galv', (0, 0, z), c=.01) for z in (.2, .8)] + [cyl('lg', .018, .9, 'Steel_Galv', (x, y, .5), bv=0, n=6) for x in (-.48, .48) for y in (-.25, .25)] + [cyl('wh', .05, .04, 'Rubber', (x, y, .05), (90, 0, 0), bv=.005, n=12) for x in (-.45, .45) for y in (-.22, .22)]
        P += box_(.4, .35, .30, (-.25, 0, .22), 4) + box_(.36, .32, .26, (.25, 0, .22), -6) + bag_((0, 0, .82), 12) + bag_((.2, .05, .82), -20) + box_(.3, .3, .2, (-.3, 0, .82), 0)
        P += [tube('hd', [(-.5, 0, .82), (-.62, 0, .95), (-.62, 0, 1.0)], .015, 'Steel_Galv', 6)]
        add('EvidenceCart', P, [((-5.6, 0, -34.2), 200)], box=[1.1, 1.0, .6], note='replaces LT1 Trolley spot')
        # police tape on stanchions, and a loose run of tape for the pit
        P = [cyl('b', .16, .04, 'Hazard_Black', (0, 0, .02), bv=.01, n=16), cyl('p', .03, .95, 'Enamel_Safety', (0, 0, .5), bv=.004, n=10), sphere('t', .045, 'Enamel_Safety', (0, 0, .98), u=10, v=6)]
        pts = [(-.04-2.2*i/12, 0, .88-.10*math.sin(math.pi*i/12)) for i in range(13)]; V = []
        for i, p in enumerate(pts): V += [(p[0], .004*math.sin(i*1.7), p[2]+.04), (p[0], -.004*math.sin(i*1.7), p[2]-.04)]
        P += [raw(V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(12)], 'Plastic_Tape', 0), raw([(x, y+.002, z) for x, y, z in V], [(2*i+1, 2*i+3, 2*i+2, 2*i) for i in range(12)], 'Plastic_Tape', 0)]
        add('TapePost', P, [((-14.6, 0, -43.1), 0), ((-14.6, 0, -39.9), 0), ((-2.2, -D, -HL[0]+3.2), 90), ((4.6, -D*3, 3.0), 0)], note='tape runs 2.2 m to its -x (Blender +x); chain posts like LT1 Post/Rope')
        # patrol beacons (wall-mounted, rotate the dome in game) and their lights
        P = [cb((.30, .18, .22), 'SteelDark', (0, -.09, 0), c=.03, hide='+y'), cyl('base', .16, .06, 'Chrome', (0, -.22, .12), bv=.01, n=16)]
        P += [lathe('dome', [(.15, .15), (.15, .30), (.12, .40), (.06, .45), (0, .46)], 'Glow_PatrolRed', (0, -.22, 0), n=16), cb((.30, .012, .14), 'Chrome', (0, -.22, .26), c=0)]
        add('Beacon_Red', P, [((x, 9.0, H-.05), 180) for x in (-20, 4)] + [((H-.05, 9.0, z), -90) for z in (-12, 20)], note='rotate child mesh about local Y for a strobe; point light #FF2238')
        P = [cb((.30, .18, .22), 'SteelDark', (0, -.09, 0), c=.03, hide='+y'), cyl('base', .16, .06, 'Chrome', (0, -.22, .12), bv=.01, n=16), lathe('dome', [(.15, .15), (.15, .30), (.12, .40), (.06, .45), (0, .46)], 'Glow_PatrolBlue', (0, -.22, 0), n=16), cb((.30, .012, .14), 'Chrome', (0, -.22, .26), c=0)]
        add('Beacon_Blue', P, [((x, 9.0, H-.05), 180) for x in (-4, 20)] + [((-H+.05, 9.0, z), 90) for z in (-12, 20)], note='point light #2C66FF')
        # corkboard with red string
        P = [panel(2.2, 1.3, .03, 'Wood_Oak', (0, 0, 0), c=.015), panel(2.08, 1.18, .02, 'Cork', (0, -.03, 0), c=.006, side=False)]
        pins = []
        for k in range(9):
            x, z = R(-.9, .9), R(-.45, .45); w_, h_ = R(.16, .26), R(.18, .30); P += [panel(w_, h_, .004, random.choice(('Paper', 'Paper_Old', 'Paper_Manila')), (x, -.052, z), (0, R(-6, 6), 0), c=0), panel(w_*.6, h_*.45, .002, 'Fabric_Grey', (x, -.056, z+h_*.12), c=0)]; pins.append((x, z+h_*.4))
            P.append(sphere('pin', .014, 'Plastic_Red', (x, -.065, z+h_*.4), u=8, v=4))
        for a, b in zip(pins, pins[1:]+pins[:1]): P.append(tube('str', [(a[0], -.066, a[1]), (b[0], -.066, b[1])], .004, 'Plastic_Red', 4))
        P += [text('WANTED', .10, .008, 'Ink', (0, -.055, .52), .002)]
        add('Corkboard', P, [((-15.95, 1.8, -44.2), 90)], note='wall-mounted, origin at its centre')
        # holding bench and a filing cabinet
        P = [cb((2.2, .45, .05), 'Steel_Galv', (0, -.25, .46), c=.01), cb((2.2, .04, .5), 'Steel_Galv', (0, -.02, .7), c=.01)] + [cb((.05, .4, .44), 'Steel_Galv', (x, -.22, .23), c=.008) for x in (-1, 0, 1)] + [lathe_ring('cuff', .045, .009, 'Chrome', (x, -.06, .8), (90, 0, 0), 14, 6, (1, 1, 1)) for x in (-.5, .5)]
        add('Bench', P, [((-15.95, 0, -38.6), 90)], box=[2.2, .9, .5], boxc=[0, .45, .25])
        P = [cb((.48, .65, 1.4), 'Enamel_InstitutionDark', (0, 0, .7), c=.015)]
        for k in range(4):
            z = .17+k*.34; o = .30 if k == 1 else 0; P += [cb((.44, .03, .30), 'Enamel_Institution', (0, -.335-o, z), c=.01), cb((.14, .03, .03), 'Steel_Galv', (0, -.36-o, z+.05), c=.008), panel(.10, .05, .004, 'Paper_Manila', (0, -.352-o, z+.10), c=.002)]
        P += [cb((.40, .3, .26), 'Enamel_InstitutionDark', (0, -.47, .48), c=.005, hide='+z')] + [cb((.02, .24, .22), random.choice(('Paper_Manila', 'Paper', 'Paper_Old')), (-.15+k*.05, -.47, .50), (R(-6, 6), 0, 0), c=.003) for k in range(7)]
        add('FileCabinet', P, [((15.4, 0, -44.0), -90), ((-HL[2]+.5, -D*3, 8), 90), ((-HL[2]+.5, -D*3, 7.4), 90)], box=[.5, 1.4, .7])
        # the sheriff's cruiser, nose in at the dock
        add('Cruiser', cruiser(), [((-11.2, 0, -35.6), 152)], box=[2.0, 1.6, 4.9], note='hero vehicle; light bar lights #FF2238 / #2C66FF')
        return S, w1_lights(L)

def w1_lights(L):
    D = L['drop']; HL = L['half']; out = []
    for x in (-20, 4): out.append({'pos': [x, 9.1, H-.5], 'color': '#FF2238', 'intensity': 14, 'range': 9, 'type': 'Point', 'strobe': True})
    for x in (-4, 20): out.append({'pos': [x, 9.1, H-.5], 'color': '#2C66FF', 'intensity': 14, 'range': 9, 'type': 'Point', 'strobe': True})
    for z in (-12, 20): out.append({'pos': [H-.5, 9.1, z], 'color': '#FF2238', 'intensity': 14, 'range': 9, 'type': 'Point', 'strobe': True}); out.append({'pos': [-H+.5, 9.1, z], 'color': '#2C66FF', 'intensity': 14, 'range': 9, 'type': 'Point', 'strobe': True})
    out.append({'pos': [-10.9, 1.7, -36.2], 'color': '#FF2238', 'intensity': 6, 'range': 5, 'type': 'Point', 'strobe': True}); out.append({'pos': [-11.5, 1.7, -35.0], 'color': '#2C66FF', 'intensity': 6, 'range': 5, 'type': 'Point', 'strobe': True})
    for x, z in ((-16, -16), (16, -16), (-16, 16), (16, 16), (0, 0)): out.append({'pos': [x, 11.5, z], 'color': '#CFE6FF', 'intensity': 70, 'range': 24, 'type': 'Point'})
    return out

def wheel(r=.34, w=.24, loc=(0, 0, 0), hub='Steel_Galv', tyre='Rubber', side=1):
    """Wheel on the X axis (axle along X); side=1 shows its face at +X."""
    P = [lathe('ty', [(r*.62, -w/2), (r*.92, -w/2), (r, -w*.36), (r, w*.36), (r*.92, w/2), (r*.62, w/2), (r*.62, -w/2)], tyre, n=24, angle=40), lathe('hb', [(r*.64, w*.42), (r*.52, w*.46), (r*.20, w*.50), (0, w*.52)], hub, n=16, angle=40), lathe('hb', [(r*.64, -w*.42), (r*.52, -w*.46), (r*.20, -w*.50), (0, -w*.52)], hub, n=16, angle=40)]
    for o in P: o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Y'))
    return turn(P, loc)
def cruiser():
    """Stylised sheriff's sedan: black ends, cream doors, push bar, light bar. Long axis along Y (front at -Y), origin on the ground."""
    P = []; L_, W_ = 4.9, 1.84; zb = .34
    def slab(y0, y1, prof, m, w=W_, bv=.05):
        o = prism('s', prof, w, m, bv=bv, seg=2); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z')); return clip(o, f'y{y1}' if y1 > 0 else f'y-{abs(y1)}', f'y{y0}' if y0 > 0 else f'y-{abs(y0)}') if False else o
    lower = [(-L_/2, zb), (-L_/2, .74), (-L_/2+.10, .84), (-1.15, .88), (1.3, .90), (L_/2-.08, .86), (L_/2, .76), (L_/2, zb)]
    for y0, y1, m in ((-L_/2-.1, -1.05, 'Plastic_Black'), (-1.05, 1.15, 'Enamel_Cream'), (1.15, L_/2+.1, 'Plastic_Black')):
        q = [(y, z) for y, z in lower]; o = prism('lb', q, W_, m, bv=.06, seg=2); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))
        bm = bmesh.new(); bm.from_mesh(o.data)
        for co, no in (((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))): bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), dist=1e-5, plane_co=co, plane_no=no, clear_outer=True)
        bm.to_mesh(o.data); bm.free(); P.append(o)
    cab = [(-.95, .86), (-.50, 1.36), (.80, 1.38), (1.30, .88)]
    o = prism('cab', cab, W_-.22, 'Plastic_Black', bv=.05, seg=2); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z')); P.append(o)
    o = prism('roof', [(-.46, 1.36), (.76, 1.38), (.74, 1.42), (-.44, 1.40)], W_-.30, 'Enamel_Cream', bv=.02, seg=1); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z')); P.append(o)
    for s in (-1, 1):
        gl = [(-.86, .92), (-.48, 1.30), (.76, 1.32), (1.20, .92)]
        P.append(raw([(s*((W_-.22)/2+.004-.0*(z-.9)), y, z) for y, z in gl], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'Screen_Dark')); P.append(cb((.03, .06, .44), 'Plastic_Black', (s*((W_-.22)/2+.01), .18, 1.11), c=.01))
        P += turn([text('SHERIFF', .17, .01, 'Gold', (0, -.003, 0), .002)], (s*(W_/2+.012), .05, .58), (0, 0, 90 if s > 0 else -90))
        P += [cb((.012, 2.0, .04), 'Gold', (s*(W_/2+.008), .05, .78), c=.002), cb((.02, .16, .03), 'Chrome', (s*(W_/2+.01), -.35, .74), c=.006), cb((.02, .16, .03), 'Chrome', (s*(W_/2+.01), .55, .74), c=.006)]
        for y in (-1.5, 1.45):
            P += wheel(.36, .26, (s*(W_/2-.10), y, .36))
            P.append(xform(arc([(.40, -.0), (.40, -.03), (.44, -.03), (.44, 0)], 'Plastic_Black', 0, 180, 14), (s*(W_/2+.0), y, .34), (0, 0, 90 if s > 0 else -90)))
    P += [raw([(-(W_-.26)/2, -.93, .90), ((W_-.26)/2, -.93, .90), ((W_-.30)/2, -.50, 1.34), (-(W_-.30)/2, -.50, 1.34)], [(0, 1, 2, 3)], 'Screen_Dark'), raw([(-(W_-.26)/2, 1.28, .90), ((W_-.26)/2, 1.28, .90), ((W_-.30)/2, .80, 1.36), (-(W_-.30)/2, .80, 1.36)], [(3, 2, 1, 0)], 'Screen_Dark')]
    P += [cb((1.5, .30, .12), 'Chrome', (0, .1, 1.48), c=.04), cb((.68, .26, .14), 'Glow_PatrolRed', (-.38, .1, 1.56), c=.05), cb((.68, .26, .14), 'Glow_PatrolBlue', (.38, .1, 1.56), c=.05)]
    P += [cb((.34, .04, .14), 'Glow_Headlight', (s*.64, -L_/2-.005, .70), c=.03) for s in (-1, 1)] + [cb((.40, .04, .12), 'Glow_TailRed', (s*.62, L_/2+.005, .74), c=.03) for s in (-1, 1)]
    P += [cb((.70, .04, .16), 'Chrome', (0, -L_/2-.01, .66), c=.02)] + [cb((W_+.04, .14, .14), 'Plastic_Black', (0, y, .44), c=.04) for y in (-L_/2-.02, L_/2+.02)]
    P += [cb((1.30, .07, .07), 'Plastic_Black', (0, -L_/2-.30, z), c=.025) for z in (.46, .80)] + [cb((.07, .30, .50), 'Plastic_Black', (s*.42, -L_/2-.16, .62), c=.025) for s in (-1, 1)]
    for s in (-1, 1):
        star = [(math.cos(math.radians(90+i*36))*(.15 if i % 2 == 0 else .07), math.sin(math.radians(90+i*36))*(.15 if i % 2 == 0 else .07)) for i in range(10)]
        o = plate(star, .01, 'Gold', c=.003); o.data.transform(Matrix.Rotation(math.radians(90 if s > 0 else -90), 4, 'Z')); o.data.transform(Matrix.Translation((s*(W_/2+.014), -.62, .60))); P.append(o)
    return turn(P, (0, 0, 0), (0, 0, 180))
