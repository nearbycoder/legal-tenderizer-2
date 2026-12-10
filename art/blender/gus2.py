"""Gus's later forms: GUS PLUS, DELUXE GUS, GUS SUPREME and GUSZILLA -> Props/Gus2..Gus5.fbx and the gus2..gus5_* portraits.
Each form is the original Gus (gus.py, untouched) re-dressed, then grown about his mouth centre so the mouth stays put:
the feet, skid and bumper grow from the floor instead. Same sub-object names, origin and facing as Props/Shredder.
blender -b -P gus2.py exports everything. WHO=2,5 picks forms; VIEW=body|mood renders previews to LT_PREVIEW."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pal_cast  # noqa: F401  adds Enamel_White, Plastic_Orange to the palette
import gus as Gm
from gus import *
from mathutils.bvhtree import BVHTree

FORMS = {2: (1.08, 'GUS PLUS'), 3: (1.16, 'DELUXE GUS'), 4: (1.25, 'GUS SUPREME'), 5: (1.40, 'GUSZILLA')}
C = Vector((0, -.2, 1.46)); CF = Vector((0, -.2, 0))      # grow about the mouth (body) or the floor under it (feet); y=-.2 keeps his back off the lobby wall
CEIL = 6.2                                                 # lobby ceiling is 6.5
BASE = {'skid', 'bump', 'hz', 'shoe', 'sole', 'lace', 'skate', 'truck', 'wheel', 'hub', 'stop', 'tire', 'rim', 'cap', 'nut', 'axle', 'shock', 'spring', 'mount'}
def sim(s, c): return Matrix.Translation(c) @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(c))
def nm(o): return o.name.split('.')[0]
def ctr(o): v = o.data.vertices; return sum((p.co for p in v), Vector())/max(1, len(v))
def kill(L, test):
    keep = []
    for o in L:
        if test(o): bpy.data.objects.remove(o, do_unlink=True)
        else: keep.append(o)
    L[:] = keep
def swap(objs, **M):
    for o in objs:
        for i, m in enumerate(o.data.materials):
            if m and m.name in M: o.data.materials[i] = mat(M[m.name])
def chaikin(P, k=3):
    for _ in range(k): P = [q for a, b in zip(P, P[1:]+P[:1]) for q in ((.75*a[0]+.25*b[0], .75*a[1]+.25*b[1]), (.25*a[0]+.75*b[0], .25*a[1]+.75*b[1]))]
    return P
def spike(p, d, L, r, m='Chrome'): d = Vector(d).normalized(); return put(lathe('spike', [(r, -.03), (r, 0), (r*.82, L*.18), (r*.30, L*.80), (0, L)], m, n=12), frame(Vector(p), d))
def star(R, r): return [((R if i % 2 == 0 else r)*math.sin(i*math.pi/5), (R if i % 2 == 0 else r)*math.cos(i*math.pi/5)) for i in range(10)]
def flip_out(o, ref):
    """Face the sheet away from ref (a point inside the body)."""
    p = o.data.polygons[len(o.data.polygons)//2]
    if p.normal.dot(p.center-Vector(ref)) < 0: o.data.flip_normals()
    return o

# ---------- shared upgrades ----------
def nameplate(S, label):
    kill(S, lambda o: nm(o) == 't' and ctr(o).z > 2.3)
    z = 2.428; y = float(face(.9, z))-.012; t = put(text(label, .158, .034, 'Enamel_Mustard', .0), Matrix.Translation((0, y-.042, z+.002))); S.append(t); hw = max(v.co.x for v in t.data.vertices)
    S += [put(prism('star', star(.072, .031), .022, 'Gold', bv=.005, seg=1), Matrix.Translation((sx*(hw+.13), y-.034, z))) for sx in (-1, 1)]
def stack(S, top, crowned):
    """Shorter stovepipe so he clears the ceiling; a crown means the bottom flange goes."""
    kill(S, lambda o: nm(o) == 'pipe' or (nm(o) in ('fl', 'b') and (ctr(o).z > top-.2 or crowned)))
    S += [lathe('pipe', [(.25, 4.50), (.25, top-.05)], 'Enamel_Coral', (0, .25, 0), n=32), lathe('fl', [(.25, top-.13), (.31, top-.125), (.325, top-.11), (.325, top-.03), (.30, top), (.215, top), (.20, top-.03)], 'Chrome', (0, .25, 0), n=32), lathe('soot', [(.205, top-.03), (0, top-.05)], 'Iron', (0, .25, 0), n=20)]
def skates(S, dx, lift=.12):
    """GUS PLUS gets rollers: roller skates under his good shoes."""
    kill(S, lambda o: nm(o) in ('shoe', 'sole', 'lace'))
    for sd in (-1, 1):
        P = Gm.shoe(sd); [o.data.transform(Matrix.Translation((sd*dx, 0, lift))) for o in P]
        M = Matrix.Translation((sd*(1.18+dx), -.86, 0)) @ Matrix.Rotation(math.radians(sd*9), 4, 'Z'); K = [box('skate', (.42, .64, .04), 'Chrome', (0, -.03, lift-.022), bv=.012, seg=2), cyl('stop', .055, .07, 'Rubber', (0, -.35, .052), bv=.012)]
        for y in (-.21, .17):
            K += [box('truck', (.26, .07, .06), 'Steel', (0, y, lift-.07), bv=.01, seg=1)]
            for x in (-.15, .15): K += [cyl('wheel', .063, .075, 'Plastic_Orange', (x, y, .063), (0, 90, 0), bv=.016, n=20), cyl('hub', .03, .082, 'Chrome', (x, y, .063), (0, 90, 0), bv=.006, n=12)]
        S += P+[put(o, M) for o in K]

def stripes(S):
    """Racing stripes: a double band round his flanks and two up the hat."""
    sh = next(o for o in S if nm(o) == 'shell'); bvh = BVHTree.FromObject(sh, bpy.context.evaluated_depsgraph_get()); P = []
    for z1, z2 in ((1.98, 2.13), (2.175, 2.225)):
        for sd in (-1, 1):
            rows = []
            for z, off in ((z1, .003), (z1+.012, .011), (z2-.012, .011), (z2, .003)):
                r = []
                for ph in np.radians(np.linspace(63, 180, 70)):
                    d = Vector((sd*math.sin(ph), -math.cos(ph), 0)); hit = bvh.ray_cast(Vector((0, .05, z))+d*6, -d)
                    r.append(tuple(hit[0]+hit[1]*off))
                rows.append(r)
            P.append(flip_out(add_mesh('stripe', rows, 'Enamel_White', closed=False, angle=60), (0, .05, 1.9)))
    prof = [(.425, 3.71), (.405, 3.85), (.39, 4.0), (.40, 4.2), (.425, 4.46), (.43, 4.49), (.41, 4.515), (.30, 4.52)]
    for a0, a1 in ((5, 15), (-15, -5)):
        rows = [[((r+off)*math.sin(math.radians(a)), .25-(r+off)*math.cos(math.radians(a)), z+(off if z > 4.5 else 0)) for r, z in prof] for a, off in ((a0, .003), (a0+1.2, .010), (a1-1.2, .010), (a1, .003))]
        P.append(flip_out(add_mesh('stripe', rows, 'Enamel_White', closed=False, angle=60), (0, .25, 4.0)))
    return P

def coronet():
    """DELUXE: a tiny gold crown round the base of his stack."""
    n = 120; A = np.linspace(0, 2*np.pi, n, endpoint=False); peak = lambda t: 1-abs(2*((t*6/(2*np.pi)+.5) % 1)-1)
    pt = lambda a, r, z: (r*math.sin(a), .25-r*math.cos(a), z); top = lambda a: 4.64+.21*peak(a)**1.7
    rows = [[pt(a, r(a), z(a)) for a in A] for r, z in ((lambda a: .30, lambda a: 4.50), (lambda a: .35, lambda a: 4.50), (lambda a: .36, lambda a: 4.56), (lambda a: .355, lambda a: 4.64), (lambda a: .36+.04*peak(a), top), (lambda a: .33+.04*peak(a), top), (lambda a: .30, lambda a: 4.60), (lambda a: .30, lambda a: 4.505))]
    P = [add_mesh('coronet', rows, 'Gold', angle=50), torus('cr', .358, .016, 'Gold', (0, .25, 4.645), n=60, k=6)]
    for i in range(6):
        a = i*np.pi/3; P.append(sphere('pearl', .032, 'Tooth', pt(a, .40, 4.875), u=12, v=8))
        b = a+np.pi/6; P.append(put(sphere('gem', 1, 'Gem_Red' if i % 2 else 'Gem_Blue', (0, 0, 0), (.038, .022, .038), u=14, v=10), Matrix.Translation(pt(b, .364, 4.58)) @ Matrix.Rotation(-b, 4, 'Z')))
    return P

def fins():
    """SUPREME: fifties tail fins, each with a tail-light that flashes with the beacons."""
    out = chaikin([(.12, 2.28), (.72, 2.22), (.78, 2.55), (.82, 2.95), (.84, 3.30), (.80, 3.42), (.71, 3.40), (.55, 3.10), (.38, 2.80), (.22, 2.58), (.08, 2.42)], 2); P, L = [], []
    for sd in (-1, 1):
        x = sd*1.86; M = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
        P.append(put(prism('fin', out, .10, 'Enamel_Coral', bv=.03, seg=2), M))
        P.append(tube('fe', [(x, y, z) for y, z in chaikin([(.08, 2.44), (.22, 2.60), (.38, 2.82), (.55, 3.12), (.71, 3.42), (.80, 3.44), (.845, 3.30)], 2)[1:-3]], .03, 'Chrome', 8, smooth_pts=2))
        F = frame((x, .735, 2.62), (0, 1, 0)); P += [put(lathe('tlb', [(.085, -.06), (.09, .0), (.085, .03), (.07, .035)], 'Chrome', n=20), F)]; L.append(put(lathe('tl', [(.072, 0), (.07, .06), (.05, .105), (0, .12)], 'Glow_Coral', n=20), F))
    return P, L

def cloth(name, rows, t, m_out, m_in, ref):
    o = flip_out(add_mesh(name, rows, m_out, closed=False, angle=70), ref); o.data.materials.append(mat(m_in)); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = t; md.offset = -1; md.material_offset = 1; md.material_offset_rim = 1; return apply_mods(o)
def cape():
    """SUPREME, somehow: a stiff villain's collar behind his eyes and a cape down his back, lined in gold."""
    H = np.linspace(0, 1, 10); T = np.radians(np.linspace(-108, 108, 45))
    col = [[((.50+.62*h**1.3)*math.sin(t), .25+(.50+.62*h**1.3)*math.cos(t)+.14*h, 2.86+(1.02+.10*abs(math.sin(t*2.5))**4)*h) for t in T] for h in H]
    U = np.linspace(-1, 1, 41); rows = []
    for v in np.linspace(0, 1, 26):
        w = .52+1.80*v**.85; e = min(1, v*5)
        rows.append([(u*w, (1-e)*(.25+.52*math.cos(u*1.2))+e*(.82+.06*v+.045*math.sin(u*math.pi*4.5)*v), 2.84-2.42*v-.05*(1-abs(math.cos(u*math.pi*4.5)))*v) for u in U])
    return [cloth('collar', col, .035, 'Velvet_Red', 'Enamel_Mustard', (0, .25, 3.1)), cloth('cape', rows, .035, 'Velvet_Red', 'Enamel_Mustard', (0, 0, 1.6))]+[sphere('clasp', .07, 'Gold', (sd*.52, .40, 2.90), (1, .6, 1), u=16, v=10) for sd in (-1, 1)]

