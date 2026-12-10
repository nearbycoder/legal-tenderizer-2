"""Ride-on machines for the Wheels pillar: Penny's Dozer and the Harvester.
Front is -Y, origin on the ground under the middle of the machine. The driver's left is +X (Unity -X after export).
Moving parts are separate objects pivoted where they turn. Run: blender -b --factory-startup -P art/blender/rides.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import pal_machines  # noqa: F401  (adds Tread, Belt, Enamel_Green ... to PALETTE)

def fin(name, groups, pivots=None, ao=.5, ground=0, views=(), size=(900, 700), moving=(), alone=(), **kw):
    """Moving parts are baked against the still body (so they carry its contact shadow) unless listed in alone."""
    objs = pack(groups, pivots); still = [o for o in objs if o.name not in moving]; bake_ao(still, ao, 32, ground=ground)
    for o in objs:
        if o.name in moving: bake_ao([o], ao, 32, others=[] if o.name in alone else still, ground=None if o.name in alone else ground)
    ship(name, objs, 'Props')
    if views: sheet(name, views, size, **kw)
    return objs

def uv_mesh(name, V_, F_, U_, mats, mi, ang=40):
    """Mesh with one UV per vertex (U_) and per-face material index (mi)."""
    o = mesh(name, V_, F_, mats[0], ang, False)
    for m in mats[1:]: o.data.materials.append(mat(m))
    o.data.polygons.foreach_set('material_index', mi); uv = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: uv.data[l.index].uv = U_[l.vertex_index]
    o.data.update(); return o

def track(name, x, y0, y1, cz, R, W=.34, t=.05, lug=.03, P=.13, pins=True):
    """Crawler track round two wheel centres (y0, y1) at height cz. UV v = metres along the loop (0..L), u = metres across.
    The lugs are moulded in; a texture scrolled along v at track speed makes the belt run."""
    S = y1-y0; L = 2*S+TAU*R; n = max(8, round(L/P)); P = L/n; ym = (y0+y1)/2
    def at(d):
        d %= L; h = S/2
        if d < h: return Vector((0, ym+d, cz-R)), Vector((0, 0, -1))
        d -= h
        if d < math.pi*R: a = -math.pi/2+d/R; return Vector((0, y1+R*math.cos(a), cz+R*math.sin(a))), Vector((0, math.cos(a), math.sin(a)))
        d -= math.pi*R
        if d < S: return Vector((0, y1-d, cz+R)), Vector((0, 0, 1))
        d -= S
        if d < math.pi*R: a = math.pi/2+d/R; return Vector((0, y0+R*math.cos(a), cz+R*math.sin(a))), Vector((0, math.cos(a), math.sin(a)))
        d -= math.pi*R; return Vector((0, y0+d, cz-R)), Vector((0, 0, -1))
    hw = W/2; ds, lf = [], []
    for k in range(n):
        for f, l in ((0, 0), (.20, 0), (.28, 1), (.64, 1), (.72, 0)): ds.append((k+f)*P); lf.append(l)
    ds.append(L); lf.append(0)
    def prof(l):     # a shallow groove down the middle splits each lug into two pads
        return [(-hw, -t/2), (-hw, t/2-.008), (-hw+.010, t/2+lug*l), (-.03, t/2+lug*min(l, .45)), (.03, t/2+lug*min(l, .45)), (hw-.010, t/2+lug*l), (hw, t/2-.008), (hw, -t/2), (.06, -t/2), (-.06, -t/2)]
    k_ = 10; V_, F_, U_, M_ = [], [], [], []
    for d, l in zip(ds, lf):
        p, nn = at(d)
        for xx, hh in prof(l): V_.append((x+xx, p.y+nn.y*hh, p.z+nn.z*hh)); U_.append((xx+hw, d))
    for i in range(len(ds)-1):
        for j in range(k_):
            a, b = i*k_+j, i*k_+(j+1) % k_; F_.append((a, b, b+k_, a+k_)); M_.append(1 if 1 <= j <= 5 else 0)
    o = uv_mesh(name, V_, F_, U_, ['Gunmetal', 'Tread'], M_, 35)
    P_ = [o]
    if pins:     # link pin heads on both flanks
        for k in range(n):
            p, nn = at((k+.5)*P)
            for s in (-1, 1): P_.append(aim(lathe('pn', [(.016, -.004), (.016, .004), (.011, .010), (0, .012)], 'Steel', n=8, angle=50), (x+s*(hw-.002), p.y, p.z), (s, 0, 0)))
    return P_, L

def gear(r1, r2, teeth, depth, m, bv=.004):
    """Toothed plate in the XZ plane, extruded along Y."""
    pts = []; d = 180/teeth
    for i in range(teeth):
        a = 360*i/teeth; pts += [polar(r1, a-d*.92), polar(r2, a-d*.42), polar(r2, a+d*.42), polar(r1, a+d*.92)]
    return prism('gr', pts, depth, m, bv=bv, seg=1)

def roadwheel(r, w, s, loc, face='Enamel_Coral', ports=5, big=True):
    """Track wheel turning about X. s = +1 outer face towards +X. Built at the origin then moved to loc (its pivot)."""
    P = []
    P.append(lathe('rm', [(r*.62, -w/2), (r*.96, -w/2), (r, -w/2+.012), (r, w/2-.012), (r*.96, w/2), (r*.62, w/2)], 'Gunmetal', n=40))
    P.append(lathe('rf', [(r*.97, 0), (r*.97, .010), (r*.90, .018), (r*.80, .014), (r*.62, .012), (r*.36, .030), (r*.22, .034), (0, .034)], face, n=40))
    P.append(torus('rt', r*.91, .009, 'Enamel_Cream', (0, 0, .016), n=40, k=6))
    if big:
        g = gear(r*.70, r*.80, 12, .016, 'Brass'); xform(g, rot=(90, 0, 0)); xform(g, (0, 0, .002)); P.append(g)
    for i in range(ports):
        a = TAU*i/ports+.3; c = (r*.55*math.cos(a), r*.55*math.sin(a))
        P += [disc(r*.13, 'Iron', (c[0], c[1], .021), (0, 0, 1), 16), torus('pr', r*.135, .008, 'Chrome', (c[0], c[1], .020), n=18, k=5)]
    P += [lathe('hb', [(r*.24, .030), (r*.24, .046), (r*.19, .062), (r*.08, .074), (0, .076)], 'Brass', n=24), xform(text('$', r*.22, .012, 'Enamel_CoralDark', (0, -.074, 0), res=1), rot=(-90, 0, 0))]
    P += ring(lambda i: hexbolt(.010, (r*.30, 0, .040), (0, 0, 1), 'Steel'), 6)
    # inner face (towards the hull)
    P.append(disc(r*.62, 'Iron', (0, 0, -w/2), (0, 0, -1), 24))
    for q in P: xform(q, rot=(0, 90*s, 0)); xform(q, loc)
    return P

# ------------------------------------------------------------------ DOZER
if want('Dozer'):
    reset(); B, BL, HP, TL, TR, ST, SW, EX, BC = [], [], [], [], [], [], [], [], []; W = {}
    TX, CZ, TRR, Y0, Y1 = .62, .29, .265, -.66, .66          # track centre x, wheel height, belt radius, idler / sprocket y
    YB, YH = -1.0, 1.06                                         # blade back, hopper hinge
    MU, CO, CR = 'Enamel_Mustard', 'Enamel_Coral', 'Enamel_Cream'
    for nm, s in (('TrackL', 1), ('TrackR', -1)):
        q, LEN = track(nm, s*TX, Y0, Y1, CZ, TRR); (TL if s > 0 else TR).extend(q)
    # wheels: idler, road wheel, sprocket per side. Wheel0-2 left (+X) front to back, Wheel3-5 right
    WP = {}
    for base, s in ((0, 1), (3, -1)):
        for k, (y, z, r) in enumerate(((Y0, CZ, .238), (0, .212, .160), (Y1, CZ, .238))):
            nm = f'Wheel{base+k}'; W[nm] = roadwheel(r, .22, s, (s*TX, y, z), big=k != 1, ports=5 if k != 1 else 4); WP[nm] = (s*TX, y, z)
    # ---- track frames and fenders
    for s in (-1, 1):
        B += [box('tf', (.16, 1.18, .20), 'Gunmetal', (s*TX, 0, CZ+.02), bv=.04, seg=2), box('tb', (.10, .30, .16), 'Iron', (s*(TX-.16), 0, CZ+.02), bv=.03, seg=2)]
        fp = [(s*TX, -.66+.38*math.cos(rad(a)), CZ+.38*math.sin(rad(a))) for a in range(160, 89, -14)]+[(s*TX, y, CZ+.38) for y in (-.40, -.10, .20, .50)]+[(s*TX, .66+.38*math.cos(rad(a)), CZ+.38*math.sin(rad(a))) for a in range(90, 9, -16)]
        xs = [-.205+.41*i/16 for i in range(17)]; outer = [(x, .052*(1-(abs(x)/.205)**3)) for x in xs]; inner = [(x*.93, .052*(1-(abs(x)/.205)**3)*.93-.022) for x in xs[::-1]]
        B.append(sweep('fd', fp, outer+inner, MU, side=(1, 0, 0), ang=40))
        B.append(sweep('fs', fp, [(-.012, .056), (.012, .056), (.010, .064), (-.010, .064)], CR, side=(1, 0, 0)))      # cream pinstripe down the crown
        B.append(sweep('fl', fp, [(.20, -.020), (.214, -.012), (.214, .010), (.20, .016)], 'Chrome', side=(1, 0, 0)))     # chrome edge on the outside lip
        B.append(sweep('fl2', fp, [(-.214, -.012), (-.20, -.020), (-.20, .016), (-.214, .010)], 'Chrome', side=(1, 0, 0)))
        # bullet headlight on the fender nose
        hx, hy, hz = s*TX, -.86, .74
        B += [aim(lathe('hl', [(0, -.16), (.03, -.155), (.075, -.115), (.090, -.06), (.092, 0), (.096, .006), (.096, .018), (.088, .022)], 'Chrome', n=28), (hx, hy, hz), (0, -1, 0)), aim(lathe('hg', [(.088, .015), (.080, .030), (.050, .040), (0, .043)], 'Glow_Warm', n=24, angle=70), (hx, hy, hz), (0, -1, 0)), torus('hr', .090, .008, 'Gold', (hx, hy-.020, hz), (90, 0, 0), 28, 6)]
        B += [tube('hs', [(hx, hy+.12, hz-.04), (hx, hy+.18, hz-.10), (hx, hy+.20, CZ+.40)], .022, 'Chrome', 10, smooth_pts=3), box('fb', (.12, .10, .03), 'Gunmetal', (hx, hy+.20, CZ+.40), bv=.012, seg=1)]
        # side step plate with rivets bridging fender and hull
        B += [box('stp', (.26, .34, .035), 'Steel', (s*TX, .30, CZ+.41), bv=.012, seg=1)]
    # ---- hull: tub, deck, nose cone, hood
    B += [box('tub', (.88, 1.84, .42), 'Gunmetal', (0, .05, .40), bv=.05, seg=2), box('dk', (.94, 1.10, .05), 'Iron', (0, .43, .645), bv=.018, seg=2)]
    B += [box('dg', (.012, 1.02, .006), 'Steel', (x, .43, .672), bv=0) for x in (-.30, -.15, 0, .15, .30)]
    def hood_fn(u, v):
        """u round the cross-section (side, over the top, other side), v front to back."""
        y = -.92+.78*v; nose = 1-(1-min(1, v/.22))**2.2; w = .40*(.72+.28*nose); h = .30*(.55+.45*nose)+.05*v
        a = math.pi*(1-u); c, sn = math.cos(a), math.sin(a); e = 2.6
        x = w*math.copysign(abs(c)**(2/e), c); z = .60+h*abs(sn)**(2/e)
        return (x, y, z)
    def hw_at(v, z):
        """Half width of the hood at depth v and height z."""
        x0, _, _ = hood_fn(1, v); top = hood_fn(.5, v)[2]; f = max(0, min(1, (z-.60)/max(1e-4, top-.60))); sn = f**(2.6/2); return x0*max(0, 1-sn*sn)**(1/2.6)
    hd = grid('hood', hood_fn, 40, 22, MU, ang=55); B.append(hd)
    B.append(grid('hc', lambda u, v: (hood_fn(u, 0)[0]*(1-v), -.92, .60+(hood_fn(u, 0)[2]-.60)*(1-v)), 40, 1, MU, ang=55, flip=True))
    # cream speed stripes and a coral belly band
    for i, z in enumerate((.74, .79, .84)):
        for s in (-1, 1): B.append(tube('ss', [(s*(hw_at(v, z)+.002), -.92+.78*v, z) for v in (.30+.07*i, .40+.07*i, .55, .75, .97)], .009, CR if i != 1 else 'Chrome', 6))
    B += [box('hb', (.86, .80, .06), CO, (0, -.54, .625), bv=.025, seg=2), sweep('hbt', [(-.43, -.94, .655), (.43, -.94, .655)], [(-.0, -.012), (.03, -.012), (.03, .012), (0, .012)], 'Gold', side=(0, -1, 0))]
    # waterfall grille in a gold horseshoe surround
    gw = [(x*.235, .66+z) for x, z in [(-1, 0), (1, 0), (1, .16), (.85, .23), (.5, .27), (0, .285), (-.5, .27), (-.85, .23), (-1, .16)]]
    B += [prism('gb', gw, .03, 'Iron', (0, -.93, 0), bv=.008, seg=1), frame('gf', gw, [(-.006, -.004), (-.004, .012), (.012, .020), (.026, .012), (.030, -.004)], 'Gold', -.945)]
    for i in range(9):
        x = -.20+.05*i; top = .66+.285*(1-(abs(x)/.235)**2)*.92
        B.append(tube('gbar', [(x, -.952, .672), (x, -.957, (top+.672)/2), (x, -.952, top-.012)], .0085, 'Chrome', 8))
    B += [prism('em', [polar(.07, 90+36*i*1, 0, .98) if i % 2 == 0 else polar(.034, 90+36*i, 0, .98) for i in range(10)], .02, 'Gold', (0, -.90, 0), (-14, 0, 0), bv=.006, seg=1)]
    B += [cyl('emc', .036, .03, CO, (0, -.905, .985), (76, 0, 0), .006, 1, 20)]
    # name on the hood sides
    for s in (-1, 1):
        g = text('DOZER', .085, .012, CR, res=2); xform(g, rot=(0, 0, 90*s)); xform(g, (0, -.40, .70)); deform(g, lambda v, s=s: Vector((s*(hw_at((v.y+.92)/.78, v.z)+.002)+v.x, v.y, v.z))); B.append(g)
    # cowl and dash
    B += [box('cw', (.80, .16, .30), MU, (0, -.12, .79), bv=.06, seg=3), box('dp', (.62, .05, .17), 'Wood_Gloss', (0, -.035, .86), (-28, 0, 0), bv=.02, seg=2)]
    B += dial(.050, (-.19, -.008, .865), (0, .88, .47), roll=0, needle=30, depth=.04)+dial(.050, (.19, -.008, .865), (0, .88, .47), roll=0, needle=-60, depth=.04)
    B += [box('dl', (.016, .02, .016), 'Glow_Mint', (x, -.016, .905), (-28, 0, 0), .004, 1) for x in (-.07, .07)]
    # low deco aero screen on the cowl
    ws = [(x, z) for x, z in [(-.34, .935), (.34, .935), (.34, 1.06), (.30, 1.11), (.20, 1.14), (-.20, 1.14), (-.30, 1.11), (-.34, 1.06)]]
    wsc = curve([(x, 0, z) for x, z in ws], 3, True)
    B += [frame('wsf', [(p.x, p.z) for p in wsc], [(-.012, -.010), (-.012, .010), (.008, .012), (.012, 0), (.008, -.012)], 'Chrome', -.19)]
    B += [mesh('wsg', [(p.x, -.19, p.z) for p in wsc]+[(0, -.19, 1.03)], [(len(wsc), i, (i+1) % len(wsc)) for i in range(len(wsc))], 'Glass', 40, False)]
    B += [mesh('wsg2', [(p.x, -.19, p.z) for p in wsc]+[(0, -.19, 1.03)], [(len(wsc), (i+1) % len(wsc), i) for i in range(len(wsc))], 'Glass', 40, False)]
    B += [box('wsb', (.04, .04, .06), 'Gunmetal', (s*.30, -.19, .935), bv=.01, seg=1) for s in (-1, 1)]
    # steering column and wheel (column axis below)
    SA = Vector((0, .46, .89)); HUB = Vector((0, .07, 1.05)); cb = HUB-SA*.28
    B += [tube('col', [cb, HUB-SA*.06], .026, 'Chrome', 12), aim(lathe('cbt', [(.07, -.02), (.07, .02), (.045, .06), (.03, .10)], 'Gunmetal', n=20), cb, SA)]
    SW += [aim(torus('swr', .165, .020, 'Wood_Gloss', n=48, k=10), HUB, SA), aim(lathe('swh', [(.05, -.03), (.055, .0), (.045, .03), (0, .036)], 'Chrome', n=20), HUB, SA)]
    for i in range(3):
        a = 90+120*i; SW.append(aim(xform(tube('sp', [(.04*math.cos(rad(a)), .04*math.sin(rad(a)), .012), (.10*math.cos(rad(a)), .10*math.sin(rad(a)), -.002), (.155*math.cos(rad(a)), .155*math.sin(rad(a)), -.004)], .011, 'Chrome', 8, smooth_pts=2), (0, 0, 0)), HUB, SA))
    SW += [aim(prism('swc', star(.030), .012, 'Gold', (0, 0, 0), (-90, 0, 0), bv=.003, seg=1), HUB+SA*.038, SA)]
    # seat: tuck-and-roll bucket on a sprung chrome post
    SY = .30; P = [cyl('sp0', .10, .03, 'Gunmetal', (0, SY, .685), bv=.01), cyl('sp1', .035, .10, 'Chrome', (0, SY, .74), bv=0, n=16), torus('spr', .055, .012, 'Steel', (0, SY, .72), n=20, k=6), torus('spr', .055, .012, 'Steel', (0, SY, .75), n=20, k=6)]
    P += [box('pan', (.54, .46, .05), 'Gunmetal', (0, SY+.02, .80), bv=.02, seg=2), box('cu', (.50, .42, .09), 'LeatherTan', (0, SY+.01, .865), bv=.04, seg=3)]
    P += [box('cr', (.06, .40, .02), 'Leather', (x, SY+.01, .912), bv=.008, seg=1) for x in (-.12, 0, .12)]
    bk = box('bk', (.52, .10, .42), 'LeatherTan', (0, SY+.24, 1.08), (-12, 0, 0), bv=.045, seg=3); P += [bk, box('bs', (.56, .06, .46), 'Gunmetal', (0, SY+.30, 1.07), (-12, 0, 0), bv=.02, seg=2)]
    P += [xform(box('br', (.06, .02, .36), 'Leather', (x, 0, 0), bv=.008, seg=1), (0, 0, 0), (-12, 0, 0)) for x in (-.13, 0, .13)]
    for o in P[-3:]: xform(o, (0, SY+.188, 1.08))
    P += [tube('sar', [(s*.28, SY-.12, .90), (s*.30, SY+.05, .99), (s*.29, SY+.22, 1.00)], .02, 'Chrome', 8, smooth_pts=3) for s in (-1, 1)]
    ST += P
    # roll hoop with the beacon on top, tail lamps, tow hitch
    hoop = [(s*.40, .56, .66) for s in (-1,)]+[(-.40, .56, 1.20), (-.34, .56, 1.56), (-.18, .56, 1.70), (0, .56, 1.73), (.18, .56, 1.70), (.34, .56, 1.56), (.40, .56, 1.20), (.40, .56, .66)]
    B += [tube('hoop', hoop, .032, CO, 12, smooth_pts=4)]+[cyl('hf', .06, .03, 'Gunmetal', (s*.40, .56, .67), bv=.01) for s in (-1, 1)]+[torus('hc', .036, .01, 'Gold', (s*.388, .56, z), (0, 90, 0), 16, 5) for s in (-1, 1) for z in (.90, 1.30)]
    B += [cyl('bb', .07, .05, 'Gunmetal', (0, .56, 1.775), bv=.012), cyl('bb2', .076, .015, 'Gold', (0, .56, 1.80), bv=.005)]
    B += [tube('bcg', [(.074*math.cos(rad(a)), .56+.074*math.sin(rad(a)), 1.81), (.078*math.cos(rad(a)), .56+.078*math.sin(rad(a)), 1.90), (0, .56, 1.97)], .006, 'Chrome', 5) for a in (45, 135, 225, 315)]
    BC += [lathe('bco', [(0, 1.81), (.064, 1.81), (.064, 1.86), (.058, 1.90), (.035, 1.935), (0, 1.945)], 'Glow_Amber', (0, .56, 0), n=24, angle=60)]
    for s in (-1, 1): B += [lathe('tlb', [(.05, -.02), (.05, .02), (.04, .03)], 'Chrome', (s*.34, 1.01, .52), (-90, 0, 0), 16), lathe('tl', [(.04, .02), (.035, .035), (0, .04)], 'Glow_Red', (s*.34, 1.01, .52), (-90, 0, 0), 16)]
    B += [box('hit', (.16, .14, .06), 'Iron', (0, 1.02, .30), bv=.015, seg=1), torus('hr', .05, .016, 'Steel', (0, 1.10, .30), (0, 0, 0), 16, 6), box('cwt', (.80, .10, .26), 'Iron', (0, .99, .37), bv=.03, seg=2)]
    B += [box('cws', (.82, .02, .03), 'Hazard_Black', (0, 1.045, .44), bv=0)]+[box('cwy', (.06, .02, .032), MU, (-.36+.09*i, 1.047, .44), (0, 45, 0), bv=0) for i in range(9)]
    # exhaust stack with a flapper cap: Exhaust is the stack, pivoted at its mouth
    ex, ey = -.27, -.40; EXT = Vector((ex, ey, 1.42))
    EX += [tube('ext', [(ex, ey, .84), (ex, ey, 1.10), (ex, ey, 1.42)], .036, 'Chrome', 16), lathe('exb', [(.05, .84), (.055, .87), (.046, .90)], 'Gold', (ex, ey, 0), n=16), lathe('exm', [(.036, 1.38), (.044, 1.41), (.044, 1.425), (.030, 1.425), (.030, 1.30)], 'Iron', (ex, ey, 0), n=16), torus('exr', .044, .006, 'Gold', (ex, ey, 1.38), n=20, k=5)]
    EX += [lathe('exs', [(.046, 1.0), (.050, 1.0), (.050, 1.24), (.046, 1.24)], 'Gunmetal', (ex, ey, 0), n=16)]+[torus('exh', .050, .004, 'Steel', (ex, ey, z), n=16, k=4) for z in (1.04, 1.08, 1.12, 1.16, 1.20)]
    EX += [xform(cyl('exf', .048, .008, 'Brass', (0, .048, 0), (12, 0, 0), .003, 1, 20), (ex, ey-.048+.0, 1.437))]
    # ---- blade on two push arms; pivot is the arm hinge
    BP = Vector((0, -.56, .30))
    prof = [(YB, .02), (YB-.10, .02), (YB-.125, .04), (YB-.08, .14), (YB-.055, .26), (YB-.065, .40), (YB-.10, .52), (YB-.135, .58), (YB-.13, .62), (YB-.09, .62), (YB-.03, .58), (YB, .52)]
    BL.append(side('mb', prof, 1.56, CO, 0, bv=.012, seg=2))
    BL.append(side('ce', [(YB-.10, .00), (YB-.135, .00), (YB-.13, .05), (YB-.09, .05)], 1.58, 'Steel', 0, bv=.006, seg=1))
    for s in (-1, 1):
        BL += [side('ep', [(YB+.01, .0), (YB-.15, .0), (YB-.16, .62), (YB-.10, .66), (YB+.01, .58)], .04, MU, s*.80, bv=.012, seg=2)]
        BL += [tube('pa', [(s*.47, BP.y, BP.z), (s*.47, -.78, .28), (s*.47, YB+.02, .22)], .045, 'Gunmetal', 12, smooth_pts=2), cyl('ph', .06, .10, 'Iron', (s*.47, BP.y, BP.z), (0, 90, 0), .012, 1, 20), cyl('pp', .03, .14, 'Chrome', (s*.47, BP.y, BP.z), (0, 90, 0), .006, 1, 12)]
        # lift ram from the hull into the blade back
        BL += [tube('rc', [(s*.34, -.62, .70), (s*.34, -.84, .48)], .038, MU, 14), tube('rr', [(s*.34, -.84, .48), (s*.34, YB+.01, .36)], .018, 'Chrome', 10), cyl('rcl', .044, .03, 'Gold', (s*.34, -.83, .49), (-48, 0, 0), .006, 1, 16)]
    BL += [box('bbk', (1.50, .05, .08), 'Gunmetal', (0, YB+.01, z), bv=.015, seg=1) for z in (.16, .40)]
    BL += [box('bbr', (.05, .05, .46), 'Gunmetal', (x, YB+.01, .30), bv=.015, seg=1) for x in (-.56, -.18, .18, .56)]
    # hazard chevrons along the top lip and a gold roll
    BL.append(sweep('blr', [(-.78, YB-.115, .615), (.78, YB-.115, .615)], [(-.022, -.022), (.022, -.022), (.022, .022), (-.022, .022)], 'Gold', side=(0, -1, 0)))
    for i in range(16):
        x = -.75+.10*i; BL.append(prism('hz', [(x, .555), (x+.05, .555), (x+.08, .595), (x+.03, .595)], .02, 'Hazard_Black', (0, YB-.10, 0), bv=0))
    BL += [prism('hzb', [(-.78, .552), (.78, .552), (.78, .598), (-.78, .598)], .016, MU, (0, YB-.09, 0), bv=0)]
    BL += [rivet(.014, (x, YB-.12, .09), (0, -1, -.2), 'Brass', 8) for x in (-.6, -.3, 0, .3, .6)]
    # ---- hopper: bent coral sheet between two side cheeks, hinged at the rear of the deck
    U = [(.585, 1.25), (.58, .98), (.60, .80), (.68, .705), (.84, .685), (1.00, .71), (1.09, .80), (1.16, .98), (1.215, 1.27)]
    path = curve(U, 3); thick = .03
    def off(path, d):
        R_ = []
        for i, p in enumerate(path):
            a = path[max(0, i-1)]; b = path[min(len(path)-1, i+1)]; t = (b-a).normalized(); R_.append(p+Vector((-t.y, t.x))*d)     # +d = into the bin
        return R_
    outl = [(p.x, p.y) for p in path]; inn = [(p.x, p.y) for p in off(path, thick)]
    HP.append(side('hs', outl+inn[::-1], 1.22, CO, 0, bv=.008, seg=1))
    for s in (-1, 1):
        HP += [side('hk', outl, .04, CO, s*.63, bv=.012, seg=2), sweep('hkr', [(s*.652, p.x, p.y) for p in path], [(-.010, -.016), (.010, -.016), (.012, .0), (.010, .016), (-.010, .016)], 'Gold', side=(1, 0, 0), ang=50)]
        HP += [sweep('hks', [(s*.651, p.x, p.y) for p in curve([(p.x, p.y) for p in off(path, .09)][2:-2], 1)], [(-.004, -.010), (.004, -.010), (.004, .010), (-.004, .010)], 'Enamel_Cream', side=(1, 0, 0))]
        HP += [hexbolt(.016, (s*.653, y, z), (s, 0, 0), 'Steel', 'Brass') for y, z in ((.66, 1.18), (1.13, 1.18), (.86, .79))]
    rim = [(-.655, .57, 1.255), (.655, .57, 1.255), (.655, 1.225, 1.28), (-.655, 1.225, 1.28)]
    HP += [sweep('lip', [Vector(p) for p in curve(rim, 1, True)], [(-.020, -.014), (.020, -.014), (.024, .004), (.012, .020), (-.012, .020), (-.024, .004)], 'Gold', closed=True)]
    for x in (-.42, .42):
        HP += [strap('hr', [(x, p.x, p.y) for p in off(path, -.008)][1:-1], .05, .016, MU, side=(1, 0, 0))]
        HP += [rivet(.011, (x, q.x, q.y), (0, n.x, n.y), 'Brass', 6) for q, n in [(p, (p-r).normalized()) for p, r in zip(off(path, -.018), path)][3::4]]
    HP += [cyl('hh', .04, 1.0, 'Iron', (0, YH, .66), (0, 90, 0), .008, 1, 16)]+[cyl('hhk', .05, .10, CO, (x, YH, .66), (0, 90, 0), .01, 1, 16) for x in (-.45, .45)]
    HP += [box('hhb', (.08, .10, .08), 'Gunmetal', (x, YH-.04, .70), (-30, 0, 0), bv=.015, seg=1) for x in (-.45, .45)]
    g = text('$', .22, .016, 'Gold', res=2); xform(g, rot=(0, 0, 180)); xform(g, rot=(-12, 0, 0)); HP.append(xform(g, (0, 1.192, 1.02)))
    HP += [torus('hrg', .16, .016, 'Gold', (0, 1.184, 1.02), (78, 0, 0), 32, 6), cyl('hbg', .15, .012, 'Enamel_Cream', (0, 1.178, 1.02), (78, 0, 0), .004, 1, 32)]
    # hinge knuckles on the deck
    B += [cyl('dkh', .045, .14, 'Gunmetal', (x, YH, .66), (0, 90, 0), .01, 1, 16) for x in (-.25, .25)]
    pv = {'Blade': tuple(BP), 'Hopper': (0, YH, .66), 'Seat': (0, SY, .67), 'Wheel': tuple(HUB), 'Exhaust': (ex, ey, 1.425), 'Beacon': (0, .56, 1.81), 'TrackL': (TX, 0, CZ), 'TrackR': (-TX, 0, CZ)}
    pv.update(WP)
    groups = {'Body': B, 'Blade': BL, 'Hopper': HP, 'TrackL': TL, 'TrackR': TR, **{k: W[k] for k in sorted(W)}, 'Seat': ST, 'Wheel': SW, 'Exhaust': EX, 'Beacon': BC}
    fin('Dozer', groups, pv, ao=.45, alone=('Hopper',), moving=('Blade', 'Hopper', 'Wheel0', 'Wheel1', 'Wheel2', 'Wheel3', 'Wheel4', 'Wheel5', 'Wheel', 'Beacon'),
        views=[((3.4, -4.2, 2.4), (0, -.1, .6), 45), ((-3.6, 3.6, 2.6), (0, .2, .7), 45), ((-4.6, -.2, .9), (0, 0, .6), 42), ((0, .62, 1.62), (0, -1.6, .55), 26)], floor=0)

def tyre(r, w, s, loc, hubm='Enamel_Green', lugs=20, ports=6):
    """Fat chevron-lug tyre on a deco hub, turning about X; s = +1 outer face towards +X. Built round Z then turned."""
    P = []; hw = w/2; rr = r-.045
    P.append(lathe('ty', [(r*.62, -hw), (rr-.02, -hw), (rr, -hw+.02), (rr+.008, -hw*.5), (rr+.010, 0), (rr+.008, hw*.5), (rr, hw-.02), (rr-.02, hw), (r*.62, hw)], 'Tread', n=56, angle=50))
    for i in range(lugs):
        a = 360*i/lugs
        for k in (-1, 1):
            o = box('lg', (.050, hw*.92, .05), 'Tread', (0, 0, 0), (0, 0, k*28), bv=.012, seg=1)
            xform(o, (0, k*hw*.47, 0)); xform(o, (rr+.012, 0, 0)); xform(o, rot=(0, 0, 0)); o.data.transform(Matrix.Rotation(rad(a+k*360/lugs*.25), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X')); P.append(o)
    # hub dish, cream ring, portholes, brass cap with lug nuts
    hr = r*.62
    P += [lathe('hd', [(hr, hw*.7), (hr*.98, hw*.78), (hr*.80, hw*.80), (hr*.45, hw*.86), (hr*.30, hw+.04), (0, hw+.04)], hubm, n=40), torus('hrc', hr*.93, .014, 'Enamel_Cream', (0, 0, hw*.78), n=40, k=6), torus('hrc2', hr*.99, .010, 'Chrome', (0, 0, hw*.72), n=40, k=5)]
    for i in range(ports):
        a = TAU*i/ports+.4; c = (hr*.62*math.cos(a), hr*.62*math.sin(a)); P += [disc(hr*.13, 'Iron', (c[0], c[1], hw*.83), (0, 0, 1), 16), torus('pr', hr*.135, .010, 'Chrome', (c[0], c[1], hw*.83), n=18, k=5)]
    P += [lathe('hc', [(hr*.30, hw+.03), (hr*.30, hw+.06), (hr*.22, hw+.09), (hr*.08, hw+.105), (0, hw+.11)], 'Brass', n=28), xform(text('$', hr*.26, .014, 'Enamel_GreenDark', (0, -(hw+.105), 0), res=1), rot=(-90, 0, 0))]
    P += ring(lambda i: hexbolt(.014, (hr*.36, 0, hw+.045), (0, 0, 1), 'Steel'), 6)
    P.append(disc(hr, 'Iron', (0, 0, -hw*.7), (0, 0, -1), 24))
    for q in P: xform(q, rot=(0, 90*s, 0)); xform(q, loc)
    return P

# ------------------------------------------------------------------ HARVESTER
if want('Harvester'):
    reset(); B, RL, HP, CH, ST, BC = [], [], [], [], [], []; W = {}; WP = {}
    GR, GD, CR, CO = 'Enamel_Green', 'Enamel_GreenDark', 'Enamel_Cream', 'Enamel_Coral'
    FY, FZ, FR, RY, RZ, RR = -.40, .56, .56, 1.08, .37, .37          # front / rear wheel centres and radii
    for k, (x, y, z, r, w) in enumerate(((.80, FY, FZ, FR, .32), (-.80, FY, FZ, FR, .32), (.70, RY, RZ, RR, .22), (-.70, RY, RZ, RR, .22))):
        nm = f'Wheel{k}'; s = 1 if x > 0 else -1; W[nm] = tyre(r, w, s, (x, y, z), lugs=20 if r > .5 else 14); WP[nm] = (x, y, z)
    # ---- threshing body: streamlined rounded hull
    def hull(u, v):
        y = -.82+2.24*v; e = 3.2; a = TAU*u; c, sn = math.cos(a), math.sin(a)
        tail = 1-max(0, (v-.80)/.20)**2*.35; nose = 1-max(0, (.10-v)/.10)**2*.25
        w = .58*tail*nose; h = .48*tail*nose
        return (w*math.copysign(abs(c)**(2/e), c), y, .86+h*math.copysign(abs(sn)**(2/e), sn))
    B.append(grid('hull', hull, 48, 28, GR, ang=50, closed_u=True, flip=True))
    for v, sgn in ((0, 1), (1, -1)): B.append(mesh('hcap', [hull(i/48, v) for i in range(48)]+[(0, -.82+2.24*v, .86)], [(48, i, (i+1) % 48)[::sgn] for i in range(48)], GR, 50, False))
    # belt line, pinstripes, louvres
    for s in (-1, 1):
        B += [tube('bl', [(s*(abs(hull(0 if s > 0 else .5, v)[0])+.006), -.82+2.24*v, z) for v in (.06, .3, .6, .86, .97)], .012, m, 6) for z, m in ((.98, CR), (1.03, 'Chrome'))]
        for i in range(5): B.append(box('lv', (.03, .20, .025), 'Chrome', (s*.588, .95+.0*i, .60+.05*i), bv=.01, seg=1))
        # porthole full of tumbling cash
        pc = Vector((s*.582, .30, .78)); B += [aim(torus('pf', .25, .032, 'Gold', n=40, k=8), pc, (s, 0, 0)), aim(torus('pf2', .21, .014, 'Brass', n=40, k=6), pc+Vector((s*.01, 0, 0)), (s, 0, 0)), aim(disc(.215, 'Paper_Old', (0, 0, -.06), (0, 0, 1), 28), pc, (s, 0, 0))]
        B += [aim(mesh('pg', [(.215*math.cos(TAU*i/28), .215*math.sin(TAU*i/28), 0) for i in range(28)]+[(0, 0, .025)], [(28, i, (i+1) % 28) for i in range(28)], 'Glass', 40, False), pc, (s, 0, 0))]
        rr_ = random.Random(4+s)
        for i in range(9):
            b = bill(.13, .06, curl(.25), 0); xform(b, rot=(rr_.uniform(-40, 40), rr_.uniform(0, 360), rr_.uniform(-30, 30))); xform(b, (rr_.uniform(-.12, .12), rr_.uniform(-.12, .12), -.03+rr_.uniform(-.02, .01))); B.append(aim(b, pc, (s, 0, 0), rr_.uniform(0, 360)))
        B += [hexbolt(.014, pc+Vector((s*.02, .25*math.cos(TAU*i/8), .25*math.sin(TAU*i/8))), (s, 0, 0), 'Steel') for i in range(8)]
        g = text('HARVESTER', .085, .012, CR, res=2); xform(g, rot=(0, 0, 90*s)); xform(g, (s*.60, .25, 1.13)); B.append(g)
    # rear: engine grille, tail lamps, axle beam with kingpins
    B += [prism('rg', rrect(.60, .34, .08, 4), .04, 'Gold', (0, 1.43, .74), bv=.01, seg=1), prism('rgi', rrect(.54, .28, .06, 4), .04, 'Iron', (0, 1.445, .74), bv=0)]
    B += [box('rgb', (.52, .02, .016), 'Chrome', (0, 1.47, .63+.045*i), bv=.006, seg=1) for i in range(6)]
    B += [lathe('tl', [(0, 0), (.05, 0), (.05, .03), (.03, .05), (0, .055)], 'Glow_Red', (s*.40, 1.39, .95), (-90, 0, 0), 16) for s in (-1, 1)]
    B += [box('rab', (1.20, .14, .12), 'Gunmetal', (0, RY, RZ+.06), bv=.03, seg=2), box('raf', (.20, .30, .40), 'Gunmetal', (0, RY-.12, .52), bv=.04, seg=2)]+[cyl('kp', .06, .16, 'Chrome', (s*.60, RY, RZ+.06), (0, 0, 0), .01, 1, 16) for s in (-1, 1)]
    B += [box('fab', (1.40, .18, .16), 'Gunmetal', (0, FY, FZ), bv=.04, seg=2)]+[cyl('fh', .12, .10, GD, (s*.62, FY, FZ), (0, 90, 0), .02, 2, 24) for s in (-1, 1)]
    # front fenders
    for s in (-1, 1):
        fp = [(s*.80, FY+.70*math.cos(rad(a)), FZ+.70*math.sin(rad(a))) for a in range(165, 0, -15)]
        xs = [-.19+.38*i/16 for i in range(17)]; outer = [(x, .05*(1-(abs(x)/.19)**3)) for x in xs]; inner = [(x*.93, .05*(1-(abs(x)/.19)**3)*.93-.022) for x in xs[::-1]]
        B += [sweep('fd', fp, outer+inner, GR, side=(1, 0, 0)), sweep('fs', fp, [(-.010, .052), (.010, .052), (.008, .060), (-.008, .060)], CR, side=(1, 0, 0)), sweep('fl', fp, [(.19, -.020), (.204, -.012), (.204, .010), (.19, .016)], 'Chrome', side=(1, 0, 0))]
        B += [box('fst', (.12, .06, .30), 'Gunmetal', (s*.66, FY+.10, FZ+.52), bv=.02, seg=1)]
    # ---- header: trough, end plates with crop dividers, cutter bar, cross auger, feeder throat
    HY0, HY1, HX = -1.62, -.98, 1.06
    tr = [(HY1, .80), (HY1, .30), (HY1-.06, .16), (HY1-.18, .12), (HY0+.06, .12), (HY0, .14)]
    tro = curve(tr, 2); trin = [(p.x+(.03 if i < 3 else 0), p.y+.03) for i, p in enumerate(tro)]
    B.append(side('tr', [(p.x, p.y) for p in tro]+[(x, z) for x, z in trin[::-1]], HX*2, GD, 0, bv=.008, seg=1))
    for s in (-1, 1):
        B += [side('ep', [(HY1+.02, .10), (HY1+.02, .86), (HY1-.20, .92), (HY0+.10, .62), (HY0-.06, .14), (HY0-.06, .10)], .05, GR, s*(HX+.025), bv=.014, seg=2)]
        B += [sweep('epr', [(s*(HX+.052), y, z) for y, z in [(HY1+.02, .86), (HY1-.20, .92), (HY0+.10, .62), (HY0-.06, .14)]], [(-.012, -.016), (.012, -.016), (.012, .016), (-.012, .016)], 'Gold', side=(1, 0, 0))]
        B += [aim(lathe('cd', [(0, 0), (.07, .0), (.075, .10), (.05, .32), (0, .42)], 'Chrome', n=20, scale=(.7, 1, 1)), (s*(HX+.02), HY0-.02, .16), (0, -1, -.18))]
        B += [hexbolt(.016, (s*(HX+.055), y, z), (s, 0, 0), 'Steel', 'Brass') for y, z in ((HY1-.10, .75), (HY0+.25, .40), (HY1-.05, .25))]
    B += [box('cb', (HX*2, .06, .05), 'Iron', (0, HY0+.01, .125), bv=.012, seg=1)]
    for i in range(31): x = -HX+.035+i*(2*HX-.07)/30; B.append(aim(lathe('kg', [(0, 0), (.018, .005), (.010, .07), (0, .085)], 'Chrome', n=6, scale=(1, .5, 1), angle=60), (x, HY0, .125), (0, -1, .05)))
    # cross auger with flighting spiralling to the middle
    ac = (HY1-.26, .38)
    B.append(cyl('ax', .07, HX*2-.08, 'Brass', (0, ac[0], ac[1]), (0, 90, 0), .01, 1, 20))
    for s in (-1, 1):
        pts = [(s*(.18+(HX-.24)*t), ac[0]+.16*math.cos(t*TAU*4.5*s), ac[1]+.16*math.sin(t*TAU*4.5*s)) for t in [i/90 for i in range(91)]]
        B.append(strap('fl', pts, .010, .17, 'Steel', side=None, up=(1, 0, 0)))
    B += [box('fh', (.70, .40, .62), GR, (0, -.86, .62), (-24, 0, 0), bv=.07, seg=3), box('fhs', (.72, .30, .03), 'Gold', (0, -.92, .93), (-24, 0, 0), bv=.01, seg=1)]
    # reel lift arms from the hull down to the reel bearings
    RC = Vector((0, -1.36, .80)); RRAD = .40
    for s in (-1, 1):
        B += [tube('ra', [(s*.50, -.40, 1.20), (s*.85, -.80, 1.10), (s*(HX+.09), RC.y, RC.z+.02)], .035, GR, 12, smooth_pts=3), cyl('rb', .07, .08, 'Gunmetal', (s*(HX+.09), RC.y, RC.z), (0, 90, 0), .015, 1, 20)]
        B += [tube('rl', [(s*.50, -.62, .95), (s*.80, -.92, .98)], .028, 'Chrome', 10), tube('rlc', [(s*.30, -.40, .98), (s*.50, -.62, .95)], .040, CO, 12)]
    # ---- reel: axle, spiders, six paddle bats with spring tines
    RL += [cyl('rx', .055, HX*2+.14, 'Brass', (0, 0, 0), (0, 90, 0), .01, 1, 20)]
    for x in (-HX+.05, 0, HX-.05):
        RL += [cyl('rs', .11, .06, GD, (x, 0, 0), (0, 90, 0), .015, 1, 24)]
        for i in range(6): a = TAU*i/6; RL.append(tube('rsp', [(x, .09*math.cos(a), .09*math.sin(a)), (x, (RRAD-.03)*math.cos(a), (RRAD-.03)*math.sin(a))], .022, 'Gunmetal', 8))
        RL.append(torus('rrg', RRAD*.62, .016, 'Gold', (x, 0, 0), (0, 90, 0), 36, 6))
    for i in range(6):
        a = TAU*i/6; c, sn = math.cos(a), math.sin(a); t = Vector((0, -sn, c))
        bat = box('bat', (HX*2-.04, .05, .16), CO if i % 2 else CR, (0, 0, 0), bv=.018, seg=2); xform(bat, rot=(math.degrees(a), 0, 0)); xform(bat, (0, RRAD*c, RRAD*sn)); RL.append(bat)
        RL.append(xform(xform(box('bte', (HX*2-.02, .062, .022), 'Gold', (0, 0, .085), bv=.008, seg=1), rot=(math.degrees(a), 0, 0)), (0, RRAD*c, RRAD*sn)))
        for k in range(14):
            x = -HX+.08+k*(2*HX-.16)/13; p = Vector((x, (RRAD-.03)*c, (RRAD-.03)*sn)); d = Vector((0, c, sn))
            RL.append(tube('tn', [p, p+d*.10-t*.02, p+d*.16-t*.06], .006, 'Steel', 5, smooth_pts=2))
    for o in RL: xform(o, tuple(RC))
    # ---- operator platform, seat, steering, railings, ladder
    DZ = 1.30
    B += [box('pd', (1.20, .98, .05), 'Iron', (0, -.36, DZ+.025), bv=.015, seg=2)]+[box('pdg', (.01, .92, .006), 'Steel', (x, -.36, DZ+.052), bv=0) for x in (-.4, -.2, 0, .2, .4)]
    B += [sweep('pde', dice([(-.60, .12, DZ+.025), (-.60, -.85, DZ+.025), (.60, -.85, DZ+.025), (.60, .12, DZ+.025)], .3, False), [(-.03, -.035), (.02, -.035), (.03, -.02), (.03, .03), (-.03, .03)], 'Gold')]
    rail = [(-.60, .05, DZ), (-.60, -.82, DZ+.0), (-.50, -.84, DZ+.62), (.50, -.84, DZ+.62), (.60, -.82, DZ), (.60, .05, DZ)]
    for s in (-1, 1): B += [tube('rp', [(s*.58, y, DZ), (s*.58, y, DZ+.62)], .02, 'Chrome', 10) for y in (-.82, -.40, .02)]+[tube('rt', [(s*.58, .02, DZ+.62), (s*.58, -.82, DZ+.62)], .022, 'Chrome', 10), tube('rm', [(s*.58, .02, DZ+.34), (s*.58, -.82, DZ+.34)], .014, 'Chrome', 8)]
    B += [tube('rf', [(-.58, -.82, DZ+.62), (.58, -.82, DZ+.62)], .022, 'Chrome', 10), tube('rf2', [(-.58, -.82, DZ+.34), (.58, -.82, DZ+.34)], .014, 'Chrome', 8)]
    for x in (-.58, .58):
        for y in (-.82, .02): B.append(sphere('rk', .03, 'Gold', (x, y, DZ+.64), u=12, v=8))
    for i in range(4): B.append(box('ld', (.30, .10, .025), 'Steel', (.70, -.10, .36+.24*i), bv=.008, seg=1))
    B += [tube('ldr', [(.70+s*.15, -.10, .22), (.70+s*.15, -.10, DZ+.04)], .02, 'Chrome', 8) for s in (-1, 1)]
    SY = -.30; P = [box('sb', (.40, .36, .10), 'Gunmetal', (0, SY, DZ+.10), bv=.03, seg=2), box('sc', (.52, .44, .10), 'LeatherTan', (0, SY, DZ+.20), bv=.045, seg=3)]
    P += [box('scr', (.06, .40, .02), 'Leather', (x, SY, DZ+.252), bv=.008, seg=1) for x in (-.13, 0, .13)]
    bk = [box('bk', (.52, .10, .46), 'LeatherTan', (0, 0, 0), bv=.045, seg=3), box('bkb', (.56, .06, .50), GD, (0, .05, 0), bv=.02, seg=2)]+[box('bkr', (.06, .02, .40), 'Leather', (x, -.052, 0), bv=.008, seg=1) for x in (-.13, 0, .13)]
    for o in bk: xform(o, rot=(-12, 0, 0)); xform(o, (0, SY+.24, DZ+.45))
    ST += P+bk
    SA = Vector((0, .40, .92)).normalized(); HUB = Vector((0, -.64, DZ+.52)); cb = Vector((0, -.80, DZ))
    B += [tube('col', [cb, HUB-SA*.05], .03, 'Chrome', 12), aim(lathe('cbt', [(.08, -.02), (.08, .03), (.05, .07)], 'Gunmetal', n=20), cb, SA)]
    B += [aim(torus('sw', .15, .019, 'Wood_Gloss', n=48, k=10), HUB, SA), aim(lathe('swh', [(.05, -.03), (.055, 0), (.045, .03), (0, .036)], 'Chrome', n=20), HUB, SA)]
    for i in range(3): a = 90+120*i; B.append(aim(tube('sp', [(.04*math.cos(rad(a)), .04*math.sin(rad(a)), .012), (.14*math.cos(rad(a)), .14*math.sin(rad(a)), -.004)], .011, 'Chrome', 8), HUB, SA))
    B += dial(.05, (-.30, -.80, DZ+.66), (0, .3, 1), needle=20, depth=.03)+dial(.05, (.30, -.80, DZ+.66), (0, .3, 1), needle=-50, depth=.03)
    # striped canopy on four posts, beacon on top
    CZ_ = 2.32
    for x in (-.56, .56):
        for y in (-.80, .04): B += [tube('cp', [(x, y, DZ+.62), (x, y, CZ_)], .022, 'Chrome', 10), lathe('cpf', [(.04, CZ_-.04), (.045, CZ_), (.03, CZ_+.02)], 'Gold', (x, y, 0), n=14)]
    def can(u, v):
        x = (u-.5)*1.40; y = -.88+1.0*v; z = CZ_+.14*(1-(2*u-1)**2)*(1-.15*(2*v-1)**2); return (x, y, z)
    cn = grid('cn', can, 16, 6, CO, thick=.02, ang=60, bv=0); cn.data.materials.append(mat(CR))
    for i, p in enumerate(cn.data.polygons): p.material_index = 1 if (int((p.center.x+.70)/(1.40/8))) % 2 else 0
    B.append(cn)
    for yy, sg in ((-.88, -1), (.12, 1)):
        for i in range(8):
            x0 = -.70+i*.175; V_ = [(x0+.175*k/6, yy, can((x0+.175*k/6+.70)/1.40, 0 if sg < 0 else 1)[2]) for k in range(7)]+[(x0+.175*k/6, yy, can((x0+.175*k/6+.70)/1.40, 0)[2]-.10-.05*math.sin(math.pi*k/6)) for k in range(6, -1, -1)]
            o = mesh('val', V_, [tuple(range(14))], CO if i % 2 else CR, 40, False); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012; apply_mods(o); B.append(o)
    B += [cyl('bbs', .07, .06, 'Gunmetal', (0, -.38, CZ_+.16), bv=.01), cyl('bbs2', .08, .014, 'Gold', (0, -.38, CZ_+.19), bv=.004)]
    B += [tube('bcg', [(.074*math.cos(rad(a)), -.38+.074*math.sin(rad(a)), CZ_+.20), (.078*math.cos(rad(a)), -.38+.078*math.sin(rad(a)), CZ_+.29), (0, -.38, CZ_+.36)], .006, 'Chrome', 5) for a in (45, 135, 225, 315)]
    BC += [lathe('bco', [(0, CZ_+.20), (.064, CZ_+.20), (.064, CZ_+.25), (.058, CZ_+.29), (.035, CZ_+.325), (0, CZ_+.335)], 'Glow_Amber', (0, -.38, 0), n=24, angle=60)]
    # exhaust stack behind the cab
    B += [tube('ex', [(-.42, .20, 1.25), (-.42, .20, 2.05)], .045, 'Chrome', 16), lathe('exm', [(.045, 2.02), (.055, 2.06), (.055, 2.08), (.04, 2.08)], 'Iron', (-.42, .20, 0), n=16), torus('exr', .055, .007, 'Gold', (-.42, .20, 2.02), n=20, k=5)]
    # ---- grain hopper: deco tank with a window strip and a gold crown
    HZ0 = 1.30; HY = (.16, 1.30)
    def tank(u, v):
        a = TAU*u; c, sn = math.cos(a), math.sin(a); e = 3.0; v = v**1.7; z = HZ0+.05+.70*v; f = 1+.10*v
        w = .54*f; d = .55*f
        return (w*math.copysign(abs(c)**(2/e), c), .73+d*math.copysign(abs(sn)**(2/e), sn), z)
    tk = grid('tk', tank, 48, 12, CO, closed_u=True, ang=50); HP.append(tk)
    def liner(u, v): x, y, z = tank(u, 1-.8*v); return (x*.95, .73+(y-.73)*.95, z)
    HP.append(grid('tki', liner, 48, 8, 'Iron', closed_u=True, ang=50, flip=True))
    HP.append(mesh('tkb', [liner(i/48, 1) for i in range(48)]+[(0, .73, liner(0, 1)[2])], [(48, (i+1) % 48, i) for i in range(48)], 'Iron', 50, False))
    HP.append(tube('tkl', [tank(i/48, 1) for i in range(48)], .03, 'Gold', 8, True))
    HP.append(tube('tkl0', [(x*1.0, y, HZ0+.06) for x, y, _ in [tank(i/48, 0) for i in range(48)]], .028, 'Gold', 8, True))
    for z, m in ((HZ0+.30, CR), (HZ0+.36, CR)): HP.append(tube('tks', [(x*(1+.10*(z-HZ0-.05)/.70)*1.006, .73+(y-.73)*(1+.10*(z-HZ0-.05)/.70)*1.006, z) for x, y, _ in [tank(i/48, 0) for i in range(48)]], .010, m, 6, True))
    HP += [box('tkf', (.60, .20, .10), GD, (0, .73, HZ0+.03), bv=.03, seg=2)]
    g = text('$', .30, .02, 'Gold', res=2); xform(g, rot=(0, 0, 180)); HP.append(xform(g, (0, 1.36, HZ0+.48)))
    HP += [cyl('tmb', .20, .02, CR, (0, 1.346, HZ0+.48), (90, 0, 0), .006, 1, 32), torus('tmr', .205, .018, 'Gold', (0, 1.352, HZ0+.48), (90, 0, 0), 32, 6)]
    # ---- unloading chute: brass auger tube, stowed alongside pointing forward; pivot at its root on the tank's left flank
    CP = Vector((.66, .95, 1.62))
    cp = [CP+Vector((.06, 0, 0)), CP+Vector((.10, -.25, .10)), CP+Vector((.10, -1.15, .26)), CP+Vector((.10, -1.35, .24))]
    CH += [cyl('crt', .10, .14, 'Gunmetal', tuple(CP), (0, 90, 0), .02, 2, 24), lathe('crb', [(.12, -.04), (.12, .04), (.10, .06)], 'Gold', tuple(CP+Vector((.03, 0, 0))), (0, 90, 0), 24)]
    CH += [tube('ct', cp, .075, 'Brass', 20, smooth_pts=4)]+[aim(torus('cbd', .078, .012, 'Gold', n=24, k=6), CP+Vector((.10, -.35-.25*i, .12+.04*i)), (0, -1, .14)) for i in range(4)]
    tip = cp[-1]; CH += [aim(lathe('csp', [(0, .0), (.085, 0), (.09, .04), (.10, .20), (.11, .24), (.09, .24), (.08, .20), (.07, .04)], CO, n=24, angle=60), tip, (0, -.15, -1)), aim(torus('csr', .105, .012, 'Gold', n=24, k=6), tip+Vector((0, -.036, -.24)), (0, -.15, -1))]
    CH += [tube('cbr', [CP+Vector((.04, .02, -.30)), CP+Vector((.10, -.30, .02))], .02, 'Chrome', 8), aim(lathe('cbrc', [(.04, 0), (.045, .02), (.03, .05)], 'Gunmetal', n=14), CP+Vector((.04, .02, -.30)), (0, 0, 1))]
    B += [box('crst', (.10, .10, .10), 'Gunmetal', (.60, -.35, 1.80), bv=.02, seg=1), tube('crs', [(.60, -.35, 1.75), (.62, -.25, 1.38)], .02, 'Chrome', 8)]
    pv = {'Reel': tuple(RC), 'Hopper': (0, .73, HZ0), 'Chute': tuple(CP), 'Seat': (0, SY, DZ+.05), 'Beacon': (0, -.38, CZ_+.20)}; pv.update(WP)
    groups = {'Body': B, 'Reel': RL, 'Hopper': HP, 'Chute': CH, **{k: W[k] for k in sorted(W)}, 'Seat': ST, 'Beacon': BC}
    fin('Harvester', groups, pv, ao=.5, moving=('Reel', 'Hopper', 'Chute', 'Wheel0', 'Wheel1', 'Wheel2', 'Wheel3', 'Beacon'), alone=('Hopper', 'Chute'),
        views=[((4.2, -5.0, 2.8), (0, -.2, 1.0), 45), ((-4.4, 4.2, 3.2), (0, .3, 1.1), 45), ((-6.0, -.4, 1.3), (0, 0, 1.1), 40), ((0, -.22, 2.25), (0, -2.6, .5), 30)], floor=0)
