"""W5 The Reserve: an art-deco cathedral of money. White and rose marble, lapis, rich gold. Fluted half-columns at every
bay seam, stepped (ziggurat) lapis niches with gold sunbursts, chevron friezes. The centre of the ceiling opens into a
stepped deco lantern (Dome dressing) so the AUDIT machine has height above the dais at the bottom of THE CORE.
Levels: THE NAVE, THE GALLERY (gilt frames on red velvet), THE CRYPT (safe-deposit walls), THE TREASURY (gold bars on
shelves), THE SANCTUM (lapis sunbursts), THE CORE (vault locking bolts)."""
from wings import *

LAMPS = {'bay': {'color': '#FFD38A', 'intensity': 5, 'range': 6, 'note': 'fan sconces at (+-2.6, 6.8, .3)'},
         'hall': {'color': '#FFE4B0'}, 'lobby': {'color': '#FFDDA0'}, 'key': {'color': '#FFF0D8'}}
CEIL_SKIP = 8
CEIL_NOTE = '; skip tiles with |x| < 8 and |z| < 8 (the Dome dressing fills that 16 m opening)'

def frame(outline, w, d, m, y=0, closed=True):
    """Strips of width w and depth d along a polyline outline in XZ (front at y-d)."""
    P = []; n = len(outline)
    for i in range(n if closed else n-1):
        a, b = Vector(outline[i]), Vector(outline[(i+1) % n]); L = (b-a).length; c = (a+b)/2; ang = math.degrees(math.atan2(b.y-a.y, b.x-a.x))
        P.append(cb((L+w, d, w), m, (c.x, y-d/2, c.y), (0, -ang, 0), c=min(.012, w*.3), hide='+y'))
    return P
def zig(hw, z0, steps, i=0):
    """Stepped deco arch outline: vertical sides up to steps[0], then (half-width, z) steps to a flat top; inset by i (negative grows it)."""
    R = [(hw-i, z0+i), (steps[0][0]-i, steps[0][1]-i)]
    for k in range(1, len(steps)): R += [(steps[k][0]-i, steps[k-1][1]-i), (steps[k][0]-i, steps[k][1]-i)]
    return R + [(-x, z) for x, z in reversed(R)]