# ---------- GUSZILLA ----------
def wheels():
    P = []; k = 1.28; prof = [(r*k, h*k) for r, h in ((.40, -.25), (.52, -.255), (.62, -.24), (.69, -.20), (.72, -.13), (.725, 0), (.72, .13), (.69, .20), (.62, .24), (.52, .255), (.40, .25), (.40, -.25))]
    def tread(a, j):
        if j not in (3, 4, 5, 6, 7): return 1
        ph = (.0, .0, .5, 1., 1.)[j-3]*.5; return 1+.075*(((a*16/(2*math.pi)+ph) % 1) < .5)
    for sd in (-1, 1):
        c = Vector((sd*2.55, -.10, .93)); F = frame(c, (sd, 0, 0), (0, 0, 1)); K = [rev('tire', prof, 'Rubber', 112, tread, angle=35)]
        K += [lathe('rim', [(r*k, h*k) for r, h in ((.405, .24), (.43, .215), (.43, .17), (.40, .15), (.30, .17), (.24, .22), (.17, .245), (.0, .25))], 'Chrome', n=48), lathe('rim', [(.405*k, -.24*k), (0, -.24*k)], 'Iron', n=32)]
        K += [lathe('cap', [(.19, .31), (.19, .37), (.15, .41), (0, .42)], 'Enamel_Coral', n=32), torus('cap', .19, .02, 'Chrome', (0, 0, .365), n=32, k=6)]
        K += [put(lathe('nut', [(.038, 0), (.038, .04), (.022, .058), (0, .06)], 'Chrome', n=6, angle=20), Matrix.Translation((.26*math.cos(a), .26*math.sin(a), .285))) for a in np.arange(0, 6.28, 1.0472)]
        P += [put(o, F) for o in K]
        P += [tube('axle', [(sd*1.98, -.10, .93), (sd*2.30, -.10, .93)], .10, 'Iron', 12), put(lathe('mount', [(.24, 0), (.24, .07), (.18, .10)], 'Iron', n=24), frame((sd*1.98, -.10, .93), (sd, 0, 0), (0, 0, 1)))]
        for y in (-.28, .28):      # coil-overs from his flank down to the hub
            a, b = Vector((sd*2.02, y-.10, 1.62)), Vector((sd*2.18, y*.40-.10, 1.02)); d = (b-a).normalized()
            P += [tube('shock', [a, b], .035, 'Chrome', 10), tube('shock', [a, a+d*(b-a).length*.55], .055, 'Iron', 12)]
            P.append(tube('spring', [tuple(a+d*t*(b-a).length*.92+(Vector((0, math.cos(k), math.sin(k))).cross(d).normalized()*0+Vector((math.cos(k)*.085*(d.x == 0), math.cos(k)*.085, math.sin(k)*.085)))) for t, k in zip(np.linspace(.05, 1, 60), np.linspace(0, 2*np.pi*7, 60))], .022, 'Plastic_Orange', 6))
    return P
