"""W3 The Lucky Lagoon: a casino's count room, open to the floor. Miami-deco: lacquered purple, aqua fins, scallop-shell
arches, eyebrow ledges, aquarium portholes, chaser bulbs and magenta/cyan neon. Levels: THE FLOOR (slot banks), HIGH LIMIT
(tufted velvet), WHALE ROOM (a whale in an aquarium), THE HOUSE (a wall of chip racks), THE HOUSE ALWAYS WINS (card suits)."""
from wings import *

LAMPS = {'bay': {'color': '#FF7AD8', 'intensity': 5.0, 'range': 6, 'note': 'fan sconces at (+-1.8, 7.8, .75) in each bay'},
         'hall': {'color': '#C08CFF'}, 'lobby': {'color': '#FFE2C0'}, 'key': {'color': '#E8C8FF'}}

def shell(R, d, m1, m2, n=9, loc=(0, 0, 0), rim='Gold'):
    """Scallop shell: alternating fluted wedges in two colours with a gold scalloped rim."""
    P = [wedge(.05, R*.98, k*180/n+1, (k+1)*180/n-1, d*(1.0 if k % 2 else .7), m1 if k % 2 else m2, 3, loc, c=.03) for k in range(n)]
    P += [arc([(R*.98, -.0), (R*.98, -d*1.05), (R+.04, -d*1.1), (R+.09, -d*.9), (R+.09, 0)], rim, 0, 180, 36, loc)]
    P += [disc(R*.16, d*1.2, rim, loc, n=12, c=.02)]
    return P
def chips(n, r, h, m, loc, rz=0):
    """A stack of n casino chips, edge stripes in white."""
    P = [cyl('ch', r, h*n, m, (0, 0, h*n/2), bv=.003, n=16)] + [cyl('cs', r+.001, h*.3, 'Plastic_White', (0, 0, h*(k+.5)), bv=0, n=16) for k in range(0, n, 3)]
    return turn(P, loc, (0, 0, rz))
def slot(loc=(0, 0, 0), rz=0, hue='Plastic_Red', seat=False):
    """Upright slot machine, ~0.9 wide, 1.95 tall, front at -Y."""
    P = [cb((.86, .66, .72), 'Enamel_LagoonDeep', (0, 0, .36), c=.03), cb((.82, .55, .9), hue, (0, .04, 1.16), c=.05), cb((.80, .1, .30), 'Chrome', (0, -.30, .80), (-25, 0, 0), c=.03)]
    P += [cb((.62, .05, .34), 'Screen_Dark', (0, -.23, 1.22), c=.03)] + [cb((.17, .02, .26), 'Plastic_White', (x, -.26, 1.22), c=.02) for x in (-.2, 0, .2)] + [text('7', .14, .01, 'Plastic_Red', (x, -.272, 1.22), .002) for x in (-.2, .2)] + [text('$', .14, .01, 'Plastic_Green', (0, -.272, 1.22), .002)]
    P += [cb((.84, .5, .44), 'Enamel_Lagoon', (0, .06, 1.83), c=.06), cb((.70, .03, .28), 'Glow_Magenta' if hue != 'Plastic_Blue' else 'Glow_Cyan', (0, -.20, 1.83), c=.03), text('LUCKY', .10, .012, 'Gold', (0, -.22, 1.83), .002)]
    P += [stud(.035, 'Glow_Bulb', (x, -.20, z), n=6, h=1) for x in (-.39, .39) for z in (1.66, 1.75, 1.84, 1.93, 2.0)]
    P += [cyl('lv', .018, .42, 'Chrome', (.47, .0, 1.3), bv=0, n=8), sphere('kn', .05, 'Plastic_Red', (.47, .0, 1.53), u=12, v=8), cb((.06, .1, .1), 'Chrome', (.45, 0, 1.12), c=.02)]
    P += [cb((.5, .02, .08), 'Gold', (0, -.33, .55), c=.01), cb((.30, .1, .06), 'Chrome', (0, -.28, .44), c=.02)]
    if seat: P += [cyl('st', .03, .55, 'Chrome', (0, -.75, .3), bv=0, n=8), cyl('sb', .2, .02, 'Chrome', (0, -.75, .02), bv=.005, n=14), lathe('ss', [(0, .58), (.2, .58), (.22, .64), (.2, .70), (0, .72)], 'Velvet_Red', (0, -.75, 0), n=16)]
    return turn(P, loc, (0, 0, rz))
def neon_box(w, h, r, m, loc=(0, 0, 0), y=0):
    x0, x1, z0, z1 = -w/2, w/2, -h/2, h/2; return turn([neon([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), (x0, y, z0+.001)], r, m, 8, 0)], loc)
def carpet(m_bg, motifs, size=2, up=0):
    """Casino carpet tile: base plus flat motif inlays clipped to the tile."""
    P = [tile(0, 0, size, size, m_bg, up, .003)]
    for pts, m in motifs:
        q = clip_poly(pts, -size/2+.003, size/2-.003, -size/2+.003, size/2-.003)
        if len(q) >= 3: P.append(inlay(q, m, up+.002, .002, .01))
    return P
def circ(cx, cy, r, n=16, a0=0): return [(cx+r*math.cos(a0+2*math.pi*i/n), cy+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)]
def ringpoly(cx, cy, r0, r1, n=16):
    """Annulus split into quads (each is a convex polygon) for inlay."""
    return [[(cx+r1*math.cos(2*math.pi*i/n), cy+r1*math.sin(2*math.pi*i/n)), (cx+r1*math.cos(2*math.pi*(i+1)/n), cy+r1*math.sin(2*math.pi*(i+1)/n)), (cx+r0*math.cos(2*math.pi*(i+1)/n), cy+r0*math.sin(2*math.pi*(i+1)/n)), (cx+r0*math.cos(2*math.pi*i/n), cy+r0*math.sin(2*math.pi*i/n))] for i in range(n)]