def bar(loc=(0, 0, 0), rz=0, L=.26, W=.085, H=.05, m='Gold_Rich'):
    """Trapezoid gold ingot, 12 tris."""
    l, w, t = L/2, W/2, .018
    V = [(-l, -w, 0), (l, -w, 0), (l, w, 0), (-l, w, 0), (-l+t, -w+t, H), (l-t, -w+t, H), (l-t, w-t, H), (-l+t, w-t, H)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return xform(raw(V, F, m, 40), loc, (0, 0, rz))
def bullion(nx, ny, layers, loc=(0, 0, 0), rz=0, m='Gold_Rich'):
    """Stacked pyramid of ingots, alternate layers crossed like a real vault stack."""
    P = []
    for k in range(layers):
        cx, cy = nx-k, ny-k
        if cx < 1 or cy < 1: break
        for i in range(cx):
            for j in range(cy): P.append(bar(((i-(cx-1)/2)*.27, (j-(cy-1)/2)*.09, k*.05), 0, m=m))
    return turn(P, loc, (0, 0, rz))
def star(r0, r1, n=5, cx=0, cz=0, a0=90): return [((r1 if k % 2 == 0 else r0)*math.cos(math.radians(a0+k*180/n))+cx, (r1 if k % 2 == 0 else r0)*math.sin(math.radians(a0+k*180/n))+cz) for k in range(2*n)]
def sunburst(r0, r1, n, loc, a0=10, a1=170, m='Gold_Rich', d=.02, gap=.45):
    """Half-sun of alternating rays on a -Y face."""
    step = (a1-a0)/n; return [wedge(r0, r1*(1 if k % 2 == 0 else .82), a0+k*step+step*gap/2, a0+(k+1)*step-step*gap/2, d, m, 1, loc, c=.004) for k in range(n)]
def chevrons(w, z, m='Gold_Rich', pitch=.5, y=0):
    o = [(-.2, 0), (0, .2), (.2, 0), (.2, .1), (0, .3), (-.2, .1)]
    return [plate([(x+a, z+b) for a, b in o], .05, m, (0, y, 0), c=.01) for x in [-w/2+pitch/2+k*pitch for k in range(int(round(w/pitch)))]]
def medallion(r, loc, m='Gold_Rich'):
    P = [disc(r, .06, m, (0, 0, 0), n=36, c=.02), ring(r*.80, r*.86, .03, 'Gold_Pale', (0, -.06, 0), n=36), plate(star(r*.22, r*.55), .05, m, (0, -.06, 0), c=.01)]
    return turn(P, loc)
def upper(w):
    """Frieze, cornice and lapis attic shared by WallBay and Header, 10.2 .. 13."""
    P = [mould([(.0, 10.1), (-.08, 10.1), (-.08, 10.2), (0, 10.2)], w, 'Gold_Rich'), field(w, 1.0, 'Marble_Black', (0, 0, 10.2), edge=.15)] + chevrons(w, 10.55, y=-.0)
    P += [mould([(.0, 11.2), (-.12, 11.2), (-.12, 11.3), (-.24, 11.3), (-.24, 11.42), (-.38, 11.42), (-.38, 11.56), (0, 11.56)], w, 'Gold_Rich'), field(w, 1.44, 'Marble_Lapis', (0, 0, 11.56), edge=.15)]
    P += [plate(star(.03, .08, 4, x, 12.25, 90), .02, 'Gold_Rich', c=.005) for x in [-w/2+.5+k*1.0 for k in range(int(w))]]
    return P

def register(L):
    D = L['drop']; F = L['floor']

    @piece('WallBay', .8, 22, WT)
    def wallbay():
        P = [mould([(.1, 0), (-.14, 0), (-.14, .44), (-.10, .50), (0, .52)], 8, 'Marble_Black'), mould([(0, .52), (-.06, .52), (-.06, .58), (0, .60)], 8, 'Gold_Rich'), field(8, 1.7, 'Marble_Rose', (0, 0, .60), edge=.15)]
        for x in (-2.3, 0, 2.3): P += [plate(rect(1.5, 1.1, x, 1.45), .02, 'Marble_Lapis', c=.01)] + frame(rect(1.5, 1.1, x, 1.45), .05, .05, 'Gold_Rich')
        P += [mould([(0, 2.3), (-.06, 2.3), (-.08, 2.33), (-.08, 2.38), (0, 2.42)], 8, 'Gold_Rich'), field(8, 7.7, 'Marble_White', (0, .0, 2.42), edge=.2)]
        # the stepped lapis niche: gold frame, sunburst, medallion, glow strips
        hw, z0, S = 1.5, 2.9, [(1.5, 7.4), (1.1, 8.2), (.7, 8.9), (.3, 9.4)]
        P += [plate(zig(hw, z0, S), .02, 'Marble_Lapis', c=.008)] + frame(zig(hw, z0, S, -.06), .14, .10, 'Gold_Rich') + frame(zig(hw, z0, S, -.26), .05, .05, 'Gold_Pale')
        P += sunburst(.42, 1.05, 11, (0, -.02, 7.25)) + [disc(.36, .04, 'Gold_Rich', (0, -.02, 7.25), n=24, c=.01)] + medallion(.72, (0, -.02, 5.0))
        for s in (-1, 1): P += [panel(.05, 4.3, .03, 'Glow_Gold', (s*1.3, -.02, 5.1), c=.01)] + [cb((.03, .04, 1.3), 'Gold_Rich', (s*k*.12, -.04, 3.45), c=.008) for k in range(1, 4)]
        P += [cb((.03, .04, 1.3), 'Gold_Rich', (0, -.04, 3.45), c=.008), cb((2.6, .2, .1), 'Marble_Black', (0, -.08, 2.92), c=.02, hide='+y')]
        # side panels with fan sconces
        for s in (-1, 1):
            x = s*2.55; P += [plate(rect(1.25, 3.4, x, 4.6), .02, 'Marble_Rose', c=.01)] + frame(rect(1.25, 3.4, x, 4.6), .06, .05, 'Gold_Rich')
            P += sunburst(.08, .42, 7, (x, -.03, 6.75), 0, 180, 'Gold_Rich', .04, .35) + [plate([(x+.3*math.cos(math.radians(a)), 6.75+.3*math.sin(math.radians(a))) for a in range(0, 181, 20)], .02, 'Glow_Gold', c=.004)]
            P += [cb((.3, .12, .08), 'Gold_Rich', (x, -.06, 6.72), c=.02)]
            P += [plate(rect(.8, .5, x, 8.6), .02, 'Marble_Lapis', c=.01)] + frame(rect(.8, .5, x, 8.6), .04, .04, 'Gold_Rich') + [plate(star(.05, .14, 4, x, 8.6, 90), .03, 'Gold_Rich', c=.006)]
        # fluted half-columns on the seams, gold bases and stepped capitals
        for s in (-1, 1):
            pr = []
            for i in range(25):
                th = math.radians((180 if s > 0 else 270)+90*i/24); r = .5-.03*(.5-.5*math.cos(2*math.pi*6*i/24)); pr.append((s*4+r*math.cos(th), r*math.sin(th)))
            P.append(post(pr, .9, 9.4, 'Marble_White', ang=60, cuts=1))
            base = lathe('cb', [(0, 0), (.66, 0), (.66, .3), (.62, .34), (.62, .5), (.56, .56), (.52, .7), (.5, .9), (0, .9)], 'Gold_Rich', (s*4, 0, 0), n=32, angle=40)
            cap = lathe('cc', [(0, 9.4), (.52, 9.4), (.56, 9.5), (.56, 9.62), (.62, 9.62), (.62, 9.76), (.70, 9.76), (.70, 9.92), (.80, 9.92), (.80, 10.1), (0, 10.1)], 'Gold_Rich', (s*4, 0, 0), n=32, angle=40)
            for o in (base, cap): P.append(clip(o, 'x4' if s > 0 else 'x-4', 'y.001'))
            P.append(clip(lathe_ring('nk', .5, .03, 'Gold_Pale', (s*4, 0, 8.9), (0, 0, 0), 32, 6, (1, 1, 1)), 'x4' if s > 0 else 'x-4', 'y.001'))
        P += upper(8)
        return P

    @piece('Header', .8, 22, HT)
    def header():
        P = [mould([(.70, 7.3), (.70, 6.5), (-.40, 6.5), (-.40, 7.3)], 4, 'Marble_Black'), mould([(-.40, 6.5), (-.44, 6.5), (-.44, 6.58), (-.40, 6.6)], 4, 'Gold_Rich'), mould([(-.40, 7.2), (-.44, 7.22), (-.44, 7.3), (-.40, 7.3)], 4, 'Gold_Rich')]
        P += chevrons(4, 6.76, y=-.40) + [mould([(0, 7.3), (-.06, 7.3), (-.06, 7.36), (0, 7.4)], 4, 'Gold_Rich'), field(4, 2.8, 'Marble_White', (0, 0, 7.4), edge=.2)]
        P += [plate([(1.5*math.cos(math.radians(a)), 7.45+1.5*math.sin(math.radians(a))) for a in range(0, 181, 10)], .02, 'Marble_Lapis', c=.008)] + sunburst(.35, 1.35, 13, (0, -.02, 7.45), 4, 176) + [disc(.3, .05, 'Gold_Rich', (0, -.02, 7.45), n=24, c=.01)]
        P += [arc([(1.5, 0), (1.5, -.06), (1.58, -.08), (1.62, -.04), (1.62, 0)], 'Gold_Rich', 0, 180, 24, (0, 0, 7.45))]
        P += upper(4)
        return P

    @piece('Ceiling', .5, 18, CT)
    def ceiling():
        """Lapis coffer with stepped gold edges and a gold rosette."""
        P = [square_([(2, -.16), (1.78, -.16), (1.78, .02)], 'Marble_White'), square_([(1.78, .02), (1.62, .02), (1.62, .12)], 'Gold_Rich'), square_([(1.62, .12), (1.44, .12), (1.44, .26)], 'Marble_White'), square_([(1.44, .26), (1.36, .26), (1.36, .30), (0, .30)], 'Marble_Lapis')]
        P += [down(disc(.42, .04, 'Gold_Rich', n=24, c=.01), .30), down(plate(star(.14, .36, 8, a0=90), .07, 'Gold_Pale', c=.01), .30), down(disc(.1, .1, 'Gold_Rich', n=12, c=.02), .30)]
        for k in range(4):
            a = math.radians(45+90*k); P.append(down(plate(star(.03, .1, 4, 1.05*math.cos(a), 1.05*math.sin(a)), .02, 'Gold_Rich', c=.005), .30))
        return P

    @piece('LobbyWall', .6, 24, HT, ground=0)
    def lobbywall():
        P = [mould([(.1, 0), (-.12, 0), (-.12, .36), (-.08, .42), (0, .44)], 4, 'Marble_Black'), mould([(0, .44), (-.05, .44), (-.05, .5), (0, .52)], 4, 'Gold_Rich'), field(4, 1.2, 'Marble_Rose', (0, 0, .52), edge=.12)]
        P += [mould([(0, 1.72), (-.05, 1.72), (-.06, 1.76), (0, 1.8)], 4, 'Gold_Rich'), field(4, 3.6, 'Marble_White', (0, 0, 1.8), edge=.2)]
        P += [plate(zig(.7, 2.1, [(.7, 4.0), (.45, 4.4), (.2, 4.7)]), .02, 'Marble_Lapis', c=.008)] + frame(zig(.7, 2.1, [(.7, 4.0), (.45, 4.4), (.2, 4.7)], -.05), .08, .07, 'Gold_Rich')
        P += medallion(.32, (0, -.02, 3.2)) + sunburst(.18, .45, 7, (0, -.02, 3.9))
        for s in (-1, 1):
            P += [cb((.36, .14, 3.6), 'Marble_White', (s*1.82, -.07, 3.6), c=.02, hide='+y', sharp='+x' if s > 0 else '-x')] + [cb((.03, .03, 3.4), 'Gold_Rich', (s*1.82+k*.09, -.145, 3.6), c=.006) for k in (-1, 0, 1)]
            P += [cb((.44, .2, .3), 'Gold_Rich', (s*1.8, -.08, 5.5), c=.03, hide='+y', sharp='+x' if s > 0 else '-x')]
        P += [mould([(0, 5.4), (-.1, 5.4), (-.1, 5.5), (-.2, 5.5), (-.2, 5.62), (0, 5.62)], 4, 'Gold_Rich'), field(4, .88, 'Marble_Black', (0, 0, 5.62), edge=.1)] + chevrons(4, 5.9)
        return P

    @piece('LobbyCeil', .4, 16, LCT)
    def lobbyceil():
        P = [square_([(2, 0), (1.9, 0), (1.9, .1)], 'Gold_Rich'), square_([(1.9, .1), (0, .1)], 'Marble_White')]
        for i in range(2):
            for j in range(2):
                x, y = -1+i*2, -1+j*2
                P += [down(plate(cut(1.6, 1.6, .2, x, -y), .03, 'Marble_Lapis', c=.01, side=True), .1), down(frame(cut(1.6, 1.6, .2, x, -y), .04, .05, 'Gold_Rich')[0], .1)][:1]
                P += [down(o, .1) for o in frame(cut(1.6, 1.6, .2, x, -y), .04, .05, 'Gold_Rich')] + [down(plate(star(.08, .26, 8, x, -y), .05, 'Gold_Rich', c=.01), .1)]
        return P

    @piece('FloorLobby', .25, 16, FT(2), floor=.7)
    def floorlobby():
        """Black marble, a gold compass star in rose marble, white marble corner diamonds."""
        P = [tile(0, 0, 2, 2, 'Gold_Rich', -.004, .004), tile(0, 0, 1.96, 1.96, 'Marble_Black', 0, .008)]
        P += [inlay(star(.08, .5, 8, a0=90), 'Marble_Rose', .003, .003), inlay(star(.05, .36, 4, a0=90), 'Gold_Rich', .004, .002)]
        P += [inlay([(x+.14*sx, y), (x, y+.14*sy), (x-.0, y)] if False else [(x, y-.16), (x+.16, y), (x, y+.16), (x-.16, y)], 'Gold_Rich', .003, .003) for x in (-.98, .98) for y in (-.98, .98) for sx, sy in ((1, 1),)]
        return P

    @piece('Rail', .25, 22, ((2, 0, 0), (-2, 0, 0)))
    def rail():
        """Deco balustrade: black marble plinth, gold urn balusters, white marble cap."""
        P = [cb((2, .3, .16), 'Marble_Black', (0, 0, .08), c=.02, hide='+x -x'), cb((2, .26, .12), 'Marble_White', (0, 0, .98), c=.03, hide='+x -x'), cb((2, .28, .03), 'Gold_Rich', (0, 0, .905), c=.006, hide='+x -x')]
        for k in range(8):
            x = -.875+k*.25; P.append(lathe('bl', [(0, .16), (.06, .16), (.06, .2), (.04, .24), (.07, .42), (.075, .5), (.05, .62), (.03, .72), (.045, .8), (.06, .84), (.06, .89), (0, .89)], 'Gold_Rich', (x, 0, 0), n=10))
        return P

    # ------------------------------------------------------------ levels (Drop 4)
    cop = [[(.0, -.3), (-.10, -.28), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]]
    @piece('Riser0', .4, 24, RT)     # THE NAVE: white marble, lapis lancet, gold reeds
    def riser0():
        P = [mould([(.06, 0), (-.08, 0), (-.08, .30), (-.04, .34), (.06, .36)], 2, 'Marble_Black'), field(2, D-.36, 'Marble_White', (0, 0, .36), edge=.15)]
        P += [plate(zig(.5, .7, [(.5, 2.7), (.32, 3.0), (.14, 3.2)]), .02, 'Marble_Lapis', c=.008)] + frame(zig(.5, .7, [(.5, 2.7), (.32, 3.0), (.14, 3.2)], -.04), .07, .06, 'Gold_Rich')
        P += [cb((.025, .03, 1.7), 'Gold_Rich', (k*.12, -.03, 1.6), c=.006) for k in (-2, -1, 0, 1, 2)] + sunburst(.1, .3, 5, (0, -.02, 2.6), 15, 165)
        P += coping(D, cop, ['Gold_Rich'])
        return P

    @piece('Riser1', .4, 24, RT)     # THE GALLERY: gilt frames on red velvet with a picture light
    def riser1():
        P = [mould([(.06, 0), (-.08, 0), (-.08, .30), (-.04, .34), (.06, .36)], 2, 'Marble_Black'), field(2, D-.36, 'Velvet_Red', (0, 0, .36), edge=.15), mould([(0, 1.0), (-.04, 1.0), (-.05, 1.04), (0, 1.08)], 2, 'Gold_Rich')]
        P += [plate(rect(1.3, 1.6, 0, 2.2), .04, 'Marble_Lapis', c=.01)] + frame(rect(1.4, 1.7, 0, 2.2), .12, .09, 'Gold_Rich') + frame(rect(1.22, 1.52, 0, 2.2), .03, .06, 'Gold_Pale')
        P += [disc(.42, .05, 'Gold_Pale', (0, -.04, 2.2), n=32, c=.015), ring(.34, .38, .02, 'Gold_Rich', (0, -.09, 2.2), n=32), lathe('bust', [(0, -.0), (.2, 0), (.16, .12), (.08, .18), (.12, .3), (.1, .4), (0, .44)], 'Gold_Rich', (0, -.09, 1.96), (90, 0, 0), n=10, scale=(1, .25, 1))][:4]
        P += [cb((.9, .1, .06), 'Gold_Rich', (0, -.2, 3.2), c=.02), panel(.84, .03, .01, 'Glow_Gold', (0, -.25, 3.17), (90, 0, 0), c=0), cb((.04, .2, .04), 'Gold_Rich', (0, -.1, 3.24), c=.01)]
        P += coping(D, cop, ['Gold_Rich'])
        return P

    @piece('Riser2', .4, 24, RT)     # THE CRYPT: safe-deposit wall
    def riser2():
        P = [mould([(.06, 0), (-.08, 0), (-.08, .30), (-.04, .34), (.06, .36)], 2, 'Marble_Black'), field(2, D-.36, 'Marble_Black', (0, 0, .36), edge=.15)]
        P += [plate(rect(1.86, 3.0, 0, 2.0), .04, 'Bronze', c=.01)]
        for i in range(4):
            for j in range(6):
                x, z = -.69+i*.46, .64+j*.47; P += [panel(.42, .43, .03, 'Gold_Pale', (x, -.04, z), c=.008), disc(.03, .02, 'Marble_Black', (x+.12, -.07, z), n=8, c=.004), panel(.12, .05, .005, 'Enamel_Cream', (x-.05, -.07, z+.12), c=0)]
        P += coping(D, cop, ['Gold_Rich'])
        return P

    @piece('Riser3', .4, 24, RT)     # THE TREASURY: gold bars on black marble shelves behind gold bars
    def riser3():
        dp = .5; P = [field(2, D, 'Marble_Black', (0, dp, 0), edge=.15), raw([(-1, -.02, .01), (1, -.02, .01), (1, dp, .01), (-1, dp, .01)], [(0, 1, 2, 3)], 'Marble_Black')]
        for j in range(3):
            z = .1+j*1.25; P += [cb((2, dp, .08), 'Marble_Rose', (0, dp/2-.02, z), c=.01, hide='+x -x'), cb((2, .04, .1), 'Gold_Rich', (0, -.04, z+.0), c=.01, hide='+x -x')]
            for i in range(7):
                for k in range(3 if (i+j) % 3 else 2):
                    P.append(bar((-.81+i*.27, .2+(k % 2)*.0, z+.04+k*.05), 0))
                    P.append(bar((-.81+i*.27, .3, z+.04+k*.05), 0))
        P += [cyl('gb', .018, D-.3, 'Gold_Rich', (x, -.12, D/2-.1), bv=0, n=8) for x in [-.9+k*.2 for k in range(10)]] + [cb((2, .06, .06), 'Gold_Rich', (0, -.12, z), c=.01, hide='+x -x') for z in (.35, D-.3)]
        P += coping(D, [[(dp, -.3), (-.16, -.28), (-.18, -.22), (-.18, -.01), (-.16, .012), (.16, .012)]], ['Gold_Rich'])
        return P

    @piece('Riser4', .4, 24, RT)     # THE SANCTUM: lapis with gold sunbursts
    def riser4():
        P = [mould([(.06, 0), (-.08, 0), (-.08, .30), (-.04, .34), (.06, .36)], 2, 'Gold_Rich'), field(2, D-.36, 'Marble_Lapis', (0, 0, .36), edge=.15)]
        P += sunburst(.25, 1.0, 9, (0, -.0, .36), 0, 180, 'Gold_Rich', .03, .4) + [plate([(.25*math.cos(math.radians(a)), .36+.25*math.sin(math.radians(a))) for a in range(0, 181, 15)], .05, 'Gold_Pale', c=.01)]
        P += [plate(star(.04, .1, 4, x, z), .02, 'Gold_Rich', c=.005) for x, z in ((-.6, 2.2), (.6, 2.2), (0, 2.8), (-.35, 3.2), (.35, 3.2))] + [cb((.03, .04, D-.36), 'Gold_Rich', (s*.98, -.02, D/2+.18), c=.006) for s in (-1, 1)]
        P += coping(D, cop, ['Gold_Rich'])
        return P

    @piece('Riser5', .4, 24, RT)     # THE CORE: vault locking bolts
    def riser5():
        P = [mould([(.06, 0), (-.08, 0), (-.08, .30), (-.04, .34), (.06, .36)], 2, 'Marble_Black'), field(2, D-.36, 'Marble_Black', (0, 0, .36), edge=.15)]
        P += [plate(rect(2, 2.6, 0, 2.1), .08, 'Bronze', c=.02)] + [cb((2, .1, .12), 'Gold_Rich', (0, -.1, z), c=.02, hide='+x -x') for z in (.86, 3.34)]
        for z in (1.45, 2.1, 2.75):
            P += [xform(cyl('bolt', .13, .34, 'Chrome', bv=.02, n=16), (0, -.24, z), (90, 0, 0)), xform(cyl('col', .19, .06, 'Gold_Rich', bv=.01, n=16), (0, -.1, z), (90, 0, 0))]
        P += [stud(.03, 'Gold_Rich', (x, -.08, z), n=6) for x in (-.85, -.55, .55, .85) for z in (1.0, 1.6, 2.2, 2.8, 3.2)]
        P += coping(D, cop, ['Gold_Rich'])
        return P

    @piece('Floor0', .25, 16, FT(F), floor=.7)    # black marble, white diamond, gold seam
    def floor0(): return [tile(0, 0, 1, 1, 'Gold_Rich', -.004, .004), tile(0, 0, .98, .98, 'Marble_Black', 0, .008), inlay([(0, -.12), (.12, 0), (0, .12), (-.12, 0)], 'Marble_Rose', .003, .003)]
    @piece('Floor1', .25, 16, FT(F), floor=.7)    # lapis with gold border
    def floor1(): return [tile(0, 0, 1, 1, 'Gold_Rich', -.004, .004), tile(0, 0, .97, .97, 'Marble_Lapis', 0, .008), inlay(star(.03, .12, 4), 'Gold_Rich', .003, .002)]
    @piece('Floor2', .25, 16, FT(F), floor=.7)    # black marble, rose cross
    def floor2(): return [tile(0, 0, 1, 1, 'Marble_Black', -.004, .004), inlay(rect(.04, .98), 'Gold_Rich', .003, .002), inlay(rect(.98, .04), 'Gold_Rich', .003, .002)]
    @piece('Floor3', .25, 16, FT(F), floor=.7)    # rose and black checker
    def floor3(): return [tile(0, 0, 1, 1, 'Gold_Rich', -.004, .004)] + [tile(x, y, .48, .48, 'Marble_Black' if (x > 0) == (y > 0) else 'Marble_Lapis', 0, .008) for x in (-.25, .25) for y in (-.25, .25)]
    @piece('Floor4', .25, 16, FT(F), floor=.7)    # lapis, gold star
    def floor4(): return [tile(0, 0, 1, 1, 'Marble_Black', -.004, .004), tile(0, 0, .96, .96, 'Marble_Lapis', 0, .008), inlay(star(.08, .3, 4, a0=45), 'Gold_Rich', .003, .002)]
    @piece('Floor5', .25, 16, FT(F), floor=.7)    # THE CORE: black marble with gold diamond
    def floor5(): return [tile(0, 0, 1, 1, 'Marble_Black', -.004, .004), inlay([(0, -.1), (.1, 0), (0, .1), (-.1, 0)], 'Gold_Rich', .003, .002)]

    for l in range(6):
        def mk(l=l): return stair(D, 'Marble_White', 'Gold_Rich', 'Marble_Black', 'Marble_Rose', 'Velvet_Red' if l in (1, 4) else None, 'Marble_Black', 'deco', 'Gold_Rich', 'Gold_Rich', 'Marble_Black', 'Gold_Rich')
        piece(f'Stair{l}', .4, 24)(mk)

    dressing_w5(L)

def square_(prof, m):
    cap = prof[-1][0] == 0; pts = prof[:-1] if cap else prof; V = []; F = []
    for h, z in pts: V += [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    for i in range(len(pts)-1): F += [(4*i+k, 4*i+4+k, 4*i+4+(k+1) % 4, 4*i+(k+1) % 4) for k in range(4)]
    if cap: n = len(pts)-1; F.append((4*n+3, 4*n+2, 4*n+1, 4*n))
    return raw(V, F, m, 30)

def dome():
    """Stepped ziggurat lantern over the 16 m ceiling opening, origin on the ceiling plane, rising 5 m to a glowing laylight."""
    P = [square_([(8.6, -.45), (7.85, -.45), (7.85, .15)], 'Gold_Rich'), square_([(7.85, .15), (7.6, .15), (7.6, 1.5)], 'Marble_White')]
    tiers = [(7.6, 1.5, 6.6, 2.7), (6.6, 2.7, 5.4, 3.8), (5.4, 3.8, 4.2, 4.8)]
    for k, (h0, z0, h1, z1) in enumerate(tiers):
        P += [square_([(h0, z0), (h0-.25, z0), (h0-.25, z0+.12)], 'Gold_Rich'), square_([(h0-.25, z0+.12), (h1, z0+.12), (h1, z1)], 'Marble_Lapis' if k % 2 == 0 else 'Marble_White')]
    P += [square_([(4.2, 4.8), (3.9, 4.8), (3.9, 5.0)], 'Gold_Rich'), square_([(3.9, 5.0), (0, 5.0)], 'Enamel_Laylight')]
    # gold ribs on each tier wall and a sunburst grille under the laylight
    for k, (h0, z0, h1, z1) in enumerate(tiers):
        for side in range(4):
            for t in (-.66, -.33, 0, .33, .66):
                o = cb((.06, .05, z1-z0-.12), 'Gold_Rich', (t*h1*2*.9/2*1.0, -(h1-.026), (z0+.12+z1)/2), c=.01); o.data.transform(Matrix.Rotation(math.radians(90*side), 4, 'Z')); P.append(o)
            o = plate(rect(h1*1.6, .3, 0, z0+.6), .03, 'Glow_Gold', (0, -h1+.0, 0), (0, 0, 180), c=.01) if k == 0 else None
            if o: o.data.transform(Matrix.Rotation(math.radians(90*side), 4, 'Z')); P.append(o)
    for k in range(16):
        a = math.radians(k*22.5); o = cb((.06, 3.9/max(abs(math.cos(a)), abs(math.sin(a))), .1), 'Gold_Rich', (0, 0, 4.92), (0, 0, 0), c=.01); o.data.transform(Matrix.Translation((0, 0, 0))); o.data.transform(Matrix.Rotation(a, 4, 'Z')); P.append(o)
    P += [down(o, 4.95) for o in [ring(1.0, 1.15, .1, 'Gold_Rich', n=40), ring(2.2, 2.32, .1, 'Gold_Rich', n=48), ring(3.2, 3.32, .1, 'Gold_Rich', n=56), disc(.5, .2, 'Gold_Rich', n=24, c=.04)]]
    P += [cyl('hang', .06, 1.2, 'Gold_Rich', (0, 0, 4.2), bv=0, n=10)]
    return P

def chandelier():
    """Three tiers of gold rings with glowing tubes, hanging 3.4 m below the origin (ceiling plane)."""
    P = [cyl('rod', .03, 1.8, 'Gold_Rich', (0, 0, -.9), bv=0, n=8), disc(.2, .06, 'Gold_Rich', (0, 0, 0), (90, 0, 0), n=16, c=.02)]
    P += [lathe('body', [(0, -1.8), (.12, -1.85), (.2, -2.2), (.12, -2.9), (.18, -3.2), (.06, -3.4), (0, -3.45)], 'Gold_Rich', n=16)]
    for r, z, n in ((1.0, -2.3, 14), (.72, -2.7, 10), (.46, -3.05, 8)):
        P += [lring(r, .035, 'Gold_Rich', (0, 0, z), n=36), lring(r, .025, 'Gold_Pale', (0, 0, z+.52), n=36)]
        P += [cyl('t', .035, .5, 'Glow_Gold', (r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z+.27), bv=0, n=6) for k in range(n)]
        P += [tube('arm', [(0, 0, -2.0), (r*.5*math.cos(a), r*.5*math.sin(a), z+.25), (r*math.cos(a), r*math.sin(a), z)], .018, 'Gold_Rich', 6, smooth_pts=3) for a in [2*math.pi*k/4+.4 for k in range(4)]]
    return P
def lring(R, r, m, loc=(0, 0, 0), rot=(0, 0, 0), n=24, k=6): return lathe_ring('lr', R, r, m, loc, rot, n, k, (1, 1, 1))

def vault_door():
    """Giant round vault door standing against a wall, face -Y, origin at the wall on the floor. 5.6 m across."""
    R, cz = 2.7, 2.95; P = []
    P += [arc([(R+.05, .0), (R+.05, -.1), (R+.15, -.2), (R+.45, -.2), (R+.55, -.1), (R+.55, 0)], 'Gold_Rich', 0, 360, 48, (0, 0, cz))]
    P += [lathe('door', [(0, 0), (R, 0), (R, .3), (R-.12, .42), (R-.3, .46), (R-.32, .56), (R*.62, .58), (R*.6, .66), (0, .68)], 'Steel', (0, -.0, cz), (90, 0, 0), n=48)]
    P += [ring(R*.62, R*.70, .04, 'Gold_Rich', (0, -.66, cz), n=48), ring(R-.32, R-.26, .04, 'Gold_Rich', (0, -.56, cz), n=48)]
    for k in range(12):
        a = 2*math.pi*k/12; x, z = (R-.08)*math.cos(a), cz+(R-.08)*math.sin(a)
        P.append(xform(cyl('lb', .1, .4, 'Chrome', bv=.02, n=12), (x*1.06, -.26, z*1+(z-cz)*.06), (0, -math.degrees(a)+90, 0)))
    P += [lring(.9, .07, 'Gold_Rich', (0, -1.05, cz), (90, 0, 0), 40, 8), cyl('hub', .26, .5, 'Gold_Rich', (0, -.85, cz), (90, 0, 0), bv=.03, n=20)]
    for a in (0, 60, 120): P.append(xform(cb((1.8, .08, .1), 'Gold_Rich', c=.03), (0, -1.05, cz), (0, a, 0)))
    P += [sphere('kn', .1, 'Gold_Rich', (.9*math.cos(math.radians(a)), -1.05, cz+.9*math.sin(math.radians(a))), u=10, v=6) for a in range(0, 360, 60)]
    P += [ring(.3, .52, .02, 'Enamel_Cream', (1.2, -.62, cz+1.2), n=24)][:0]
    P += [cb((.5, .8, 1.6), 'Steel', (R+.5, -.35, cz), c=.06), cyl('hg', .18, 1.9, 'Chrome', (R+.55, -.8, cz), bv=.02, n=16)]
    P += [text('RESERVE', .26, .03, 'Gold_Rich', (0, -.70, cz-1.2), .006)]
    return P
def torchere(h=2.2):
    P = [lathe('st', [(0, 0), (.32, 0), (.32, .08), (.2, .14), (.08, .3), (.05, .5), (.05, h-.5), (.08, h-.4), (.06, h-.3), (.12, h-.24), (0, h-.24)], 'Gold_Rich', n=16)]
    P += [lathe('bw', [(0, h-.3), (.14, h-.28), (.36, h-.1), (.44, h), (.40, h), (.30, h-.08), (0, h-.12)], 'Gold_Pale', n=20), disc(.36, .04, 'Glow_Gold', (0, 0, h-.06), (-90, 0, 0), n=20, c=.01)]
    return P
def urn():
    P = [cb((.7, .7, 1.0), 'Marble_Black', (0, 0, .5), c=.03), cb((.78, .78, .08), 'Gold_Rich', (0, 0, 1.0), c=.02)]
    P += [lathe('u', [(0, 1.04), (.24, 1.04), (.24, 1.1), (.12, 1.18), (.14, 1.3), (.36, 1.55), (.38, 1.75), (.28, 1.92), (.32, 1.98), (.32, 2.02), (0, 2.02)], 'Gold_Rich', n=24)]
    P += [xform(lring(.12, .025, 'Gold_Rich', n=16), (s*.36, 0, 1.78), (90, 0, 0)) for s in (-1, 1)]
    P += [xform(lathe('lv', [(0, 0), (.2, 0), (.2, .08), (.08, .5), (0, .56)], 'Leaf_Dark', n=6), (math.cos(a)*.16, math.sin(a)*.16, 1.98), (math.cos(a)*25, math.sin(a)*25, 0)) for a in [k*1.256 for k in range(5)]]
    return P
def stanchions(n=3, gap=1.6):
    P = []
    for k in range(n):
        x = (k-(n-1)/2)*gap; P += [lathe('sp', [(0, 0), (.18, 0), (.18, .04), (.05, .1), (.03, .9), (.05, .94), (0, 1.02)], 'Gold_Rich', (x, 0, 0), n=12), sphere('sb', .055, 'Gold_Rich', (x, 0, 1.0), u=10, v=6)]
        if k < n-1: P.append(tube('rope', [(x, 0, .9), (x+gap/2, 0, .68), (x+gap, 0, .9)], .03, 'Velvet_Red', 8, smooth_pts=4))
    return P
def dais():
    """Three-tier round marble dais for the bottom level; AUDIT hangs above it."""
    P = []
    for k, (r, m) in enumerate(((4.6, 'Marble_Black'), (3.7, 'Marble_White'), (2.8, 'Marble_Rose'))):
        z = k*.2; P += [lathe('t', [(0, z), (r, z), (r, z+.17), (r-.03, z+.2), (0, z+.2)], m, n=64), lathe_ring('gr', r-.02, .025, 'Gold_Rich', (0, 0, z+.19), (0, 0, 0), 64, 5, (1, 1, 1))]
    P += [flat(plate(star(.4, 1.9, 8, a0=90), .02, 'Gold_Rich', c=.006, side=False), .6), flat(disc(.6, .02, 'Marble_Lapis', n=32, c=.006, side=False), .605)]
    P += [ring(1.9, 2.0, .02, 'Gold_Rich', n=64)][:0]
    return P

def dressing_w5(L):
    D = L['drop']; HL = L['half']

    @dressing
    def props():
        S = {}
        def add(name, parts, at, box=None, note=None, **kw): S[name] = dict(parts=parts, at=at, **({'box': box} if box else {}), **({'note': note} if note else {}), **kw)
        t = text('THE RESERVE', 1.25, .16, 'Gold_Rich', (0, -.17, 0), .03); w = width(t)+2.6
        P = [t, plate(zig(w/2, -1.0, [(w/2, .6), (w/2-.4, 1.0), (w/2-.9, 1.3)]), .3, 'Marble_Black', (0, .3, 0), c=.04)] + frame(zig(w/2, -1.0, [(w/2, .6), (w/2-.4, 1.0), (w/2-.9, 1.3)], -.06), .1, .08, 'Gold_Rich', -.0)
        P += sunburst(.5, 1.7, 15, (0, -.02, 1.3), 6, 174, 'Gold_Rich', .05) + [disc(.46, .08, 'Gold_Rich', (0, -.02, 1.3), n=28, c=.02), plate(star(.12, .32, 5, 0, 1.3), .05, 'Gold_Pale', (0, -.1, 0), c=.01)]
        P += [panel(w-.8, .05, .01, 'Glow_Gold', (0, -.05, -.75), c=0)]
        add('Sign_Wing', P, [((0, 8.3, H-.95), 180)], note='gold sunburst crest; in front of the +z niche bay seam')
        for l, n in enumerate(('THE NAVE', 'THE GALLERY', 'THE CRYPT', 'THE TREASURY', 'THE SANCTUM', 'THE CORE')):
            t = text(n, .5, .07, 'Gold_Rich', (0, -.09, 0), .012); w = width(t)+1.1
            P = [t, plate(zig(w/2, -.45, [(w/2, .3), (w/2-.25, .5)]), .16, 'Marble_Black', (0, .14, 0), c=.03)] + frame(zig(w/2, -.45, [(w/2, .3), (w/2-.25, .5)], -.04), .05, .05, 'Gold_Rich', .0) + [plate(star(.04, .12, 4, s*(w/2-.3), 0), .03, 'Gold_Rich', c=.006) for s in (-1, 1)]
            h = HL[l]; y = -D*(l+1)
            add(f'Sign_L{l}', P, [((0, y+D*.8, h-.62), 180)] if l < len(HL)-1 else [((h-.62, y+D*.8, 0), -90)], note='on the riser of its level')
        add('Dome', dome(), [((0, 12.7, 0), 0)], shadows=False, note='fills the ceiling opening (Ceiling tiles skipped where |x|,|z| < 8); clear height above the dais', dist=1.2, rays=16)
        add('Chandelier', chandelier(), [((x, 12.7, z), 0) for x, z in ((-18, -18), (18, -18), (-18, 18), (18, 18), (0, -18), (0, 18), (-18, 0), (18, 0))], shadows=False, note='hangs 3.45 m; keep centre clear for AUDIT')
        add('VaultDoor', vault_door(), [((-15.05, 0, -40.0), 90)], box=[6.6, 5.9, 1.2], boxc=[0, 2.95, .55], note='hero door on the lobby -x wall')
        P = bullion(5, 4, 4, (0, 0, .14)) + [cb((1.7, .7, .14), 'Marble_Black', (0, 0, .07), c=.02)]
        add('Bullion', P, [((9.5, 0, -45.6), 0), ((-6.8, 0, -45.6), 0), ((HL[1]-1.2, -D*2, -6), 90), ((HL[1]-1.2, -D*2, 6), 90), ((-HL[3]+1.2, -D*4, 0), 90), ((HL[4]-1.0, -D*5, -4), 90), ((-HL[4]+1.0, -D*5, 4), 90)], box=[1.7, .35, .7])
        add('Column', [post([(.55*math.cos(math.radians(a)), .55*math.sin(math.radians(a))) for a in range(180, 541, 10)], .8, 5.6, 'Marble_White', ang=40)] + [lathe('b', [(0, 0), (.75, 0), (.75, .3), (.66, .4), (.6, .62), (.55, .8), (0, .8)], 'Gold_Rich', n=32), lathe('c', [(0, 5.6), (.6, 5.6), (.66, 5.8), (.76, 5.86), (.76, 6.06), (.9, 6.1), (.9, 6.5), (0, 6.5)], 'Gold_Rich', n=32)] + [cb((.04, .04, 4.6), 'Gold_Rich', (.55*math.cos(math.radians(a)), .55*math.sin(math.radians(a)), 3.2), (0, 0, a), c=.008) for a in range(0, 360, 30)],
            [((-8.2, 0, -33.4), 0), ((8.2, 0, -33.4), 0)], box=[1.5, 6.5, 1.5], note='floor-to-lobby-ceiling columns flanking the opening')
        add('Torchere', torchere(), [((s*4.1, -D*6+.0, t*4.1), 0) for s in (-1, 1) for t in (-1, 1)] + [((-14.4, 0, -33.4), 0), ((14.4, 0, -33.4), 0)], box=[.7, 2.2, .7])
        add('Urn', urn(), [((-14.4, 0, -46.9), 0), ((14.4, 0, -46.9), 0), ((-HL[0]+.9, -D, -HL[0]+.9), 0), ((HL[0]-.9, -D, HL[0]-.9), 0), ((HL[0]-.9, -D, -HL[0]+.9), 0), ((-HL[0]+.9, -D, HL[0]-.9), 0)], box=[.8, 2.3, .8])
        add('Stanchions', stanchions(), [((-3.0, 0, -36.6), 0), ((3.0, 0, -36.6), 0), ((0, -D*3, -HL[2]+1.6), 0)], box=[3.4, 1.0, .3])
        add('Dais', dais(), [((0, -D*6, 0), 0)], box=[9.2, .6, 9.2], boxc=[0, .3, 0], note='bottom-level centre; AUDIT machine hangs above (nothing else overhead)')
        return S, w5_lights(L)

def w5_lights(L):
    D = L['drop']; HL = L['half']; out = []
    for x, z in ((-18, -18), (18, -18), (-18, 18), (18, 18), (0, -18), (0, 18), (-18, 0), (18, 0)): out.append({'pos': [x, 9.6, z], 'color': '#FFD08A', 'intensity': 40, 'range': 16, 'type': 'Point', 'note': 'chandelier'})
    out.append({'pos': [0, 17.0, 0], 'color': '#FFE6B8', 'intensity': 60, 'range': 50, 'type': 'Spot', 'at': [0, -D*6, 0], 'angle': 34, 'shadow': True, 'note': 'laylight shaft onto the dais'})
    for l in range(1, len(HL)): out.append({'pos': [0, -D*(l+1)+3.0, 0], 'color': '#FFD9A0' if l != 4 else '#9DB8FF', 'intensity': 30, 'range': HL[l]*1.4, 'type': 'Point'})
    for s in (-1, 1): out.append({'pos': [s*4.1, -D*6+2.4, 0], 'color': '#FFC65A', 'intensity': 14, 'range': 6, 'type': 'Point', 'note': 'torcheres'})
    return out