def floods():
    """Light racks on posts either side of the hat; the lamps glow with his marquee bulbs."""
    P, L = [], []
    for sd in (-1, 1):
        x0 = sd*1.45; P += [tube('rack', [(x0, .10, 2.62), (x0, .10, 3.90), (x0*.99, .10, 3.95), (sd*.60, .10, 3.95)], .045, 'Chrome', 10, smooth_pts=2), lathe('rf', [(.11, 2.62), (.11, 2.68), (.06, 2.74)], 'Iron', (x0, .10, 0), n=20)]
        for x in (sd*.85, sd*1.25):
            M = Matrix.Translation((x, -.02, 4.08)) @ Matrix.Rotation(math.radians(12), 4, 'X')
            K = [box('fh', (.32, .22, .25), 'Hazard_Black', (0, .04, 0), bv=.05, seg=3), box('fb', (.34, .03, .27), 'Chrome', (0, -.075, 0), bv=.012, seg=2), cyl('fk', .03, .12, 'Steel', (0, .05, -.14), bv=.004, n=10)]
            K += [box('fg', (.012, .02, .21), 'Chrome', (gx, -.11, 0), bv=0) for gx in (-.06, .06)]
            P += [put(o, M) for o in K]; L.append(put(box('flood', (.27, .03, .20), 'Glow_Warm', (0, -.088, 0), bv=.02, seg=2), M))
    return P, L