def register(L):
    D = L['drop']; F = L['floor']

    @piece('WallBay', .8, 22, WT)
    def wallbay():
        P = [mould([(.10, 0), (-.14, 0), (-.14, .72), (-.10, .78), (.0, .80)], 8, 'Enamel_LagoonDeep'), mould([(-.14, .70), (-.16, .70), (-.16, .78), (-.12, .80)], 8, 'Gold')]
        P += [field(8, 8.6, 'Enamel_Lagoon', (0, .03, .8), edge=.3)]
        for x in (-3.0, -2.5, 2.5, 3.0): P.append(cb((.05, .05, 4.4), 'Gold', (x, -.0, 3.0), c=.012, hide='+y'))
        # scallop-shell arch with neon outline over a glowing aquarium niche
        R = 2.0; Z = 5.2
        P += [plate([(-1.7, 1.4), (1.7, 1.4), (1.7, Z), (-1.7, Z)], .05, 'Enamel_LagoonDeep', c=.02)] + shell(R-.3, .16, 'Enamel_Aqua', 'Enamel_Lagoon', 11, (0, -.05, Z))
        P += [neon([(R*math.cos(math.radians(a)), -.32, Z+R*math.sin(math.radians(a))) for a in range(0, 181, 10)], .035, 'Glow_Magenta', 8, 0)] + [neon([(s*R, -.32, Z), (s*R, -.32, 1.4)], .035, 'Glow_Magenta', 8, 0) for s in (-1, 1)]
        P += [plate([(-1.5, 1.6), (1.5, 1.6), (1.5, 5.15), (-1.5, 5.15)], .02, 'Enamel_AquaGlow', (0, -.05, 0), c=.01, side=False)]
        for k in range(5): P.append(plate([(-.24, 0), (.0, .12), (.2, .04), (.32, .12), (.3, -.12), (.2, -.04), (.0, -.12)], .02, 'Enamel_LagoonDeep', (-1.0+k*.52, -.07, 2.0+(k % 3)*.9), (0, 0, 0), c=.008))
        P += [disc(.025+.015*(k % 3), .005, 'Plastic_White', (-1.2+k*.45, -.072, 2.4+(k*5 % 7)*.35), n=8, c=.002, side=False) for k in range(6)]
        P += [plate([(-1.6, 0), (1.6, 0), (1.6, .3), (-1.6, .3)], .12, 'Gold', (0, 0, 1.25), c=.03), plate([(-1.62, 0), (1.62, 0), (1.66, .06), (-1.66, .06)], .16, 'Enamel_Cream', (0, 0, 1.52), c=.02)]
        # Miami fins at the pilasters with a cyan slot of neon between them
        for s in (-1, 1):
            sh = '+x' if s > 0 else '-x'; P += [cb((.62, .3, .8), 'Enamel_LagoonDeep', (s*(4-.31), -.15, .4), c=.03, hide='+y', sharp=sh)]
            for k, (x, d) in enumerate(((.10, .44), (.30, .36), (.50, .28))): P.append(cb((.10, d, 8.6), 'Enamel_Cream' if k != 1 else 'Enamel_Aqua', (s*(4-x), -d/2, 5.1), c=.03, hide='+y'))
            P += [cb((.04, .04, 8.4), 'Glow_Cyan', (s*(4-.20), -.12, 5.1), c=.01), cb((.04, .04, 8.4), 'Glow_Cyan', (s*(4-.40), -.10, 5.1), c=.01)]
            P += [cb((.66, .5, .3), 'Gold', (s*(4-.33), -.25, 9.55), c=.04, hide='+y', sharp=sh)]
        # eyebrow ledge with neon under it, portholes with fish, chaser bulbs
        P += [mould([(.1, 9.40), (-.80, 9.40), (-.86, 9.46), (-.86, 9.58), (-.80, 9.64), (.1, 9.64)], 8, 'Enamel_Cream'), mould([(-.70, 9.39), (-.70, 9.36), (-.66, 9.36), (-.66, 9.39)], 8, 'Glow_Magenta')]
        for x in (-2.4, 0, 2.4):
            P += [ring(.48, .62, .14, 'Gold', (x, 0, 10.6), n=28), disc(.48, .02, 'Glow_Cyan', (x, .04, 10.6), n=24, c=.005, side=False), plate([(-.24, 0), (-.06, .12), (.16, .06), (.26, .14), (.24, -.12), (.16, -.06), (-.06, -.12)], .01, 'Enamel_LagoonDeep', (x+.05, .02, 10.55), c=.005)]
            P += [disc(.03, .005, 'Plastic_White', (x-.2+.1*k, .015, 10.75+.08*k), n=8, c=.002, side=False) for k in range(3)]
        P += [field(8, 1.6, 'Enamel_LagoonDeep', (0, .02, 9.64), edge=.2)]
        P += [mould([(.1, 11.30), (-.30, 11.30), (-.36, 11.36), (-.36, 11.70), (-.30, 11.76), (.1, 11.76)], 8, 'Enamel_Lagoon'), mould([(-.36, 11.40), (-.40, 11.40), (-.40, 11.66), (-.36, 11.66)], 8, 'Gold')]
        P += bulbs([-3.8+k*.4 for k in range(20)], 11.53, .05, 'Glow_Bulb', -.40)
        P += [field(8, 1.24, 'Enamel_Lagoon', (0, .02, 11.76), edge=.2)] + [mould([(.1, 12.6), (-.2, 12.6), (-.2, 13.0)], 8, 'Gold')]
        for s in (-1.8, 1.8):   # fan sconces
            P += [wedge(.05, .34, 20, 160, .10, 'Gold', 6, (s, 0, 7.6), c=.02), wedge(.04, .26, 30, 150, .16, 'Glow_Bulb', 5, (s, 0, 7.62), c=.03), cb((.1, .12, .3), 'Gold', (s, -.06, 7.45), c=.02, hide='+y')]
        return P

    @piece('Header', .8, 22, HT)
    def header():
        P = [mould([(.70, 7.40), (.70, 6.50), (-.90, 6.50), (-.96, 6.56), (-.96, 7.30), (-.90, 7.40), (-.2, 7.40)], 4, 'Enamel_LagoonDeep')]
        P += bulbs([-1.8+k*.4 for k in range(10)], 6.62, .06, 'Glow_Bulb', -.96) + bulbs([-1.8+k*.4 for k in range(10)], 7.28, .06, 'Glow_Bulb', -.96)
        P += [mould([(-.96, 6.90), (-1.0, 6.90), (-1.0, 7.0), (-.96, 7.0)], 4, 'Glow_Magenta'), mould([(-.90, 6.50), (-.90, 6.47), (-.86, 6.47), (-.86, 6.50)], 4, 'Glow_Cyan')]
        P += [mould([(-.2, 7.40), (-.2, 7.6), (.1, 7.6)], 4, 'Gold'), field(4, 1.8, 'Enamel_Lagoon', (0, .02, 7.6), edge=.2)] + shell(1.3, .12, 'Enamel_Aqua', 'Enamel_LagoonDeep', 9, (0, -.0, 7.65))
        P += [mould([(.1, 9.40), (-.80, 9.40), (-.86, 9.46), (-.86, 9.58), (-.80, 9.64), (.1, 9.64)], 4, 'Enamel_Cream'), mould([(-.70, 9.39), (-.70, 9.36), (-.66, 9.36), (-.66, 9.39)], 4, 'Glow_Magenta'), field(4, 1.66, 'Enamel_LagoonDeep', (0, .02, 9.64), edge=.2)]
        P += [ring(.48, .62, .14, 'Gold', (0, 0, 10.6), n=28), disc(.48, .02, 'Glow_Cyan', (0, .04, 10.6), n=24, c=.005, side=False)]
        P += [mould([(.1, 11.30), (-.30, 11.30), (-.36, 11.36), (-.36, 11.70), (-.30, 11.76), (.1, 11.76)], 4, 'Enamel_Lagoon'), mould([(-.36, 11.40), (-.40, 11.40), (-.40, 11.66), (-.36, 11.66)], 4, 'Gold')] + bulbs([-1.8+k*.4 for k in range(10)], 11.53, .05, 'Glow_Bulb', -.40)
        P += [field(4, 1.24, 'Enamel_Lagoon', (0, .02, 11.76), edge=.2), mould([(.1, 12.6), (-.2, 12.6), (-.2, 13.0)], 4, 'Gold')]
        return P

    @piece('Ceiling', .5, 18, CT)
    def ceiling():
        """Stepped purple coffer, magenta cove light on the first step, gold sunburst rosette with a bulb."""
        P = [square_([(2, -.06), (1.72, -.06), (1.72, .10)], 'Enamel_LagoonDeep'), square_([(1.72, .10), (1.60, .10), (1.60, .14)], 'Gold'), square_([(1.60, .14), (1.36, .14), (1.36, .30)], 'Enamel_Lagoon'), square_([(1.36, .30), (0.0, .30)], 'Enamel_LagoonDeep')]
        P += [square_([(1.66, .095), (1.62, .095), (1.62, .11)], 'Glow_Magenta')]
        P += [xform(plate([(.12, -.04), (.62, -.10), (.70, 0), (.62, .10), (.12, .04)], .05, 'Gold', c=.012), (0, 0, .30), (90, 0, 22.5*k)) for k in range(16)]
        P += [xform(disc(.16, .08, 'Gold', n=16, c=.03), (0, 0, .30), (90, 0, 0)), sphere('bl', .09, 'Glow_Bulb', (0, 0, .2), u=12, v=8)]
        return P

    @piece('LobbyWall', .6, 24, HT, ground=0)
    def lobbywall():
        P = [mould([(.1, 0), (-.10, 0), (-.10, .16), (-.06, .2), (0, .2)], 4, 'Enamel_LagoonDeep'), field(4, 1.0, 'Enamel_Lagoon', (0, .03, .2), edge=.15), mould([(0, 1.2), (-.06, 1.2), (-.08, 1.24), (-.08, 1.3), (-.04, 1.34), (0, 1.34)], 4, 'Gold')]
        P += [field(4, 3.5, 'Gold', (0, .03, 1.34), edge=.15)] + [plate(rect(1.78, 3.3, x, 3.09), .03, 'Chrome_Smoke', c=.008, side=False) for x in (-.9, .9)]
        P += [mould([(.03, 4.84), (-.05, 4.86), (-.07, 4.9), (-.07, 4.96), (0, 5.0)], 4, 'Gold'), mould([(0, 5.0), (0, 5.5)], 4, 'Enamel_Lagoon'), mould([(0, 5.5), (-.10, 5.5), (-.10, 5.56), (0, 5.56)], 4, 'Glow_Magenta'), mould([(0, 5.56), (-.18, 5.6), (-.24, 5.7), (-.24, 6.5)], 4, 'Enamel_LagoonDeep')]
        for x in (-1.5, -.5, .5, 1.5): P.append(plate([(-.18, 0), (0, .16), (.18, 0), (0, .32)][::1], .03, 'Gold', (x, 0, 5.1), c=.01))
        for s in (-1, 1): P += [cb((.20, .12, 6.5), 'Enamel_Cream', (s*1.90, -.06, 3.25), c=.02, hide='+y', sharp='+x' if s > 0 else '-x'), cb((.04, .04, 5.0), 'Glow_Cyan', (s*1.86, -.13, 3.3), c=.01)]
        return P

    @piece('LobbyCeil', .4, 16, LCT)
    def lobbyceil():
        P = [square_([(2, 0), (1.9, 0), (1.9, .06)], 'Gold'), square_([(1.9, .06), (1.5, .06), (1.5, .24)], 'Enamel_LagoonDeep'), square_([(1.5, .24), (0, .24)], 'Chrome_Smoke')]
        P += [square_([(1.56, .07), (1.52, .07), (1.52, .09)], 'Glow_Cyan')] + [sphere('b', .06, 'Glow_Bulb', (x, y, .22), u=10, v=6) for x in (-.75, .75) for y in (-.75, .75)] + [xform(ring(.07, .10, .02, 'Gold', n=12), (x, y, .24), (90, 0, 0)) for x in (-.75, .75) for y in (-.75, .75)]
        return P

    @piece('FloorLobby', .25, 16, FT(2), floor=.7)
    def floorlobby():
        """Count-room carpet: plum ground, a teal ring and a gold star in every half metre, pink dots between."""
        M = []
        for cx in (-.5, .5):
            for cy in (-.5, .5):
                M += [(circ(cx, cy, .26, 14), 'Fabric_CarpetTeal'), (circ(cx, cy, .20, 14), 'Fabric_Carpet'), ([(cx+math.cos(math.radians(90+i*36))*(.15 if i % 2 == 0 else .065), cy+math.sin(math.radians(90+i*36))*(.15 if i % 2 == 0 else .065)) for i in range(10)], 'Fabric_CarpetGold')]
        for cx, cy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)): M += [(circ(cx, cy, .07, 10), 'Fabric_CarpetPink')]
        return carpet('Fabric_Carpet', M)

    @piece('Rail', .25, 22, ((2, 0, 0), (-2, 0, 0)))
    def rail():
        P = []
        for s in (-1, 1): P += [lathe('p', [(0, 0), (.09, 0), (.09, .03), (.05, .06), (.03, .12), (.03, .88), (.05, .9), (.05, .96), (0, .98)], 'Gold', (s*.92, 0, 0), n=16)]
        P += [mould([(.0, .95), (-.05, .97), (-.06, 1.0), (-.05, 1.03), (0, 1.05), (.05, 1.03), (.06, 1.0), (.05, .97), (0, .95)], 2, 'Chrome', ang=180), panel(1.7, .62, .02, 'Velvet_Purple', (0, .01, .48), c=.01), panel(1.7, .62, .02, 'Velvet_Purple', (0, .01, .48), (0, 0, 180), c=.01)]
        P += [cb((1.76, .04, .03), 'Gold', (0, 0, z), c=.008) for z in (.16, .80)] + [cb((2, .03, .025), 'Glow_Magenta', (0, 0, .06), c=.008)]
        return P

    # ------------------------------------------------------------ levels
    @piece('Riser0', .4, 24, RT)     # THE FLOOR: banks of slot machines
    def riser0():
        P = [field(2, D, 'Enamel_LagoonDeep', (0, .74, 0), edge=.2), raw([(-1, -.02, .01), (1, -.02, .01), (1, .74, .01), (-1, .74, .01)], [(0, 1, 2, 3)], 'Fabric_Carpet')]
        P += slot((-.5, .38, 0), 0, 'Plastic_Red') + slot((.5, .38, 0), 0, 'Plastic_Blue')
        P += [cb((2, .8, .4), 'Enamel_Lagoon', (0, .33, 2.62), c=.03, hide='+x -x'), cb((2, .04, .3), 'Glow_Magenta', (0, -.08, 2.62), c=.01, hide='+x -x'), text('JACKPOT', .2, .015, 'Gold', (0, -.11, 2.62), .003)]
        P += [field(2, D-2.82, 'Enamel_Lagoon', (0, .02, 2.82), edge=.15)] + bulbs([-.9+k*.2 for k in range(10)], 3.3, .045, 'Glow_Bulb', -.02)
        P += coping(D, [[(.02, -.44), (-.10, -.42), (-.12, -.38), (-.12, -.01), (-.10, .012), (.16, .012)], [(-.122, -.30), (-.124, -.30), (-.124, -.24), (-.122, -.24)]], ['Gold', 'Glow_Cyan'])
        return P

    @piece('Riser1', .4, 24, RT)     # HIGH LIMIT: tufted velvet in gold frames
    def riser1():
        P = [mould([(.06, 0), (-.08, 0), (-.08, .28), (-.04, .32), (.06, .32)], 2, 'Enamel_LagoonDeep'), field(2, D-.32, 'Gold', (0, .08, .32), edge=.2)]
        for x in (-.5, .5):
            P += [plate(cut(.92, D-.92, .12, x, D/2+.02), .06, 'Velvet_Purple', (0, .08, 0), c=.05)]
            for i in range(3):
                for j in range(6): P.append(stud(.025, 'Gold', (x-.28+i*.28+(.14 if j % 2 else 0)*(i < 2), .015, .7+j*.45), n=6))
        P += [mould([(.06, D-.56), (-.06, D-.54), (-.08, D-.48), (-.08, D-.42), (.0, D-.38)], 2, 'Gold'), field(2, .38, 'Enamel_Lagoon', (0, .02, D-.38), edge=.1)]
        P += coping(D, [[(.0, -.24), (-.10, -.22), (-.12, -.16), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Gold'])
        return P

    @piece('Riser2', .4, 24, RT)     # WHALE ROOM: a lit aquarium with a whale going past
    def riser2():
        P = [mould([(.06, 0), (-.10, 0), (-.10, .5), (-.06, .56), (.06, .56)], 2, 'Enamel_LagoonDeep'), field(2, D-.56, 'Enamel_LagoonDeep', (0, .40, .56), edge=.2)]
        P += [plate(rect(2.0, D-1.2, 0, D/2+.05), .02, 'Glow_Cyan', (0, .38, 0), c=.005, side=False)]
        wh = [(-1.4, .0), (-1.0, -.32), (-.2, -.44), (.6, -.30), (1.0, -.10), (1.25, .12), (1.45, .30), (1.30, .02), (1.50, -.24), (1.10, -.06), (.7, .14), (0, .30), (-.8, .26), (-1.3, .14)]
        P.append(clip(plate([(x, z) for x, z in wh], .03, 'Enamel_LagoonDeep', (-.3, .34, D/2+.1), c=.01), 'x1', 'x-1'))
        P.append(clip(plate([(x, z) for x, z in wh], .03, 'Enamel_LagoonDeep', (1.7, .34, D/2+.1), c=.01), 'x1', 'x-1'))
        P += [disc(.03+.02*(k % 3), .005, 'Plastic_White', (-.8+k*.37, .335, 1.2+(k*7 % 5)*.45), n=8, c=.002, side=False) for k in range(5)]
        for k in range(7): x = -1+2*k/6; P.append(plate([(x-.08, .56), (x+.08, .56), (x+.03, .56+.3+.2*(k % 2)), (x-.03, .56+.3+.2*(k % 2))], .03, 'Plastic_Green', (0, .36, 0), c=.01))
        P += [cb((2, .42, .12), 'Gold', (0, .19, .62), c=.02, hide='+x -x'), cb((2, .42, .12), 'Gold', (0, .19, D-.62), c=.02, hide='+x -x')] + [cb((.1, .42, D-1.36), 'Gold', (s*.95, .19, D/2), c=.02) for s in (-1, 1)]
        P += [field(2, .56, 'Enamel_Lagoon', (0, .02, D-.56), edge=.1), raw([(-1, .4, D-.56), (1, .4, D-.56), (1, .02, D-.56), (-1, .02, D-.56)], [(0, 1, 2, 3)], 'Enamel_LagoonDeep')]
        P += coping(D, [[(.0, -.24), (-.10, -.22), (-.12, -.16), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Enamel_Cream'])
        return P

    @piece('Riser3', .45, 24, RT)    # THE HOUSE: the wall of chip racks
    def riser3():
        P = [field(2, D, 'Enamel_LagoonDeep', (0, .42, 0), edge=.2), raw([(-1, -.02, .01), (1, -.02, .01), (1, .42, .01), (-1, .42, .01)], [(0, 1, 2, 3)], 'Wood_Gloss')]
        cols = ('Plastic_Red', 'Plastic_Green', 'Plastic_Black', 'Plastic_Purple', 'Plastic_Blue', 'Plastic_White', 'Plastic_Yellow')
        for j in range(4):
            z = .1+j*.92; P += [cb((2, .44, .05), 'Wood_Gloss', (0, .2, z), c=.01, hide='+x -x'), cb((2, .02, .06), 'Gold', (0, -.02, z), c=.005, hide='+x -x')]
            for i in range(8):
                x = -.875+i*.25; n = 16+((i*7+j*3) % 5)*3; m = cols[(i+j*3) % 7]; hh = n*.018
                P += [cyl('ch', .10, hh, m, (x, .15, z+.025+hh/2), bv=0, n=10)] + [cyl('cs', .101, .012, 'Plastic_White' if m != 'Plastic_White' else 'Plastic_Red', (x, .15, z+.025+hh*f), bv=0, n=10) for f in (.33, .66)]
        P += coping(D, [[(.42, -.24), (-.10, -.22), (-.12, -.16), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Gold'])
        return P

    @piece('Riser4', .4, 24, RT)     # THE HOUSE ALWAYS WINS: card suits on red and black lacquer
    def riser4():
        P = [mould([(.06, 0), (-.10, 0), (-.10, .4), (-.06, .46), (.06, .46)], 2, 'Gold'), field(2, D-.46, 'Enamel_CoralDark', (0, .08, .46), edge=.2)]
        P += [plate(cut(1.84, 2.9, .25, 0, 2.0), .05, 'Ink', (0, .08, 0), c=.03), plate(cut(1.70, 2.76, .22, 0, 2.0), .07, 'Enamel_CoralDark', (0, .08, 0), c=.03)]
        def suit(k, s_):
            if k == 0: return [(0, -.5), (.45, .05), (.42, .32), (.22, .45), (0, .3), (-.22, .45), (-.42, .32), (-.45, .05)]      # heart
            if k == 1: return [(0, -.55), (.4, 0), (0, .55), (-.4, 0)]      # diamond
        P += [plate([(x*.9, z*.9) for x, z in suit(0, 1)], .12, 'Plastic_Red', (0, .0, 2.55), c=.04), plate([(x*.5, z*.5) for x, z in suit(1, 1)], .10, 'Gold', (0, .0, 1.35), c=.03)]
        P += [text('A', .32, .03, 'Gold', (x, -.0, z), .006) for x, z in ((-.62, 3.15), (.62, .82))]
        P += [neon([(-.86, -.12, .58), (.86, -.12, .58)], .025, 'Glow_Magenta', 8, 0), neon([(-.86, -.12, D-.42), (.86, -.12, D-.42)], .025, 'Glow_Magenta', 8, 0)]
        P += coping(D, [[(.08, -.3), (-.10, -.28), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Gold'])
        return P

    @piece('Floor0', .25, 16, FT(F), floor=.7)    # THE FLOOR carpet: purple with pink and teal palm-frond fans
    def floor0():
        M = []
        for cx, cy in ((-.5, -.5), (.5, .5)):
            for k in range(7): a = math.radians(-30+k*40); M.append(([(cx, cy), (cx+.48*math.cos(a-.17), cy+.48*math.sin(a-.17)), (cx+.52*math.cos(a), cy+.52*math.sin(a)), (cx+.48*math.cos(a+.17), cy+.48*math.sin(a+.17))], 'Fabric_CarpetTeal' if k % 2 else 'Fabric_CarpetPink'))
            M.append((circ(cx, cy, .08, 10), 'Fabric_CarpetGold'))
        for cx, cy in ((.5, -.5), (-.5, .5)): M += [(circ(cx, cy, .14, 12), 'Fabric_CarpetGold'), (circ(cx, cy, .08, 12), 'Fabric_Carpet')]
        return carpet('Fabric_Carpet', M)
    @piece('Floor1', .25, 16, FT(F), floor=.7)    # HIGH LIMIT carpet: crimson diamonds ruled in gold on plum
    def floor1():
        M = [([(0, -.98), (.98, 0), (0, .98), (-.98, 0)], 'Fabric_CarpetGold'), ([(0, -.92), (.92, 0), (0, .92), (-.92, 0)], 'Velvet_Red'), ([(0, -.22), (.22, 0), (0, .22), (-.22, 0)], 'Fabric_CarpetGold'), ([(0, -.15), (.15, 0), (0, .15), (-.15, 0)], 'Fabric_Carpet')]
        for cx, cy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): M.append(([(cx, cy-.16), (cx+.16, cy), (cx, cy+.16), (cx-.16, cy)], 'Fabric_CarpetTeal'))
        return carpet('Fabric_Carpet', M)
    @piece('Floor2', .25, 16, FT(F), floor=.7)    # WHALE ROOM: aqua terrazzo with gold wave strips
    def floor2():
        P = [tile(0, 0, 2, 2, 'Gold', -.004, .004), inlay(rect(1.97, 1.97), 'Enamel_TealDark', 0, .006, .03)]
        for y in (-.5, .5):
            pts = [(-1+2*i/16, y+.12*math.sin(math.pi*i/4)) for i in range(17)]
            for a, b in zip(pts, pts[1:]): P.append(inlay([(a[0], a[1]-.02), (b[0], b[1]-.02), (b[0], b[1]+.02), (a[0], a[1]+.02)], 'Gold', .002, 0, .006))
        return P
    @piece('Floor3', .25, 16, FT(F), floor=.7)    # THE HOUSE: black and white marble check, gold dots
    def floor3():
        P = [tile(0, 0, 2, 2, 'Gold', -.004, .004)] + [tile(x, y, .985, .985, 'Marble_Black' if (x > 0) == (y > 0) else 'Marble_Cream', 0, .008) for x in (-.5, .5) for y in (-.5, .5)]
        P += [inlay(circ(0, 0, .07, 10), 'Gold', .003), inlay(circ(1, 1, .07, 10), 'Gold', .003)]
        return P
    @piece('Floor4', .25, 16, FT(F), floor=.7)    # THE HOUSE ALWAYS WINS: red and black harlequin
    def floor4():
        P = [tile(0, 0, 2, 2, 'Gold', -.004, .004)]
        for cx, cy, m in ((0, 0, 'Enamel_CoralDark'), (-1, -1, 'Enamel_CoralDark'), (1, -1, 'Enamel_CoralDark'), (-1, 1, 'Enamel_CoralDark'), (1, 1, 'Enamel_CoralDark'), (-1, 0, 'Marble_Black'), (1, 0, 'Marble_Black'), (0, -1, 'Marble_Black'), (0, 1, 'Marble_Black')):
            q = clip_poly([(cx, cy-.49), (cx+.49, cy), (cx, cy+.49), (cx-.49, cy)], -1, 1, -1, 1)
            if len(q) >= 3: P.append(inlay(q, m, 0, .006, .03))
        return P

    def rails_neon(D_, yr, W):
        P = [tube('h', [(0, yr, 1.0), (7, yr, -D_+1.0), (7.16, yr, -D_+.97)], .04, 'Chrome', 10), tube('n', [(0, yr+.01, .08), (7, yr+.01, -D_+.08)], .02, 'Glow_Magenta', 6)]
        P += [cyl('b', .016, .9, 'Gold', (7*(k+.5)/12, yr, -D_*(k+.5)/12+.52), bv=0, n=6) for k in range(12)]
        for x, z in ((0, 0), (7.1, -D_)): P += [lathe('nw', [(0, 0), (.12, 0), (.12, .06), (.06, .12), (.05, 1.0), (.09, 1.04), (.09, 1.1), (0, 1.14)], 'Gold', (x, yr, z), n=16), sphere('gl', .08, 'Glow_Bulb', (x, yr, z+1.2), u=12, v=8)]
        return P
    for l, (tr, run_, side_) in enumerate((('Fabric_Carpet', 'Fabric_CarpetPink', 'Enamel_LagoonDeep'), ('Velvet_Red', 'Fabric_CarpetGold', 'Enamel_LagoonDeep'), ('Enamel_Aqua', 'Fabric_CarpetTeal', 'Enamel_LagoonDeep'), ('Marble_Black', 'Velvet_Red', 'Marble_Black'), ('Enamel_CoralDark', 'Fabric_CarpetGold', 'Marble_Black'))):
        def mk(tr=tr, run_=run_, side_=side_): return stair(D, tr, 'Gold', 'Enamel_LagoonDeep', None, run_, side_, rails_neon, trim='Gold')
        piece(f'Stair{l}', .4, 24)(mk)

    dressing_w3(L)

def square_(prof, m):
    """Concentric squares seen from below, (half width, height) outer to inner; a last width of 0 closes the middle."""
    cap = prof[-1][0] == 0; pts = prof[:-1] if cap else prof; V = []; F = []
    for h, z in pts: V += [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    for i in range(len(pts)-1): F += [(4*i+k, 4*i+4+k, 4*i+4+(k+1) % 4, 4*i+(k+1) % 4) for k in range(4)]
    if cap: n = len(pts)-1; F.append((4*n+3, 4*n+2, 4*n+1, 4*n))
    return raw(V, F, m, 30)

def dressing_w3(L):
    D = L['drop']; HL = L['half']

    @dressing
    def props():
        S = {}
        def add(name, parts, at, box=None, note=None, **kw): S[name] = dict(parts=parts, at=at, **({'box': box} if box else {}), **({'note': note} if note else {}), **kw)
        # the marquee
        t = text('THE LUCKY LAGOON', 1.25, .18, 'Gold', (0, -.20, -.1), .035); w = width(t)+2.6
        P = [t, plate(notch(w, 2.4, .24), .34, 'Enamel_LagoonDeep', (0, .34, 0), c=.05), plate(notch(w-.24, 2.16, .2), .05, 'Enamel_Lagoon', (0, -.02, 0), c=.03, side=False)]
        P += bulbs([-w/2+.45+k*.42 for k in range(int((w-.9)/.42)+1)], 1.04, .07, 'Glow_Bulb', -.03) + bulbs([-w/2+.45+k*.42 for k in range(int((w-.9)/.42)+1)], -1.04, .07, 'Glow_Bulb', -.03)
        P += [neon([(-w/2+.3, -.08, .80), (w/2-.3, -.08, .80)], .03, 'Glow_Magenta', 8, 0), neon([(-w/2+.3, -.08, -.80), (w/2-.3, -.08, -.80)], .03, 'Glow_Cyan', 8, 0)]
        P += shell(1.1, .16, 'Enamel_Aqua', 'Enamel_LagoonDeep', 9, (0, .0, 1.22))
        for s in (-1, 1):     # neon palms either side
            x = s*(w/2+.6); P += [neon([(x, -.06, -1.2), (x+s*.05, -.06, -.2), (x-s*.02, -.06, .6), (x+s*.08, -.06, 1.3)], .045, 'Glow_Cyan', 8, 3)]
            for a in (20, 55, 95, 130, 165): r_ = math.radians(a); P.append(neon([(x+s*.08, -.06, 1.3), (x+s*.08+.55*math.cos(r_), -.06, 1.3+.35*math.sin(r_)), (x+s*.08+.9*math.cos(r_), -.06, 1.3+.05*math.sin(r_))], .035, 'Glow_Magenta', 8, 3))
        add('Sign_Wing', P, [((0, 9.2, H-1.2), 180)], note='marquee in front of the +z eyebrow ledge')
        for l, n in enumerate(('THE FLOOR', 'HIGH LIMIT', 'WHALE ROOM', 'THE HOUSE', 'THE HOUSE ALWAYS WINS')):
            t = text(n, .55, .07, 'Gold', (0, -.09, 0), .012); w = width(t)+1.0
            P = [t, plate(notch(w, 1.05, .12), .18, 'Enamel_LagoonDeep', (0, .16, 0), c=.03)] + bulbs([-w/2+.25+k*.3 for k in range(int((w-.5)/.3)+1)], .42, .04, 'Glow_Bulb', -.02) + bulbs([-w/2+.25+k*.3 for k in range(int((w-.5)/.3)+1)], -.42, .04, 'Glow_Bulb', -.02)
            h = HL[l]; y = -D*(l+1)
            add(f'Sign_L{l}', P, [((0, y+D*.82, h-.52), 180)] if l < len(HL)-1 else [((h-.5, y+D*.82, 0), -90)], note='on the riser of its level')
        P = slot((-1.0, 0, 0), 0, 'Plastic_Red', True) + slot((0, 0, 0), 0, 'Plastic_Purple', True) + slot((1.0, 0, 0), 0, 'Plastic_Blue', True) + [cb((3.0, .7, .1), 'Enamel_LagoonDeep', (0, 0, .05), c=.02)]
        add('SlotBank', P, [((-11.5, 0, -33.6), 180), ((HL[1]-2.2, -D*2, -8), -90), ((HL[1]-2.2, -D*2, 6), -90)], box=[3.0, 2.1, 1.6], boxc=[0, 1.05, -.3])
        # roulette table
        P = [cb((2.6, 1.3, .1), 'Wood_Gloss', (0, 0, .82), c=.04), cb((2.44, 1.14, .02), 'Fabric_Felt', (0, 0, .875), c=.01), cb((2.2, 1.1, .76), 'Enamel_LagoonDeep', (0, 0, .4), c=.04)]
        P += [lathe('bowl', [(0, .88), (.5, .88), (.5, .95), (.46, .97), (.40, .93), (.12, .95), (.05, 1.02), (0, 1.03)], 'Wood_Gloss', (-.7, 0, 0), n=32)]
        P += [xform(wedge(.18, .40, k*360/18, (k+1)*360/18-1, .01, 'Plastic_Red' if k % 2 else 'Plastic_Black', 1, c=.002), (-.7, 0, .945), (-90, 0, 0)) for k in range(18)]
        P += [cyl('sp', .02, .12, 'Gold', (-.7, 0, 1.0), bv=0, n=8)] + [cb((.06, .5, .006), 'Gold', (-.7, 0, 1.05), (0, 0, a), c=0) for a in (0, 90)]
        P += [cb((.14, .1, .006), 'Plastic_Red' if (i+j) % 2 else 'Plastic_Black', (-.1+i*.16, -.36+j*.18, .887), c=0) for i in range(7) for j in range(5)]
        P += chips(10, .02, .004, 'Plastic_Green', (.3, .3, .885)) + chips(6, .02, .004, 'Plastic_Red', (.55, -.2, .885)) + chips(14, .02, .004, 'Plastic_Purple', (.9, .1, .885))
        add('Roulette', P, [((-9.0, 0, -36.2), 10), ((-HL[3]+2.5, -D*4, -5), 90)], box=[2.6, .95, 1.3])
        # cashier chip tray and a stack of chip racks
        P = [cb((1.0, .4, .08), 'Wood_Gloss', (0, 0, .04), c=.02)]
        for i, m in enumerate(('Plastic_Red', 'Plastic_Green', 'Plastic_Black', 'Plastic_Purple', 'Plastic_Blue', 'Plastic_White')):
            P.append(xform(cyl('row', .02, .86, m, bv=.002, n=10), (0, -.15+i*.06, .1), (0, 90, 0)))
        add('ChipTray', P, [((12.8, 1.1, -37.6), -90), ((11.4, 0, -46.9), 0)], note='sits on a desk top or the floor')
        # count table with bills, strapped bundles and a counting machine
        P = [cb((2.4, 1.0, .05), 'Plastic_White', (0, 0, .9), c=.01)] + [cyl('lg', .03, .88, 'Chrome', (x, y, .44), bv=0, n=8) for x in (-1.1, 1.1) for y in (-.42, .42)]
        P += [cb((.34, .3, .22), 'Enamel_Cream', (.7, 0, 1.03), c=.04), cb((.2, .1, .05), 'Money', (.7, -.1, 1.17), (25, 0, 0), c=.01), cb((.12, .02, .05), 'Screen_Dark', (.7, -.16, 1.06), c=.005), text('9,999', .03, .003, 'Glow_Mint', (.7, -.172, 1.06), .0005)]
        for k in range(9): P += [cb((.155, .068, .03), 'Money', (-.9+(k % 3)*.18, -.2+(k // 3)*.09, .94+.0), (0, 0, R(-6, 6)), c=.004), cb((.03, .069, .032), 'Paper_Manila', (-.9+(k % 3)*.18, -.2+(k // 3)*.09, .94), (0, 0, 0), c=0)]
        P += [cb((.4, .3, .25), 'Glass', (-.1, .15, 1.05), c=.02), cb((.36, .26, .1), 'Money', (-.1, .15, .98), c=.02)]
        add('CountTable', P, [((6.2, 0, -41.5), 0), ((-6.2, 0, -41.5), 0)], box=[2.4, .95, 1.0])
        # blackjack table
        o = [(1.1*math.cos(math.radians(a)), .55*math.sin(math.radians(a))) for a in range(180, 361, 12)]
        tb = plate(o, .1, 'Wood_Gloss', c=.03); tb.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X')); tb.data.transform(Matrix.Translation((0, .25, .9)))
        fe = plate([(x*.92, y*.88) for x, y in o], .02, 'Fabric_Felt', c=.01, side=False); fe.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X')); fe.data.transform(Matrix.Translation((0, .25, .92)))
        P = [tb, fe, cyl('pd', .2, .8, 'Enamel_LagoonDeep', (0, 0, .4), bv=.02, n=16)] + [cb((.06, .09, .002), 'Plastic_White', (-.6+k*.3, -.05, .925), (0, 0, R(-15, 15)), c=0) for k in range(5)] + chips(8, .02, .004, 'Plastic_Red', (.1, .18, .92))
        add('CardTable', P, [((-HL[2]+2.2, -D*3, 8), 90), ((HL[2]-2.2, -D*3, -10), -90)], box=[2.2, .95, 1.1])
        # dome cameras, the eye in the sky
        P = [cyl('m', .16, .06, 'Plastic_Black', (0, 0, -.03), bv=.01, n=16), sphere('d', .14, 'Chrome_Smoke', (0, 0, -.06), (1, 1, .8), u=16, v=8)]
        add('EyeInSky', P, [((x, 6.5, z), 0) for x, z in ((-8, -40), (8, -40), (0, -44))], note='hangs from the lobby ceiling (origin on the ceiling)')
        # potted neon palm
        P = [lathe('pot', [(0, 0), (.32, 0), (.36, .5), (.30, .55), (0, .5)], 'Enamel_Aqua', n=20), tube('tr', [(0, 0, .5), (.08, 0, 1.4), (.02, 0, 2.3), (.12, 0, 3.0)], .07, 'Wood_Walnut', 10, smooth_pts=3)]
        for k in range(7):
            a = math.radians(k*360/7); d = Vector((math.cos(a), math.sin(a), 0)); base = Vector((.12, 0, 3.0)); P.append(tube('fr', [base, base+d*.6+Vector((0, 0, .25)), base+d*1.1+Vector((0, 0, .05)), base+d*1.4+Vector((0, 0, -.25))], .035, 'Glow_Magenta' if k % 2 else 'Glow_Cyan', 8, smooth_pts=3))
        add('NeonPalm', P, [((-14.6, 0, -33.4), 0), ((14.6, 0, -33.4), 0)], box=[.8, 3.0, .8])
        return S, w3_lights(L)

def w3_lights(L):
    D = L['drop']; HL = L['half']; out = []
    for x, z, c in ((-16, -16, '#FF5AD2'), (16, -16, '#5AE8FF'), (-16, 16, '#5AE8FF'), (16, 16, '#FF5AD2'), (0, 0, '#C08CFF')): out.append({'pos': [x, 10.5, z], 'color': c, 'intensity': 55, 'range': 22, 'type': 'Point'})
    out.append({'pos': [0, 9.2, H-3.5], 'color': '#FFD9A0', 'intensity': 30, 'range': 10, 'type': 'Point', 'note': 'marquee glow'})
    for l in range(1, len(HL)): out.append({'pos': [0, -D*(l+1)+3.0, 0], 'color': ('#FF5AD2', '#5AE8FF', '#C08CFF', '#FF4040')[(l-1) % 4], 'intensity': 35, 'range': HL[l]*1.4, 'type': 'Point'})
    return out
