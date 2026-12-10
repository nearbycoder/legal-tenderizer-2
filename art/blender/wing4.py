"""W4 The Press Hall: the Evergreen Mint's printing floor. Cream and green glazed tile, cast-iron columns with brass bands,
arched factory windows, copper steam mains with gauges and handwheels, riveted girders. Levels: PROOFING (pinned proof
sheets), PLATE ROOM (racks of engraved plates), INTAGLIO (the flank of a giant press), THE CURING VATS (copper vats with
sight glasses), MASTER PLATES (guilloche medallions on green marble). Drop is 4.5 m here."""
from wings import *
from wing2 import truss

LAMPS = {'bay': {'color': '#FFE2A8', 'intensity': 5.5, 'range': 6, 'note': 'green-shaded gooseneck lamps at (+-1.8, 7.8, .75)'},
         'hall': {'color': '#E8FFE0'}, 'lobby': {'color': '#FFE6B8'}, 'key': {'color': '#E8FFE8'}}

def tiles(x0, x1, z0, z1, m, tw=.5, th=.25, d=.025, y=0, off=True):
    P = []; rows = max(1, round((z1-z0)/th)); th = (z1-z0)/rows
    for j in range(rows):
        o = (j % 2)*tw/2 if off else 0; x = x0-tw+o
        while x < x1:
            a, b = max(x, x0), min(x+tw, x1)
            if b-a > .02: P.append(panel(b-a-.01, th-.01, d, m, ((a+b)/2, y, z0+th*(j+.5)), c=min(.012, (b-a)*.3)))
            x += tw
    return P
def lring(R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), n=24, k=6): return lathe_ring('lr', R, r, m, loc, rot, n, k, (1, 1, 1))
def gauge(r, loc, rot=(0, 0, 0)):
    """Brass steam gauge facing -Y, origin on its back."""
    P = [lathe('gb', [(0, 0), (r, 0), (r*1.08, .02), (r*1.08, .05), (r*.95, .06), (0, .055)], 'Brass', (0, 0, 0), (90, 0, 0), n=20), disc(r*.86, .004, 'Enamel_Cream', (0, -.056, 0), n=20, c=.002, side=False)]
    P += [xform(cb((.012, .004, r*.7), 'Ink', (0, 0, r*.3), c=0), (0, -.062, 0), (0, 35, 0)), xform(cb((r*.16, .004, r*.05), 'Plastic_Red', c=0), (0, -.061, 0), (0, -40, 0))]
    P[-1].data.transform(Matrix.Translation((r*.45, 0, r*.4)))
    return turn(P, loc, rot)
def wheel_valve(r, loc, axis='y'):
    """Handwheel on a valve stem, facing -Y."""
    P = [lring(r, r*.12, 'Enamel_Coral', (0, 0, 0), (90, 0, 0), 20)] + [cb((.02, .02, r*2), 'Enamel_Coral', (0, 0, 0), (0, a, 0), c=.004) for a in (0, 60, 120)] + [cyl('st', .02, .12, 'Brass', (0, .06, 0), (90, 0, 0), bv=0, n=8)]
    return turn(P, loc)
def gooseneck(loc):
    """Wall gooseneck lamp with a green enamel shade, origin on the wall."""
    P = [disc(.08, .04, 'Brass', (0, 0, 0), n=12, c=.01), tube('gn', [(0, -.03, 0), (0, -.25, .05), (0, -.45, .0), (0, -.55, -.12)], .02, 'Brass', 8, smooth_pts=3)]
    P += [lathe('sh', [(.05, -.12), (.07, -.16), (.20, -.30), (.24, -.34), (.24, -.36), (.22, -.36), (.18, -.32), (.06, -.18), (0, -.16)], 'Enamel_Press', (0, -.58, .04), n=20), sphere('bl', .07, 'Glow_Warm', (0, -.58, -.26), u=10, v=6)]
    return turn(P, loc)
def sheets(w, d, h, loc=(0, 0, 0), rz=0, m='Paper_Sheet'):
    """A stack of uncut currency sheets: pale paper body with green printed tops every few centimetres."""
    P = [cb((w, d, h), m, (0, 0, h/2), c=.006)] + [cb((w-.02, d-.02, .004), 'Money', (R(-.01, .01), R(-.01, .01), z), (0, 0, R(-1.5, 1.5)), c=0) for z in [h*k/6 for k in range(1, 7)]]
    return turn(P, loc, (0, 0, rz))

