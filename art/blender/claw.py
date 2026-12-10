"""The Lucky Lagoon's giant claw: an overhead gantry dressed like a casino claw machine.
Everything ships in Props/Claw.fbx as separate objects laid out assembled, each pivoted where it moves:
  GantrySection  1 m tileable bridge beam along X, origin = bottom centre of the beam (tile at x = i + .5)
  GantryEnd      end truck, origin where it meets the beam end; built for the -X end (turn 180 deg about up for +X)
  GantryRail     1 m tileable runway rail along Y that the end trucks roll on, origin = rail top centre
  Trolley        carriage under the beam, same origin as the beam; cable leaves it at (0, 0, -.86)
  Cable          1 m of hanging cable, origin at its top, hanging to z = -1 (scale Unity Y for length)
  Head           claw hub, origin at the shackle pin on top
  Finger0..3     each pivoted on its hinge pin round the hub; positive rotation about its hinge axis opens it
  Lamp           down-pointing spotlight, origin at its yoke pivot
Run: blender -b --factory-startup -P art/blender/claw.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import pal_machines  # noqa: F401

CO, CD, CR = 'Enamel_Coral', 'Enamel_CoralDark', 'Enamel_Cream'
BW, BH = .62, .82            # beam width (Y), height (Z)
CABLE_Z = -.86               # cable exit under the trolley
HEAD_Z = CABLE_Z-1.0         # head shackle when one cable unit hangs
HZ, HR = -.66, .44           # finger hinges: height below the shackle, radius

def section(x0=-.5, x1=.5):
    """One metre of beam: coral web panels with chrome warren struts, gold-trimmed chords, marquee bulbs, trolley flanges underneath."""
    P, G = [], []; L = x1-x0
    for s in (-1, 1):
        y = s*BW/2
        P += [box('web', (L, .03, BH-.16), CO, (0, y-s*.01, BH/2), bv=0)]
        for z, r in ((.06, .055), (BH-.06, .055)): P.append(cyl('ch', r, L, 'Chrome', (0, y, z), (0, 90, 0), 0, 1, 14))
        for z in (.125, BH-.125): P.append(box('gt', (L, .018, .022), 'Gold', (0, y+s*.012, z), bv=.006, seg=1))
        # warren truss: down at the joins, up in the middle
        for a, b in (((x0, .13), (0, BH-.13)), ((0, BH-.13), (x1, .13))):
            P.append(tube('st', [(a[0], y+s*.030, a[1]), (b[0], y+s*.030, b[1])], .026, 'Chrome', 10))
        P += [cyl('gs', .05, .03, 'Gold', (0, y+s*.035, BH-.13), (90, 0, 0), .008, 1, 18), cyl('gs', .05, .03, 'Gold', (x0, y+s*.035, .13), (90, 0, 0), .008, 1, 18), cyl('gs', .05, .03, 'Gold', (x1, y+s*.035, .13), (90, 0, 0), .008, 1, 18)]
        # gold sunburst rising from the middle of the bottom chord, cream studs in the upper triangles
        for k in range(7):
            a0 = 12+156*k/7; o = wedge(.07, .30 if k % 2 == 0 else .24, a0+2, a0+156/7-2, .012, 'Gold' if k % 2 == 0 else CR, (0, 0, 0), 1)
            xform(o, rot=(0, 0, 90*s+90)); xform(o, ((x0+x1)/2, y+s*.006, .14)); P.append(o)
        P.append(xform(xform(wedge(0, .065, 0, 180, .016, 'Gold', (0, 0, 0), 6), rot=(0, 0, 90*s+90)), ((x0+x1)/2, y+s*.010, .14)))
        for cx in (x0+L*.15, x1-L*.15): P.append(aim(lathe('sd', [(0, -.01), (.030, -.01), (.032, .004), (.022, .016), (0, .020)], CR, n=14), (cx, y+s*.004, BH-.24), (0, s, 0)))
        for i in range(2):
            bx = x0+L*(.25+.5*i)
            for z in (.03, BH-.03):
                q = bulb(.030, (bx, y+s*.06, z), (0, s, 0), n=10); P.append(q[0]); G.append(q[1])
    # top cap, bottom flanges the trolley runs on
    P += [box('top', (L, BW-.04, .03), CR, (0, 0, BH-.02), bv=0), box('bot', (L, BW-.04, .03), 'Gunmetal', (0, 0, .02), bv=0)]
    for s in (-1, 1):
        P += [box('fw', (L, .022, .10), 'Gunmetal', (0, s*.20, -.05), bv=0), box('ff', (L, .14, .022), 'Chrome', (0, s*.20, -.11), bv=0)]
    return P, G

if want('Claw'):
    reset(); GS, GG = section(); EN, TR, HD, LP, CB, RL = [], [], [], [], [], []; F = {}
    # ---------------- end truck (beam end at x = 0, truck out towards -X)
    ex = -.5
    EN += [box('tk', (.50, 2.4, .46), CO, (ex-.25, 0, .55), bv=.06, seg=3), box('tkb', (.54, 2.44, .06), 'Gold', (ex-.25, 0, .31), bv=.02, seg=2), box('tkt', (.54, 2.44, .06), 'Gold', (ex-.25, 0, .79), bv=.02, seg=2)]
    EN += [box('tkp', (.04, BW+.10, BH+.10), 'Gunmetal', (ex-.02, 0, BH/2), bv=.015, seg=1)]+[hexbolt(.020, (ex-.045, y, z), (-1, 0, 0), 'Steel', 'Brass') for y in (-.28, .28) for z in (.08, .42, .74)]
    for s in (-1, 1):
        wy = s*.92
        EN += [cyl('wh', .20, .10, 'Chrome', (ex-.25, wy, .30), (0, 90, 0), .02, 2, 32), cyl('whf', .23, .025, 'Gunmetal', (ex-.25+.06, wy, .30), (0, 90, 0), .006, 1, 32), cyl('whh', .07, .16, 'Brass', (ex-.25, wy, .30), (0, 90, 0), .015, 1, 20)]
        EN += [box('wg', (.56, .56, .10), CO, (ex-.25, wy, .58), bv=.04, seg=2)]
    # marquee bulbs and a cream stripe along the hall-facing flank
    for y in [-1.10+.10*i for i in range(23)]:
        if abs(y) > .40: q = bulb(.026, (ex+.005, y, .70), (1, 0, 0), m='Glow_Warm' if round(y*10) % 2 else 'Glow_Red', n=8); EN += [q[0], q[1]]
    EN += [box('tks', (.012, 2.36, .03), CR, (ex+.002, 0, .46), bv=.004, seg=1)]+[box('tkd', (.02, .60, .16), CD, (ex+.004, s*.80, .55), bv=.02, seg=2) for s in (-1, 1)]
    # motor, gearbox and a round marquee sign facing the hall
    EN += [cyl('mt', .14, .34, 'Chrome', (ex-.25, -.35, .98), (90, 0, 0), .02, 2, 28), torus('mtr', .145, .012, 'Gold', (ex-.25, -.20, .98), (90, 0, 0), 28, 6), torus('mtr', .145, .012, 'Gold', (ex-.25, -.50, .98), (90, 0, 0), 28, 6)]
    EN += [box('gb', (.30, .26, .26), 'Gunmetal', (ex-.25, .05, .93), bv=.05, seg=2)]
    sc = Vector((ex-.28, 0, 1.55)); EN += [aim(o, sc, (1, 0, 0)) for o in [cyl('sgb', .62, .10, CD, (0, 0, 0), (0, 0, 0), .03, 2, 48), torus('sgr', .62, .035, 'Gold', (0, 0, .05), n=48, k=8), cyl('sgf', .54, .02, CR, (0, 0, .06), (0, 0, 0), .006, 1, 48)]]
    EN += [box('sgp', (.12, .20, .45), 'Gunmetal', (ex-.28, 0, 1.0), bv=.03, seg=1)]
    for i in range(24):
        a = TAU*i/24; q = bulb(.028, (sc.x+.07, .585*math.cos(a), sc.z+.585*math.sin(a)), (1, 0, 0), m='Glow_Red' if i % 2 else 'Glow_Warm', n=8); EN.append(q[0]); EN.append(q[1])
    t = text('LUCKY', .16, .03, CO, res=2); xform(t, rot=(0, 0, 90)); EN.append(xform(t, (sc.x+.09, 0, sc.z+.14)))
    t = text('CLAW', .22, .03, 'Gold', res=2); xform(t, rot=(0, 0, 90)); EN.append(xform(t, (sc.x+.09, 0, sc.z-.15)))
    EN += [prism('sgs', star(.07), .02, 'Gold', (0, 0, 0), (0, 0, 90), bv=.005, seg=1)]; xform(EN[-1], (sc.x+.09, 0, sc.z+.38))
    # ---------------- runway rail (along Y)
    RL += [box('rw', (.04, 1.0, .20), 'Gunmetal', (0, 0, -.12), bv=0), box('rt', (.16, 1.0, .03), 'Chrome', (0, 0, -.015), bv=0), box('rb', (.20, 1.0, .03), 'Gunmetal', (0, 0, -.235), bv=0)]
    RL += [box('rbk', (.30, .10, .30), CO, (0, 0, -.40), bv=.03, seg=2), hexbolt(.018, (0, -.051, -.40), (0, -1, 0), 'Steel', 'Brass')]
    place(RL, (ex-.25, 3.0, .10))
    # ---------------- trolley: four flanged wheels on the beam flanges, coral carriage with a winch drum
    for s in (-1, 1):
        for x in (-.32, .32): TR += [cyl('tw', .07, .06, 'Chrome', (x, s*.20, -.065), (90, 0, 0), .01, 1, 20), cyl('twf', .085, .012, 'Gunmetal', (x, s*.235, -.065), (90, 0, 0), .003, 1, 20), box('twb', (.10, .04, .20), 'Gunmetal', (x, s*.27, -.16), bv=.012, seg=1)]
    car = lathe('car', [(0, -.20), (.30, -.20), (.36, -.24), (.40, -.32), (.42, -.44), (.40, -.60), (.33, -.72), (.16, -.80), (0, -.82)], CO, n=48, scale=(1.25, 1, 1)); TR.append(car)
    TR += [lathe('carb', [(.40, -.20), (.44, -.21), (.44, -.25), (.40, -.26)], 'Gold', n=48, scale=(1.25, 1, 1)), torus('carr', .425, .016, 'Gold', (0, 0, -.46), n=48, k=6, scale=(1.25, 1, 1)), box('cartop', (.84, .50, .05), 'Gunmetal', (0, 0, -.19), bv=.015, seg=1)]
    TR += [lathe('cnose', [(.10, -.76), (.13, -.80), (.11, -.86), (.05, -.875), (0, -.875)], 'Chrome', n=24)]
    for i in range(20):
        a = TAU*i/20; p = Vector((.428*1.25*math.cos(a), .428*math.sin(a), -.40)); d = Vector((math.cos(a)/1.25, math.sin(a), -.05)).normalized()
        q = bulb(.024, p, d, m='Glow_Warm' if i % 2 else 'Glow_Red', n=8); TR += [q[0], q[1]]
    # winch drum visible through side windows
    for s in (-1, 1):
        w = [(x*.22, z-.42) for x, z in rrect(1, .32, .12, 4)]
        TR += [frame('wf', w, [(-.008, -.010), (-.006, .010), (.010, .012), (.014, -.006)], 'Gold', 0)]; xform(TR[-1], rot=(0, 0, 90*s)); xform(TR[-1], (0, s*.418, 0))
        TR += [xform(xform(prism('wg', w, .01, 'Iron', bv=0), rot=(0, 0, 90*s)), (0, s*.40, 0))]
    TR += [cyl('dr', .10, .30, 'Chrome', (0, 0, -.42), (0, 90, 0), .01, 1, 24)]+[torus('drw', .102, .008, 'Steel', (-.12+.024*i, 0, -.42), (0, 90, 0), 18, 4) for i in range(11)]
    for s in (-1, 1): TR += [prism('chev', [(-.10, 0), (0, -.08), (.10, 0), (.10, .04), (0, -.04), (-.10, .04)], .02, 'Gold', (s*.52, 0, -.55), (0, 0, 90), bv=.004, seg=1)]
    # ---------------- lamp: theatre spot on a yoke under the carriage, pointing straight down
    LPV = Vector((.30, -.30, -.74))
    LP += [box('ly', (.03, .30, .03), 'Gunmetal', (0, 0, .02), bv=.008, seg=1)]+[box('lya', (.03, .03, .16), 'Gunmetal', (0, s*.135, -.05), bv=.008, seg=1) for s in (-1, 1)]
    lb = [lathe('lb', [(0, .10), (.08, .10), (.10, .06), (.10, -.14), (.115, -.16), (.115, -.19), (.09, -.19)], 'Chrome', n=28), lathe('ll', [(.09, -.185), (.08, -.20), (0, -.205)], 'Glow_White', n=24, angle=60)]
    lb += [torus('lf', .105, .010, 'Gold', (0, 0, z), n=28, k=5) for z in (-.02, .01, .04)]+[cyl('lk', .02, .30, 'Brass', (0, 0, -.05), (90, 0, 0), .004, 1, 12)]
    for q in lb: xform(q, (0, 0, -.02))
    LP += lb
    place(LP, tuple(LPV))
    TR += [box('lmt', (.08, .08, .06), 'Gunmetal', (LPV.x, LPV.y, LPV.z+.04), bv=.01, seg=1)]
    # ---------------- cable: three twisted strands, top at the origin
    for k in range(3):
        CB.append(tube('cs', [(.010*math.cos(TAU*(k/3+j/40*3)), .010*math.sin(TAU*(k/3+j/40*3)), -j/40) for j in range(41)], .011, 'Steel', 6))
    for o in CB: xform(o, (0, 0, CABLE_Z))
    # ---------------- head: shackle, deco dome with bulbs, hinge ring
    H = [lathe('dome', [(0, -.04), (.10, -.05), (.24, -.12), (.36, -.24), (.45, -.40), (.48, -.52), (.48, -.56)], CO, n=48, angle=50)]
    H += [lathe('band', [(.48, -.56), (.50, -.565), (.50, -.62), (.48, -.625)], 'Gold', n=48), lathe('bell', [(.48, -.625), (.46, -.66), (.38, -.70), (.20, -.74), (0, -.75)], 'Chrome', n=48)]
    for i in range(8):     # gold ribs down the dome
        a = TAU*i/8+TAU/16; H.append(tube('rib', [((r+.003)*math.cos(a), (r+.003)*math.sin(a), z) for r, z in ((.12, -.055), (.26, -.13), (.37, -.25), (.455, -.40), (.482, -.53))], .014, 'Gold', 6, smooth_pts=3))
    for i in range(16):
        a = TAU*i/16; q = bulb(.026, (.47*math.cos(a), .47*math.sin(a), -.47), (math.cos(a), math.sin(a), .3), m='Glow_Warm' if i % 2 else 'Glow_Red', n=8); H += [q[0], q[1]]
    H += [lathe('cap', [(0, .0), (.10, -.0), (.12, -.04), (.10, -.07)], 'Gold', n=28), torus('eye', .07, .022, 'Chrome', (0, 0, .07), (90, 0, 0), 24, 8), cyl('pin', .02, .18, 'Brass', (0, 0, .07), (90, 0, 0), .004, 1, 12)]
    for s in (-1, 1): H += [box('shk', (.03, .02, .12), 'Chrome', (0, s*.07, .03), bv=.006, seg=1)]
    for i in range(4):     # $ medallions between the fingers
        a = 45+90*i; c = Vector((.46*math.cos(rad(a)), .46*math.sin(rad(a)), -.39)); d = Vector((math.cos(rad(a)), math.sin(rad(a)), .55)).normalized()
        H += [aim(cyl('md', .09, .02, CR, (0, 0, 0), (0, 0, 0), .006, 1, 28), c, d), aim(torus('mdr', .09, .012, 'Gold', n=28, k=6), c, d), aim(xform(text('$', .10, .012, CD, res=1), rot=(-90, 0, 0)), c+d*.012, d)]
    # hinge lugs on the bell
    for i in range(4):
        a = rad(90*i); r_ = Vector((math.cos(a), math.sin(a), 0)); tng = Vector((-math.sin(a), math.cos(a), 0))
        for s in (-1, 1): H.append(aim(box('lug', (.03, .14, .12), 'Gunmetal', (0, 0, 0), bv=.012, seg=1), r_*(HR-.02)+tng*s*.075+Vector((0, 0, HZ)), tng, 0))
        H.append(aim(cyl('hp', .028, .20, 'Brass', (0, 0, 0), bv=.006, seg=1, n=12), r_*HR+Vector((0, 0, HZ)), tng))
    place(H, (0, 0, HEAD_Z))
    HD += H
    # ---------------- fingers, built for +X then turned
    def finger(i):
        a = 90*i; P = []
        spine = [(HR, 0, HZ), (HR+.17, 0, HZ-.10), (HR+.27, 0, HZ-.36), (HR+.20, 0, HZ-.66), (.26, 0, HZ-.92), (.10, 0, HZ-1.02)]
        sp = curve(spine, 5); n_ = len(sp)-1; P.append(tube('fs', sp, .05, 'Chrome', 16, radii=[.078-.036*(i/n_)**1.3 for i in range(n_+1)]))
        P += [cyl('fk', .068, .13, CO, (HR, 0, HZ), (90, 0, 0), .016, 2, 24), cyl('fkc', .05, .15, 'Gold', (HR, 0, HZ), (90, 0, 0), .01, 1, 20)]
        def fr(t):
            k = t*n_; i0 = min(n_-1, int(k)); p = sp[i0].lerp(sp[i0+1], k-i0); d = (sp[i0+1]-sp[i0]).normalized(); return p, d, Vector((d.z, 0, -d.x))      # point, tangent, outward normal
        # coral knuckle guards riding on the back of the finger, gold edge strips
        for t0, t1, w in ((.05, .30, .15), (.34, .58, .135), (.62, .82, .115)):
            path = [fr(t0+(t1-t0)*j/6)[0]+fr(t0+(t1-t0)*j/6)[2]*(.05) for j in range(7)]
            P.append(sweep('kg', path, [(-w/2, -.03), (w/2, -.03), (w/2+.008, .0), (w/2-.012, .035), (-w/2+.012, .035), (-w/2-.008, 0)], CO, side=(0, 1, 0), ang=50))
            P.append(sweep('kgt', [q+fr(t0)[2]*0 for q in path], [(-.012, .030), (.012, .030), (.012, .046), (-.012, .046)], 'Gold', side=(0, 1, 0)))
        # spoon-shaped gold talon with a rubber grip facing in
        p, d, nrm = fr(1.0)
        tl = lathe('tl', [(0, -.03), (.06, -.03), (.075, .03), (.065, .10), (.03, .15), (0, .16)], 'Gold', n=20, scale=(1.35, .55, 1)); P.append(aim(tl, p-d*.02, d))
        P.append(aim(box('pad', (.11, .05, .14), 'Rubber', bv=.02, seg=2), fr(.88)[0]-fr(.88)[2]*.045, fr(.88)[1]))
        P += [aim(rivet(.012, (0, 0, 0), (0, 0, 1), 'Brass', 8), q+fr(t)[2]*.088, fr(t)[2]) for t in (.17, .46, .72) for q in [fr(t)[0]]]
        for o in P: xform(o, rot=(0, 0, a)); xform(o, (0, 0, HEAD_Z))
        return P
    for i in range(4): F[f'Finger{i}'] = finger(i)
    pv = {'GantrySection': (0, 0, 0), 'GantryEnd': (ex, 0, 0), 'GantryRail': (ex-.25, 3.0, .10), 'Trolley': (0, 0, 0), 'Cable': (0, 0, CABLE_Z), 'Head': (0, 0, HEAD_Z), 'Lamp': tuple(LPV)}
    for i in range(4): a = rad(90*i); pv[f'Finger{i}'] = (HR*math.cos(a), HR*math.sin(a), HEAD_Z+HZ)
    groups = {'GantrySection': GS+GG, 'GantryEnd': EN, 'GantryRail': RL, 'Trolley': TR, 'Cable': CB, 'Head': HD, **F, 'Lamp': LP}
    objs = pack(groups, pv)
    O = {o.name: o for o in objs}
    for o in objs: bake_ao([o], .35, 32, others=[O['GantrySection']] if o.name in ('Trolley', 'Lamp') else [O['Trolley']] if o.name == 'GantrySection' and False else [])
    ship('Claw', objs, 'Props')
    # ---------- preview: tile the beam, drop the claw, open one set of fingers
    for i in range(-4, 5):
        if i: dup(O['GantrySection'], name='gs').location = (i, 0, 0)
    e = O['GantryEnd']; e.location = (-4.0, 0, 0); e2 = e.copy(); bpy.context.scene.collection.objects.link(e2); e2.location = (4.0, 0, 0); e2.rotation_euler = (0, 0, math.pi)
    O['GantryRail'].location = (-4.25, 0, .10); [setattr(dup(O['GantryRail'], name='r'), 'location', (-4.25, y, .10)) for y in (-1, 1, 2)]
    O['Cable'].scale = (1, 1, 1.4); O['Head'].location.z -= .4
    for i in range(4):
        f = O[f'Finger{i}']; f.location.z -= .4; a = rad(90*i); f.rotation_mode = 'AXIS_ANGLE'; f.rotation_axis_angle = (rad(-24), -math.sin(a), math.cos(a), 0)
    bpy.context.view_layer.update()
    sheet('Claw', [((5.5, -7.0, 1.0), (0, 0, -.8), 40), ((2.0, -4.2, -1.2), (0, 0, -2.5), 40), ((-1.4, -2.2, .9), (-.4, 0, .1), 38), ((-1.0, -3.4, .2), (-3.6, 0, .9), 38)], (900, 700))