def menace(S, G):
    """Spikes: along his top edge, on the fins, his chin and his brows."""
    sh = next(o for o in S if nm(o) == 'shell'); bvh = BVHTree.FromObject(sh, bpy.context.evaluated_depsgraph_get())
    for x in (1.22, 1.50, 1.78):
        for sd in (-1, 1):
            p, n, *_ = bvh.ray_cast(Vector((sd*x, -.60, 5)), Vector((0, 0, -1))); S.append(spike(p, n+Vector((0, -.35, .2)), .40, .085))
    for sd in (-1, 1):
        for y, z in ((.24, 2.66), (.40, 2.90), (.57, 3.18)): S.append(spike((sd*1.86, y+.02, z), (0, -.45, 1), .26, .06))
    W = 1.40; path = lambda u, o: (u*(W+o*.3), -.955+.17*abs(u)**2.6-o, .80+.10*abs(u)**2.2)
    G['Jaw'] += [spike(path(u, .12), (u*.25, -1, -.15), .20, .05) for u in np.linspace(-.86, .86, 9)[:-1]+.1075]
    for s, k in ((1, 'L'), (-1, 'R')): G['Brow'+k] += [spike(L(x, -.29, z, s), (x*.9, .25, 1), .17, .045) for x, z in ((-.22, .55), (0, .595), (.22, .55))]