def register(L):
    D = L['drop']; F = L['floor']

    @piece('WallBay', .8, 22, WT)
    def wallbay():
        P = [mould([(.10, 0), (-.12, 0), (-.12, .22), (-.08, .26), (0, .26)], 8, 'Enamel_PressDark')] + tiles(-4, 4, .26, 1.3, 'Enamel_TileGreen', .3, .15, .02)
        P += [field(8, 1.04, 'Enamel_PressDark', (0, .03, .26), edge=.12), mould([(0, 1.3), (-.04, 1.3), (-.06, 1.33), (-.06, 1.40), (-.03, 1.44), (0, 1.44)], 8, 'Brass')]
        # cream tile field with an arched factory window
        W, Z0, Z1 = 1.55, 2.4, 7.0
        P += [field(8, 7.56, 'Enamel_TileShadow', (0, .03, 1.44), edge=.2)]
        for s in (-1, 1): P += turn(tiles(0, 4-W-.25, 1.44, 9.0, 'Enamel_Tile'), (s*(W+.25) if s > 0 else -4, 0, 0))
        P += tiles(-W-.25, W+.25, 1.44, Z0-.2, 'Enamel_Tile')
        def archpts(r, k=16): return [(r*math.cos(math.pi*i/k), Z1+r*math.sin(math.pi*i/k)) for i in range(k+1)]
        ow = [(W+.25, Z0-.2), (W+.25, 9.0), (-W-.25, 9.0), (-W-.25, Z0-.2)]
        P += [plate([(W+.25, 9.0), (-W-.25, 9.0)] + [((W+.25)*math.cos(math.pi*(1-i/24)), Z1+(W+.25)*math.sin(math.pi*(1-i/24))) for i in range(25)], .025, 'Enamel_Tile', c=.01)]
        P += [arc([(W-.02, .0), (W-.02, -.06), (W+.06, -.12), (W+.22, -.12), (W+.25, -.06), (W+.25, 0)], 'Enamel_TileGreen', 0, 180, 20, (0, 0, Z1))]
        for s in (-1, 1): P += [cb((.27, .12, Z1-Z0+.2), 'Enamel_TileGreen', (s*(W+.115), -.06, (Z0-.2+Z1)/2), c=.03, hide='+y')]
        P += [cb((2*W+.6, .2, .16), 'Brass', (0, -.08, Z0-.18), c=.03, hide='+y')]
        pane = [(W, Z0), (W, Z1)] + [(W*math.cos(math.pi*i/16), Z1+W*math.sin(math.pi*i/16)) for i in range(1, 16)] + [(-W, Z1), (-W, Z0)]
        P += [plate(pane, .01, 'Enamel_PaneGlow', (0, .025, 0), c=.004, side=False)]
        for x in (-W*.5, 0, W*.5): P += [cb((.05, .08, Z1-Z0+(math.sqrt(max(0, W*W-x*x)))), 'Iron_Cast', (x, -.0, (Z0+Z1+math.sqrt(max(0, W*W-x*x)))/2), c=.008)]
        for z in [Z0+(Z1-Z0)*k/5 for k in range(1, 5)]: P.append(cb((2*W, .06, .05), 'Iron_Cast', (0, -.0, z), c=.008))
        P += [arc([(W*k, .0), (W*k, -.04), (W*k+.05, -.04), (W*k+.05, 0)], 'Iron_Cast', 0, 180, 16, (0, .02, Z1)) for k in (.55, 1.0)]
        P += [cb((.4, .14, .5), 'Enamel_TileGreen', (0, -.1, Z1+W+.12), c=.04), plate([(-.14, 0), (.14, 0), (.08, .32), (-.08, .32)], .16, 'Brass', (0, -.02, Z1+W-.04), c=.03)]
        # cast-iron half columns with brass bands, spandrel brackets
        for s in (-1, 1):
            col = lathe('col', [(0, 0), (.36, 0), (.36, .3), (.30, .36), (.27, .5), (.24, .6), (.24, 9.1), (.30, 9.2), (.36, 9.45), (.40, 9.6), (0, 9.6)], 'Enamel_Press', (s*4, 0, 0), n=24, angle=40)
            P.append(clip(col, 'x4' if s > 0 else 'x-4', 'y.001'))
            for z in (1.2, 3.0, 6.0, 9.0): P.append(clip(lathe_ring('bd', .25, .03, 'Brass', (s*4, 0, z), (0, 0, 0), 24, 6, (1, 1, 1)), 'x4' if s > 0 else 'x-4', 'y.001'))
            o = [(s*3.76, 9.6), (s*3.76, 8.6), (s*3.3, 9.0), (s*2.6, 9.6)]; P.append(plate(o, .10, 'Enamel_PressDark', (0, -.05, 0), c=.02))
            P += [disc(.12, .12, 'Enamel_PressDark', (s*3.45, -.05, 9.3), n=12, c=.02)][:0]
        # steam mains, gauges, handwheel, riveted plate girder above
        P += pipe([(-4, -.32, 8.6), (4, -.32, 8.6)], .11, 'Copper', 16) + pipe([(-4, -.30, 8.95), (4, -.30, 8.95)], .07, 'Copper', 14)
        P += [xform(cyl('fl', .15, .05, 'Brass', bv=.01, n=16), (x, -.32, 8.6), (0, 90, 0)) for x in (-2.0, 2.0)] + [xform(cyl('fl', .10, .04, 'Brass', bv=.01, n=14), (x, -.30, 8.95), (0, 90, 0)) for x in (-1.0, 3.0)]
        P += [cb((.06, .4, .06), 'Iron_Cast', (x, -.2, 8.42), c=.01) for x in (-3, 0, 3)]
        P += pipe([(.6, -.32, 8.6), (.6, -.32, 8.2), (.6, -.25, 8.0)], .04, 'Copper', 10) + gauge(.13, (.6, -.36, 7.9)) + wheel_valve(.14, (-.7, -.46, 8.6))
        P += [field(8, 3.4, 'Enamel_PressDark', (0, .02, 9.6), edge=.2), mould([(.1, 9.6), (-.5, 9.6), (-.5, 10.6), (.1, 10.6)], 8, 'Enamel_Press'), mould([(-.5, 9.66), (-.52, 9.66), (-.52, 9.72), (-.5, 9.72)], 8, 'Brass'), mould([(-.5, 10.48), (-.52, 10.48), (-.52, 10.54), (-.5, 10.54)], 8, 'Brass')]
        P += [stud(.03, 'Brass', (-3.9+k*.3, -.5, z), n=6) for k in range(27) for z in (9.8, 10.4)]
        P += truss(8, 1.4, 'Enamel_PressDark', (0, -.4, 11.6), 1.0) + [field(8, .9, 'Enamel_Tile', (0, .02, 10.6), edge=.1)]
        for s in (-1.8, 1.8): P += gooseneck((s, 0, 8.05))
        return P

    @piece('Header', .8, 22, HT)
    def header():
        P = [mould([(.70, 7.30), (.70, 6.50), (-.45, 6.50), (-.45, 7.30)], 4, 'Enamel_PressDark'), mould([(-.45, 6.56), (-.47, 6.56), (-.47, 6.62), (-.45, 6.62)], 4, 'Brass'), mould([(-.45, 7.18), (-.47, 7.18), (-.47, 7.24), (-.45, 7.24)], 4, 'Brass')]
        P += [stud(.03, 'Brass', (-1.9+k*.3, -.45, z), n=6) for k in range(13) for z in (6.75, 7.05)]
        P += tiles(-2, 2, 7.30, 8.4, 'Enamel_TileGreen', .3, .15, .02) + [field(4, 1.1, 'Enamel_PressDark', (0, .03, 7.3), edge=.1), mould([(0, 8.4), (-.06, 8.42), (-.06, 8.5), (0, 8.52)], 4, 'Brass')]
        P += pipe([(-2, -.32, 8.6+.3), (2, -.32, 8.6+.3)], .11, 'Copper', 16) + [xform(cyl('fl', .15, .05, 'Brass', bv=.01, n=16), (0, -.32, 8.9), (0, 90, 0))]
        P += [field(4, .9, 'Enamel_Tile', (0, .03, 8.52), edge=.1)] + gooseneck((-1.0, 0, 8.25)) + gooseneck((1.0, 0, 8.25))
        P += [field(4, 3.6, 'Enamel_PressDark', (0, .02, 9.4), edge=.2), mould([(.1, 9.6), (-.5, 9.6), (-.5, 10.6), (.1, 10.6)], 4, 'Enamel_Press'), mould([(-.5, 9.66), (-.52, 9.66), (-.52, 9.72), (-.5, 9.72)], 4, 'Brass'), mould([(-.5, 10.48), (-.52, 10.48), (-.52, 10.54), (-.5, 10.54)], 4, 'Brass')]
        P += [stud(.03, 'Brass', (-1.9+k*.3, -.5, z), n=6) for k in range(13) for z in (9.8, 10.4)] + truss(4, 1.4, 'Enamel_PressDark', (0, -.4, 11.6), 1.0)
        return P

    @piece('Ceiling', .5, 18, CT)
    def ceiling():
        """Iron-framed skylight lantern: four glowing panes, riveted ribs, a green pendant on a long brass rod."""
        P = [square_([(2, -.14), (1.72, -.14), (1.72, .08), (1.42, .08), (1.42, .34)], 'Enamel_PressDark'), square_([(1.42, .34), (1.3, .34)], 'Brass'), square_([(1.3, .34), (0, .34)], 'Enamel_PaneGlow')]
        for k in range(2): o = cb((2.6, .10, .26), 'Iron_Cast', (0, 0, .21), c=.01); o.data.transform(Matrix.Rotation(math.radians(90*k), 4, 'Z')); P.append(o)
        P += [stud(.025, 'Brass', (0, 0, 0), n=6)][:0]
        P += [cyl('rod', .015, .7, 'Brass', (0, 0, -.05), bv=0, n=6), lathe('sh', [(.05, -.38), (.10, -.44), (.36, -.62), (.40, -.66), (.40, -.68), (.37, -.68), (.32, -.63), (.08, -.47), (0, -.45)], 'Enamel_Press', n=20), sphere('bl', .09, 'Glow_Warm', (0, 0, -.62), u=10, v=6)]
        return P

    @piece('LobbyWall', .6, 24, HT, ground=0)
    def lobbywall():
        P = [mould([(.1, 0), (-.10, 0), (-.10, .18), (-.06, .22), (0, .22)], 4, 'Enamel_PressDark')] + tiles(-2, 2, .22, 1.3, 'Enamel_TileGreen', .3, .15, .02) + [field(4, 1.1, 'Enamel_PressDark', (0, .03, .22), edge=.1)]
        P += [mould([(0, 1.3), (-.04, 1.3), (-.06, 1.33), (-.06, 1.40), (-.03, 1.44), (0, 1.44)], 4, 'Brass')] + tiles(-2, 2, 1.44, 5.2, 'Enamel_Tile') + [field(4, 3.76, 'Enamel_TileShadow', (0, .03, 1.44), edge=.15)]
        P += [mould([(0, 5.2), (-.06, 5.2), (-.06, 5.45), (0, 5.45)], 4, 'Enamel_TileGreen'), mould([(0, 5.45), (-.04, 5.47), (-.04, 5.52), (0, 5.54)], 4, 'Brass'), mould([(0, 5.54), (-.02, 5.54), (-.02, 6.5)], 4, 'Enamel_PressDark'), mould([(-.02, 6.0), (-.3, 6.0), (-.3, 6.5)], 4, 'Enamel_PressDark')]
        P += pipe([(-2, -.16, 4.6), (2, -.16, 4.6)], .06, 'Copper', 12) + [cb((.05, .14, .05), 'Iron_Cast', (x, -.08, 4.55), c=.008, hide='+y') for x in (-1, 1)]
        for s in (-1, 1): P += [cb((.22, .16, 6.5), 'Enamel_Press', (s*1.89, -.08, 3.25), c=.02, hide='+y', sharp='+x' if s > 0 else '-x')] + [cb((.24, .18, .05), 'Brass', (s*1.88, -.09, z), c=.01, hide='+y', sharp='+x' if s > 0 else '-x') for z in (1.3, 5.45)]
        return P

    @piece('LobbyCeil', .4, 16, LCT)
    def lobbyceil():
        """Pressed-tin ceiling: embossed squares and rosettes, cream on a green cornice."""
        P = [square_([(2, 0), (1.85, 0), (1.85, .10)], 'Enamel_PressDark'), square_([(1.85, .10), (0, .10)], 'Enamel_Press')]
        for i in range(4):
            for j in range(4):
                x, y = -1.35+i*.9, -1.35+j*.9; P += [down(plate(cut(.74, .74, .1, x, -y), .03, 'Enamel_TileGreen', c=.015, side=True), .10), down(disc(.12, .05, 'Brass', (x, 0, -y), n=8, c=.02), .10)]
        return P

    @piece('FloorLobby', .25, 16, FT(2), floor=.7)
    def floorlobby():
        """Victorian encaustic: green and cream with a terracotta star in each 2 m."""
        P = [tile(0, 0, 2, 2, 'Enamel_PressDark', -.004, .004)]
        for i in range(8):
            for j in range(8):
                x, y = -.875+i*.25, -.875+j*.25; ring_ = max(abs(i-3.5), abs(j-3.5))
                m = 'Enamel_PressDark' if ring_ > 3 else 'Enamel_Press' if ring_ > 2 else 'Enamel_TileShadow' if (i+j) % 2 else 'Enamel_PressDark'
                P.append(tile(x, y, .24, .24, m, 0, .004, .015))
        P += [inlay([(math.cos(math.radians(90+k*45))*(.24 if k % 2 == 0 else .10), math.sin(math.radians(90+k*45))*(.24 if k % 2 == 0 else .10)) for k in range(8)], 'Terracotta', .003, .003)]
        return P

    @piece('Rail', .25, 22, ((2, 0, 0), (-2, 0, 0)))
    def rail():
        P = []
        for s in (-1, 1): P += [lathe('p', [(0, 0), (.08, 0), (.08, .05), (.04, .10), (.035, .9), (.05, .92), (.05, .98), (0, 1.0)], 'Iron_Cast', (s*.94, 0, 0), n=12), sphere('k', .05, 'Brass', (s*.94, 0, 1.02), u=10, v=6)]
        P += [mould([(.0, .95), (-.04, .96), (-.05, .99), (-.04, 1.02), (0, 1.03), (.04, 1.02), (.05, .99), (.04, .96), (0, .95)], 2, 'Brass', ang=180), cb((1.9, .04, .04), 'Iron_Cast', (0, 0, .12), c=.008), cb((1.9, .03, .03), 'Iron_Cast', (0, 0, .9), c=.006)]
        for k in range(9): x = -.8+k*.2; P += [cyl('bl', .012, .78, 'Iron_Cast', (x, 0, .51), bv=0, n=6)] + ([lathe_ring('sc', .07, .012, 'Iron_Cast', (x+.1, 0, .51), (90, 0, 0), 12, 4, (1, 1, 1))] if k < 8 else [])
        return P

    # ------------------------------------------------------------ levels (Drop 4.5)
    @piece('Riser0', .4, 24, RT)     # PROOFING: proof sheets pinned to green baize boards under inspection lamps
    def riser0():
        P = [mould([(.06, 0), (-.08, 0), (-.08, .30), (-.04, .34), (.06, .34)], 2, 'Wood_Walnut'), field(2, D-.34, 'Wood_Walnut', (0, .06, .34), edge=.2)]
        P += [mould([(.06, 1.2), (-.08, 1.2), (-.10, 1.24), (-.10, 1.28), (.06, 1.3)], 2, 'Brass'), plate(cut(1.7, 2.1, .08, 0, 2.55), .05, 'Velvet_Green', (0, .06, 0), c=.02), plate(cut(1.78, 2.18, .08, 0, 2.55), .03, 'Brass', (0, .07, 0), c=.01)]
        for i in range(2):
            x, z = -.4+i*.8, 2.55+(.25 if i else -.2); P += [panel(.66, .9, .004, 'Paper_Sheet', (x, .0, z), c=0), panel(.56, .26, .002, 'Money', (x, -.004, z+.26), c=0), panel(.56, .26, .002, 'Money', (x, -.004, z-.04), c=0), panel(.56, .26, .002, 'Money', (x, -.004, z-.34), c=0)] + [cb((.05, .02, .04), 'Brass', (x+dx, -.01, z+.42), c=.006) for dx in (-.28, .28)]
        P += gooseneck((0, 0, D-.4))
        P += coping(D, [[(.0, -.3), (-.10, -.28), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Brass'])
        return P

    @piece('Riser1', .45, 24, RT)    # PLATE ROOM: racks of engraved printing plates on edge
    def riser1():
        dp = .7; P = [field(2, D, 'Enamel_PressDark', (0, dp+.02, 0), edge=.2), raw([(-1, -.02, .01), (1, -.02, .01), (1, dp, .01), (-1, dp, .01)], [(0, 1, 2, 3)], 'Iron_Cast')]
        for j in range(3):
            z = .1+j*1.4; P += [cb((2, .7, .06), 'Iron_Cast', (0, .33, z), c=.01, hide='+x -x'), cb((2, .04, .1), 'Brass', (0, -.02, z+.02), c=.01, hide='+x -x')]
            for k in range(14):
                x = -.93+k*.143; h = 1.0+.15*((k*5+j) % 3); m = ('Copper', 'Steel', 'Brass')[(k+j) % 3]
                P += [cb((.018, .56, h), m, (x, .35, z+.04+h/2), (0, R(-6, 6), 0), c=.004), panel(.06, .03, .002, 'Paper_Manila', (x, .066, z+.04+h-.08), (0, 0, 90), c=0)][:1] + [cb((.006, .04, .04), 'Paper_Manila', (x, .06, z+.04+h-.06), c=0)]
        P += [cb((.06, .7, D), 'Brass', (s*.97, .33, D/2), c=.01) for s in (-1, 1)]
        P += coping(D, [[(dp, -.3), (-.10, -.28), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Enamel_Press'])
        return P

    @piece('Riser2', .45, 24, RT)    # INTAGLIO: the flank of a press the size of a house; rollers run straight through the seams
    def riser2():
        P = [field(2, D, 'Enamel_PressDark', (0, .5, 0), edge=.2), cb((2, .6, .5), 'Iron_Cast', (0, .2, .25), c=.02, hide='+x -x +y')]
        for r, z, m in ((.62, 1.2, 'Steel'), (.48, 2.42, 'Rubber'), (.34, 3.32, 'Copper')):
            P += [xform(cyl('rl', r, 2.0, m, bv=0, n=28), (0, .35, z), (0, 90, 0))] + [xform(cyl('rb', r+.03, .06, 'Brass', bv=.01, n=28), (x, .35, z), (0, 90, 0)) for x in (-.97, .97)]
        P += [plate([(-1, .5), (1, .5), (1, .62), (-1, .62)], .5, 'Enamel_Press', (0, .1, 0), c=.02)]
        P += [panel(1.6, .6, .005, 'Paper_Sheet', (0, -.28, 1.2), (-12, 0, 0), c=0), panel(1.4, .5, .003, 'Money', (0, -.29, 1.2), (-12, 0, 0), c=0)][:0]
        P += [cb((2, .08, .08), 'Brass', (0, -.3, z), c=.012, hide='+x -x') for z in (.55, 4.0)] + [stud(.035, 'Brass', (x, -.34, 4.0), n=6) for x in (-.75, -.25, .25, .75)]
        P += [cb((2, .45, .3), 'Ink_Green', (0, .1, 2.0), c=.04, hide='+x -x'), cb((2, .02, .06), 'Brass', (0, -.13, 2.12), c=.006, hide='+x -x')]
        P += coping(D, [[(.5, -.42), (-.14, -.40), (-.16, -.36), (-.16, -.01), (-.14, .012), (.16, .012)]], ['Enamel_Press'])
        return P

    @piece('Riser3', .4, 24, RT)     # THE CURING VATS: riveted copper vats with glowing green sight glasses
    def riser3():
        P = [field(2, D, 'Enamel_PressDark', (0, .5, 0), edge=.2)]
        vat = lathe('vat', [(0, .2), (.78, .2), (.86, .3), (.86, 3.6), (.80, 3.75), (.4, 3.95), (.12, 4.0), (0, 4.0)], 'Copper', (0, .45, 0), n=28)
        P.append(clip(vat, 'y.45'))
        for z in (.6, 1.6, 2.6, 3.4): P.append(clip(lathe_ring('vb', .87, .025, 'Brass', (0, .45, z), (0, 0, 0), 28, 5, (1, 1, 1)), 'y.45'))
        P += [stud(.025, 'Brass', (.86*math.sin(math.radians(a)), .45-.86*math.cos(math.radians(a))-.01, z), n=6) for a in range(-60, 61, 20) for z in (1.1, 2.1, 3.0)]
        P += [plate(rect(.16, 1.2, 0, 2.0), .02, 'Glow_Mint', (.42, -.32, 0), (0, 0, -30), c=.01), cb((.22, .06, 1.3), 'Brass', (.42, -.31, 2.0), (0, 0, -30), c=.02)][:1]
        P += [cb((.2, .1, 1.3), 'Brass', (.0, -.40, 2.0), c=.02), plate(rect(.12, 1.2, 0, 2.0), .02, 'Glow_Mint', (0, -.45, 0), c=.008)]
        P += pipe([(-1, -.2, .45), (1, -.2, .45)], .07, 'Copper', 12) + pipe([(.0, -.2, .45), (.0, -.45, .45), (0, -.45, .8)], .04, 'Copper', 10) + wheel_valve(.13, (0, -.62, .9)) + gauge(.12, (-.55, -.46, 1.2))
        P += [disc(.06, .1, 'Enamel_PressDark', (0, .0, .0))][:0]
        P += coping(D, [[(.5, -.3), (-.10, -.28), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Copper'])
        return P

    @piece('Riser4', .4, 24, RT)     # MASTER PLATES: guilloche rosettes in brass on green marble
    def riser4():
        P = [mould([(.06, 0), (-.10, 0), (-.10, .4), (-.06, .46), (.06, .46)], 2, 'Marble_Black'), field(2, D-.46, 'Marble_Green', (0, .08, .46), edge=.2)]
        Z = 2.35; P += [disc(.78, .08, 'Brass', (0, .0, Z), n=40, c=.03), disc(.70, .02, 'Enamel_PressDark', (0, -.08, Z), n=40, c=.01, side=False)]
        for k in range(3):
            pts = []
            for i in range(121):
                t = 2*math.pi*i/120; rr = .30+.07*k+.07*math.sin(9*t+k*1.1); pts.append((rr*math.cos(t), -.10, Z+rr*math.sin(t)))
            P.append(tube('gl', pts, .007, 'Gold', 4))
        P += [disc(.2, .06, 'Gold', (0, -.08, Z), n=24, c=.02), text('E', .2, .03, 'Enamel_PressDark', (0, -.14, Z), .004)]
        for s in (-1, 1): P += [cb((.12, .1, D-.9), 'Brass', (s*.94, .03, D/2+.15), c=.02, hide='+y', sharp='+x' if s > 0 else '-x')]
        P += [mould([(.06, D-.5), (-.08, D-.48), (-.12, D-.42), (-.12, D-.36), (.0, D-.3)], 2, 'Brass')]
        P += coping(D, [[(.0, -.3), (-.10, -.28), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Marble_Black'])
        return P

    T = F
    @piece('Floor0', .25, 16, FT(T), floor=.7)    # PROOFING: cast-iron anti-slip plates
    def floor0():
        P = [tile(0, 0, 1, 1, 'Iron_Cast', -.004, .004), tile(0, 0, .98, .98, 'Enamel_PressDark', 0, .008)]
        P += [inlay([(x-.06, y), (x, y-.06), (x+.06, y), (x, y+.06)], 'Iron_Cast', .003, .002, .008) for x in (-.3, 0, .3) for y in (-.3, 0, .3)]
        return P
    @piece('Floor1', .25, 16, FT(T), floor=.7)    # PLATE ROOM: oak end-grain blocks
    def floor1():
        P = [tile(0, 0, 1, 1, 'WoodDark', -.004, .004)] + [tile(-.375+i*.25+(.125 if j % 2 else 0)*0, -.4375+j*.125, .245, .12, 'Wood_Walnut' if (i+j) % 2 else 'WoodDark', 0, .004, .015) for i in range(4) for j in range(8)]
        return P
    @piece('Floor2', .25, 16, FT(T), floor=.7)    # INTAGLIO: green steel plate with a brass seam
    def floor2(): return [tile(0, 0, 1, 1, 'Brass', -.004, .004), tile(0, 0, .97, .97, 'Enamel_Press', 0, .008), inlay([(-.05, 0), (0, -.05), (.05, 0), (0, .05)], 'Brass', .003, .002)]
    @piece('Floor3', .25, 16, FT(T), floor=.7)    # THE CURING VATS: green and cream quarry tiles
    def floor3(): return [tile(0, 0, 1, 1, 'Enamel_PressDark', -.004, .004)] + [tile(x, y, .48, .48, 'Enamel_TileGreen' if (x > 0) == (y > 0) else 'Enamel_PressDark', 0, .008) for x in (-.25, .25) for y in (-.25, .25)]
    @piece('Floor4', .25, 16, FT(T), floor=.7)    # MASTER PLATES: black marble with a brass compass
    def floor4():
        P = [tile(0, 0, 1, 1, 'Brass', -.004, .004), tile(0, 0, .98, .98, 'Marble_Black', 0, .008)]
        P += [inlay([(0, -.3), (.06, -.06), (.3, 0), (.06, .06), (0, .3), (-.06, .06), (-.3, 0), (-.06, -.06)], 'Brass', .003, .003), inlay([(0, -.12), (.12, 0), (0, .12), (-.12, 0)], 'Marble_Green', .004, .002)]
        return P

    def iron_rail(D_, yr, W):
        P = [tube('h', [(0, yr, 1.0), (7, yr, -D_+1.0), (7.16, yr, -D_+.97)], .04, 'Brass', 10), tube('l', [(0, yr, .14), (7, yr, -D_+.14)], .025, 'Iron_Cast', 8)]
        P += [cyl('b', .013, .86, 'Iron_Cast', (7*(k+.5)/16, yr, -D_*(k+.5)/16+.57), bv=0, n=6) for k in range(16)]
        for x, z in ((0, 0), (7.1, -D_)): P += [lathe('nw', [(0, 0), (.1, 0), (.1, .08), (.06, .14), (.05, 1.0), (.08, 1.04), (.08, 1.1), (0, 1.14)], 'Iron_Cast', (x, yr, z), n=12), sphere('k', .07, 'Brass', (x, yr, z+1.18), u=10, v=6)]
        return P
    for l, (tr, side_) in enumerate((('Iron_Cast', 'Enamel_PressDark'), ('Wood_Oak', 'Enamel_PressDark'), ('Enamel_Press', 'Enamel_PressDark'), ('Enamel_TileGreen', 'Enamel_PressDark'), ('Marble_Black', 'Marble_Green'))):
        def mk(tr=tr, side_=side_): return stair(D, tr, 'Brass', 'Enamel_PressDark', None, None, side_, iron_rail, trim='Brass')
        piece(f'Stair{l}', .4, 24)(mk)

    dressing_w4(L)

def square_(prof, m):
    cap = prof[-1][0] == 0; pts = prof[:-1] if cap else prof; V = []; F = []
    for h, z in pts: V += [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    for i in range(len(pts)-1): F += [(4*i+k, 4*i+4+k, 4*i+4+(k+1) % 4, 4*i+(k+1) % 4) for k in range(4)]
    if cap: n = len(pts)-1; F.append((4*n+3, 4*n+2, 4*n+1, 4*n))
    return raw(V, F, m, 30)

def press():
    """Intaglio press body, 5.2 long (X) x 2.8 deep x 3.4 tall; front (feed side) at -Y. Rollers are separate parts."""
    P = []; Wd = 1.15
    side = [(-2.6, 0), (2.6, 0), (2.6, .5), (2.3, .6), (2.1, 2.2), (1.4, 3.0), (.6, 3.3), (-.6, 3.3), (-1.4, 3.0), (-2.1, 2.2), (-2.3, .6), (-2.6, .5)]
    holes = []
    for s in (-1, 1):
        o = plate(side, .22, 'Enamel_Press', (0, s*Wd+(.11 if s > 0 else -.11), 0), (0, 0, 0 if s < 0 else 180), c=.05)
        P.append(o)
        P += [arc([(.58, .0), (.58, -.12), (.66, -.16), (.74, -.12), (.74, 0)], 'Brass', 0, 360, 28, (x, s*(Wd+.22)*1 - (0 if s > 0 else 0), z), (0, 0, 0 if s < 0 else 180)) for x, z in ((-.9, 1.5), (.9, 1.5))]
        P += [arc([(.36, 0), (.36, -.1), (.44, -.12), (.50, -.1), (.50, 0)], 'Brass', 0, 360, 24, (0, s*(Wd+.22), 2.6), (0, 0, 0 if s < 0 else 180))]
        P += [plate([(-2.5, .1), (2.5, .1), (2.5, .4), (-2.5, .4)], .05, 'Brass', (0, s*(Wd+.22)+(.0 if s < 0 else 0), 0), (0, 0, 0 if s < 0 else 180), c=.02)]
        P += [text('EVERGREEN', .22, .03, 'Brass', (0, -.0, 0), .005)]; xform(P[-1], (0, s*(Wd+.22), .95), (0, 0, 0 if s < 0 else 180))
    P += [cb((5.6, 2.9, .2), 'Iron_Cast', (0, 0, .1), c=.04), cb((1.6, 2.2, .1), 'Wood_Oak', (-1.8, -.2, 1.25), (0, -12, 0), c=.02), cb((1.4, 2.0, .04), 'Paper_Sheet', (-1.8, -.2, 1.32), (0, -12, 0), c=.01)]
    P += [cb((1.4, 1.9, .35), 'Paper_Sheet', (2.3, 0, .38), c=.02)] + [cb((1.36, 1.86, .004), 'Money', (2.3, 0, .22+k*.06), c=0) for k in range(5)]
    P += [cb((.6, 2.3, .5), 'Ink_Green', (.9, 0, 2.95), c=.05), cb((.66, 2.34, .06), 'Brass', (.9, 0, 3.2), c=.02), cb((.2, .2, .4), 'Enamel_PressDark', (-1.3, Wd+.4, .4), c=.03)]
    P += [lring(.55, .05, 'Enamel_Coral', (-1.6, -(Wd+.42), 1.0), (90, 0, 0), 28)] + [cb((.04, .04, 1.1), 'Enamel_Coral', (-1.6, -(Wd+.42), 1.0), (0, a, 0), c=.01) for a in (0, 60, 120)]
    P += pipe([(2.6, Wd, 2.8), (3.0, Wd, 2.8), (3.0, Wd, 4.5)], .06, 'Copper', 10) + [gauge(.12, (2.6, -(Wd+.24), 2.3))]
    return P
def press_rollers():
    """Separate spinning rollers (axis along local X once yawed into place); returned as (parts, offset, rpm)."""
    out = []
    for (x, z, r, m, rpm) in ((-.9, 1.5, .55, 'Steel', 10), (.9, 1.5, .55, 'Rubber', -10), (0, 2.6, .34, 'Copper', 16)):
        P = [xform(cyl('rl', r, 2.3, m, bv=.01, n=32), (0, 0, 0), (90, 0, 0)), xform(cyl('rh', r*.5, 2.75, 'Brass', bv=.01, n=16), (0, 0, 0), (90, 0, 0))]
        P += [xform(cb((.05, 2.31, .02), 'Brass', (0, 0, r-.005), c=0), (0, 0, 0), (0, a, 0)) for a in (0, 90, 180, 270)]
        for o in P: o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))     # build along Y then turn so the axis is local X
        out.append((P, (x, 0, z), rpm))
    return out

def dressing_w4(L):
    D = L['drop']; HL = L['half']

    @dressing
    def props():
        S = {}
        def add(name, parts, at, box=None, note=None, **kw): S[name] = dict(parts=parts, at=at, **({'box': box} if box else {}), **({'note': note} if note else {}), **kw)
        t = text('EVERGREEN MINT', 1.3, .16, 'Brass', (0, -.17, 0), .03); w = width(t)+3.0
        P = [t, plate(notch(w, 2.2, .2), .30, 'Enamel_PressDark', (0, .30, 0), c=.04), plate(notch(w-.2, 2.0, .18), .05, 'Enamel_Press', (0, -.02, 0), c=.03, side=False)]
        P += [panel(w-.6, .05, .01, 'Brass', (0, -.07, s*.82), c=.004) for s in (-1, 1)]
        P += [disc(.95, .2, 'Brass', (0, -.05, 1.55), n=36, c=.04), disc(.82, .04, 'Enamel_Cream', (0, -.25, 1.55), n=36, c=.01, side=False)] + [xform(cb((.03, .01, .1), 'Ink', (0, -.30, .7), c=0), (0, 0, 1.55), (0, a, 0)) for a in range(0, 360, 30)]
        P += [xform(cb((.04, .01, .55), 'Ink', (0, -.31, .27), c=0), (0, 0, 1.55), (0, 50, 0)), xform(cb((.05, .01, .40), 'Ink', (0, -.315, .2), c=0), (0, 0, 1.55), (0, -70, 0))]
        for s in (-1, 1): P += [xform(lathe('lv', [(.0, 0), (.25, 0), (.25, .1), (.12, .5), (0, .55)], 'Leaf_Dark', n=6), (s*(w/2+.15), -.1, -.3), (0, 0, 0)), xform(lathe('lv', [(.0, 0), (.2, 0), (.2, .1), (.1, .4), (0, .45)], 'Leaf', n=6), (s*(w/2+.15), -.1, .15), (0, 0, 0))]
        add('Sign_Wing', P, [((0, 9.0, H-.95), 180)], note='with a clock face; in front of the +z steam mains')
        for l, n in enumerate(('PROOFING', 'PLATE ROOM', 'INTAGLIO', 'THE CURING VATS', 'MASTER PLATES')):
            t = text(n, .55, .07, 'Brass', (0, -.09, 0), .012); w = width(t)+1.0
            P = [t, plate(notch(w, 1.0, .12), .18, 'Enamel_PressDark', (0, .16, 0), c=.03), plate(notch(w-.12, .88, .1), .03, 'Enamel_Press', (0, -.01, 0), c=.02, side=False)] + [stud(.035, 'Brass', (s*(w/2-.1), -.05, z), n=6) for s in (-1, 1) for z in (-.34, .34)]
            h = HL[l]; y = -D*(l+1)
            add(f'Sign_L{l}', P, [((0, y+D*.78, h-.72), 180)] if l < len(HL)-1 else [((h-.5, y+D*.78, 0), -90)], note='on the riser of its level')
        add('IntaglioPress', press(), [((-11.2, 0, -36.5), 90), ((11.8, 0, -36.0), -90), ((-HL[2]+1.9, -D*3, -6), 90), ((HL[3]-1.9, -D*4, 3), -90)], box=[5.4, 3.4, 2.9], rollers=press_rollers(), note='hero press; Roller_IntaglioPress<k> children spin about local X')
        add('SheetStack', sheets(1.0, .7, .8) + [cb((1.1, .8, .12), 'Wood_Pallet', (0, 0, -.06), c=.01)], [((-13.8, .12, -46.8), 4), ((-12.6, .12, -46.9), -6), ((HL[1]-1.0, -D*2+.12, -9), 90), ((HL[1]-1.0, -D*2+.12, -7.6), 84), ((-HL[1]+1.0, -D*2+.12, 10), 90)], box=[1.1, .95, .8])
        P = [lathe('dr', [(0, 0), (.30, 0), (.30, .04), (.29, .1), (.29, .4), (.31, .42), (.29, .44), (.29, .8), (.30, .84), (.30, .88), (0, .88)], 'Ink_Green', n=20), cyl('cap', .05, .02, 'Brass', (.15, 0, .89), bv=.005, n=10), text('INK', .12, .01, 'Enamel_Cream', (0, -.295, .6), .002)]
        add('InkDrum', P, [((15.2, 0, -46.9), 0), ((14.5, 0, -46.6), 40), ((15.1, 0, -45.9), -20), ((-HL[4]+.8, -D*5, -5), 0), ((-HL[4]+.8, -D*5, -4.2), 30)], box=[.62, .9, .62])
        # drying lines strung across the hall above the money, sheets pegged to them
        P = [tube('ln', [(-8, 0, 0), (0, 0, -.35), (8, 0, 0)], .008, 'Rope', 5, smooth_pts=6)]
        for k in range(28):
            x = -7.4+k*.55; sag = -.35*(1-(x/8)**2); a = R(-6, 6); P += [xform(panel(.42, .30, .003, 'Paper_Sheet', c=0), (x, 0, sag-.17), (0, a, 0)), xform(panel(.36, .24, .002, 'Money', c=0), (x, -.0035, sag-.17), (0, a, 0)), xform(panel(.36, .24, .002, 'Money', c=0), (x, .0035, sag-.17), (0, a, 180)), cb((.02, .02, .06), 'Wood_Oak', (x, 0, sag), c=.004)]
        add('DryingLine', P, [((0, 10.2, z), 0) for z in (-16, -8, 0, 8, 16)] + [((z, 10.2, 0), 90) for z in (-20, 20)], note='16 m lines hung 10.2 m up between the walls; sheets sway')
        P = [cb((1.6, .8, .06), 'Wood_Oak', (0, 0, .92), c=.02)] + [cb((.08, .08, .9), 'Iron_Cast', (x, y, .45), c=.01) for x in (-.74, .74) for y in (-.34, .34)] + sheets(.9, .5, .06, (-.1, 0, .95), 3)
        P += [tube('arm', [(.6, .3, .95), (.6, .3, 1.5), (.3, .1, 1.65)], .015, 'Brass', 8, smooth_pts=3), lring(.12, .02, 'Brass', (.3, .1, 1.6), n=20), xform(disc(.11, .01, 'Glass', n=16, c=.002), (.3, .1, 1.6), (-90, 0, 0))]
        add('InspectTable', P, [((13.4, 0, -40.8), -90), ((-HL[0]+1.0, -D, 4), 90)], box=[1.6, 1.0, .8])
        P = [xform(cyl('roll', .55, 1.6, 'Paper_Sheet', bv=.02, n=28), (0, 0, .55), (0, 90, 0)), xform(cyl('core', .12, 1.64, 'Cardboard', bv=.005, n=14), (0, 0, .55), (0, 90, 0)), cb((1.8, 1.0, .1), 'Wood_Pallet', (0, 0, -.0), c=.01)]
        add('PaperRoll', P, [((-14.6, 0, -33.6), 90), ((HL[2]-1.0, -D*3, 8), 0)], box=[1.8, 1.1, 1.1])
        P = pipe([(0, 0, 0), (0, 0, 5.0), (0, .4, 5.4), (0, .4, 13)], .14, 'Copper', 16) + [xform(cyl('fl', .2, .06, 'Brass', bv=.01, n=16), (0, 0, z)) for z in (1.0, 3.0)] + wheel_valve(.2, (0, -.25, 1.6)) + gauge(.16, (.22, -.14, 2.2))
        add('SteamRiser', P, [((-15.6, 0, -47.6), 0), ((15.6, 0, -47.6), 0)], note='vertical main up a lobby corner into the ceiling')
        return S, w4_lights(L)

def w4_lights(L):
    D = L['drop']; HL = L['half']; out = []
    for x, z in ((-16, -16), (16, -16), (-16, 16), (16, 16), (0, 0), (0, 16)): out.append({'pos': [x, 11.0, z], 'color': '#EAFFE6', 'intensity': 55, 'range': 22, 'type': 'Point'})
    for x in (-11.2, 11.8): out.append({'pos': [x, 4.6, -36.3], 'color': '#FFE2A8', 'intensity': 30, 'range': 7, 'type': 'Point'})
    for l in range(1, len(HL)): out.append({'pos': [0, -D*(l+1)+3.4, 0], 'color': '#9CFFB8' if l == 3 else '#FFE2A8', 'intensity': 35, 'range': HL[l]*1.4, 'type': 'Point'})
    return out
