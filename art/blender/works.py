"""Crew automation and hub stations, one FBX each in Props/:
  Conveyor      2 m straight belt along Y (y -1..1), belt top at z .85. Objects: Conveyor (frame), Conveyor_Belt (UV v = metres along Y)
  ConveyorEnd   feed end with hopper and drum, built off the -Y end of a section: origin at the joint, reaches to y -1.35.
                Objects: ConveyorEnd, ConveyorEnd_Belt (UV v continues the section's: metres, decreasing towards the drum)
  Tube          2 m pneumatic brass tube along Y, origin on its axis at mid length. Objects: Tube, Tube_Glass. TubeStand: a floor post, axis .9 up
  TubeElbow     90 deg bend, origin on the axis at the open end facing +Y; the tube leaves heading -Y and turns to +X, ending at (.7, -.7, 0)
  CrewDigSpot, ContractBoard (+ ContractCard0..2), BlackMarket, FreightLift (+ Platform, Gate, Lever), Workshop
Front is -Y, origins on the ground. Run: blender -b --factory-startup -P art/blender/works.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import pal_machines  # noqa: F401

MU, CO, CR, CD = 'Enamel_Mustard', 'Enamel_Coral', 'Enamel_Cream', 'Enamel_CoralDark'

def fin(name, groups, pivots=None, ao=.4, ground=0, views=(), size=(900, 700), moving=(), alone=(), **kw):
    objs = pack(groups, pivots); still = [o for o in objs if o.name not in moving]; bake_ao(still, ao, 32, ground=ground)
    for o in objs:
        if o.name in moving: bake_ao([o], ao, 32, others=[] if o.name in alone else still, ground=None if o.name in alone else ground)
    ship(name, objs, 'Props')
    if views: sheet(name, views, size, **kw)
    return objs

def uv_mesh(name, V_, F_, U_, mats, mi, ang=40):
    o = mesh(name, V_, F_, mats[0], ang, False)
    for m in mats[1:]: o.data.materials.append(mat(m))
    o.data.polygons.foreach_set('material_index', mi); uv = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: uv.data[l.index].uv = U_[l.vertex_index]
    o.data.update(); return o

def ribbon(name, path, w, t=.014, v0=0., sgn=1.):
    """Belt following a (y, z) path; its outer face is to the left of travel. UV u = metres across, v = v0 + sgn * metres along."""
    P = [Vector(p) for p in path]; hw = w/2; L = 0.; V_, U_, F_ = [], [], []
    prof = [(-hw, -t/2), (hw, -t/2), (hw, t/2+.008), (hw-.022, t/2+.008), (hw-.028, t/2), (-hw+.028, t/2), (-hw+.022, t/2+.008), (-hw, t/2+.008)]; k = len(prof)
    for i, p in enumerate(P):
        if i: L += (p-P[i-1]).length
        a = P[max(0, i-1)]; b = P[min(len(P)-1, i+1)]; tg = (b-a).normalized(); n = Vector((tg.y, -tg.x))
        for x, h in prof: V_.append((x, p.x+n.x*h, p.y+n.y*h)); U_.append((x+hw, v0+sgn*L))
    for i in range(len(P)-1):
        for j in range(k): a, b = i*k+j, i*k+(j+1) % k; F_.append((a, b, b+k, a+k))
    F_ += [tuple(range(k))[::-1], tuple(range((len(P)-1)*k, len(P)*k))]
    return uv_mesh(name, V_, F_, U_, ['Belt'], [0]*len(F_), 35)

def hazard(x0, x1, y, z, h, m2=MU, w=.07, d=.008, sgn=-1):
    """Chevron hazard band in the XZ plane at y, facing sgn*Y."""
    P = [box('hzb', (x1-x0, d, h), 'Hazard_Black', ((x0+x1)/2, y, z), bv=0)]; n = int((x1-x0)/(w*2))
    for i in range(n):
        x = x0+w*.5+i*w*2; P.append(prism('hz', [(x, z-h/2), (x+w, z-h/2), (x+w+h*.6, z+h/2), (x+h*.6, z+h/2)], d*1.4, m2, (0, y, 0), bv=0))
    return P

def leg(x, y, z0, z1, m='Gunmetal', foot=True):
    P = [box('lg', (.07, .07, z1-z0), m, (x, y, (z0+z1)/2), bv=.015, seg=1)]
    if foot: P += [box('ft', (.16, .16, .025), 'Iron', (x, y, .0125), bv=.008, seg=1)]+[hexbolt(.012, (x+a, y+b, .025), (0, 0, 1), 'Steel') for a, b in ((-.05, -.05), (.05, .05))]
    return P

# ------------------------------------------------------------------ CONVEYOR (2 m section)
BZ, BW_, RZ = .85, .90, .45          # belt top, belt width, return run top
def frame_side(s, y0, y1, P):
    x = s*.50
    P += [box('sk', (.04, y1-y0, .32), MU, (x, (y0+y1)/2, .74), bv=.012, seg=2), box('skl', (.07, y1-y0, .03), 'Gold', (x+s*.005, (y0+y1)/2, .905), bv=.01, seg=1)]
    P += [box('skb', (.06, y1-y0, .04), 'Gunmetal', (x, (y0+y1)/2, .57), bv=.012, seg=1)]
    hl = (y1-y0)/2-.02; P += [xform(xform(o, rot=(0, 0, 90*s)), (x+s*.022, (y0+y1)/2, .63)) for o in hazard(-hl, hl, 0, 0, .05)]
    for y in [y0+.15+i*.35 for i in range(int((y1-y0-.2)/.35)+1)]: P.append(rivet(.010, (x+s*.021, y, .86), (s, 0, 0), 'Brass', 6))
    if y1-y0 > 1.5:      # brass maker's plate mid-span
        ym = (y0+y1)/2; pl = [prism('np', rrect(.46, .10, .03, 3), .012, 'Gold', bv=.004, seg=1), prism('npi', rrect(.42, .07, .02, 3), .006, CD, (0, -.008, 0), bv=0), text('PENNY WORKS', .042, .006, CR, (0, -.012, 0), res=1)]
        for o in pl: xform(o, rot=(0, 0, 90*s)); xform(o, (x+s*.026, ym, .755))
        P += pl
    return P

if want('Conveyor'):
    reset(); P = []; BT = []
    for s in (-1, 1): frame_side(s, -1, 1, P)
    for s in (-1, 1): P += [box('jf', (.05, .03, .40), 'Gunmetal', (s*.50, y, .72), bv=.01, seg=1) for y in (-.985, .985)]+[hexbolt(.012, (s*.53, y, z), (s, 0, 0), 'Steel') for y in (-.985, .985) for z in (.62, .82)]
    # carrying rollers under the top run, return rollers lower
    for y in (-.75, -.25, .25, .75): P += [cyl('rl', .045, .96, 'Chrome', (0, y, BZ-.016-.045), (0, 90, 0), .004, 1, 16)]+[cyl('rla', .02, 1.04, 'Steel', (0, y, BZ-.061), (0, 90, 0), 0, 1, 8)]
    for y in (-.5, .5): P += [cyl('rr', .04, .94, 'Steel', (0, y, RZ-.014-.04), (0, 90, 0), .004, 1, 14), box('rrb', (1.02, .05, .04), 'Gunmetal', (0, y, RZ-.054), bv=.01, seg=1)]
    # one A-leg pair in the middle keeps a 2 m rhythm when tiled
    for s in (-1, 1): P += [tube('al', [(s*.50, -.25, .56), (s*.56, 0, .02)], .03, 'Gunmetal', 10), tube('al', [(s*.50, .25, .56), (s*.56, 0, .02)], .03, 'Gunmetal', 10), box('ft', (.18, .20, .03), 'Iron', (s*.56, 0, .015), bv=.008, seg=1)]
    P += [tube('xb', [(-.53, 0, .28), (.53, 0, .28)], .022, 'Gunmetal', 10)]
    # belt: top run and return run, UV v = metres along Y (top) and continuing round
    BT += [ribbon('bt', [(y, BZ-.007) for y in [-1+.25*i for i in range(9)]], BW_, v0=-1, sgn=1), ribbon('br', [(y, RZ-.007) for y in [1-.25*i for i in range(9)]][::1], BW_, v0=5, sgn=1)]
    BT[-1].data.flip_normals()
    fin('Conveyor', {'Conveyor': P, 'Conveyor_Belt': BT}, ao=.3, views=[((2.6, -3.0, 2.0), (0, 0, .55), 40), ((1.6, .9, .6), (0, -.3, .55), 40)], floor=0)

if want('ConveyorEnd'):
    reset(); P = []; BT = []; DY, DR = -1.0, .19       # drum centre y, radius
    for s in (-1, 1): frame_side(s, DY-.12, 0, P)
    for s in (-1, 1):
        P += [side('ec', [(DY-.12, .58), (DY-.12, .90), (DY-.30, .86), (DY-.38, .74), (DY-.30, .60)], .04, MU, s*.50, bv=.012, seg=2), sweep('ecr', [(s*.522, y, z) for y, z in [(DY-.12, .905), (DY-.30, .86), (DY-.38, .74), (DY-.30, .60), (DY-.12, .575)]], [(-.012, -.016), (.012, -.016), (.012, .016), (-.012, .016)], 'Gold', side=(1, 0, 0))]
        P += [cyl('bb', .07, .06, 'Gunmetal', (s*.53, DY, BZ-DR), (0, 90, 0), .012, 1, 20), cyl('bbc', .04, .04, 'Brass', (s*.575, DY, BZ-DR), (0, 90, 0), .008, 1, 16)]
        P += [box('jf', (.05, .03, .40), 'Gunmetal', (s*.50, -.015, .72), bv=.01, seg=1)]+leg(s*.50, DY+.05, .02, .58)
    P += [cyl('drum', DR-.016, .94, 'Chrome', (0, DY, BZ-DR), (0, 90, 0), .006, 1, 32)]+[cyl('rl', .045, .96, 'Chrome', (0, -.5, BZ-.061), (0, 90, 0), .004, 1, 16)]
    P += [tube('xb', [(-.53, DY+.05, .30), (.53, DY+.05, .30)], .022, 'Gunmetal', 10)]
    # drive: chrome motor, brass flywheel and a belt to the drum axle
    mx = .70; P += [cyl('mo', .14, .30, 'Chrome', (mx, DY+.30, .40), (90, 0, 0), .02, 2, 28)]+[torus('mor', .145, .010, 'Gold', (mx, DY+.30+dy, .40), (90, 0, 0), 28, 5) for dy in (-.10, .10)]
    P += [box('mb', (.30, .44, .06), 'Gunmetal', (mx, DY+.30, .23), bv=.015, seg=1), tube('ms', [(mx, DY+.30, .23), (mx-.12, DY+.30, .02)], .025, 'Gunmetal', 8), tube('ms', [(mx, DY+.30, .23), (mx+.10, DY+.30, .02)], .025, 'Gunmetal', 8)]
    P += [cyl('fw', .16, .05, 'Brass', (.60, DY, BZ-DR), (0, 90, 0), .01, 1, 32), cyl('fwh', .05, .08, 'Gold', (.62, DY, BZ-DR), (0, 90, 0), .01, 1, 16), cyl('mp', .06, .05, 'Brass', (mx-.15, DY+.30, .40), (0, 90, 0), .01, 1, 20)]
    for i in range(5): a = TAU*i/5; P.append(tube('fws', [(.61, DY, BZ-DR), (.61, DY+.13*math.cos(a), BZ-DR+.13*math.sin(a))], .012, 'Brass', 6))
    P += [tube('vb', [(.635, DY+.155*math.cos(a), BZ-DR+.155*math.sin(a)) for a in [math.pi/2+math.pi*i/10 for i in range(11)]]+[(.635, DY+.30+.055*math.cos(a), .40+.055*math.sin(a)) for a in [math.pi*3/2+math.pi*i/10 for i in range(11)]], .012, 'Rubber', 6, closed=True)]
    # feed hopper on a frame above the belt
    def hop(u, v):
        a = TAU*u; c, sn = math.cos(a), math.sin(a); e = 3.6; z = 1.02+.62*v; w = .30+.32*v**1.3; d = .26+.26*v**1.3
        return (w*math.copysign(abs(c)**(2/e), c), DY+.25+d*math.copysign(abs(sn)**(2/e), sn), z)
    P += [grid('hp', hop, 48, 8, CO, closed_u=True, thick=.025, offset=-1, ang=50), tube('hpr', [hop(i/48, 1) for i in range(48)], .028, 'Gold', 8, True), tube('hpr0', [hop(i/48, 0) for i in range(48)], .02, 'Gunmetal', 8, True)]
    for i in range(4): a = TAU*(i+.5)/4; p = hop(i/4+.125, .55); P += [tube('hps', [(p[0]*1.05, p[1]+(p[1]-DY-.25)*.05, p[2]), (math.copysign(.50, p[0]), p[1], .90)], .022, 'Gunmetal', 8)]
    g = text('FEED ME', .075, .012, CR, res=2); P.append(xform(xform(g, rot=(18, 0, 0)), (0, hop(.75, .5)[1]-.03, 1.33)))
    P += [xform(xform(prism('fmp', rrect(.46, .13, .04, 3), .02, 'Enamel_CoralDark', bv=.006, seg=1), rot=(18, 0, 0)), (0, hop(.75, .5)[1]-.012, 1.33))]
    # belt from the joint, round the drum and back (v keeps counting metres)
    path = [(y, BZ-.007) for y in [0, -.25, -.5, -.75, DY]]+[(DY-(DR-.007+.007)*math.sin(a), BZ-DR+(DR)*math.cos(a)) for a in [math.pi*i/16 for i in range(1, 17)]]+[(y, BZ-2*DR) for y in (-.75, -.5, -.25, 0)]
    BT.append(ribbon('be', path, BW_, v0=1, sgn=-1))
    fin('ConveyorEnd', {'ConveyorEnd': P, 'ConveyorEnd_Belt': BT}, ao=.3, views=[((2.4, -3.4, 2.2), (0, -.6, .7), 40), ((-1.8, -2.4, 1.0), (0, -.7, .7), 40)], floor=0)

# ------------------------------------------------------------------ PNEUMATIC TUBE
TR_ = .20
if want('Tube'):
    reset(); P, G = [], []
    def seg(y0, y1, m='Brass', r=TR_): return lathe('ts', [(r-.018, y0), (r, y0), (r, y1), (r-.018, y1)], m, (0, 0, 0), (-90, 0, 0), 32)
    P += [seg(-1, -.30), seg(.30, 1)]
    for y0 in (-1, .985): P += [lathe('fl', [(TR_-.018, y0), (TR_+.045, y0), (TR_+.050, y0+.005), (TR_+.050, y0+.010), (TR_+.045, y0+.015), (TR_-.018, y0+.015)], 'Gold', (0, 0, 0), (-90, 0, 0), 32)]
    for i in range(8): a = TAU*(i+.5)/8; P += [hexbolt(.011, (( TR_+.030)*math.cos(a), y, (TR_+.030)*math.sin(a)), (0, d, 0), 'Steel') for y, d in ((-.985, 1), (.985, -1))]
    for y in (-.62, .62): P += [lathe('bd', [(TR_, y-.03), (TR_+.012, y-.025), (TR_+.014, y), (TR_+.012, y+.025), (TR_, y+.03)], CO, (0, 0, 0), (-90, 0, 0), 32)]
    # inspection window: glass barrel in a brass cage
    P += [lathe('wc', [(TR_-.018, y0), (TR_+.03, y0), (TR_+.03, y0+.05*sg), (TR_-.018, y0+.05*sg)], 'Gold', (0, 0, 0), (-90, 0, 0), 32) for y0, sg in ((-.30, 1), (.30, -1))]
    G += [lathe('wg', [(TR_-.004, -.25), (TR_-.004, .25)], 'Glass', (0, 0, 0), (-90, 0, 0), 32), lathe('wgi', [(TR_-.010, .25), (TR_-.010, -.25)], 'Glass', (0, 0, 0), (-90, 0, 0), 32)]
    for i in range(6): a = TAU*i/6+.26; P.append(cyl('wb', .010, .50, 'Brass', ((TR_+.012)*math.cos(a), 0, (TR_+.012)*math.sin(a)), (90, 0, 0), 0, 1, 8))
    # arrow decal and a little label plate
    P += [aim(prism('ar', [(-.05, -.02), (.02, -.02), (.02, -.045), (.07, 0), (.02, .045), (.02, .02), (-.05, .02)], .006, CR, bv=0), (0, y, TR_+.001), (0, 0, 1), 90) for y in (-.80, .80)]
    fin('Tube', {'Tube': P, 'Tube_Glass': G}, ao=.25, ground=None, views=[((1.6, -1.8, .9), (0, 0, 0), 40)])

if want('TubeStand'):
    reset(); P = []; AZ = .90
    P += [lathe('ba', [(0, 0), (.20, 0), (.21, .02), (.18, .05), (.07, .09)], 'Gunmetal', n=24), cyl('po', .05, AZ-.32, 'Gunmetal', (0, 0, (AZ-.32)/2+.06), bv=.008, n=16)]
    P += [prism('sad', [polar(TR_+.06, 180+180*i/16, 0, AZ) for i in range(17)]+[polar(TR_+.002, 360-180*i/16, 0, AZ) for i in range(17)], .12, CO, bv=.012, seg=2)]     # half cradle under the tube
    P += [lathe('strap', [(TR_+.002, -.025), (TR_+.014, -.025), (TR_+.016, 0), (TR_+.014, .025), (TR_+.002, .025)], 'Brass', (0, 0, AZ), (-90, 0, 0), 32)]+[hexbolt(.014, (s*(TR_+.03), 0, AZ+.005), (s, 0, 0), 'Steel') for s in (-1, 1)]
    P += [box('sb', (.16, .10, .14), CO, (0, 0, AZ-TR_-.10), bv=.03, seg=2)]+ring(lambda i: hexbolt(.012, (.15, 0, .04), (0, 0, 1), 'Steel'), 4, start=45)
    fin('TubeStand', {'TubeStand': P}, ao=.3, views=[((1.2, -1.6, 1.1), (0, 0, .5), 40)], floor=0)

if want('TubeElbow'):
    reset(); P, G = [], []; R = .70
    def c(t): a = math.pi/2*t; return Vector((R-R*math.cos(a), -R*math.sin(a), 0))
    pts = [c(i/24) for i in range(25)]
    P += [tube('eb', pts, TR_, 'Brass', 28), tube('ei', pts[::-1], TR_-.018, 'Iron', 24)]
    for t, d in ((0, (0, 1, 0)), (1, (-1, 0, 0))):
        p = c(t); P.append(aim(lathe('fl', [(TR_-.018, 0), (TR_+.045, 0), (TR_+.050, -.005), (TR_+.050, -.010), (TR_+.045, -.015), (TR_-.018, -.015)], 'Gold', n=32), p, d))
        for i in range(8): a = TAU*(i+.5)/8; P += aims(hexbolt(.011, ((TR_+.030)*math.cos(a), (TR_+.030)*math.sin(a), -.015), (0, 0, -1), 'Steel'), p, d)
    for t in (.33, .66):
        p = c(t); a = math.pi/2*t; d = Vector((math.sin(a), -math.cos(a), 0)); P.append(aim(lathe('bd', [(TR_, -.03), (TR_+.012, -.025), (TR_+.014, 0), (TR_+.012, .025), (TR_, .03)], CO, n=32), p, d))
    fin('TubeElbow', {'TubeElbow': P}, ao=.25, ground=None, views=[((1.6, -1.8, 1.2), (.35, -.35, 0), 40)])

# ------------------------------------------------------------------ shared small props
def crate(w, d, h, loc=(0, 0, 0), rot=0, m='Wood', m2='WoodDark', stencil=None):
    """Slatted crate standing on the ground at loc, front -Y."""
    P = [box('cb', (w-.02, d-.02, h-.02), m2, (0, 0, h/2), bv=0)]
    for s in (-1, 1):
        for k in range(3): P += [box('sl', (w, .022, h/3-.012), m, (0, s*(d/2-.011), h/6+k*h/3), bv=.006, seg=1), box('sl', (.022, d, h/3-.012), m, (s*(w/2-.011), 0, h/6+k*h/3), bv=.006, seg=1)]
        P += [box('cp', (.06, .03, h), m2 if m != m2 else m, (s*(w/2-.03), -d/2-.006, h/2), bv=.008, seg=1), box('cp', (.06, .03, h), m, (s*(w/2-.03), d/2+.006, h/2), bv=.008, seg=1)]
    P += [box('tp', (w, d, .025), m, (0, 0, h-.0125), bv=.006, seg=1)]+[box('tps', (w-.01, .004, .01), m2, (0, (k-2)*d/5, h+.001), bv=0) for k in range(1, 4)]
    if stencil: P.append(text(stencil, .055, .004, 'Ink', (0, -d/2-.012, h*.55), res=1))
    for o in P: xform(o, rot=(0, 0, rot)); xform(o, loc)
    return P

def lantern(loc, s=1.0):
    """Hurricane lantern hanging from loc (its bail top)."""
    x, y, z = loc; P, G = [], []
    P += [lathe('lb', [(0, -.30), (.075, -.30), (.085, -.28), (.085, -.24), (.06, -.22)], 'Brass', n=20), lathe('lt', [(.05, -.08), (.085, -.07), (.075, -.045), (.03, -.02), (.015, -.01), (0, -.005)], 'Brass', n=20)]
    P += [lathe('lg', [(.04, -.22), (.07, -.19), (.075, -.15), (.065, -.10), (.045, -.08)], 'Glass', n=20)]
    G += [sphere('fl', .022, 'Glow_Warm', (0, 0, -.165), (1, 1, 1.5), u=10, v=8)]
    for i in range(4): a = TAU*i/4+.4; P.append(tube('lw', [(.08*math.cos(a), .08*math.sin(a), -.225), (.09*math.cos(a), .09*math.sin(a), -.15), (.08*math.cos(a), .08*math.sin(a), -.08)], .004, 'Gunmetal', 4, smooth_pts=2))
    P += [tube('bl', [(-.07, 0, -.05)]+[(.07*math.cos(math.pi-math.pi*i/10)*1.0, 0, -.05+.07*math.sin(math.pi*i/10)) for i in range(1, 10)]+[(.07, 0, -.05)], .004, 'Gunmetal', 5)]
    for o in P+G: xform(o, scale=(s, s, s)); xform(o, (x, y, z))
    return P, G

def bundle(loc, rot=(0, 0, 0), s=1.0):
    """A strapped bundle of notes, centred on loc."""
    P = [box('bn', (.16*s, .07*s, .045*s), 'Money', bv=.006*s, seg=1), box('bb', (.03*s, .073*s, .048*s), 'Paper', bv=0)]
    for o in P: xform(o, (0, 0, 0), rot); xform(o, loc)
    return P

def jaw(c, R, d=1, notch=True):
    """Spanner head outline round c (x, z): open jaw facing d*X, or a ring when notch is False."""
    if not notch: return [polar(R, a, *c) for a in range(0, 360, 20)]
    w = R*.48; a0 = math.degrees(math.asin(w/R))+6
    pts = [polar(R, a, *c) for a in [a0+(360-2*a0)*i/14 for i in range(15)]]
    pts += [(c[0]+R*math.cos(rad(a0))*.98, c[1]-w), (c[0]+R*.05, c[1]-w), (c[0]+R*.05, c[1]+w), (c[0]+R*math.cos(rad(a0))*.98, c[1]+w)]
    return pts if d > 0 else [(2*c[0]-x, z) for x, z in pts][::-1]
def wrench(L=.30, m='Chrome', th=.008):
    """Combination spanner along X in the XZ plane, facing -Y."""
    R = L*.11; P = [prism('wh', rrect(L*.80, R*.85, R*.4, 3), th, m, bv=th*.3, seg=1)]
    P += [prism('wj', jaw((L*.43, 0), R, 1), th*1.1, m, bv=th*.3, seg=1), prism('wr', jaw((-L*.43, 0), R*.95, notch=False), th*1.1, m, bv=th*.3, seg=1, holes=[[polar(R*.5, a+30, -L*.43, 0) for a in range(0, 360, 60)]])]
    return P

if want('CrewDigSpot'):
    reset(); P, G = [], []
    # wheelbarrow with a load of notes, nose down towards -Y
    def tub(u, v):
        a = TAU*u; c, sn = math.cos(a), math.sin(a); e = 3.4; w = .26+.17*v; d = .30+.20*v; z = .30+.32*v
        return (w*math.copysign(abs(c)**(2/e), c), d*math.copysign(abs(sn)**(2/e), sn)*(1 if sn > 0 else 1.0)-.10*v*(sn < 0), z)
    W = [grid('tub', tub, 40, 6, CO, closed_u=True, thick=.02, offset=1, ang=55), tube('tr', [tub(i/40, 1) for i in range(40)], .018, 'Gold', 7, True)]
    W += [mesh('tb', [tub(i/40, 0) for i in range(40)]+[(0, 0, .30)], [(40, (i+1) % 40, i) for i in range(40)], CO, 50, False)]
    rr = random.Random(9); W += [mesh('lb', [tub(i/40, .80) for i in range(40)]+[(0, -.02, .70)], [(40, i, (i+1) % 40) for i in range(40)], 'Money', 50, False)]
    for i in range(34):     # heap of strapped bundles
        a = i*2.4; f = math.sqrt(i/34); x, y = .30*f*math.cos(a)*.78, .36*f*math.sin(a)-.03; z = .575+.13*(1-f)+rr.uniform(.0, .02)
        W += bundle((x, y, z), (rr.uniform(-14, 14), rr.uniform(-14, 14), rr.uniform(0, 180)))
    for i in range(5): W.append(bill(.16, .07, curl(.3), 0, loc=(rr.uniform(-.2, .2), rr.uniform(-.25, .2), .70), rot=(rr.uniform(-80, -50), rr.uniform(-25, 25), rr.uniform(0, 360))))
    for s in (-1, 1):
        W += [tube('hd', [(s*.20, -.62, .20), (s*.22, -.30, .33), (s*.26, .30, .42), (s*.30, .78, .52)], .022, 'Wood_Oak', 10, smooth_pts=2), lathe('gp', [(.024, 0), (.028, .01), (.028, .11), (.022, .12)], 'Rubber', (s*.30, .78, .52), (-79, 0, 0), 12)]
        W += [tube('lg', [(s*.24, .30, .40), (s*.26, .36, .02)], .016, 'Gunmetal', 8), box('lf', (.06, .10, .02), 'Iron', (s*.26, .37, .01), bv=.005, seg=1)]
    W += [lathe('wt', [(.10, -.04), (.17, -.045), (.185, -.03), (.185, .03), (.17, .045), (.10, .04)], 'Tread', (0, -.62, .19), (0, 90, 0), 28), lathe('wh', [(.10, -.035), (.10, .035), (.04, .05), (0, .05)], MU, (0, -.62, .19), (0, 90, 0), 20)]
    W += [cyl('ax', .015, .46, 'Steel', (0, -.62, .19), (0, 90, 0), 0, 1, 8)]
    for o in W: xform(o, rot=(0, 0, 28)); xform(o, (-.75, .15, 0))
    P += W
    # lantern on a crook pole
    P += [lathe('pb', [(0, 0), (.13, 0), (.14, .02), (.06, .06)], 'Iron', (.95, .35, 0), n=16), tube('pl', [(.95, .35, .02), (.95, .35, 1.55), (.95, .30, 1.70), (.92, .12, 1.74), (.90, .02, 1.66)], .022, 'Wood_Walnut', 10, smooth_pts=3)]
    q, g = lantern((.90, .02, 1.64)); P += q; G += g
    # dig-here sign and a crew-only rope line
    P += [box('sp', (.07, .07, 1.25), 'Wood_Oak', (.35, .55, .625), bv=.012, seg=1)]
    for z, txt, ang, w in ((1.10, 'DIG HERE', -8, .62), (.82, 'CREW ONLY', 6, .58)):
        bd = [prism('sb', [(-w/2, -.09), (w/2-.10, -.09), (w/2, 0), (w/2-.10, .09), (-w/2, .09)], .03, 'Wood', bv=.008, seg=1), text(txt, .085, .006, CD, (-.04, -.018, 0), res=1)]
        P += [xform(xform(o, rot=(0, ang, 0)), (.35-.02+w*.25, .51, z)) for o in bd]+[rivet(.010, (.35, .49, z), (0, -1, 0), 'Iron', 6)]
    for x, y in ((-1.25, -.75), (0, -1.0), (1.25, -.75)): P += [box('stk', (.05, .05, .55), 'Wood_Oak', (x, y, .275), bv=.01, seg=1), sphere('stc', .035, CO, (x, y, .56), u=10, v=6)]
    P += [tube('rp', [(-1.25, -.75, .50), (-.62, -.90, .43), (0, -1.0, .50)], .010, 'Rope', 6, smooth_pts=4), tube('rp', [(0, -1.0, .50), (.62, -.90, .43), (1.25, -.75, .50)], .010, 'Rope', 6, smooth_pts=4)]
    for x in (-.62, .62): P.append(prism('fg', [(-.05, 0), (.05, 0), (0, -.09)], .004, MU if x < 0 else CO, (x, -.90, .43), bv=0))
    # hard hat on an upturned crate, scattered bundles
    P += crate(.50, .40, .38, (-.05, .85, 0), 8, stencil='TOOLS')
    P += [lathe('hh', [(0, .405), (.13, .40), (.145, .395), (.18, .385), (.18, .38), (.13, .38), (.125, .42), (.10, .49), (.05, .52), (0, .525)], MU, (-.05, .85, 0), n=28, angle=60), torus('hhb', .126, .008, 'Hazard_Black', (-.05, .85, .425), n=28, k=5)]
    for i in range(6): P += bundle((rr.uniform(-.5, .6), rr.uniform(-.6, -.2), .025), (0, 0, rr.uniform(0, 180)))
    P += [box('hhr', (.03, .26, .03), MU, (-.05, .85, .515), bv=.012, seg=1)]
    fin('CrewDigSpot', {'CrewDigSpot': P, 'DigGlow': G}, ao=.35, views=[((2.6, -3.2, 2.0), (0, 0, .55), 40), ((-1.6, -2.4, 1.6), (-.4, .2, .6), 40)], floor=0)

if want('ContractBoard'):
    reset(); P, G = [], []; C = {}; BWd, BHt, BZ_ = 1.90, 1.15, 1.42
    for s in (-1, 1):
        P += [box('pst', (.10, .10, 2.05), 'Wood_Walnut', (s*1.0, .04, 1.025), bv=.02, seg=2), lathe('pf', [(0, 0), (.09, 0), (.095, .02), (.07, .06), (.06, .10)], 'Brass', (s*1.0, .04, 0), n=18), lathe('pc', [(.07, 2.05), (.075, 2.08), (.05, 2.12), (0, 2.14)], 'Brass', (s*1.0, .04, 0), n=18)]
        P += [tube('br', [(s*1.0, .04, .30), (s*1.0, .45, .02)], .025, 'Wood_Walnut', 8), box('bf', (.10, .14, .03), 'Brass', (s*1.0, .46, .015), bv=.008, seg=1)]
    out = [(x, z+BZ_) for x, z in rrect(BWd+.12, BHt+.12, .05, 3)]
    P += [cuts(box('ck', (BWd, .03, BHt), 'Cork', (0, .02, BZ_), bv=0), x=[-.8+.2*i for i in range(9)], z=[BZ_-.5+.125*i for i in range(9)]), frame('fr', out, [(-.07, -.01), (-.07, .03), (-.05, .05), (.0, .05), (.01, .03), (.01, -.01)], 'Wood_Gloss', -.01), frame('fb', [(x, z+BZ_) for x, z in rrect(BWd+.005, BHt+.005, .02, 2)], [(-.006, .0), (-.006, .012), (.006, .012), (.006, 0)], 'Gold', -.012)]
    P += [box('bk', (BWd+.1, .02, BHt+.1), 'WoodDark', (0, .05, BZ_), bv=0)]
    # deco header: stepped arch with marquee bulbs and the title
    hz = BZ_+BHt/2+.24; hd = [(-.80, -.20), (.80, -.20), (.80, .06), (.55, .06), (.55, .14), (.30, .14), (.30, .22), (-.30, .22), (-.30, .14), (-.55, .14), (-.55, .06), (-.80, .06)]
    P += [prism('hd', [(x, z+hz) for x, z in hd], .06, CO, (0, -.005, 0), bv=.012, seg=2), frame('hf', [(x*.96, z*.92+hz-.005) for x, z in hd], [(-.008, .0), (-.006, .012), (.006, .012), (.008, 0)], 'Gold', -.04)]
    P += [text('CONTRACTS', .11, .018, CR, (0, -.045, hz-.075), res=2), prism('hst', star(.05), .02, 'Gold', (0, -.045, hz+.12), bv=.005, seg=1)]
    for i in range(9): q = bulb(.020, (-.72+.18*i, -.04, hz-.15), (0, -1, 0), n=8); P.append(q[0]); G.append(q[1])
    # three contract cards (game writes onto these), pinned
    rr = random.Random(5)
    for i, x in enumerate((-.62, 0, .62)):
        a = (-3, 2, -2)[i]; cz = BZ_-.02
        card = [box('cd', (.46, .006, .62), 'Paper', bv=0), box('cdh', (.46, .007, .10), (MU, CO, 'Enamel_Teal')[i], (0, 0, .26), bv=0), box('cdl', (.30, .008, .008), 'Ink', (0, 0, .15), bv=0)]
        for o in card: xform(o, rot=(0, a, 0)); xform(o, (x, -.004, cz))
        C[f'ContractCard{i}'] = card
        P += [lathe('pin', [(0, 0), (.012, 0), (.014, .010), (.008, .014), (.0, .016)], 'Plastic_Red', (x, -.010, cz+.27), (90, 0, 0), 10), cyl('pn', .002, .02, 'Steel', (x, 0, cz+.27), (90, 0, 0), 0, 1, 4)]
    # odds and ends round the cards: notes, a wanted poster, string, a PAID stamp
    for x, z, a, m in ((-.88, BZ_+.44, 8, 'Enamel_Mustard'), (.86, BZ_+.42, -6, 'Skin_Pink'), (-.86, BZ_-.46, 4, 'Paper_Old'), (.30, BZ_+.43, 3, 'Paper_Old')):
        o = grid('nt', lambda u, v: Vector(((u-.5)*.14, -.012*(1-v)**2-.002, (v-1)*.14)), 1, 4, m, .002); xform(o, rot=(0, a, 0)); P += [xform(o, (x, -.005, z+.07)), rivet(.010, (x, -.01, z+.055), m='Brass', n=8, h=1.2)]
    P += [tube('str', [(-.88, -.012, BZ_+.45), (-.62, -.012, BZ_+.27), (.30, -.012, BZ_+.44)], .003, 'Plastic_Red', 4)]
    P += [xform(xform(text('PAID', .07, .004, 'Plastic_Red', res=1), rot=(0, 18, 0)), (.86, -.012, BZ_-.44)), xform(xform(frame('pf2', rrect(.22, .10, .02, 2), [(-.006, 0), (.006, 0), (.006, .004), (-.006, .004)], 'Plastic_Red'), rot=(0, 18, 0)), (.86, -.010, BZ_-.44))]
    # little shelf with a stamp, ink pad and a tip jar
    sz = BZ_-BHt/2-.12; P += [box('sh', (1.4, .22, .04), 'Wood_Gloss', (0, -.10, sz), bv=.01, seg=1)]+[side('sb', [(.0, sz-.02), (-.20, sz-.02), (0, sz-.18)], .03, 'Brass', x, bv=.004, seg=1) for x in (-.6, .6)]
    P += [box('ip', (.14, .09, .02), 'Iron', (-.40, -.12, sz+.03), bv=.006, seg=1), lathe('stp', [(0, 0), (.035, 0), (.035, .02), (.015, .03), (.015, .07), (.03, .09), (.025, .12), (0, .125)], 'Wood_Gloss', (-.20, -.11, sz+.02), n=14)]
    P += [lathe('jar', [(0, 0), (.06, 0), (.065, .01), (.065, .14), (.05, .16), (.05, .175)], 'Glass', (.35, -.11, sz+.02), n=20)]+[coin(.022, .004, 'Gold', n=10, detail=0, loc=(.35+rr.uniform(-.03, .03), -.11+rr.uniform(-.03, .03), sz+.025+.005*i)) for i in range(6)]
    P += [text('TIPS', .03, .004, 'Ink', (.35, -.177, sz+.10), res=1)]
    fin('ContractBoard', {'ContractBoard': P, 'CBoardBulbs': G, **C}, {f'ContractCard{i}': (x, -.004, BZ_-.02) for i, x in enumerate((-.62, 0, .62))}, ao=.35, views=[((1.4, -4.0, 1.7), (0, 0, 1.35), 40), ((-1.3, -1.8, 1.4), (-.3, 0, 1.2), 40)], floor=0)

if want('BlackMarket'):
    reset(); P, G = [], []; rr = random.Random(11); TZ = .98
    # crate counter, topped with a plank and a green felt mat
    for x, h, rot in ((-.82, .94, 2), (0, .94, -1.5), (.82, .94, 3)): P += crate(.78, .62, h, (x, .02, 0), rot, stencil=('FRAGILE', 'NOT STOLEN', 'MISC.')[int(x/.82)+1])
    P += [cuts(box('ct', (2.56, .74, .05), 'Wood_Oak', (0, 0, TZ+.025), bv=.012, seg=2), x=[-1, -.5, 0, .5, 1]), box('fm', (1.10, .44, .006), 'Velvet_Green', (.55, .02, TZ+.053), bv=0)]
    P += [box('pk', (2.56, .006, .004), 'WoodDark', (0, y, TZ+.051), bv=0) for y in (-.18, .18)]
    # trench coat flung over the front, belt and buttons and one dangling sleeve
    def coat(u, v):
        x = (u-.5)*1.22; fold = .022*math.sin(u*TAU*3.5+v*1.5)*min(1, v*2.5)
        if v < .22: t = v/.22; return Vector((x, .22-.56*t, TZ+.058+.02*math.sin(t*math.pi)+fold*.3))
        t = (v-.22)/.78; hem = .05*math.sin(u*TAU*2.3)+.04*u
        return Vector((x*(1+.06*t), -.36-.012-.03*t+fold, TZ+.05-(.66+hem)*t))
    co = grid('coat', coat, 32, 16, 'Gabardine', thick=.012, offset=1, ang=60); P.append(xform(co, (-.42, 0, 0)))
    for k in range(2):
        for j in range(3): P.append(xform(lathe('bt', [(0, 0), (.016, 0), (.018, .005), (0, .009)], 'Gold', (0, 0, 0), (90, 0, 0), 10), (-.42+(-.10 if k == 0 else .10), -.396-.005*j, TZ-.12-.16*j)))
    P += [box('blt', (1.28, .012, .06), 'Gabardine', (-.42, -.402, TZ-.38), bv=.004, seg=1), frame('bk', rrect(.09, .08, .01, 2), [(-.007, 0), (.007, 0), (.007, .006), (-.007, .006)], 'Gold', -.412)]
    xform(P[-1], (-.42, 0, TZ-.38))
    for s in (-1, 1): P.append(prism('lap', [(0, 0), (s*.16, -.02), (s*.20, -.20), (s*.05, -.12)], .01, 'Gabardine', (-.42+s*.04, -.395, TZ-.02), bv=.003, seg=1))
    P += [tube('slv', [(.20, -.25, TZ+.07), (.30, -.36, TZ+.03), (.33, -.41, TZ-.20), (.30, -.42, TZ-.50)], .065, 'Gabardine', 14, smooth_pts=3, radii=[.06, .07, .07, .075]), lathe('cuf', [(.06, 0), (.08, 0), (.08, .05), (.06, .05)], 'Gabardine', (.30, -.42, TZ-.55), n=14)]
    # on the counter: brass bell, a bundle stack, scales, a magnifier
    P += [lathe('bel', [(0, 0), (.06, 0), (.06, .008), (.045, .02), (.04, .05), (.02, .07), (0, .075)], 'Brass', (.95, -.15, TZ+.05), n=20), cyl('bp', .006, .02, 'Gold', (.95, -.15, TZ+.135), n=8)]
    for i in range(4): P += bundle((.55+rr.uniform(-.01, .01), .06, TZ+.08+.048*i), (0, 0, rr.uniform(-8, 8)))
    P += [lathe('scb', [(0, 0), (.08, 0), (.08, .02), (.02, .03), (.015, .30)], 'Brass', (.15, .10, TZ+.05), n=16), cyl('scbar', .008, .40, 'Brass', (.15, .10, TZ+.36), (0, 90, 0), 0, 1, 8)]
    for s in (-1, 1): P += [tube('scc', [(.15+s*.19, .10, TZ+.36), (.15+s*.19+.04, .10, TZ+.18)], .002, 'Gold', 4), tube('scc', [(.15+s*.19, .10, TZ+.36), (.15+s*.19-.04, .10, TZ+.18)], .002, 'Gold', 4), lathe('scp', [(0, 0), (.07, .0), (.08, .02)], 'Brass', (.15+s*.19, .10, TZ+.17), n=16)]
    P += [coin(.02, .004, 'Gold', n=10, detail=0, loc=(-.04+.012*i, .10, TZ+.18+.004*i)) for i in range(3)]
    # posts, crossbar and the hanging sign
    PY = .42
    for s in (-1, 1): P += [box('po', (.10, .10, 2.55), 'Wood_Walnut', (s*1.22, PY, 1.275), bv=.02, seg=2), box('pof', (.18, .18, .05), 'Iron', (s*1.22, PY, .025), bv=.01, seg=1)]
    P += [box('xb', (2.64, .10, .10), 'Wood_Walnut', (0, PY, 2.50), bv=.02, seg=2)]
    sw, sh_, sz = 1.80, .42, 2.08
    P += [prism('sg', rrect(sw, sh_, .06, 4), .05, 'Enamel_Plum', (0, PY, sz), bv=.012, seg=2), frame('sgf', [(x, z+sz) for x, z in rrect(sw-.02, sh_-.02, .05, 4)], [(-.012, -.004), (-.010, .012), (.008, .018), (.014, 0)], 'Gold', PY-.03)]
    for s in (-1, 1): P += chain([(s*.70, PY, sz+sh_/2), (s*.70, PY, 2.45)], 6, .018, 'Gunmetal')
    nt = text('CLEAN NOTES', .14, .02, 'Glow_Mint', (0, PY-.04, sz-.02), res=2); G.append(nt)
    for i in range(12): q = bulb(.016, (-.82+i*1.64/11, PY-.035, sz+.165), (0, -1, 0), m='Glow_Warm', n=8); P.append(q[0]); G.append(q[1])
    P += [text('(no questions)', .042, .006, CR, (0, PY-.04, sz-.155), res=1)]
    # laundry line of washed notes behind the counter
    ln = [(-1.17, PY-.02, 1.82)]+[(x, PY-.02, 1.82-.10*(1-(x/1.17)**2)) for x in (-.8, -.4, 0, .4, .8)]+[(1.17, PY-.02, 1.82)]
    P += [tube('cl', ln, .005, 'Rope', 5, smooth_pts=4)]
    for i in range(7):
        x = -.90+.30*i; zc = 1.82-.10*(1-(x/1.17)**2); b = bill(.15, .068, lambda v: Vector((v.x, v.y+.015*math.sin(v.x*30), v.z)), 0, loc=(x, PY-.02, zc-.04), rot=(0, rr.uniform(-6, 6), rr.uniform(-10, 10))); P.append(b)
        P += [box('pg', (.012, .016, .05), 'Wood', (x+s_*.05, PY-.02, zc-.008), bv=.003, seg=1) for s_ in (-1, 1)]
    # wash tub with suds and a washboard
    tx = -1.55; P += [lathe('wt', [(0, .02), (.22, .02), (.24, 0), (.25, .02), (.30, .36), (.32, .38), (.30, .38), (.27, .34)], 'Steel', (tx, -.15, 0), n=32, angle=50), lathe('wtw', [(.27, .30), (0, .30)], 'Glass', (tx, -.15, 0), n=32)]
    for s in (-1, 1): P.append(torus('wh', .05, .008, 'Steel', (tx+s*.31, -.15, .34), (0, 90, 0), 12, 5))
    for i in range(26): a = i*2.4; r = .23*math.sqrt(i/26); k = rr.uniform(.025, .05); P.append(sphere('sd', k, 'Plastic_White', (tx+r*math.cos(a), -.15+r*math.sin(a), .315+k*.5+rr.uniform(0, .02)), (1, 1, .7), u=10, v=6))
    wb = [box('wbf', (.36, .03, .62), 'Wood', (0, 0, .31), bv=.01, seg=1), box('wbm', (.30, .036, .34), 'Steel', (0, 0, .32), bv=0)]+[cyl('wbr', .008, .30, 'Chrome', (0, -.02, .17+.024*i), (0, 90, 0), 0, 1, 6) for i in range(14)]
    for o in wb: xform(o, rot=(-14, 0, 0)); xform(o, (tx+.05, .20, 0))
    P += wb+[box('soap', (.08, .05, .03), 'Skin_Pink', (tx+.30, -.48, .015), (0, 0, 20), .01, 2)]
    # hanging lamp on a bent arm, green shade
    P += [tube('la', [(1.17, PY-.02, 1.74), (1.0, PY-.14, 1.78), (.72, -.02, 1.78), (.58, -.05, 1.74)], .02, 'Gunmetal', 8, smooth_pts=3), cyl('lac', .05, .08, 'Iron', (1.17, PY-.02, 1.74), (0, 90, 0), .01, 1, 12)]+chain([(.58, -.05, 1.74), (.58, -.05, 1.62)], 3, .014, 'Brass')
    P += [lathe('ls', [(.03, 0), (.04, .02), (.18, -.12), (.20, -.15), (.19, -.155), (.17, -.13), (.035, -.005)], 'Enamel_Green', (.58, -.05, 1.60), n=28, angle=60), lathe('lsi', [(.17, -.13), (.03, -.01)], 'Enamel_Cream', (.58, -.05, 1.60), n=28)]
    G.append(sphere('lb', .045, 'Glow_Warm', (.58, -.05, 1.50), u=12, v=8))
    # Old Dime's stool, cash box
    P += [cyl('stt', .19, .05, 'Wood_Oak', (-.25, .55, .62), bv=.012, n=24)]+[tube('stl', [(-.25+.13*math.cos(a), .55+.13*math.sin(a), .60), (-.25+.20*math.cos(a), .55+.20*math.sin(a), 0)], .018, 'Wood_Walnut', 6) for a in (.5, 2.6, 4.7)]
    P += [box('cbx', (.30, .20, .14), 'Iron', (-.95, .05, TZ+.12), (0, 0, 8), .02, 2), box('cbl', (.06, .02, .04), 'Brass', (-.95, -.06, TZ+.14), (0, 0, 8), .006, 1)]
    fin('BlackMarket', {'BlackMarket': P, 'BMGlow': G}, ao=.35, views=[((1.6, -4.2, 1.9), (0, 0, 1.2), 40), ((-1.9, -2.2, 1.5), (-.6, 0, .9), 40)], floor=0)

if want('FreightLift'):
    reset(); F, PL, GT, LV = [], [], [], []; T_, TD = 'Enamel_Teal', 'Enamel_TealDark'; H = 6.6; S = 3.0; CX = 3.28
    # ---- shaft frame: four I-beam columns, guide rails, top crown with a sheave and a deco sign
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*CX, sy*CX
            F += [box('cw', (.08, .30, H), TD, (x, y, H/2), bv=.012, seg=1), box('cf', (.30, .06, H), TD, (x, y-sy*.12, H/2), bv=.012, seg=1), box('cf', (.30, .06, H), TD, (x, y+sy*.12, H/2), bv=.012, seg=1)]
            F += [box('cb', (.50, .50, .10), 'Iron', (x, y, .05), bv=.02, seg=1), box('cbc', (.40, .40, .12), 'Gold', (x, y, .16), bv=.03, seg=2), box('cc', (.42, .42, .14), 'Gold', (x, y, H+.07), bv=.04, seg=2)]
            F += [box('gr', (.05, .10, H-.3), 'Chrome', (x-sx*.17, y, H/2), bv=.01, seg=1)]
            F += [hexbolt(.025, (x+a, y+b, .10), (0, 0, 1), 'Steel', 'Brass') for a in (-.18, .18) for b in (-.18, .18)]
    for sy in (-1, 1): F += [box('hb', (2*CX+.30, .30, .40), T_, (0, sy*CX, H+.20), bv=.04, seg=2), box('hbt', (2*CX+.30, .32, .04), 'Gold', (0, sy*CX, H+.02), bv=.012, seg=1)]
    for sx in (-1, 1): F += [box('hs', (.30, 2*CX-.30, .40), T_, (sx*CX, 0, H+.20), bv=.04, seg=2)]
    F += [box('cr', (.40, 2*CX, .30), TD, (0, 0, H+.55), bv=.04, seg=2)]
    sv = [lathe('sv', [(.70, -.10), (.74, -.10), (.74, -.04), (.66, 0), (.74, .04), (.74, .10), (.70, .10), (.20, .06), (.20, -.06)], 'Brass', n=48), cyl('svh', .18, .30, 'Gunmetal', bv=.03, seg=2, n=24)]
    for i in range(6): a = TAU*i/6; sv.append(tube('svs', [(.18*math.cos(a), .18*math.sin(a), 0), (.68*math.cos(a), .68*math.sin(a), 0)], .04, 'Brass', 8))
    for o in sv: xform(o, rot=(0, 90, 0)); xform(o, (0, .80, H+1.30))
    F += sv+[box('svb', (.50, .30, 1.0), TD, (s*.30, .80, H+.95), bv=.04, seg=2) for s in (-1, 1)]
    F += [tube('cbl', [(x, .80+.74, H+1.30), (x, .80+.74, H+.75)], .02, 'Steel', 8) for x in (-.05, .05)]
    # sign over the mouth of the shaft, facing -Y
    sz = H+.95; ssh = [(-1.6, -.42), (1.6, -.42), (1.6, .10), (1.2, .10), (1.2, .30), (.6, .30), (.6, .46), (-.6, .46), (-.6, .30), (-1.2, .30), (-1.2, .10), (-1.6, .10)]
    F += [prism('sg', [(x, z+sz) for x, z in ssh], .12, T_, (0, -CX-.10, 0), bv=.02, seg=2), frame('sgf', [(x*.97, z*.94+sz) for x, z in ssh], [(-.02, 0), (-.016, .03), (.016, .03), (.02, 0)], 'Gold', -CX-.17)]
    F += [text('FREIGHT', .34, .05, 'Gold', (0, -CX-.19, sz-.10), bv=.006, res=2)]+[wedge(.18, .44, 20+i*20+3, 20+i*20+17, .02, 'Gold' if i % 2 else MU, (0, -CX-.17, sz+.20), 1) for i in range(7)]
    for i in range(15): q = bulb(.035, (-1.50+i*3.0/14, -CX-.17, sz-.33), (0, -1, 0), n=8); F += [q[0], q[1]]
    F += [box('sgb', (.12, .12, .40), TD, (s*1.1, -CX-.05, H+.45), bv=.02, seg=1) for s in (-1, 1)]
    # ---- platform: plank deck, hazard lip, three caged sides, control pedestal
    DZ = .25
    PL += [cuts(box('dk', (2*S, 2*S, DZ), 'Wood_Oak', (0, 0, DZ/2), bv=.03, seg=2), x=[-2, -1, 0, 1, 2], y=[-2, -1, 0, 1, 2])]
    PL += [box('pl', (2*S-.1, .012, .006), 'WoodDark', (0, -S+.30+.40*i, DZ+.002), bv=0) for i in range(14)]
    PL += [box('dg', (2*S+.06, .10, .06), 'Gold', (0, sy*S, DZ-.03), bv=.02, seg=1) for sy in (-1, 1)]+[box('dg', (.10, 2*S+.06, .06), 'Gold', (sx*S, 0, DZ-.03), bv=.02, seg=1) for sx in (-1, 1)]
    PL += [xform(o, (0, -S+.20, DZ+.001)) for o in [box('hzb', (2*S-.2, .30, .006), 'Hazard_Black', bv=0)]+[prism('hz', [(-.05, -.15), (.10, -.15), (.15, .15), (0, .15)], .008, MU, (x, 0, 0), (-90, 0, 0), bv=0) for x in [-2.75+.30*i for i in range(19)]]]
    CH = 2.5
    for sx, sy, ax in ((-1, 0, 'y'), (1, 0, 'y'), (0, 1, 'x')):
        L_ = 2*S
        for t in [-S+.15+i*.30 for i in range(20)]:
            x, y = (sx*(S-.06), t) if ax == 'y' else (t, sy*(S-.06)); PL.append(cyl('bar', .018, CH-.30, 'Chrome', (x, y, DZ+.30+(CH-.30)/2), bv=0, n=8))
        for z, r in ((DZ+.30, .04), (DZ+1.25, .03), (DZ+CH, .045)):
            a, b = ((sx*(S-.06), -S+.06, z), (sx*(S-.06), S-.06, z)) if ax == 'y' else ((-S+.06, sy*(S-.06), z), (S-.06, sy*(S-.06), z)); PL.append(tube('rl', [a, b], r, T_, 10))
        PL.append(box('kp', (.04, L_-.1, .28), MU, (sx*(S-.06), 0, DZ+.14)) if ax == 'y' else box('kp', (L_-.1, .04, .28), MU, (0, sy*(S-.06), DZ+.14)))
    for sx in (-1, 1):
        for sy in (-1, 1): PL += [box('cp', (.14, .14, CH+.1), T_, (sx*(S-.06), sy*(S-.06), DZ+(CH+.1)/2), bv=.025, seg=2), lathe('fn', [(.08, 0), (.08, .03), (.05, .06), (.07, .12), (0, .20)], 'Gold', (sx*(S-.06), sy*(S-.06), DZ+CH+.1), n=16)]
    for sx in (-1, 1): PL += [box('gg', (.10, .08, CH+.1), 'Gunmetal', (sx*(S-.20), -S+.05, DZ+(CH+.1)/2), bv=.015, seg=1)]
    px, py = 2.35, -2.35
    PL += [box('pd', (.36, .30, .85), T_, (px, py, DZ+.425), bv=.05, seg=3), box('pdt', (.40, .34, .05), 'Gold', (px, py, DZ+.875), bv=.015, seg=1)]
    PL += dial(.07, (px-.10, py-.155, DZ+.62), (0, -1, 0), needle=40, depth=.04)+[box('pdl', (.05, .02, .05), 'Glow_Red', (px+.10, py-.155, DZ+.66), bv=.01, seg=1), box('pdl', (.05, .02, .05), 'Glow_Mint', (px+.10, py-.155, DZ+.58), bv=.01, seg=1)]
    PL += [prism('pq', [polar(.20, a, 0, 0) for a in range(20, 161, 10)]+[(0, 0)], .03, 'Brass', (px, py, DZ+.90), (0, 0, 90), bv=.006, seg=1)]
    for i, (a, t) in enumerate(((35, 'UP'), (145, 'DN'))): PL.append(xform(xform(text(t, .05, .006, 'Ink', res=1), rot=(0, 0, 90)), (px+.025, py+.13*math.cos(rad(a)), DZ+.90+.13*math.sin(rad(a)))))
    LP_ = Vector((px, py, DZ+.92))
    LV += [cyl('lpv', .035, .10, 'Gunmetal', (0, 0, 0), (0, 90, 0), .01, 1, 16), tube('lr', [(0, 0, 0), (0, -.06, .25), (0, -.08, .42)], .016, 'Chrome', 10, smooth_pts=2), sphere('lk', .045, 'Plastic_Red', (0, -.085, .45), u=14, v=10)]
    place(LV, tuple(LP_))
    # ---- gate: rises straight up; built at the front edge
    GW = 2*S-.40
    GT += [box('gb', (GW, .06, .10), 'Hazard_Black', (0, 0, .05), bv=.015, seg=1), box('gt', (GW, .06, .08), T_, (0, 0, 2.20), bv=.015, seg=1), box('gm', (GW, .05, .05), T_, (0, 0, 1.10), bv=.012, seg=1)]
    GT += [prism('gh', [(x, .02), (x+.08, .02), (x+.12, .08), (x+.04, .08)], .07, MU, (0, 0, 0), bv=0) for x in [-GW/2+.04+.16*i for i in range(int(GW/.16))]]
    GT += [cyl('gv', .016, 2.10, 'Chrome', (x, 0, 1.15), bv=0, n=8) for x in [-GW/2+.10+.20*i for i in range(int(GW/.20))]]
    for s in (-1, 1): GT += [box('gs', (.08, .08, 2.25), T_, (s*GW/2, 0, 1.12), bv=.015, seg=1)]
    GT += [prism('gx', [(-.06, 0), (.06, 0), (.06, 1.0), (-.06, 1.0)], .04, MU, (x, -.02, 1.16), (0, 0, 0), bv=.006) for x in ()]+[torus('gha', .05, .012, 'Brass', (0, -.06, 1.10), (90, 0, 0), 16, 5)]
    place(GT, (0, -S+.02, DZ))
    fin('FreightLift', {'FreightLift': F, 'Platform': PL, 'Gate': GT, 'Lever': LV}, {'Gate': (0, -S+.02, DZ), 'Lever': tuple(LP_)}, ao=.6, moving=('Platform', 'Gate', 'Lever'),
        views=[((9.0, -12.5, 7.0), (0, 0, 3.8), 40), ((3.0, -4.5, 2.4), (1.5, -1.5, 1.0), 40)], size=(900, 760), floor=0)

if want('Workshop'):
    reset(); P, G = [], []; rr = random.Random(21); TZ = .96
    # heavy butcher-block bench on steel legs, shelf and a coral drawer stack
    P += [cuts(box('tp', (3.0, .86, .08), 'Wood_Oak', (0, 0, TZ-.04), bv=.015, seg=2), x=[-1.2, -.6, 0, .6, 1.2])]+[box('sm', (3.0, .004, .006), 'WoodDark', (0, y, TZ+.001), bv=0) for y in (-.215, 0, .215)]
    for x in (-1.42, 1.42):
        for y in (-.36, .36): P += [box('lg', (.07, .07, TZ-.08), 'Gunmetal', (x, y, (TZ-.08)/2), bv=.015, seg=1), box('lf', (.12, .12, .02), 'Iron', (x, y, .01), bv=.006, seg=1)]
    P += [box('sh', (2.9, .76, .04), 'Wood', (0, 0, .25), bv=.01, seg=1), box('ap', (2.9, .03, .10), 'Gunmetal', (0, -.42, TZ-.13), bv=.01, seg=1)]
    dx = .92; P += [box('dc', (.82, .74, .60), 'Gunmetal', (dx, 0, .58), bv=.02, seg=2)]
    for i in range(3):
        z = .38+.19*i; P += [box('dr', (.76, .03, .16), CO, (dx, -.375, z), bv=.012, seg=2), lathe('dp', [(.012, -.06), (.016, -.05), (.016, .05), (.012, .06)], 'Brass', (dx, -.40, z+.02), (0, 90, 0), 10)]
        P += [box('dpl', (.02, .02, .03), 'Brass', (dx+s*.06, -.393, z+.02), bv=.004, seg=1) for s in (-1, 1)]+[box('dl', (.12, .006, .05), 'Paper', (dx, -.392, z-.035), bv=0)]
    # red toolbox on the shelf
    tb = [box('tb', (.50, .24, .20), 'Plastic_Red', (0, 0, .10), bv=.02, seg=2), box('tbl', (.52, .26, .04), 'Plastic_Red', (0, 0, .21), bv=.015, seg=2), tube('tbh', [(-.12, 0, .23), (-.12, 0, .29), (.12, 0, .29), (.12, 0, .23)], .012, 'Chrome', 8, smooth_pts=2)]
    tb += [box('tbc', (.04, .02, .05), 'Chrome', (s*.16, -.125, .19), bv=.006, seg=1) for s in (-1, 1)]
    P += place(tb, (-.75, -.05, .27), (0, 0, -6))
    # pegboard with a painted shadow board of tools
    PBZ, PY = 1.66, .44
    P += [cuts(box('pb', (3.0, .03, 1.3), 'Cardboard', (0, PY, PBZ), bv=0), x=[-1.2+.4*i for i in range(7)], z=[PBZ-.45, PBZ-.15, PBZ+.15, PBZ+.45]), frame('pbf', [(x, z+PBZ) for x, z in rrect(3.04, 1.34, .02, 2)], [(-.025, -.01), (-.025, .02), (.0, .025), (.01, .0)], 'Wood_Walnut', PY-.015)]
    for i in range(29):
        for j in range(12): P.append(disc(.007, 'Ink', (-1.40+.10*i, PY-.0155, PBZ-.55+.10*j), (0, -1, 0), 6))
    def hang(objs, x, z, rot=0, outline=True):
        """Hang a tool (built in the XZ plane facing -Y) on the board with a cream outline behind it."""
        Q = []
        for o in flatten(objs): xform(o, rot=(0, rot, 0)); xform(o, (x, PY-.03, z)); Q.append(o)
        return Q
    for k, (x, L) in enumerate(((-1.30, .34), (-1.18, .28), (-1.07, .23))): P += hang(wrench(L), x, PBZ+.05, 90)+[cyl('hk', .004, .05, 'Steel', (x, PY-.03, PBZ+.05+L/2+.01), (90, 0, 0), 0, 1, 6)]
    hm = [prism('hmh', rrect(.035, .36, .015, 2), .025, 'Wood_Oak', bv=.006, seg=1), box('hmd', (.16, .045, .045), 'Iron', (0, 0, .18), bv=.008, seg=1), prism('hmc', [(.08, .16), (.13, .20), (.12, .165)], .04, 'Iron', bv=.004)]
    P += hang(hm, -.85, PBZ, 0)
    for x, m in ((-.65, 'Plastic_Red'), (-.58, 'Plastic_Blue'), (-.51, MU)):
        sd = [lathe('sdh', [(0, 0), (.016, 0), (.019, .02), (.016, .09), (.010, .10)], m, n=10), cyl('sds', .004, .14, 'Steel', (0, 0, -.07), bv=0, n=6), box('sdt', (.010, .002, .012), 'Steel', (0, 0, -.145), bv=0)]
        P += [xform(o, (x, PY-.035, PBZ+.05)) for o in sd]
    saw = [prism('sb', [(-.20, -.02), (.25, -.05), (.25, .05), (-.20, .055)], .003, 'Steel', bv=0), prism('sh', [(-.36, -.07), (-.19, -.07), (-.19, .08), (-.33, .09), (-.38, .02)], .025, 'Wood_Gloss', bv=.006, seg=1, holes=[[(-.33, -.03), (-.23, -.03), (-.23, .04), (-.31, .045)]])]
    P += hang(saw, .10, PBZ+.30, 0)
    pl = [tube('pa', [(-.10, 0, -.02), (0, 0, 0), (.06, 0, .005)], .007, 'Steel', 6), tube('pa', [(-.10, 0, .02), (0, 0, 0), (.06, 0, -.005)], .007, 'Steel', 6), tube('pg', [(-.22, 0, -.05), (-.10, 0, -.02)], .012, 'Plastic_Red', 8), tube('pg', [(-.22, 0, .05), (-.10, 0, .02)], .012, 'Plastic_Red', 8)]
    P += hang(pl, .50, PBZ-.05, 90)
    P += [torus('cw', .09, .008, 'Copper', (.80+.003*i, PY-.04, PBZ+.25), (90, 0, 0), 24, 5) for i in range(5)]+[cyl('cwh', .006, .05, 'Steel', (.80, PY-.03, PBZ+.33), (90, 0, 0), 0, 1, 6)]
    # tape measure, C-clamps, a pinned sketch of the claw and a little jar shelf
    P += [cyl('tm', .045, .035, MU, (1.05, PY-.04, PBZ+.30), (90, 0, 0), .01, 2, 24), box('tmt', (.02, .036, .03), 'Steel', (1.09, PY-.04, PBZ+.27), bv=.004, seg=1)]
    for k, x in enumerate((1.25, 1.36)):
        cl = [tube('cc', [(0, 0, .07), (-.06, 0, .07), (-.06, 0, -.07), (0, 0, -.07)], .010, 'Plastic_Blue', 8), cyl('cs', .005, .12, 'Steel', (0, 0, -.02), bv=0, n=6), box('ch', (.05, .012, .012), 'Plastic_Red', (0, 0, -.085), bv=.003, seg=1)]
        P += [xform(o, (x, PY-.04, PBZ+.25)) for o in cl]
    sk = grid('sk', lambda u, v: Vector(((u-.5)*.34, -.015*(1-v)**2, (v-1)*.26)), 2, 4, 'Paper_Old', .002); P += [xform(xform(sk, rot=(0, -4, 0)), (.20, PY-.02, PBZ+.48))]
    P += [torus('sks', .06, .003, 'Ink', (.20, PY-.025, PBZ+.34), (90, 0, 0), 24, 3), box('skl', (.16, .002, .004), 'Ink', (.20, PY-.025, PBZ+.42), bv=0)]+[rivet(.010, (.20+s_*.15, PY-.03, PBZ+.47), m='Plastic_Red', n=8, h=1.2) for s_ in (-1, 1)]
    P += [box('js', (.70, .14, .025), 'Wood_Walnut', (.80, PY-.08, PBZ-.32), bv=.006, seg=1)]+[side('jsb', [(PY, PBZ-.33), (PY-.12, PBZ-.33), (PY, PBZ-.45)], .02, 'Brass', x, bv=0) for x in (.52, 1.08)]
    for i, (m, h) in enumerate((('Glass', .12), ('Glass', .10), ('Glass', .14), ('Glass', .11))):
        x = .55+.17*i; P += [lathe('jr', [(0, 0), (.045, 0), (.05, .01), (.05, h), (.04, h+.01), (.04, h+.02)], m, (x, PY-.08, PBZ-.307), n=16), cyl('jl', .043, .02, ('Plastic_Red', MU, 'Plastic_Blue', CO)[i], (x, PY-.08, PBZ-.307+h+.025), bv=.004, n=16)]
        P += [screw(.008, (x+rr.uniform(-.02, .02), PY-.08+rr.uniform(-.02, .02), PBZ-.30+.01*k), (0, 0, 1), 'Brass', n=6)[0] for k in range(3)]
    # gear-shaped header plate
    hz = PBZ+.80; P += [prism('hp', rrect(1.60, .26, .06, 4), .05, CO, (0, PY-.03, hz), bv=.012, seg=2), frame('hpf', [(x, z+hz) for x, z in rrect(1.56, .22, .05, 4)], [(-.008, 0), (-.006, .012), (.006, .012), (.008, 0)], 'Gold', PY-.06)]
    P += [text("PENNY'S WORKSHOP", .085, .012, CR, (.05, PY-.062, hz), res=2)]
    gr = [polar(.075 if i % 2 == 0 else .095, i*360/24, 0, 0) for i in range(24)]
    P += [prism('hg', [(x-.70, z+hz) for x, z in gr], .03, 'Gold', (0, PY-.07, 0), bv=.006, seg=1, holes=[[polar(.03, a, -.70, hz) for a in range(0, 360, 30)]])]
    # bench vice on the front right
    vx, vy = 1.12, -.30
    V = [box('vb', (.18, .20, .06), 'Enamel_Teal', (0, .04, .03), bv=.015, seg=2), box('vf', (.20, .10, .14), 'Enamel_Teal', (0, .04, .12), bv=.02, seg=2), box('vm', (.20, .09, .12), 'Enamel_Teal', (0, -.14, .11), bv=.02, seg=2)]
    V += [box('vj', (.20, .012, .05), 'Steel', (0, -.012, .165), bv=.003, seg=1), box('vj', (.20, .012, .05), 'Steel', (0, -.088, .165), bv=.003, seg=1), box('vs', (.06, .20, .04), 'Steel', (0, -.06, .07), bv=.008, seg=1)]
    V += [cyl('vsc', .014, .26, 'Chrome', (0, -.20, .10), (90, 0, 0), .003, 1, 10), cyl('vh', .009, .26, 'Chrome', (0, -.31, .10), (0, 90, 0), 0, 1, 8)]+[sphere('vhb', .018, 'Gold', (s*.13, -.31, .10), u=10, v=6) for s in (-1, 1)]
    P += place(V, (vx, vy, TZ))
    # angle-poise lamp lighting the gadget
    la = [(-1.30, .28, TZ), (-1.30, .28, TZ+.06), (-1.22, .16, TZ+.62), (-.86, -.02, TZ+.74)]
    P += [lathe('lb', [(0, 0), (.09, 0), (.09, .02), (.03, .04), (.025, .06)], 'Gunmetal', (la[0][0], la[0][1], TZ), n=20), tube('la1', la[1:3], .012, CO, 8), tube('la2', la[2:], .012, CO, 8), sphere('lk', .022, 'Brass', la[2], u=10, v=6)]
    P += [tube('lsp', [Vector(la[1]).lerp(Vector(la[2]), t)+Vector((.02, 0, 0))+Vector((0, .012*math.cos(t*60), .012*math.sin(t*60))) for t in [i/80 for i in range(81)]], .003, 'Steel', 4)]
    sh = [lathe('ls', [(.02, 0), (.03, .02), (.10, -.10), (.11, -.13), (.10, -.13), (.025, -.005)], CO, n=24, angle=60), lathe('lsi', [(.10, -.125), (.03, -.01)], CR, n=24)]
    G.append(aim(sphere('lbb', .035, 'Glow_Warm', (0, 0, -.06), u=10, v=8), la[3], (.45, -.25, -.85)))
    P += [aim(o, la[3], (.45, -.25, -.85)) for o in sh]
    # the half-built gadget: a mini claw on a test stand, one finger still on the bench
    gx, gy = -.42, -.02
    P += [grid('bp', lambda u, v: (gx+(u-.5)*.62, gy+(v-.5)*.44, TZ+.002+.006*math.sin(u*3)), 4, 2, 'Plastic_Blue', thick=.002)]
    for i in range(5): P.append(box('bpl', (.48, .44*.004/.44, .002), 'Plastic_White', (gx, gy-.15+.07*i, TZ+.01), bv=0))
    P += [torus('bpc', .08, .002, 'Plastic_White', (gx+.15, gy+.08, TZ+.011), n=24, k=3)]
    gs = [cyl('gb', .10, .03, 'Gunmetal', (0, 0, .015), bv=.008, n=24), cyl('gp', .016, .52, 'Chrome', (0, 0, .28), bv=0, n=12), tube('ga', [(0, 0, .52), (0, -.02, .56), (.18, -.02, .56), (.22, -.02, .54)], .014, 'Chrome', 10, smooth_pts=2)]
    hd = [lathe('hd', [(0, 0), (.05, -.005), (.09, -.04), (.10, -.08), (.10, -.10)], CO, n=28), lathe('hdb', [(.10, -.10), (.105, -.105), (.105, -.12), (.09, -.125), (.04, -.14), (0, -.142)], 'Gold', n=28)]
    hd += [prism('hdg', [polar(.03 if i % 2 else .04, i*30, 0, 0) for i in range(12)], .006, 'Brass', (.0, -.075, -.07), (0, 0, 0), bv=0), tube('hdw', [(.04, -.06, -.06), (.07, -.09, -.03), (.03, -.11, .0)], .004, 'Plastic_Red', 5, smooth_pts=3)]
    hd += [lathe('vt', [(0, 0), (.012, 0), (.014, .03), (.010, .045), (0, .05)], 'Glow_Mint', (0, 0, -.005), n=10)]
    for i in range(2):
        a = rad(120*i+30); hd.append(tube('hf', [(.09*math.cos(a), .09*math.sin(a), -.11), (.13*math.cos(a), .13*math.sin(a), -.16), (.11*math.cos(a), .11*math.sin(a), -.26), (.04*math.cos(a), .04*math.sin(a), -.30)], .010, 'Chrome', 8, smooth_pts=3))
    place(hd, (.22, -.02, .52)); gs += hd
    P += place(place(gs, scale=(1.7, 1.7, 1.7)), (gx, gy, TZ))
    P += [tube('lf', [(gx-.05, gy-.20, TZ+.012), (gx+.02, gy-.22, TZ+.016), (gx+.10, gy-.18, TZ+.014)], .010, 'Chrome', 8, smooth_pts=3), prism('cvr', [polar(.08, a, 0, 0) for a in range(0, 360, 30)], .006, CO, (gx+.24, gy-.16, TZ+.006), (90, 0, 0), bv=0)]
    for i in range(6): P.append(prism('gr', [polar(.018 if k % 2 else .024, k*360/16, 0, 0) for k in range(16)], .006, 'Brass', (gx-.20+rr.uniform(-.08, .08), gy-.18+rr.uniform(-.05, .05), TZ+.004), (90, 0, rr.uniform(0, 40)), bv=0))
    for i in range(8): P.append(screw(.006, (gx+.30+rr.uniform(-.06, .06), gy-.25+rr.uniform(-.04, .04), TZ+.003), (0, 0, 1), 'Steel', n=6)[0])
    # mug, oil can, stool
    P += [lathe('mg', [(0, 0), (.045, 0), (.05, .01), (.05, .11), (.046, .115), (.042, .108), (.042, .012), (0, .012)], CR, (.30, .20, TZ), n=20), torus('mh', .028, .008, CR, (.35, .20, TZ+.06), (90, 0, 0), 14, 6), torus('mst', .0505, .006, CO, (.30, .20, TZ+.08), n=20, k=4)]
    P += [lathe('oc', [(0, 0), (.07, 0), (.075, .01), (.075, .06), (.04, .12), (.012, .14)], 'Brass', (.55, .25, TZ), n=20), tube('ocs', [(.55, .25, TZ+.13), (.55, .15, TZ+.28), (.55, .10, TZ+.34)], .006, 'Brass', 6, radii=[.008, .006, .003])]
    P += [cyl('st', .17, .045, 'Wood_Oak', (.15, -.78, .60), bv=.012, n=24)]+[tube('stl', [(.15+.12*math.cos(a), -.78+.12*math.sin(a), .58), (.15+.19*math.cos(a), -.78+.19*math.sin(a), 0)], .016, 'Gunmetal', 6) for a in (.4, 2.5, 4.6)]+[torus('str', .15, .008, 'Gunmetal', (.15, -.78, .25), n=20, k=4)]
    fin('Workshop', {'Workshop': P, 'WGlow': G}, ao=.35, views=[((1.4, -4.0, 2.0), (0, 0, 1.25), 40), ((-.3, -1.5, 1.55), (-.55, 0, 1.05), 40)], floor=0)

if want('CrewTools'):
    reset(); T = {}
    # pickaxe: origin at the lower grip, handle up +Z
    pk = [lathe('ph', [(.016, -.14), (.020, -.13), (.020, .10), (.017, .40), (.016, .70), (.019, .80), (0, .80)], 'Wood_Oak', n=12), hose('pg', [(0, 0, -.13), (0, 0, .07)], .023, 'LeatherTan', 8, .1, 10)]
    pk += [tube('pkh', [(-.30, 0, .70), (-.15, 0, .79), (0, 0, .82), (.15, 0, .79), (.32, 0, .70)], .02, 'Steel', 10, smooth_pts=4, radii=[.004, .016, .030, .018, .005]), box('pke', (.07, .05, .07), CO, (0, 0, .815), bv=.012, seg=1), box('pkw', (.02, .055, .03), 'Brass', (0, 0, .86), bv=.004, seg=1)]
    T['Pickaxe'] = place(pk, (-.60, 0, .20))
    # clipboard: origin at the middle of its left edge, facing -Y
    cb = [prism('cb', rrect(.23, .32, .012, 2), .008, 'Cardboard', (.115, 0, 0), bv=.002, seg=1), prism('cp', rrect(.21, .27, .004, 1), .003, 'Paper', (.115, -.006, -.015), bv=0)]
    cb += [box('ln', (.14, .002, .004), 'Ink', (.115, -.008, .08-.03*i), bv=0) for i in range(6)]+[box('ck', (.012, .003, .012), 'Leaf', (.035, -.008, .08-.03*i), bv=0) for i in range(4)]
    cb += [prism('cl', [(-.05, 0), (.05, 0), (.04, .035), (-.04, .035)], .012, 'Chrome', (.115, -.008, .135), bv=.003, seg=1), cyl('clr', .008, .07, 'Chrome', (.115, -.012, .165), (0, 90, 0), .002, 1, 8)]
    cb += [lathe('pn', [(0, 0), (.005, .01), (.005, .15), (.003, .155)], MU, (.23, -.01, -.02), (0, 0, 0), 6)]
    T['Clipboard'] = place(cb, (-.15, 0, .30))
    # ledger: thick green book lying flat, origin at its centre
    lg = [box('lc', (.20, .27, .012), 'Velvet_Green', (0, 0, .044), bv=.004, seg=1), box('lc', (.20, .27, .012), 'Velvet_Green', (0, 0, .006), bv=.004, seg=1), box('lp', (.19, .26, .028), 'Paper', (.004, 0, .025), bv=.002, seg=1)]
    lg += [box('lsp', (.02, .275, .056), 'Leather', (-.098, 0, .025), bv=.008, seg=1)]+[box('lb', (.024, .008, .058), 'Gold', (-.099, y, .025), bv=.002, seg=1) for y in (-.09, -.05, .05, .09)]
    lg += [box('lco', (.035, .035, .060), 'Gold', (.088, .123*sy, .025), bv=.004, seg=1) for sy in (1, -1)]
    lg += [xform(text('LEDGER', .026, .003, 'Gold', res=1), rot=(-90, 0, 0)), box('lr', (.012, .06, .002), 'Plastic_Red', (.05, -.16, .030), (12, 0, 0), bv=0)]
    xform(lg[-2], (0, .02, .051))
    T['Ledger'] = place(lg, (.25, 0, 0))
    # stopwatch: origin at its centre, face -Y
    sw = [lathe('sc', [(0, -.012), (.032, -.012), (.038, -.006), (.039, .004), (.034, .012), (.030, .011)], 'Gold', (0, 0, 0), (90, 0, 0), 32), disc(.031, 'Enamel_Cream', (0, -.0115, 0), (0, -1, 0), 24)]
    sw += [lathe('cry', [(.031, .010), (.02, .014), (0, .016)], 'Glass', (0, 0, 0), (90, 0, 0), 20)]
    for i in range(12): sw.append(xform(box('tk', (.002, .001, .006 if i % 3 else .009), 'Ink', (0, -.012, .025), bv=0), rot=(0, 30*i, 0)))
    sw += [prism('hd', [(-.0015, -.004), (.0015, -.004), (.0008, .024), (-.0008, .024)], .001, 'Plastic_Red', (0, -.013, 0), (0, -50, 0), bv=0), cyl('hc', .003, .003, 'Gold', (0, -.014, 0), (90, 0, 0), 0, 1, 8)]
    sw += [cyl('cr', .007, .012, 'Gold', (0, 0, .045), bv=.002, n=12), knurl('crk', .009, .008, 'Gold', 10, .1, (0, 0, .055)), torus('ring', .014, .003, 'Gold', (0, 0, .072), (90, 0, 0), 14, 5), cyl('pb', .004, .010, 'Gold', (.027, 0, .033), (0, -40, 0), .001, 1, 8)]
    T['Stopwatch'] = place(sw, (.60, 0, .20))
    pv = {'Pickaxe': (-.60, 0, .20), 'Clipboard': (-.15, 0, .30), 'Ledger': (.25, 0, 0), 'Stopwatch': (.60, 0, .20)}
    fin('CrewTools', T, pv, ao=.08, ground=None, views=[((.3, -2.6, 1.1), (0, 0, .42), 38), ((.6, -.25, .28), (.6, 0, .21), 40)])