def build(lv, lick=True):
    s, label = FORMS[lv]; G = Gm.gus(lick); S = G['Shredder']; base = set(BASE)
    swap([p for v in G.values() for p in v], Brass='Chrome', BrassDark='Steel', Copper='Chrome'); swap([p for p in S if nm(p) == 'shell'], Enamel_Cream='Chrome')      # chromed side panels
    nameplate(S, label); stack(S, min(5.92, 1.46+(CEIL-1.46)/s), lv >= 3)
    if lv == 2: base |= {'bow', 'knot', 'dot'}
    else: kill(S, lambda o: nm(o) in ('bow', 'knot', 'dot'))
    if lv < 5: skates(S, (0, .0, .22, .30)[lv-2] if lv < 5 else 0)
    if lv >= 3: S += stripes(S)+coronet()
    if lv >= 4: P, Lt = fins(); S += P; G['Beacons'] += Lt
    if lv == 4: S += cape()
    if lv == 5:
        kill(S, lambda o: nm(o) in ('shoe', 'sole', 'lace', 'skate', 'truck', 'wheel', 'hub', 'stop', 'hose', 'hf', 'hc', 'horn', 'st', 'vw', 'vs', 'vk'))
        S += wheels(); P, Lz = floods(); S += P; G['Bulbs'] += Lz; menace(S, G)
    return G, s, base

def assemble2(G, s, base, q=24):
    T, TF = Matrix.Translation((0, 0, LIFT[0])) @ sim(s, C), Matrix.Translation((0, 0, LIFT[1])) @ sim(s, CF)
    for k in ('RollerA', 'RollerB'):
        for p in G[k]: p.data.transform(Matrix.Translation(Gm.ORG[k]))      # gus.py builds rollers at the origin
    for k, v in G.items():
        for p in v: p.data.transform(TF if k == 'Shredder' and nm(p) in base else T); p.data.update()
    ORG = {k: tuple(T @ Vector(p)) for k, p in Gm.ORG.items()}
    big = [p for p in G['Shredder'] if nm(p) in ('shell', 'lip', 'pod', 'hood', 'bump', 'skid', 'neck', 'crown', 'pipe', 'ball', 'bag', 'gum', 'shoe', 'tire', 'fin', 'cape', 'collar')]
    bake_ao(big, .45*s, q, ground=0); bake_ao([p for p in G['Shredder'] if p not in big], .25*s, q, others=big, ground=0)
    for p in big:
        if nm(p) in ('ball', 'bag'):
            for c in p.data.color_attributes[0].data: v = c.color_srgb; c.color_srgb = (max(v[0], .88), 0, v[2], 1)
    o = {k: join(v, k) for k, v in G.items()}; fuse(o['Shredder'], Copper='Chrome', SteelDark='Iron', Enamel_TealDark='Enamel_Teal', Plastic_Black='Hazard_Black', BrassDark='Steel', Ink='Hazard_Black', Brass='Chrome')
    for k in ('RollerA', 'RollerB'): o[k].data.transform(Matrix.Translation(-Vector(ORG[k]))); o[k].location = ORG[k]
    for k, p in ORG.items():
        if k[0] != 'R': o[k].data.transform(Matrix.Translation(-Vector(p))); o[k].location = p
    for k in o:
        if k.startswith(('Brow', 'Meter')): v = o[k].data.vertices; c = sum((p.co for p in v), Vector())/len(v); o[k].data.transform(Matrix.Translation(-c)); o[k].location = c
    bpy.context.view_layer.update()
    for k in o:
        if k != 'Shredder': bake_ao([o[k]], (.22 if k in ('Jaw', 'RollerA', 'RollerB') else .05)*s, q)
    return o
LIFT = (0, 0)   # body, feet: Guszilla trades the skates for wheels, so both come up to stand on the floor
def make(lv, lick=True):
    global LIFT; LIFT = (.27, .09) if lv == 5 else (0, 0); return assemble2(*build(lv, lick))
def height(o): return max((q.matrix_world @ v.co).z for q in o.values() for v in q.data.vertices)

def mood2(lv, name, path, spp=128, size=720):
    s = FORMS[lv][0]; reset(); p, lick, Gm.CHEEK = Gm.MOODS[name]; o = make(lv, lick); Gm.CHEEK = 0.
    p = dict(p, jaw=p['jaw']*s, look=tuple(v*s for v in p['look']), lid=tuple(v*s for v in p['lid']), brow=tuple((a*s, b) for a, b in p['brow'])); Gm.act(o, **p)
    import random; rnd = random.Random(5 + lv)
    for m in bpy.data.materials:
        if m.name.startswith('Glow'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.6 if name != 'angry' or m.name != 'Glow_Coral' else 5
        if m.name == 'Chrome': b = m.node_tree.nodes['Principled BSDF'].inputs; b['Metallic'].default_value = .55; b['Roughness'].default_value = .22      # the studio has no environment for a mirror to show
    if name == 'angry':
        for k in o:
            if k.startswith('Meter') or k == 'Strips': o[k].data.materials[0] = mat('Glow_Coral')
    before = set(bpy.data.objects)
    if name == 'hungry': sphere('drool', 1, 'Gem_Clear', (.13, -1.11, .395), (.045, .04, .062), u=24, v=16); tube('dr', [(.13, -1.10, .56), (.13, -1.11, .42)], .016, 'Gem_Clear', 10, radii=[.034, .018])
    if name == 'happy':
        for i in range(46): x = rnd.uniform(-2.3, 2.2); z = rnd.uniform(.3, 4.4); box('cf', (.085, .012, .13), rnd.choice(('Money', 'Money', 'Paper', 'Enamel_Mustard', 'Pink', 'Enamel_Teal')), (x, -1.5-rnd.random(), z), [rnd.uniform(-70, 70) for _ in '123'], 0) if abs(x) > 1.35 or z > 3.75 or z < 1.0 else 0
        for x, r in ((-.75, -14), (-.42, 8), (.95, 12)): [put(q, Matrix.Translation((x, -.62, 1.22)) @ Matrix.Rotation(math.radians(r), 4, 'Y') @ Matrix.Rotation(math.radians(-24), 4, 'X')) for q in (box('nt', (.30, .012, .62), 'Money', (0, 0, 0), bv=0), box('nt', (.24, .016, .52), 'Paper', (0, 0, 0), bv=0), cyl('nt', .075, .020, 'Money', (0, 0, .02), (90, 0, 0), bv=0))]
    T = sim(s, C); new = [q for q in bpy.data.objects if q not in before and q.type == 'MESH']
    for q in new: q.data.transform(T)
    if new: bake_ao(new, .05, 8)
    cam, look = (T @ Vector(v) for v in ((-3.3, -13.2, 1.75), (-.05, -.4, 2.38)))
    if lv >= 3: cam += Vector((0, 0, .16*s)); look += Vector((0, 0, .16*s))      # room for the crown
    studio(path, tuple(cam), tuple(look), 102 if lv < 3 else 96, (size, size), spp)

if __name__ == '__main__':
    V = os.environ.get('VIEW', ''); R.OUT = OUT; WHO = [int(w) for w in os.environ.get('WHO', '2,3,4,5').split(',')]
    for lv in WHO:
        if V == 'mood':
            for k in (ONLY if (ONLY := os.environ.get('ONLY', '').split(',')) != [''] else Gm.MOODS): mood2(lv, k, f'{OUT}/gus{lv}_{k}.png', 32, 560)
            continue
        reset(); o = make(lv); n = {k: tris(v) for k, v in o.items()}; print('GUS', lv, {k: v for k, v in n.items() if not k.startswith('Meter')}, 'TOTAL', sum(n.values()), 'HEIGHT', round(height(o), 2))
        if V == 'body': s = FORMS[lv][0]; sheet(f'gus{lv}', (0, 0, 2.5*s), 17*s, (900, 1000), 85, views=((0, 0), (-38, 6), (60, 4), (160, 12)))
        if not V:
            export(f'Gus{lv}', list(o.values()), 'Props')
            for k in sorted(o): print('ORIGIN', lv, k, tuple(round(v, 4) for v in o[k].location), n[k])
            for k in Gm.MOODS: mood2(lv, k, f'{UI}/gus{lv}_{k}.png')
