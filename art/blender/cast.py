"""The sequel's cast: Penny, Old Dime, the crew (Tater, Quill, Mops, Bolt, Velvet, Pip & Squeak) and AUDIT.
Built with raccoon.py's distance-field sculpting toolkit so they sit next to Nickel. Every speaking character has
the parts the game's Puppet rig animates by name: Head, Jaw, EyeL, EyeR, LidL, LidR, BrowL, BrowR (plus Body,
ArmL, ArmR, Tail), with origins on their pivots, exactly like Nickel.fbx.

    blender -b --factory-startup -P cast.py                      # every FBX + every portrait
    WHO=penny blender -b --factory-startup -P cast.py            # one character (FBX + portraits)
    WHO=penny VIEW=body|face|mood blender -b ... -P cast.py      # previews into $LT_PREVIEW
Characters are sculpted in Nickel's frame (about 1.38 m tall, head centre z 1.04) and then scaled whole."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raccoon as R; from raccoon import *
import pal_cast

# ======================================================================================================
# heads
# ======================================================================================================
def eyeball2(s, st, E, ER, look=(0, 0), pupil=1.0, slit=0, name=None):
    """Nickel's eye with a size, position and optional slit pupil (cats)."""
    P = []; ir = st.get('irisdeg', 35); a = [0, 20*pupil*ir/35, ir, ir+3.5, 180]; ms = ['Eye_Pupil', st['iris'], 'Eye_Pupil', 'Eye_White']
    if slit: a[1] = 0
    for i, m in enumerate(ms):
        if a[i+1] <= a[i]: continue
        k = (2, 3, 1, 6)[i]; pr = [(ER*math.sin(math.radians(x)), ER*math.cos(math.radians(x))) for x in np.linspace(a[i], a[i+1], k+1)]; P.append(lathe('e', pr, m, (0, 0, 0), (90, 0, 0), 28, angle=180))
    if slit:
        o = lathe('slit', [(0, ER*1.004)]+[(ER*1.004*math.sin(math.radians(x)), ER*1.004*math.cos(math.radians(x))) for x in np.linspace(4, 25*pupil, 4)], 'Eye_Pupil', (0, 0, 0), (90, 0, 0), 24, angle=180)
        for v in o.data.vertices: v.co.x *= slit
        P.append(o)
    for ax, az, r in ((-13, 16, 9.5), (12, -13, 4.5)):
        o = lathe('g', [(0, ER*1.008), (ER*1.005*math.sin(math.radians(r)), ER*1.005*math.cos(math.radians(r)))], 'Eye_White', n=14); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); o.data.transform(Euler((math.radians(-az), 0, math.radians(ax))).to_matrix().to_4x4()); P.append(o)
    o = join(P, name or 'Eye'+'RL'[s > 0]); o.data.transform(Euler((math.radians(look[1]), 0, math.radians(look[0]))).to_matrix().to_4x4()); o.data.transform(Matrix.Translation((s*E[0], E[1], E[2]))); return o

def lid2(s, m, E, ER, e0, e1, tilt=0, n=18, arch=0):
    """Eyelid visor hinged on X through the eye centre (copy of raccoon.lid with the eye as a parameter)."""
    r0, r1 = ER*1.0247, ER*1.1034; bm = bmesh.new(); up = 1 if e1 > e0 else -1; rows = []; mid, t = (r0+r1)/2, (r1-r0)/2
    prof = [(r0, 10)]+[(mid-t*math.cos(a), -t*math.sin(a)/mid*57.3*1.6) for a in np.linspace(0, math.pi, 4)]+[(r1, d) for d in np.linspace(10, abs(e1-e0), 5)]
    for r, d in prof:
        row = []
        for i in range(n+1):
            ph = math.radians(8+164*i/n); th = math.radians(e0+tilt*math.cos(ph)*s+arch*math.sin(ph)**2+up*d); row.append(bm.verts.new((r*math.cos(ph), -r*math.sin(ph)*math.cos(th), r*math.sin(ph)*math.sin(th))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((a[i], a[i+1], b[i+1], b[i]) if up < 0 else (b[i], b[i+1], a[i+1], a[i]))
    bmesh.ops.reverse_faces(bm, faces=bm.faces); me = bpy.data.meshes.new('lid'); bm.to_mesh(me); bm.free(); o = smooth(link(me, 'lid', m), 180); xform(o, (s*E[0], E[1], E[2])); return o

def raccoon_skull(st, snout=(-.318, -.052, .064, .046), scale=(1, 1, 1)):
    return R.skull(st) if snout == (-.318, -.052, .064, .046) else None

def teeth_row(z0, z1, rx, ry, k, w, y0=-.218, m='Tooth', span=1.25, gold=()):
    out = []
    for i, t in enumerate(np.linspace(-span, span, k)):
        o = add_mesh('tooth', [[(a*w*f0, b*.004, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, f0 in ((z0, 1), (z1, .82))], 'Gold' if i in gold else m, caps=(0, 1), angle=30)
        out.append(put(o, Matrix.Translation((rx*math.sin(t), y0-ry*math.cos(t), 0)) @ Matrix.Rotation(t, 4, 'Z')))
    return out

def chead(sp, st, ex):
    """Generalised raccoon.head(). sp: species (skull field, eye, markings, ears, nose, teeth, extras)."""
    P = {}; E = A3(sp.get('eye', (.110, -.170, 1.050))); ER = sp.get('er', .089); dy = sp.get('dy', 0.)
    S0 = sp['skull'](st); up = ex.get('corner', (.004, .020)); pads = sp.get('pads', lr(ell((.050, -.283+dy, HZ-.105), (.080, .088, .057))))
    f = U(.020, S0, pads); f = U(.035, f, lr(ell((.112, -.200+dy*.6, .902), (.050, .060, .036)))); cav = ell((0, -.205+dy, .906), (.084, .100, .042))
    UPW, DWN = A3([(.096, .889), (.118, .888), (.140, .898), (.156, .917), (.162, .934)]), A3([(.094, .888), (.112, .884), (.127, .873), (.137, .856), (.142, .836)])
    smile = [[tuple(q) for q in hit(f, [(s*x, -.6, z+max(u, 0)*k) for (x, z), k in zip(UPW+(DWN-UPW)*min(1, max(0, -u/.05)), (0, 0, .1, .5, 1))], (0, 1, 0), .0005)] for s, u in ((-1, up[0]), (1, up[1]))]
    low = math.radians(ex.get('low', sp.get('lid0', 36)-62 if sp.get('lid0', 36) > 37 else -25)); e = A3((0, math.sin(low), math.cos(low)))
    f = U(.022, f, lr(both(ell(E, (ER+.0105,)*3), lambda P: (P-E) @ e, .006))); f = cut(f, lr(both(ell(E, (ER+.0125,)*3), lambda P: -(P-E) @ e, .004)), .012); f = cut(f, cav, .006)
    paint = sp['paint'](f, E, ER, st)+[(lambda p: .0030-cav(p), 'Ink')]
    lo, hi = sp.get('box', ((-.45, -.47, .74), (.45, .34, 1.36)))
    keep = lambda P: np.clip(1.6-np.abs(nrm(np.column_stack((np.abs(P[:, 0]), P[:, 1:]))-E)-ER*1.1)/.010, 0, 1)*(P[:, 1] < E[1]-.01)
    P['Head'] = [sculpt('head', f, lo, hi, .0072, st['fur'], sp.get('tris', 7200), paint, keep=keep)]
    P['Head'] += [tube('smile', q, .005, 'Ink', 6, radii=[.0055, .0060, .0058, .0050, .0015], smooth_pts=3) for q in smile]
    P['Head'] += sp['nose'](st)
    if sp.get('teeth', 'fang') == 'fang': P['Head'] += [prism('fang', [(-.012, .016), (.012, .016), (.008, -.006), (0, -.024), (-.008, -.006)], .012, 'Tooth', (.054, -.344-dy*0, .884), (8, 0, 0), .004, 1)]
    P['Head'] += teeth_row(.912, .866, .066, .084, 9, .0094, -.218+dy, gold=sp.get('gold', ()))+sp.get('extra_teeth', lambda: [])()
    lower = teeth_row(.868, .896, .062, .079, 9, .0088, -.218+dy) if ex.get('grit') else []
    lidm = st.get('lid', st['dark']); bm_ = st.get('browm', st['light'])
    for s, k in ((-1, 'R'), (1, 'L')):
        P['Eye'+k] = [eyeball2(s, st, E, ER, ex.get('look', (0, 0)), ex.get('pupil', 1), st.get('slit', 0))]
        P['Lid'+k] = [lid2(s, lidm, E, ER, ex.get('lid', sp.get('lid0', 36)), 125, ex.get('tilt', -3)+sp.get('tilt0', 0))]
        bp, br = sp.get('brow', ([(.036, 1.150), (.075, 1.172), (.130, 1.176), (.200, 1.138)], [.016, .025, .023, .004]))
        b = chain([tuple(q) for q in hit(S0, [(s*x, -.6, z) for x, z in bp], (0, 1, 0), .004)], br, 6); P['Brow'+k] = [sculpt('brow', b, (min(0, s*.30), -.40, 1.04), (max(0, s*.30), -.02, 1.30), .0055, bm_, 300)]
        P['Head'] += [xform(xform(q, (-s*.20, -.04, -1.17)), (s*.20, .04, 1.17), (0, s*ex.get('droop', 0), 0)) for q in sp['ears'](s, st)]
        if sp.get('whiskdots', True):
            for x, z in ((.078, .948), (.106, .930), (.102, .960)): P['Head'].append(sphere('wd', .0055, st['dark'], hit(f, [(s*x, -.6, z)], (0, 1, 0), .0005)[0], u=6, v=4))
        for w in sp.get('whiskers', ()):      # (x, z, direction, length)
            p0 = hit(f, [(s*w[0], -.6, w[1])], (0, 1, 0), -.002)[0]; d = Vector((s*w[2][0], w[2][1], w[2][2])).normalized(); P['Head'].append(tube('wh', [p0, p0+d*w[3]*.5+Vector((0, 0, .006)), p0+d*w[3]], .0022, st.get('whiskm', 'Fur_Cream'), 4, radii=[.0026, .0020, .0006], smooth_pts=3))
    jm = st.get('jaw', st['light'])
    j = U(.02, ell((0, -.226+dy, .898), (.102, .110, .062)), ell((0, -.262+dy, .860), (.050, .055, .036))); dish = ell((0, -.222+dy, .912), (.080, .088, .036)); j = cut(both(j, half((0, 0, 1), .903), .008), dish, .006)
    P['Jaw'] = [sculpt('jaw', j, (-.13, -.40+dy, .78), (.13, 0, .96), .0065, jm, 800, [(lambda p: .002-dish(p), 'Ink')]), sculpt('tongue', cut(ell((0, -.232+dy, .888), (.048, .070, .014)), cap((0, -.33+dy, .905), (0, -.18+dy, .905), .006, .004), .006), (-.07, -.34+dy, .86), (.07, -.13, .93), .005, 'Tongue', 260)]+lower
    P['Jaw'] += sp.get('chin', lambda st: [])(st)
    if 'extra' in sp: sp['extra'](P, f, st, ex)
    return P

# ---- raccoon (Penny) ----
def raccoon_paint(f, E, ER, st):
    front = lambda p: np.column_stack((np.abs(p[:, 0]), 0*p[:, 0], p[:, 2])); muz = ell((0, 0, .940), (.150, 9, .062)); ey, ez = E[0], E[2]
    mask = lambda p: -np.maximum(np.maximum(p[:, 1]-.10, U(.035, cap((ey, 0, ez), (ey+.040, 0, ez-.010), ER+.017, ER-.007), cap((ey+.040, 0, ez-.010), (.335, 0, ez-.058), ER-.009, .008), cap((0, 0, 1.30), (0, 0, 1.00), .034, .036))(wrap(p))), np.minimum(.004-muz(front(p)), -.2-p[:, 1]))
    light = lambda p: -U(.03, ell((0, 0, HZ-.110), (.130, 9, .095)), cap((.08, 0, .905), (.20, 0, .915), .085, .060), cap((.20, 0, .915), (.36, 0, .900), .060, .006))(wrap(p))
    return [(light, st['light']), (mask, st['dark'])]
def raccoon_nose(st):
    nz = U(.02, ell((0, -.362, HZ-.028), (.052, .035, .029)), ell((0, -.366, HZ-.052), (.028, .030, .026))); nz = cut(nz, lr(cap((.024, -.402, HZ-.042), (.040, -.385, HZ-.036), .0085, .006)), .006)
    return [sculpt('nose', nz, (-.07, -.42, .94), (.07, -.31, 1.06), .0045, 'Skin_Nose', 460)]
RACCOON = dict(skull=R.skull, paint=raccoon_paint, nose=raccoon_nose, ears=R.ear, eye=(.112, -.172, 1.052), er=.094)

# ======================================================================================================
# bodies
# ======================================================================================================
def hand2(side, M, curl=(.5, .5, .5), thumb=.3, spread=0, digits=None, palm='Glove', fingers=None, cuff=None, k=1.0, nails=None):
    """raccoon.hand with the materials as parameters: bare paws (palm == fingers) or fingerless gloves."""
    yk = -1 if side > 0 else 1; F, S, T = [], [], []
    def digit(pts, r): pts = [A3(p) for p in pts]; r = [q*k for q in r]; F.append(chain(pts, r, 3)); q = pts[0]*.35+pts[1]*.65; S.append(cap(pts[0], q, r[0]+.0025, r[0]+.0030)); T.append(chain([q*.8+pts[0]*.2]+pts[1:], [r[0]-.001]+r[1:], 3))
    for i, c in enumerate(curl):
        x = .029-.029*i; p = A3((x, 0, .066)); a = 0; pts = [p]; tilt = spread*(1-i)*.25
        for L, b in ((.036, 48), (.028, 62), (.019, 40)): a += math.radians(b*c); p = p+L*A3((tilt*math.cos(a), -math.sin(a), math.cos(a))); pts.append(p)
        digit(digits[i] if digits and digits[i] is not None else pts, [.0195, .0185, .0175, .0150])
    t0 = A3((.026, -.006, .020)); t1 = t0+A3((.030, -.012*thumb*2, .024)); digit(digits[3] if digits else [t0, t1, t1+A3((.020*(1-thumb), -.030*thumb, .028))], [.0215, .0195, .0155])
    palmf = U(.018, ell((0, 0, .046), (.051, .028, .042)), cap((0, 0, -.03), (0, 0, .02), .030, .035)); mir = lambda g: (lambda P: g(P*A3((1, yk, 1))))
    if fingers is None or fingers == palm: o = [sculpt('hand', mir(U(.010, palmf, *F)), (-.09, -.12, -.05), (.13, .12, .19), .0052, palm, 1100)]
    else: o = [sculpt('hand', mir(U(.010, palmf, *S)), (-.09, -.12, -.05), (.13, .12, .19), .0050, palm, 720), sculpt('fingers', mir(U(0, *T)), (-.09, -.13, -.05), (.14, .13, .20), .0050, fingers, 820)]
    if nails:      # little claws at each fingertip
        for i, c in enumerate(curl): pass
    if cuff: o.append(rev('gc', [(.030, -.012), (.041, -.012), (.043, -.002), (.041, .008), (.030, .010)], cuff, 20))
    return [put(q, M) for q in o]

def limb2(side, pose, sleeve='Fabric_White', fur='Fur_Grey', upto=1.0, roll=None, hand=dict(), R0=.084, R1=.074, R2=.056, off=(0, 0, 0), cuffm=None, wr=.0045, scale=1.16):
    """Sleeved arm along raccoon.py's pose splines (written for the left arm, mirrored). upto < 1 rolls the
    sleeve up and shows the fur forearm; roll is the material of the rolled band."""
    p = pose; pts = [(side*(x+off[0]), y+off[1], z+off[2]) for x, y, z in p['pts']]; fingers = (side*p['fingers'][0], *p['fingers'][1:]); thumb_dir = (side*p['thumb_dir'][0], *p['thumb_dir'][1:])
    kw = {q: v for q, v in p.items() if q not in ('pts', 'fingers', 'thumb_dir')}
    Q = np.array(spline(pts, 10)); S = np.concatenate(([0], np.cumsum(nrm(np.diff(Q, axis=0))))); L = S[-1]; n = seg(20); T = np.gradient(Q, axis=0); T /= nrm(T)[:, None]; X = []; x = np.cross(T[0], (0, 1, .3))
    for t in T: x = x-t*(x @ t); x /= np.linalg.norm(x); X.append(x)
    X = np.array(X); at = lambda A, s: A3([np.interp(s, S, A[:, k]) for k in range(3)]); rad = lambda s: float(np.interp(s/L, [0, .55, 1], [R0, R1, R2]))
    def ring(s, o=0, w=0):
        c, t, x = at(Q, s), at(T, s), at(X, s); t /= np.linalg.norm(t); y = np.cross(t, x); r = rad(s)+o
        return [tuple(c+(x*math.cos(a)+y*math.sin(a))*(r*(1+w*math.sin(a*3+s*41)*math.cos(s*23)))) for a in [2*math.pi*i/n for i in range(n)]]
    out = []; cut_ = L*upto
    ss = np.linspace(0, cut_, max(4, int(cut_/.012)))
    out.append(add_mesh('sleeve', [ring(s, 0, wr/R1*1.0) for s in ss], sleeve, angle=80))
    M0 = frame(Q[0], T[0], X[0]); out.append(put(lathe('sh', [(R0*math.sin(a), -R0*math.cos(a)) for a in np.linspace(0, math.pi/2, 6)], sleeve, n=n, angle=180), M0))
    if upto < 1:
        sf = np.linspace(cut_-.02, L, max(4, int((L-cut_)/.012)))
        out.append(add_mesh('arm', [ring(s, -.016) for s in sf], fur, angle=80))
        if roll:      # rolled-up band
            c, t = at(Q, cut_), at(T, cut_); out.append(put(rev('roll', [(rad(cut_)-.006, -.030), (rad(cut_)+.010, -.026), (rad(cut_)+.016, -.010), (rad(cut_)+.016, .010), (rad(cut_)+.010, .024), (rad(cut_)-.006, .028)], roll, 32, lambda a, j: 1+.03*math.sin(a*5)), frame(tuple(c), tuple(t))))
    e, d = Q[-1], T[-1]
    if cuffm: out.append(put(rev('cuff', [(.040, -.030), (.060, -.026), (.065, -.012), (.064, .006), (.056, .018), (.040, .020)], cuffm, 32, ribs(16, .03)), frame(e, d)))
    z = Vector(fingers).normalized(); M = frame(Vector(e)+Vector(d)*.022+z*.014, z, thumb_dir) @ Matrix.Scale(scale, 4)
    out += hand2(side, M, **kw, **hand); return out, M

def torso_field(hip=(.236, .210, .235, .385), chest=(.180, .155, .165, .60), neck=(.128, .108, .70, .83), sh=(.115, .705)):
    return U(.07, ell((0, -.005, hip[3]), hip[:3]), ell((0, .015, chest[3]), chest[:3]), cap((0, .02, neck[2]), (0, .025, neck[3]), neck[0], neck[1]), lr(ell((sh[0], .01, sh[1]), (.085, .080, .060))))

def shell(name, f, t, region, m, lo, hi, res=.0075, tris=1200, paint=(), k=.004):
    """A garment: the body grown by t, clipped by region (negative inside)."""
    return sculpt(name, both(grow(f, t), region, k), lo, hi, res, m, tris, paint)
def slab(lo, hi):      # axis-aligned box region field (negative inside)
    lo, hi = A3(lo), A3(hi); c = (lo+hi)/2; h = (hi-lo)/2
    return lambda P: np.max(np.abs(P-c)-h, -1)
def stitches(f, pts, off=.006, m='Paper', r=.0028, gap=.020, L=.011):
    """Dashed running stitch along a path lying on f."""
    Q = spline(pts, 8); Q = [A3(q) for q in Q]; s = np.r_[0, np.cumsum([np.linalg.norm(b-a) for a, b in zip(Q, Q[1:])])]; out = []
    for t in np.arange(gap*.5, s[-1]-L, gap):
        a = A3([np.interp(t, s, np.array(Q)[:, k]) for k in range(3)]); b = A3([np.interp(t+L, s, np.array(Q)[:, k]) for k in range(3)]); q = onto(f, [a, b], off); out.append(tube('st', q, r, m, 4))
    return out
def button(p, n, r=.014, m='Brass'):
    return put(lathe('btn', [(0, .006), (r*.8, .006), (r, .003), (r, -.002), (0, -.002)], m, n=14), frame(p, n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)))

def legs(tr_m='Fabric_Teal', turn_m=None, boot_m='LeatherTan', w=1.0, h=1.0, bare=None):
    """Trousers like Nickel's (scaled in width w), turn-ups and boots, or bare feet (bare = fur material)."""
    tr = U(.03, ell((0, .0, .250), (.205*w, .178, .090)), lr(cap((.095*w, .0, .22), (.112*w, .006, .165-.03*(h-1)), .098, .082))); P = [sculpt('trousers', tr, (-.30, -.24, .05), (.30, .24, .37), .0085, tr_m, 1000)]
    if turn_m:
        for s in (-1, 1): P.append(lathe('turn', [(.070, .118), (.086, .112), (.093, .124), (.092, .150), (.084, .158)], turn_m, (s*.112*w, .010, 0), n=28))
    if bare: P += feet(bare, w)
    else:
        B = R.boots(boot_m)
        if w != 1:
            for o in B: c = sum((v.co for v in o.data.vertices), Vector())/len(o.data.vertices); s = 1 if c.x > 0 else -1; xform(o, (s*.106*(w-1), 0, 0))
        P += B
    return P, tr
def feet(m, w=1.0, toes=4, long=1.0, claw=None):
    P = []
    for s in (-1, 1):
        f = U(.03, ell((0, -.050*long, .050), (.075, .105*long, .050)), cap((0, .01, .06), (0, .015, .16), .062, .066))
        for i in range(toes): a = (i-(toes-1)/2)*.42; f = U(.012, f, ell((math.sin(a)*.052, -.118*long-abs(math.cos(a))*.025+.02, .036), (.024, .030, .026)))
        P.append(sculpt('foot', both(f, half((0, 0, -1), -.004), .004), (-.12, -.26, -.02), (.12, .12, .2), .0062, m, 700))
        if claw:
            for i in range(toes): a = (i-(toes-1)/2)*.42; P.append(xform(lathe('claw', [(.008, 0), (.006, .012), (0, .022)], claw, n=8), (math.sin(a)*.056, -.148*long-abs(math.cos(a))*.025+.02, .030), (-80, 0, 0)))
        for o in P[-1-(toes if claw else 0):]: xform(o, (s*.106*w, 0, 0), (0, 0, s*10))
    return P

def ring_tail(st, pts=None):
    return R.tail(st, pts) if pts else R.tail(st)

# ======================================================================================================
# assembly, AO, origins, portraits
# ======================================================================================================
def place_head(G, Mh, keys=('Head', 'Jaw', 'EyeL', 'EyeR', 'LidL', 'LidR', 'BrowL', 'BrowR')):
    for k in keys:
        for o in G.get(k, []): o.data.transform(Mh)
FACE = ('Head', 'Jaw', 'EyeL', 'EyeR', 'LidL', 'LidR', 'BrowL', 'BrowR')
def scale_all(o, k):
    """Uniform size change after assembly: meshes and origins together."""
    for v in o.values(): v.data.transform(Matrix.Scale(k, 4)); v.location = v.location*k
    bpy.context.view_layer.update()
def rig2(o, suffix=''):
    bpy.context.view_layer.update(); h = o['Head'+suffix]
    for k in FACE[1:]:
        if k+suffix in o: q = o[k+suffix]; q.parent = h; q.matrix_parent_inverse = h.matrix_world.inverted()
def pose2(o, P):
    for k, r in P.items():
        if k in o: o[k].rotation_euler = [math.radians(a) for a in r]
    bpy.context.view_layer.update()
def height(o):
    bpy.context.view_layer.update(); z = [ (q.matrix_world @ v.co).z for q in o.values() for v in q.data.vertices]; return max(z)

# portrait framing: Nickel's camera relative to his head, carried into each character's head frame
NCAM, NLOOK = Vector((-.62, -2.75, 1.10)), Vector((-.015, 0, 1.000))
def portrait(path, o, hm, q=4.0, spp=96, size=720, zoom=1.0, shift=(0, 0, 0)):
    """hm: the head's placement matrix (canonical head frame -> world), as used for the model."""
    look = hm @ NLOOK + Vector(shift); s = hm.to_scale()[0]; cam = look+(NCAM-NLOOK)*s*zoom
    R.detail(); R.studio(path, tuple(cam), tuple(look), 88, (size, size), spp)

# mood table shared by everyone: (expression, arm poses, puppet pose) -- as raccoon.MOODS
MOODS = {
 'smile': (dict(corner=(.026, .026), low=-15, look=(5, -2), tilt=-4), dict(jaw=15, lid=(-2, -2), brow=((.010, 4), (.014, 4)), head=(-3, -5, 4))),
 'talk':  (dict(corner=(.008, .012), look=(4, 0)), dict(jaw=19, lid=(-6, -6), brow=((.010, 2), (.020, 8)), head=(0, 4, 8))),
 'wow':   (dict(corner=(-.030, -.030), look=(3, 3), pupil=.60, low=-34), dict(jaw=30, lid=(-24, -24), brow=((.034, 8), (.034, 8)), head=(-5, 0, 4))),
 'sly':   (dict(corner=(.034, -.012), look=(16, -3), low=-12, tilt=2), dict(jaw=0, lid=(9, 19), brow=((.018, 10), (-.008, -12)), head=(3, 7, 10))),
 'sad':   (dict(corner=(-.06, -.06), look=(2, 8), pupil=1.25, tilt=-26, droop=38), dict(jaw=0, lid=(6, 6), brow=((.004, -20), (.004, -20)), head=(7, -7, -2))),
 'angry': (dict(corner=(-.05, -.05), look=(5, 2), pupil=.80, tilt=34, low=-16, droop=16, grit=True), dict(jaw=8, lid=(12, 12), brow=((-.030, 26), (-.030, 26)), head=(4, 0, 6)))}
def act(o, p, suffix='', k=1.0):
    s = suffix; R_ = {'Head'+s: p['head'], 'Jaw'+s: (p['jaw'], 0, 0), 'LidR'+s: (p['lid'][0], 0, 0), 'LidL'+s: (p['lid'][1], 0, 0), 'BrowR'+s: (0, p['brow'][0][1], 0), 'BrowL'+s: (0, -p['brow'][1][1], 0)}
    pose2(o, R_)
    for kk, i in (('BrowR'+s, 0), ('BrowL'+s, 1)): o[kk].location.z += p['brow'][i][0]*k
    bpy.context.view_layer.update()

# ======================================================================================================
# Penny
# ======================================================================================================
PENNY = dict(fur='Fur_Taupe', dark='Fur_Dark', light='Fur_Cream', iris='Iris_Blue', scruff=False)
def radial(f, c, dirs, hi=.7, off=0.):
    """Where rays from c meet the surface of f (plus off along the ray)."""
    c = A3(c); D = A3(dirs); D = D/nrm(D)[:, None]; lo = np.zeros(len(D)); up = np.full(len(D), hi)
    for _ in range(26): m = (lo+up)/2; d = f(c+D*m[:, None]); lo = np.where(d < 0, m, lo); up = np.where(d < 0, up, m)
    return c+D*(lo+off)[:, None], D
def band_dirs(a, ts, back=0.):
    """Directions round a head band tilted so the front rides up by a degrees (and the back down by back)."""
    out = []
    for t in ts:
        ca = math.radians(a if math.sin(t) > 0 else -back); out.append((math.cos(t), -math.sin(t)*math.cos(ca), abs(math.sin(t))*math.sin(ca)))
    return out
def goggles(f, c=(0, .03, 1.12), a=34, back=8, lens='Gem_Amber', strap='Leather', cup='Brass', W=.080, spread=.42):
    """Welding goggles pushed up on the forehead: two cups on a strap that rings the head."""
    ts = np.linspace(0, 2*np.pi, 49)[:-1]; Q, D = radial(f, c, band_dirs(a, ts, back), off=.010); P = [tube('strap', [Vector(q) for q in Q], .017, strap, 8, closed=True, smooth_pts=2)]
    P[-1].scale = (1, 1, 1)
    for s in (-1, 1):
        t = math.pi/2-s*spread; q, d = radial(f, c, band_dirs(a, [t], back), off=.004); q, d = Vector(q[0]), Vector(d[0]); d = (d+Vector((0, -.25, .55))).normalized(); F = Matrix.Translation(q) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        P += [put(o, F) for o in (lathe('cup', [(W*.80, -.020), (W*.94, -.010), (W*1.0, .016), (W*1.0, .040), (W*.92, .052), (W*.80, .052)], cup, n=32),
              lathe('ring', [(W*.78, .046), (W*.88, .054), (W*.88, .066), (W*.82, .072), (W*.70, .070)], 'SteelDark', n=32), lathe('lens', [(W*.74, .062), (W*.55, .070), (0, .074)], lens, n=28),
              xform(lathe('glint', [(0, .0752), (W*.20, .0745)], 'Eye_White', n=10), (-W*.28, W*.30, 0)))]
        P += [put(o, F) for o in [lathe('bolt', [(.010, 0), (.008, .006), (0, .008)], 'SteelDark', (W*.97*math.cos(u), W*.97*math.sin(u), .030), (0, 0, 0), n=6) for u in np.linspace(0, 6.28, 6, endpoint=False)]]
        if s < 0: qa = F @ Vector((W*.95, 0, .030))
        else: qb = F @ Vector((-W*.95, 0, .030))
    P.append(tube('bridge', [qa, (qa+qb)/2+Vector((0, -.012, .014)), qb], .011, 'SteelDark', 8, smooth_pts=3))
    return P
def bandana_tie(f, m='Fabric_Red'):
    return []
def penny_extra(P, f, st, ex):
    # tuft of bangs flicking up from the crown, and freckles
    for p, r in (([(.0, -.06, 1.25), (.02, -.16, 1.30), (.06, -.24, 1.31)], [.050, .036, .003]), ([(-.03, -.04, 1.26), (-.06, -.14, 1.31), (-.11, -.19, 1.35)], [.046, .032, .003]), ([(.04, -.02, 1.26), (.09, -.10, 1.32), (.15, -.12, 1.36)], [.040, .028, .003])):
        P['Head'].append(sculpt('tuft', chain(p, r, 6, flat=((0, .4, 1), 1.6)), (-.25, -.35, 1.15), (.25, .1, 1.45), .0055, st['fur'], 260))
    for s in (-1, 1):
        for x, z in ((.150, .968), (.172, .955), (.162, .985), (.186, .975)): P['Head'].append(sphere('fr', 1, 'Terracotta', hit(f, [(s*x, -.6, z)], (0, 1, 0), -.0012)[0], (.0062, .0040, .0062), u=8, v=5))
    P['Head'] += goggles(f)
PENNY_SP = dict(RACCOON, extra=penny_extra, lid0=44)

def overall_bib(T, front=True, z0=.30, z1=.66, w=.150, t=.016, m='Fabric_Teal'):
    reg = lambda P: np.maximum(np.maximum(np.abs(P[:, 0])-w*(1+.25*np.clip((.52-P[:, 2])/.2, 0, 1)), P[:, 2]-z1), np.maximum(z0-P[:, 2], P[:, 1]*(1 if front else -1)))
    return shell('bib', T, t, reg, m, (-.3, -.3, .2), (.3, .3, .75), .0065, 1400)

def wrench(L=.50, m='Steel'):
    """A big adjustable wrench, along +Z from the grip."""
    h = rbox((0, 0, L*.42), (.062, .028, L*.84), .012); jaw0 = rbox((0, 0, L*.90), (.185, .036, .135), .020); notch = rbox((.016, 0, L*1.0), (.064, .07, .100), .012)
    f = cut(U(.03, h, jaw0), notch, .006); f = cut(f, cap((0, -.05, L*.10), (0, .05, L*.10), .014, .014), .004)
    P = [sculpt('wrench', f, (-.12, -.05, -.05), (.12, .05, L*1.04), .004, m, 1400)]
    P.append(cyl('knurl', .026, .074, 'Brass', (-.024, 0, L*.78), (0, 90, 0), n=16, bv=.003))
    P += [cyl('kr', .0275, .004, 'BrassDark', (-.024+x, 0, L*.78), (0, 90, 0), n=16, bv=0) for x in np.linspace(-.03, .03, 6)]
    P.append(box('grip', (.078, .042, L*.36), 'Plastic_Red', (0, 0, L*.24), bv=.016))
    return P

def toolbelt(tr, m='LeatherTan'):
    P = [hug('belt', tr, .262, [(-.022, -.01), (-.022, .012), (-.016, .016), (.016, .016), (.022, .012), (.022, -.01)], m, 64)]
    y = -.20; P += [prism('bk', rrect(.060, .048, .008, 2), .010, 'Steel', (0, y, .266), bv=.002, seg=1, holes=[rrect(.038, .026, .005, 2)])]
    for x, ww, hh, tool in ((.17, .085, .10, 'driver'), (-.165, .095, .09, 'hammer'), (.08, .055, .07, None)):
        p = onto(tr, [(x, -.4 if x != .08 else -.4, .215)], .030)[0]; n = Vector((p.x*1.2, p.y, 0)).normalized(); M = frame(p, n, (0, 0, 1)) if False else Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        P.append(put(sculpt('pouch', rbox((0, 0, 0), (ww, hh, .045), .012), (-.07, -.07, -.04), (.07, .07, .04), .004, 'Leather_Brown', 300), M))
        P.append(put(box('flap', (ww+.006, .030, .050), 'Leather_Brown', (0, hh/2-.012, .010), (12, 0, 0), bv=.008), M))
        P.append(put(button((0, hh/2-.024, .036), Vector((0, 0, 1)), .008, 'Brass'), M))
        if tool == 'driver': P += [put(o, M) for o in (cyl('h', .014, .070, 'Plastic_Yellow', (.022, .060, .000), (90, 0, 0), n=12, bv=.004), cyl('s', .005, .050, 'Steel', (.022, .115, .0), (90, 0, 0), n=8, bv=.001))]
        if tool == 'hammer': P += [put(o, M) for o in (cyl('h', .011, .120, 'Wood', (-.018, .075, .006), (90, 0, 0), n=10, bv=.003), box('hd', (.075, .028, .030), 'SteelDark', (-.018, .140, .006), bv=.006))]
    return P

def penny_body(L_pose, R_pose, prop='wrench'):
    st = PENNY; G = {}
    T = torso_field(hip=(.215, .195, .220, .385), chest=(.165, .145, .150, .595))
    B = [sculpt('torso', T, (-.32, -.3, .2), (.32, .3, .9), .0080, 'Fabric_Mustard', 2200)]
    B += [hug('collar', T, .790, [(-.020, -.01), (-.016, .012), (-.002, .022), (.014, .022), (.024, .012), (.026, -.01)], 'Fabric_Navy', 48, 0, .02)]
    lg, tr = legs('Fabric_Teal', 'Fabric_TealDark', 'LeatherTan'); B += lg
    B.append(overall_bib(T, True)); B.append(overall_bib(T, False, z1=.56, w=.13))
    # straps over the shoulders, brass buttons, a pocket and two patches
    for s in (-1, 1):
        st_ = onto(T, [(s*.115, -.2, .645), (s*.125, -.12, .74), (s*.120, .0, .79), (s*.112, .12, .72), (s*.10, .2, .56)], .018); B.append(tube('strap', st_, .015, 'Fabric_Teal', 8, smooth_pts=3)); B[-1].scale = (1, 1, 1)
        q = onto(T, [(s*.115, -.4, .630)], .030)[0]; B.append(button(q, Vector((s*.1, -1, .25)).normalized(), .017))
    pc = onto(T, [(0, -.4, .52)], .026)[0]; B.append(put(sculpt('pocket', rbox((0, 0, 0), (.13, .10, .016), .010), (-.09, -.07, -.03), (.09, .07, .03), .004, 'Fabric_TealDark', 260), frame(pc, (0, -1, .12), (1, 0, 0))))
    B += [put(o, frame(pc, (0, -1, .12), (1, 0, 0))) for o in (cyl('pen', .008, .10, 'Plastic_Red', (-.035, .030, .010), (0, 0, 0), n=8, bv=.002), cyl('pen', .008, .09, 'Plastic_Yellow', (.035, .025, .010), (0, 0, 12), n=8, bv=.002), lathe('rul', [(.0, .07), (.007, .07)], 'Steel', (.010, .035, .010), n=6))]
    for p, n, m, w, h, a in (((-.13, -.4, .20), (-.3, -1, 0), 'Velvet_Red', .085, .075, 10), ((.16, -.4, .12), (.4, -1, 0), 'Fabric_Mustard', .07, .06, -14)):
        q = onto(tr, [p], .010)[0]; Mf = frame(q, Vector(n).normalized(), (1, 0, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'); B.append(put(sculpt('patch', rbox((0, 0, 0), (w, h, .012), .006), (-.07, -.07, -.03), (.07, .07, .03), .0035, m, 200), Mf))
        for u in np.linspace(-1, 1, 4): B += [put(tube('st', [(u*w*.38, h*.5-.002, .008), (u*w*.38, h*.5+.010, .008)], .0026, 'Paper', 4), Mf), put(tube('st', [(u*w*.38, -h*.5+.002, .008), (u*w*.38, -h*.5-.010, .008)], .0026, 'Paper', 4), Mf)]
    B += toolbelt(tr)
    G['Body'] = B; G['Tail'] = R.tail(st, ((0, .13, .275), (.03, .26, .21), (.10, .37, .28), (.14, .42, .46), (.11, .39, .62), (.03, .33, .72)))
    G['ArmL'], ML = limb2(1, L_pose, 'Fabric_Mustard', st['dark'], .55, 'Fabric_Mustard', dict(palm=st['dark']), R0=.078, R1=.068, R2=.052)
    G['ArmR'], MR = limb2(-1, R_pose, 'Fabric_Mustard', st['dark'], .55, 'Fabric_Mustard', dict(palm=st['dark']), R0=.078, R1=.068, R2=.052)
    if prop == 'wrench': G['ArmR'] += [put(o, MR @ Matrix.Translation(GRIP) @ Matrix.Rotation(math.radians(-90), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((0, 0, -.075))) for o in wrench(.40)]
    return G, T

CARRY = dict(pts=[(SH, .0, .715), (.262, .0, .640), (.316, -.010, .545), (.326, -.040, .460), (.318, -.075, .400)], fingers=(.10, -1, -.25), thumb_dir=(0, .25, 1), curl=(.95, 1.0, 1.02), thumb=1.0)
SHOULDER = dict(pts=[(SH, .0, .715), (.285, -.040, .630), (.335, -.130, .570), (.300, -.215, .590), (.245, -.245, .640)], fingers=(-.90, -.30, .10), thumb_dir=(.22, .78, .58), curl=(.95, 1.0, 1.02), thumb=1.0)
HOLD = dict(pts=[(SH, .0, .715), (.275, -.030, .625), (.305, -.120, .545), (.270, -.215, .505), (.215, -.265, .500)], fingers=(-.30, -.95, .05), thumb_dir=(0, -.1, 1), curl=(.25, .30, .35), thumb=.3)
SALUTE = dict(pts=[(SH, .0, .715), (.300, -.060, .760), (.330, -.150, .880), (.250, -.200, 1.000), (.175, -.215, 1.080)], fingers=(-.55, -.15, .75), thumb_dir=(-.2, -.95, .2), curl=(.05, .05, .08), thumb=.05, spread=.1)
GRIP = (.004, -.034, .070)
def in_fist(M, objs, along=0., flip=False, tilt=0.):
    """Props built along +Z, gripped through the fist's knuckle axis (local X of the hand). along shifts them along their axis."""
    F = (Matrix.Rotation(math.radians(180), 4, 'X') if flip else Matrix()) @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
    return [put(o, M @ Matrix.Translation(GRIP) @ Matrix.Rotation(math.radians(-90), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'Z') @ F @ Matrix.Translation((0, 0, -along))) for o in objs]

def character(sp, st, ex, neck, hs, parts, arm_piv, tail_piv=(0, .13, .275), tilt=0):
    """Head (built in Nickel's head frame) placed on a body; returns parts, pivots, head matrix and AO hints."""
    G = chead(sp, st, ex); Mh = Matrix.Translation(neck) @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Scale(hs, 4) @ Matrix.Translation(-Vector(NECK))
    place_head(G, Mh); G.update(parts); E = Vector(sp.get('eye', (.110, -.170, 1.050)))
    piv = {'Head': tuple(neck), 'Jaw': tuple(Mh @ Vector(JAW)), 'ArmL': tuple(arm_piv[0]), 'ArmR': tuple(arm_piv[1]), 'Tail': tuple(tail_piv)}
    piv['EyeL'] = piv['LidL'] = tuple(Mh @ E); piv['EyeR'] = piv['LidR'] = tuple(Mh @ Vector((-E.x, E.y, E.z)))
    return G, piv, Mh, dict(eyeL=A3(Mh @ E), er=sp.get('er', .089)*hs)
def shoulder(off=(0, 0, 0)): return [(SH+off[0], off[1], .715+off[2]), (-SH-off[0], off[1], .715+off[2])]

# ---------------- generic head parts ----------------
def gskull(head=(.268, .245, .240), hc=(0, .02, 1.043), cheek=((.135, -.04, .93), (.15, .145, .118)), brow=((.115, -.13, 1.08), (.115, .097, .092)),
           snout=((0, -.15, 1.05), (0, -.318, .988), .064, .046), tufts=(), k=.08, extra=()):
    f = U(k, ell(hc, head), lr(ell(*cheek)), lr(ell(*brow)), *extra)
    if tufts: f = U(.016, f, *[lr(chain(p, r, 6, flat=((.25, 1, .1), 1.5))) for p, r in tufts])
    return U(.05, f, cap(*snout))
def pnose(c=(0, -.362, 1.012), w=1.0, k=1.0, m='Skin_Nose'):
    c = A3(c); nz = U(.02*k, ell(c, (.052*w, .035*k, .029*k)), ell(c+A3((0, -.004*k, -.024*k)), (.028*w, .030*k, .026*k)))
    nz = cut(nz, lr(cap(c+A3((.024*w, -.040*k, -.014*k)), c+A3((.040*w, -.023*k, -.008*k)), .0085*k, .006*k)), .006*k)
    return [sculpt('nose', nz, c-.09, c+.09, .0040, m, 460)]
def round_ear(s, c, r, rot, outer, inner, rim=None, depth=.55, k=.72, res=.0065, tris=560):
    c = A3((s*c[0], c[1], c[2])); rot = (rot[0], s*rot[1], s*rot[2]); o = ell(c, r, rot); inn = ell(c+A3((0, -r[1]*depth, -.008)), (r[0]*k, r[1], r[2]*k), rot); o = cut(o, inn, .010)
    pt = [(lambda p: .003-inn(p), inner)] if not rim else [(lambda p: .013-inn(p), rim), (lambda p: .003-inn(p), inner)]
    m = max(r)*1.5; return [sculpt('ear', o, c-m, c+m, res, outer, tris, pt)]
def flat_ear(s, pts, radii, outer, inner, rim=None, fk=2.6, fd=(0, 1, 0), dent=.022, res=.0062, tris=700, tip=None):
    """Leaf-shaped ear (rabbit, cat, squirrel): a flattened tapering chain with a scooped front."""
    P = [(s*x, y, z) for x, y, z in pts]; o = chain(P, radii, 6, flat=(fd, fk)); inn = chain([(x, y-dent, z) for x, y, z in P], [r*.70 for r in radii[:-1]]+[radii[-1]*.5], 6, flat=(fd, fk)); o = cut(o, inn, .006)
    pt = ([(lambda p: .010-inn(p), rim)] if rim else [])+[(lambda p: .002-inn(p), inner)]
    if tip: pt.append(tip)
    lo = np.min(P, 0)-max(radii)*1.2; hi = np.max(P, 0)+max(radii)*1.2; return [sculpt('ear', o, lo, hi, res, outer, tris, pt)]
def brows(pts, radii): return (pts, radii)
def whisk(xz, dirs, L): return [(x, z, d, l) for (x, z), d, l in zip(xz, dirs, L)]
WHISK = [(.080, .942, (1, -.35, .10), .20), (.092, .928, (1, -.30, -.12), .22), (.070, .925, (1, -.45, -.28), .17)]
def ring_tube(name, pts, r, m, n=12, radii=None, ridges=0, k=.12):
    """Tube along a smooth path; ridges adds rings (scaly tails)."""
    o = tube(name, pts, r, m, n, radii=radii, smooth_pts=4)
    if ridges:
        V = np.array([v.co[:] for v in o.data.vertices]); # ridges by ring index
        for i, v in enumerate(o.data.vertices):
            ring = i//n; v.co = v.co  # tube() ring order: rows of n
    return o

# ---------------- generic clothes ----------------
def vest(T, m, z0=.30, z1=.74, v=.60, t=.014, paint=(), arm=.150, zc=.50):
    reg = lambda P: np.maximum.reduce([z0-P[:, 2]-.04*np.clip(.02-np.abs(P[:, 0]), 0, 1)*0, P[:, 2]-z1, np.where(P[:, 1] < 0, np.clip(P[:, 2]-zc, 0, 1)*v+.006-np.abs(P[:, 0]), -1), np.minimum(np.abs(P[:, 0])-arm, P[:, 2]-.56)])
    return shell('vest', T, t, reg, m, (-.34, -.32, .18), (.34, .32, .86), .0062, 2200, paint)
def bowtie(p, m, k=1.0, knot=None):
    c = A3(p); lv = U(.010*k, *[chain([tuple(c), tuple(c+A3((s*.042*k, -.004*k, .006*k))), tuple(c+A3((s*.072*k, 0, 0)))], [.012*k, .028*k, .024*k], 4, flat=((0, 1, 0), 1.9)) for s in (-1, 1)])
    kn = ell(c+A3((0, -.008*k, 0)), (.017*k, .015*k, .019*k)); return [sculpt('bow', lv, c-.11*k, c+.11*k, .0032, m, 520), sculpt('knot', kn, c-.04*k, c+.04*k, .0030, knot or m, 120)]
def straps(T, m, w=.115, off=.018, r=.015, back=True):
    out = []
    for s in (-1, 1): q = onto(T, [(s*w, -.2, .645), (s*(w+.01), -.12, .74), (s*w, .0, .79), (s*(w-.005), .12, .72), (s*(w-.015), .2, .56) if back else (s*w, .2, .70)], off); out.append(tube('strap', q, r, m, 8, smooth_pts=3))
    return out
def plaid(m, k=.060, w=.010):
    """Paint field for check lines (positive on the lines)."""
    return lambda P: np.maximum(w-np.abs(((P[:, 0]+.5*k) % k)-.5*k), w-np.abs(((P[:, 2]+.5*k) % k)-.5*k))
def holes(cs, r):
    C = A3(cs); return lambda P: -np.min(nrm(P[:, None, :]-C[None])-A3(r)[None], 1)
def flatcap2(m='Fabric_Check', band='Leather_Brown', btn='Leather_Brown', up=0, tip=0, sx=1.0, badge=None):
    P = R.flatcap(up, tip)
    if badge:      # swap Nickel's 5 for another coin
        o = [q for q in P if q.data.materials[0].name == 'SteelDark'][0]; P.remove(o); bpy.data.objects.remove(o)
        M = Matrix.Translation((0, .020, 1.206+up)) @ Euler([math.radians(a) for a in (-13+tip, 5, 0)]).to_matrix().to_4x4() @ frame((.196, -.207, .052), (.68, -.72, .12), (.72, .68, 0))
        P.append(put(xform(text(badge, .024 if len(badge) > 1 else .030, .004, 'SteelDark'), (0, 0, .005), (-90, 0, 0)), M))
    for o in P:
        for i, q in enumerate(o.data.materials):
            o.data.materials[i] = mat({'Velvet_Red': m, 'Enamel_CoralDark': band, 'Enamel_Mustard': btn}.get(q.name, q.name))
    return P
def hardhat(c=(0, .015, 1.205), tilt=-12, m='Plastic_Yellow', lamp=True):
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(tilt), 4, 'X'); P = []
    P.append(rev('dome', [(.262, .0), (.268, .030), (.262, .085), (.236, .150), (.190, .205), (.120, .240), (.001, .252)], m, 48, None, angle=40))
    P.append(rev('brim', [(.250, -.006), (.300, -.012), (.318, -.004), (.318, .006), (.300, .010), (.258, .020)], m, 48, None))
    for v in P[-1].data.vertices:      # longer peak at the front
        if v.co.y < 0: k = (-v.co.y/.32)**2; v.co.x *= 1+.10*k; v.co.y *= 1+.32*k; v.co.z -= .030*k
    P.append(rev('ridge', [(.0, .0), (.024, .0)], m, 4)); P.pop()
    P += [put(xform(box('rib', (.048, .30, .040), m, (0, 0, 0), bv=.018), (0, 0, 0)), Matrix.Translation((0, .0, .236)) @ Matrix.Rotation(math.radians(0), 4, 'X'))]
    for v in P[-1].data.vertices: v.co.z += -.9*v.co.y**2
    P.append(rev('band', [(.262, .028), (.266, .030), (.266, .062), (.262, .064)], 'Plastic_Black', 48))
    if lamp:
        L = Matrix.Translation((0, -.262, .120)) @ Matrix.Rotation(math.radians(-80), 4, 'X')
        P += [put(o, L) for o in (lathe('lb', [(.050, -.020), (.058, .000), (.060, .040), (.054, .052), (.044, .052)], 'Brass', n=24), lathe('lr', [(.044, .046), (.050, .052), (.048, .062), (.040, .062)], 'Chrome', n=24), lathe('lens', [(.042, .050), (.030, .058), (0, .062)], 'Glow_Warm', n=20), box('clip', (.040, .060, .016), 'SteelDark', (0, -.040, -.010), bv=.005))]
    return [put(o, M) for o in P]
def visor(f, c=(0, .03, 1.14), a=26, back=6, m='Plastic_Green', band='Plastic_Black', reach=.15, droop=22, span=70, trim=None):
    """Card-dealer / accountant eyeshade: elastic band round the head and a translucent-looking brim."""
    ts = np.linspace(0, 2*np.pi, 49)[:-1]; Q, D = radial(f, c, band_dirs(a, ts, back), off=.008); P = [tube('vband', [Vector(q) for q in Q], .016, band, 8, closed=True, smooth_pts=2)]
    rows = []; tt = np.radians(np.linspace(90-span, 90+span, 17)); Qb, Db = radial(f, c, band_dirs(a, tt, back), off=.012)
    for v in np.linspace(0, 1, 6):
        row = []
        for q, d, t in zip(Qb, Db, tt):
            h = A3((d[0], d[1], 0)); h /= np.linalg.norm(h); e = abs(math.sin(t))**.6; r = reach*v*(.35+.65*e); row.append(tuple(q+h*r+A3((0, 0, -math.tan(math.radians(droop))*r))))
        rows.append(row)
    br = R.thick(add_mesh('brim', rows, m, closed=False, angle=60), .008); P.append(br)
    if trim: P.append(tube('trim', [Vector(p) for p in rows[-1]], .007, trim, 6, smooth_pts=2))
    P.append(tube('bedge', [Vector(p) for p in rows[0]], .012, band, 6, smooth_pts=2))
    return P
def spectacles(E, ER, m='Gold', lens='Glass', k=1.18, r=1.10):
    P = []; pts = []
    for s in (-1, 1):
        n = Vector((s*.18, -1, 0)).normalized(); c = Vector((s*E[0], E[1], E[2]))+n*ER*k; F = Matrix.Translation(c) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        P += [put(torus('rim', ER*r, .0060, m, n=32, k=6), F)]+([put(lathe('lens', [(ER*r, 0), (0, .004)], lens, n=24), F)] if lens else [put(lathe('glint', [(ER*.30, 0), (ER*.22, .001)], 'Eye_White', n=12), F @ Matrix.Translation((-ER*.45, ER*.48, 0)))])
        pts.append((F @ Vector((-s*ER*r, 0, .002)), F @ Vector((s*ER*r, 0, 0))))
    a, b = pts[0][0], pts[1][0]; P.append(tube('brg', [a, (a+b)/2+Vector((0, -.008, .012)), b], .0050, m, 6, smooth_pts=3))
    for s, (_, q) in zip((-1, 1), pts): P.append(tube('arm', [q, q+Vector((s*.04, .06, .004)), q+Vector((s*.08, .20, -.01))], .0045, m, 6, smooth_pts=2))
    return P
def monocle(E, ER, s=-1, m='Gold'):
    n = Vector((s*.22, -1, .05)).normalized(); c = Vector((s*E[0], E[1], E[2]))+n*ER*1.20; F = Matrix.Translation(c) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    P = [put(lathe('mono', [(ER*1.02, -.006), (ER*1.16, -.006), (ER*1.20, .000), (ER*1.16, .007), (ER*1.02, .007)], m, n=36), F), put(lathe('glint', [(ER*.34, 0), (ER*.26, .001)], 'Eye_White', n=12), F @ Matrix.Translation((ER*.45, ER*.50, .004)))]
    q = F @ Vector((s*ER*.85, -ER*.85, 0)); P.append(put(torus('lp', .010, .0032, m, n=12, k=5), Matrix.Translation(q)))
    P.append(tube('chain', [q, q+Vector((s*.010, .004, -.040)), q+Vector((s*.030, .030, -.085)), q+Vector((s*.040, .070, -.115))], .0026, m, 5, smooth_pts=4))
    return P

# ---------------- props ----------------
def pickaxe(L=.62):
    P = [tube('haft', [(0, 0, 0), (0, .006, L*.5), (0, 0, L)], .021, 'Wood', 10, radii=[.022, .020, .024], smooth_pts=2), cyl('cap', .024, .020, 'SteelDark', (0, 0, L*.02), bv=.004, n=12)]
    head = U(.02, chain([(-.22, 0, L*.93), (-.10, 0, L*.985), (0, 0, L*1.0)], [.006, .026, .040], 6), chain([(0, 0, L*1.0), (.10, 0, L*.985), (.20, 0, L*.95)], [.040, .030, .014], 6, flat=((0, 0, 1), 1.4)))
    P.append(sculpt('pick', head, (-.26, -.06, L*.85), (.24, .06, L*1.08), .0045, 'Steel', 700)); P.append(cyl('coll', .034, .080, 'SteelDark', (0, 0, L*.99), bv=.006, n=16))
    P += [cyl('wrap', .0235, .016, 'Rope', (0, 0, L*(.12+.022*i)), bv=.003, n=12) for i in range(6)]
    return P
def capsule(L=.24, r=.052):
    P = [lathe('cap', [(0, -L/2-.02), (r*.7, -L/2-.02), (r, -L/2), (r, -L/2+.04), (r*.92, -L/2+.045)], 'Chrome', n=24), lathe('cap', [(0, L/2+.02), (r*.7, L/2+.02), (r, L/2), (r, L/2-.04), (r*.92, L/2-.045)], 'Chrome', n=24)]
    P += [lathe('body', [(r*.94, -L/2+.04), (r*.94, L/2-.04)], 'Brass', n=24), lathe('win', [(r*.955, -.045), (r*.955, .045)], 'Glass', n=24)]
    P += [torus('band', r*.96, .006, 'Plastic_Red', (0, 0, z), n=24, k=6) for z in (-L/2+.055, L/2-.055)]
    P += [box('note', (.050, .010, .080), 'Money', (0, 0, 0), (0, 0, 20), bv=.003)]
    return P
def adding_machine():
    P = [sculpt('am', U(.02, rbox((0, 0, .05), (.30, .22, .10), .025), rbox((0, .04, .12), (.28, .14, .10), .03)), (-.2, -.16, -.02), (.2, .16, .22), .006, 'Enamel_Green', 900)]
    for i in range(4):
        for j in range(5): P.append(cyl('key', .0115, .016, 'Plastic_White' if j < 4 else 'Plastic_Red', (-.10+j*.050, -.090+i*.030, .100+.016*i), (-14, 0, 0), bv=.003, n=12))
    P += [cyl('roll', .040, .24, 'Paper', (0, .085, .200), (0, 90, 0), bv=.006, n=20), cyl('rod', .010, .28, 'Chrome', (0, .085, .200), (0, 90, 0), bv=.002, n=10)]
    P += [R.thick(add_mesh('tape', [[(x, .085-.040*math.sin(t), .200+.040*math.cos(t)-max(0, t-1.6)*.0) for x in (-.06, .06)] for t in np.linspace(0, 1.6, 5)]+[[(x, .085-.04-.02*k, .20-.02-.05*k) for x in (-.06, .06)] for k in (1, 2, 3)], 'Paper', closed=False, angle=60), .002)]
    P += [tube('crank', [(.155, .02, .10), (.215, .02, .10), (.215, .02, .20), (.215, -.03, .25)], .010, 'Chrome', 8), sphere('knob', .020, 'Plastic_Red', (.215, -.035, .262))]
    P += [box('win', (.12, .010, .030), 'Screen_Dark', (0, -.035, .175), (-30, 0, 0), bv=.004)]
    return P
def card_fan(M, n=5):
    P = []
    for i in range(n):
        a = -44+22*i; T = Matrix.Translation((0, .0022*i, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Y')
        P += [put(put(o, T), M) for o in (box('card', (.070, .0020, .100), 'Enamel_White', (0, 0, .085), bv=0), prism('pip', [(0, -.016), (.012, 0), (0, .016), (-.012, 0)], .0030, 'Plastic_Red' if i % 2 else 'Enamel_Black', (0, -.0005, .090), bv=0), prism('pip', [(0, -.006), (.005, 0), (0, .006), (-.005, 0)], .0030, 'Plastic_Red' if i % 2 else 'Enamel_Black', (-.024, -.0005, .126), bv=0))]
    return P
def keyring():
    return [torus('ring', .030, .004, 'Steel', (0, 0, 0), (0, 90, 0), 24, 6), box('key', (.016, .004, .060), 'Brass', (0, .002, -.055), bv=.002), lathe('kh', [(0, -.004), (.018, -.004), (.020, .0), (.018, .004), (0, .004)], 'Brass', (0, .002, -.024), (90, 0, 0), n=14),
            sculpt('fob', rbox((0, 0, -.045), (.040, .012, .050), .014), (-.04, -.03, -.09), (.04, .03, 0), .003, 'Plastic_Red', 160)]
def welding_mask(c=(0, -.05, 1.32), n=(0, -.35, 1)):
    n = Vector(n).normalized(); F = Matrix.Translation(c) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    sh = lambda P: rbox((0, 0, 0), (.30, .27, .040), .030)(P)+.55*(P[:, 0]**2+P[:, 1]**2)*0
    plate = lambda P: rbox((0, 0, 0), (.36, .32, .036), .032)(np.column_stack((P[:, 0], P[:, 1], P[:, 2]+1.6*P[:, 0]**2+.5*P[:, 1]**2)))
    P = [sculpt('mask', plate, (-.23, -.21, -.30), (.23, .21, .06), .0045, 'Enamel_Black', 1400)]
    P += [put(o, Matrix.Translation((0, .035, .020-.5*.035**2))) for o in (box('wf', (.150, .062, .014), 'SteelDark', (0, 0, 0), bv=.006), box('lens', (.124, .040, .010), 'Gem_Green', (0, 0, .004), bv=.004))]
    P += [lathe('stud', [(.012, 0), (.010, .008), (0, .010)], 'Steel', (x, y, .020-1.6*x*x-.5*y*y), n=8) for x in (-.14, .14) for y in (-.12, .12)]
    P += [tube('stripe', [(x, -.140, .020-1.6*x*x-.5*.14**2) for x in np.linspace(-.15, .15, 9)], .006, 'Plastic_Yellow', 6, smooth_pts=2)]
    return [put(o, F) for o in P]

# ======================================================================================================
# Penny (registered below)
# ======================================================================================================
def penny(ex={}, L=R.HIP, Rp=CARRY, prop='wrench'):
    B, T = penny_body(L, Rp, prop); return character(PENNY_SP, PENNY, ex, Vector((0, .03, .80)), 1.06, B, shoulder())

# ======================================================================================================
# Old Dime -- opossum fence
# ======================================================================================================
DIME = dict(fur='Fur_White', dark='Fur_Dark', light='Fur_White', iris='Iris_Brown', irisdeg=42, lid='Fur_Dark', browm='Fur_Light', jaw='Fur_White', whiskm='Fur_White')
def dime_paint(f, E, ER, st):
    grey = lambda P: (P[:, 1]-.02)-.5*np.maximum(.90-P[:, 2], 0)*0
    patch = lr(ell((E[0]+.004, E[1]-.014, E[2]-.010), (ER+.024, ER+.036, ER+.022), (0, 0, -18)))
    return [(grey, 'Fur_Smoke'), (lambda P: -patch(P), 'Fur_Dark')]
def dime_ears(s, st):
    P = round_ear(s, (.205, .055, 1.215), (.092, .026, .102), (0, 34, 0), 'Skin_Nose', 'Skin_Tail', None, .5)
    return P
def dime_extra(P, f, st, ex):
    E = A3(DIME_SP['eye']); ER = DIME_SP['er']
    P['Head'] += monocle(E, ER, -1)
    P['Head'] += flatcap2('Fabric_Check', 'Leather_Brown', 'Leather_Brown', -.004, 2, badge='10')
    for s in (-1, 1):      # crow's feet and an old man's cheek tufts
        for k in range(3): q = hit(f, [(s*(E[0]+ER*1.05+.008*k), -.6, E[2]-.020+.022*k)], (0, 1, 0), .0012); P['Head'].append(tube('wr', [q[0]+Vector((0, .0, -.004)), q[0]+Vector((s*.028, .012, .004*(k-1)))], .0032, 'Fur_Mid', 5, radii=[.0035, .0012]))
DIME_SP = dict(skull=lambda st: gskull(head=(.250, .238, .225), hc=(0, .03, 1.045), cheek=((.13, -.05, .93), (.140, .140, .110)), brow=((.108, -.13, 1.075), (.110, .096, .088)),
                                     snout=((0, -.13, 1.035), (0, -.430, .976), .070, .030)),
               eye=(.106, -.176, 1.048), er=.080, dy=-.040, pads=lr(ell((.040, -.325, .935), (.064, .092, .052))), paint=dime_paint, ears=dime_ears, lid0=20, tilt0=-6,
               nose=lambda st: pnose((0, -.452, .985), .80, .85, 'Skin_Pink'), gold=(1, 5, 6), brow=([(.040, 1.148), (.080, 1.170), (.135, 1.172), (.205, 1.146)], [.022, .036, .034, .010]),
               whiskers=[(.050, .955, (1, -.55, .05), .24), (.058, .940, (1, -.45, -.12), .26), (.046, .930, (1, -.65, -.25), .20)], whiskdots=False, extra=dime_extra, tris=7600)
def rot_field(f, c, rx):
    Rm = rotm((rx, 0, 0)); c = A3(c); return lambda P: f((P-c) @ Rm+c)
def dime_body(L, Rp, prop='cane'):
    st = DIME; G = {}; c = (0, .02, .32); hunch = 24
    T0 = torso_field(hip=(.210, .200, .215, .380), chest=(.165, .150, .155, .585), neck=(.110, .095, .68, .80), sh=(.112, .700)); T = rot_field(T0, c, hunch)
    Rm = Matrix.Translation(c) @ Matrix.Rotation(math.radians(hunch), 4, 'X') @ Matrix.Translation(-Vector(c))
    hole = holes([(.11, -.18, .50), (-.06, -.19, .40), (.13, .12, .60), (-.15, .10, .45), (.02, .19, .52), (-.12, -.15, .60)], [.020, .014, .022, .016, .018, .012]); hole_r = lambda P: hole((P-A3(c)) @ rotm((hunch, 0, 0))+A3(c))
    B = [sculpt('torso', T, (-.32, -.42, .18), (.32, .3, .86), .0080, 'Fabric_White', 2200)]
    vs = lambda P: vest(T0, 'Fabric_Tweed', .30, .74, .55, .014, [(lambda Q: hole(Q)+.006, 'Ink'), (hole, 'Fabric_White')])
    V = vs(None); V.data.transform(Rm); B.append(V)
    for z in (.34, .40, .46):      # brass buttons down the closed front
        q = onto(grow(T0, .014), [(.0, -.4, z)], .004)[0]; b = button(q, Vector((0, -1, 0)), .013); b.data.transform(Rm); B.append(b)
    B += [o for o in bowtie((0, -.135, .770), 'Velvet_Red', .95, 'Enamel_CoralDark')]; [o.data.transform(Rm) for o in B[-2:]]
    B.append(hug('collar', T0, .770, [(-.010, -.01), (-.006, .012), (.010, .020), (.028, .018), (.040, .006), (.040, -.01)], 'Fabric_White', 48, 0, .02)); B[-1].data.transform(Rm)
    lg, tr = legs('Fabric_Navy', 'Fabric_Navy', bare=None, w=.92); B += [o for o in lg if not o.name.startswith(('boot', 'sole', 'welt', 'top', 'lace', 'bow'))]
    B += feet('Skin_Tail', .92, 4, 1.15, 'Fur_Light')
    # gold watch chain across the waistcoat
    a, b = onto(grow(T0, .014), [(.05, -.4, .42)], .004)[0], onto(grow(T0, .014), [(.17, -.4, .48)], .004)[0]
    for i in range(11): t = i/10; q = a.lerp(b, t)+Vector((0, -.006*math.sin(t*math.pi), -.040*math.sin(t*math.pi))); o = torus('lk', .0080, .0026, 'Gold', tuple(q), (90 if i % 2 else 0, 90 if not i % 2 else 25, 20+40*t), 7, 4, (1.35, 1, 1)); o.data.transform(Rm); B.append(o)
    G['Body'] = B
    tp = [(0, .16, .30), (.02, .34, .16), (.10, .52, .05), (.30, .60, .03), (.46, .50, .07), (.50, .36, .14), (.42, .28, .20), (.33, .32, .22)]
    G['Tail'] = [tube('tail', tp, .04, 'Skin_Tail', 14, radii=[.060, .048, .040, .032, .024, .018, .012, .004], smooth_pts=6), sculpt('tbase', U(.03, ell((0, .14, .31), (.075, .07, .075)), cap((0, .14, .31), (.01, .24, .23), .065, .050)), (-.12, 0, .14), (.12, .32, .42), .0065, 'Fur_Smoke', 400)]
    off = (0, -.155, -.075)
    G['ArmL'], ML = limb2(1, L, 'Fabric_White', 'Skin_Tail', 1.0, None, dict(palm='Skin_Tail'), R0=.074, R1=.064, R2=.050, off=off, cuffm='Fabric_White')
    G['ArmR'], MR = limb2(-1, Rp, 'Fabric_White', 'Skin_Tail', 1.0, None, dict(palm='Skin_Tail'), R0=.074, R1=.064, R2=.050, off=off, cuffm='Fabric_White')
    for k, side in (('ArmL', 1), ('ArmR', -1)):      # sleeve garters keep his cuffs out of the ink
        pts = (L if side > 0 else Rp)['pts']; p = Vector((side*(pts[1][0]+off[0]), pts[1][1]+off[1], pts[1][2]+off[2])); q = Vector((side*(pts[2][0]+off[0]), pts[2][1]+off[1], pts[2][2]+off[2])); d = (q-p).normalized()
        G[k].append(put(rev('garter', [(.066, -.012), (.074, -.010), (.076, .0), (.074, .010), (.066, .012)], 'Velvet_Red', 28), frame(p.lerp(q, .5), d)))
    if 'cane' in (prop or ''):
        p = ML @ Vector(GRIP); top = p+Vector((0, 0, .055)); G['ArmL'] += [tube('cane', [Vector((p.x, p.y, 0.01)), top], .021, 'Wood_Gloss', 10), tube('crook', [top, top+Vector((0, -.03, .06)), top+Vector((0, -.10, .07)), top+Vector((0, -.12, .02))], .022, 'Wood_Gloss', 10, smooth_pts=3),
                                           lathe('fer', [(0, 0), (.024, 0), (.024, .045), (.021, .05)], 'Gold', (p.x, p.y, 0), n=14), torus('collar', .024, .007, 'Gold', tuple(top), n=14, k=6)]
    if 'coin' in (prop or ''):
        c10 = [lathe('coin', [(0, .004), (.034, .004), (.037, .0065), (.043, .0065), (.045, .004), (.045, -.004), (.043, -.0065), (.037, -.0065), (.034, -.004), (0, -.004)], 'Gold', n=24), xform(text('10', .034, .004, 'BrassDark'), (0, 0, .005), (-90, 0, 0)), xform(text('10', .034, .004, 'BrassDark'), (0, 0, -.005), (90, 0, 0))]
        G['ArmR'] += [put(o, MR @ frame((.048, -.058, .132), (.06, -.90, .42), (1, 0, 0))) for o in c10]
    return G, off
DCANE = dict(pts=[(SH, .0, .715), (.262, -.02, .640), (.318, -.070, .545), (.330, -.120, .450), (.318, -.150, .390)], fingers=(.10, -1, -.25), thumb_dir=(0, .25, 1), curl=(.95, 1.0, 1.02), thumb=1.0)
def dime(ex={}, L=DCANE, Rp=R.DOWN, prop='cane'):
    B, off = dime_body(L, Rp, prop); return character(DIME_SP, DIME, ex, Vector((0, -.205, .755)), .98, B, shoulder(off), (0, .16, .30), tilt=-14)

# ======================================================================================================
# Tater -- badger digger
# ======================================================================================================
TATER = dict(fur='Fur_White', dark='Fur_Dark', light='Fur_White', iris='Iris_Amber', lid='Fur_Dark', browm='Fur_White', jaw='Fur_White')
def tater_paint(f, E, ER, st):
    grey = lambda P: P[:, 1]-.05
    stripe = lambda P: -U(.04, cap((.030, 0, 1.000), (E[0]*1.0, 0, E[2]+.008), .040, ER+.012), cap((E[0], 0, E[2]+.008), (.40, 0, 1.17), ER+.012, .070))(wrap(P))
    return [(grey, 'Fur_Mid'), (stripe, 'Fur_Dark')]
TATER_SP = dict(skull=lambda st: gskull(head=(.292, .250, .222), hc=(0, .03, 1.035), cheek=((.165, -.03, .925), (.170, .150, .120)), brow=((.118, -.12, 1.075), (.118, .100, .090)),
                                      snout=((0, -.14, 1.025), (0, -.350, .985), .072, .044), tufts=[([(.16, .0, .94), (.28, .02, .91), (.37, .05, .85)], [.085, .058, .003]), ([(.13, -.02, .89), (.22, -.01, .85), (.29, .02, .78)], [.070, .050, .003])]),
                eye=(.118, -.180, 1.045), er=.080, paint=tater_paint, ears=lambda s, st: round_ear(s, (.240, .065, 1.175), (.068, .030, .056), (0, 38, 0), 'Fur_Dark', 'Fur_White', None, .4),
                nose=lambda st: pnose((0, -.375, 1.008), 1.12, 1.05), lid0=45, extra=lambda P, f, st, ex: P['Head'].extend(hardhat((0, .020, 1.195), -10)), tris=7400)
def tater_body(L, Rp, prop='pick'):
    G = {}; off = (.040, 0, -.010)
    T = torso_field(hip=(.262, .225, .245, .385), chest=(.215, .175, .170, .600), neck=(.140, .120, .70, .82), sh=(.150, .700))
    B = [sculpt('torso', T, (-.36, -.32, .18), (.36, .32, .9), .0080, 'Fabric_Red', 2600, [(plaid('Velvet_Red', .062, .0075), 'Velvet_Red')])]
    B += [hug('collar', T, .800, [(-.020, -.01), (-.016, .014), (-.002, .026), (.016, .028), (.028, .016), (.030, -.01)], 'Velvet_Red', 48, 0, .02)]
    lg, tr = legs('Fabric_Denim', 'Fabric_Navy', 'Leather_Brown', w=1.18); B += lg
    B.append(overall_bib(T, True, w=.175, m='Fabric_Denim')); B.append(overall_bib(T, False, z1=.56, w=.15, m='Fabric_Denim')); B += straps(T, 'Fabric_Denim', .14)
    for s in (-1, 1): q = onto(T, [(s*.14, -.4, .630)], .030)[0]; B.append(button(q, Vector((s*.1, -1, .25)).normalized(), .019, 'Copper'))
    pc = onto(T, [(0, -.4, .52)], .026)[0]; B.append(put(sculpt('pocket', rbox((0, 0, 0), (.15, .11, .016), .010), (-.1, -.08, -.03), (.1, .08, .03), .004, 'Fabric_Navy', 260), frame(pc, (0, -1, .12), (1, 0, 0))))
    B += stitches(grow(T, .016), [(-.07, -.4, .465), (.07, -.4, .465)], .010, 'Plastic_Yellow', .0024)
    B += [put(o, frame(pc, (0, -1, .12), (1, 0, 0))) for o in (cyl('chalk', .010, .07, 'Paper', (-.04, .040, .010), (0, 0, 8), n=8, bv=.003), sculpt('glove', U(.01, rbox((0, 0, 0), (.06, .05, .02), .01), cap((-.02, .02, 0), (-.03, .06, .0), .011, .010), cap((.0, .025, 0), (.0, .07, .0), .011, .010)), (-.06, -.05, -.03), (.06, .1, .03), .003, 'LeatherTan', 200))]
    for o in B[-1:]: o.data.transform(Matrix.Translation((0, 0, 0)))
    G['Body'] = B; G['Tail'] = [sculpt('tail', U(.03, ell((0, .21, .30), (.07, .08, .06)), cap((0, .22, .30), (0, .30, .26), .06, .03)), (-.12, .1, .18), (.12, .38, .42), .0065, 'Fur_Mid', 300)]
    sl = dict(R0=.090, R1=.080, R2=.062, off=off, scale=1.26)
    G['ArmL'], ML = limb2(1, L, 'Fabric_Red', 'Fur_Dark', .52, 'Velvet_Red', dict(palm='Fur_Dark'), **sl)
    G['ArmR'], MR = limb2(-1, Rp, 'Fabric_Red', 'Fur_Dark', .52, 'Velvet_Red', dict(palm='Fur_Dark'), **sl)
    # leaning on it, head down by his boot: over the shoulder it ran through his chest, upright through his hat
    if prop == 'pick': G['ArmR'] += in_fist(MR, pickaxe(.64), .18, False, -60)   # swung back over the shoulder; upright, its head went through his
    return G, off
def tater(ex={}, L=R.HIP, Rp=SHOULDER, prop='pick'):
    B, off = tater_body(L, Rp, prop); return character(TATER_SP, TATER, ex, Vector((0, .02, .82)), 1.02, B, shoulder(off), (0, .21, .30))

# ======================================================================================================
# Quill -- porcupine accountant
# ======================================================================================================
QUILL = dict(fur='Fur_Brown', dark='Quill_Dark', light='Fur_Fawn', iris='Iris_Brown', irisdeg=40, lid='Fur_Brown', browm='Quill_Dark', jaw='Fur_Fawn')
def quill_paint(f, E, ER, st):
    light = lambda p: -U(.03, ell((0, 0, HZ-.105), (.125, 9, .090)), cap((.08, 0, .910), (.20, 0, .925), .080, .055))(wrap(p))
    return [(light, 'Fur_Fawn')]
def quills(f, c, n, rng, L=(.10, .17), r=.016, back=(0, .8, .25), seed=1, region=None):
    """Two-tone spines: dark roots, cream tips, fanned back along the body."""
    rnd = np.random.default_rng(seed); out = []; i = 0
    while len(out) < n*2 and i < n*40:
        i += 1; d = rnd.normal(size=3); d /= np.linalg.norm(d)
        if not rng(d): continue
        q, D = radial(f, c, [d], off=-.004); q = Vector(q[0]); g = Vector(grad(f, A3([q[:]]))[0]).normalized(); a = (g+Vector(back)*1.1).normalized(); l = rnd.uniform(*L); F = Matrix.Translation(q) @ a.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        out += [put(lathe('qd', [(r, -.01), (r*.80, l*.30), (r*.55, l*.50)], 'Quill_Dark', n=7, angle=60), F), put(lathe('qt', [(r*.55, l*.50), (r*.30, l*.80), (0, l)], 'Quill_Tip', n=7, angle=60), F)]
    return out
def quill_extra(P, f, st, ex):
    E = A3(QUILL_SP['eye']); ER = QUILL_SP['er']
    P['Head'] += quills(f, (0, .06, 1.06), 95, lambda d: d[1] > -.15 and d[2] > -.25 and not (d[1] < .35 and d[2] > .55 and abs(d[0]) < .5) or (d[1] > .3 and d[2] > -.6), (.13, .23), .014, (0, 1.2, .45), 3)
    P['Head'] += spectacles(E, ER, 'Gold', None, 1.22, 1.05); buck(P, -.300, .884, .022, .032)
    P['Head'] += visor(f, (0, .03, 1.15), 22, 2, 'Plastic_Green', 'Plastic_Black', .16, 20, 74)
    q = Vector((.235, .02, 1.13)); P['Head'] += [tube('pencil', [q, q+Vector((.03, -.17, -.06))], .011, 'Plastic_Yellow', 6), tube('pt', [q+Vector((.03, -.17, -.06)), q+Vector((.036, -.20, -.071))], .011, 'Wood', 6, radii=[.011, .002])]
QUILL_SP = dict(skull=lambda st: gskull(head=(.262, .245, .232), hc=(0, .03, 1.04), cheek=((.14, -.05, .93), (.150, .140, .118)), snout=((0, -.14, 1.03), (0, -.305, .985), .072, .054)),
                eye=(.108, -.178, 1.048), er=.078, paint=quill_paint, ears=lambda s, st: round_ear(s, (.225, .03, 1.150), (.048, .026, .044), (0, 30, 0), 'Fur_Brown', 'Skin_Pink', None, .4),
                nose=lambda st: pnose((0, -.342, 1.010), 1.15, 1.0, 'Skin_Nose'), lid0=45, extra=quill_extra, teeth='none', pads=lr(ell((.052, -.275, .935), (.084, .082, .060))), tris=7600)
def quill_body(L, Rp, prop='adder'):
    G = {}; off = (.020, 0, -.02)
    T = torso_field(hip=(.252, .235, .250, .380), chest=(.190, .170, .160, .590), neck=(.128, .112, .70, .80), sh=(.125, .690))
    B = [sculpt('torso', T, (-.36, -.32, .14), (.36, .34, .88), .0080, 'Fabric_White', 2400)]
    B += [hug('collar', T, .790, [(-.010, -.01), (-.006, .014), (.012, .024), (.030, .020), (.042, .006), (.040, -.01)], 'Fabric_White', 48, 0, .02)]
    B += bowtie((0, -.130, .770), 'Fabric_Navy', .85, 'Fabric_Navy')
    lg, tr = legs('Fabric_Check', 'Fabric_Check', 'Leather', w=1.10); B += lg
    B += straps(T, 'Velvet_Red', .12, .010, .012, back=True)
    for s in (-1, 1): q = onto(T, [(s*.12, -.4, .40)], .012)[0]; B.append(box('clip', (.030, .010, .028), 'Steel', tuple(q), bv=.004))
    B += quills(T, (0, .05, .55), 150, lambda d: d[1] > .05 and d[2] > -.45, (.14, .25), .015, (0, .9, .25), 7)
    G['Body'] = B; G['Tail'] = [sculpt('tail', U(.03, ell((0, .22, .28), (.06, .06, .05))), (-.1, .12, .18), (.1, .32, .38), .0065, 'Fur_Brown', 160)]
    sl = dict(R0=.082, R1=.072, R2=.056, off=off)
    G['ArmL'], ML = limb2(1, L, 'Fabric_White', 'Fur_Brown', 1.0, None, dict(palm='Quill_Dark'), cuffm='Fabric_White', **sl)
    G['ArmR'], MR = limb2(-1, Rp, 'Fabric_White', 'Fur_Brown', 1.0, None, dict(palm='Quill_Dark'), cuffm='Fabric_White', **sl)
    for k, side, p in (('ArmL', 1, L), ('ArmR', -1, Rp)):
        a = Vector((side*(p['pts'][1][0]+off[0]), p['pts'][1][1], p['pts'][1][2]+off[2])); b = Vector((side*(p['pts'][2][0]+off[0]), p['pts'][2][1], p['pts'][2][2]+off[2])); d = (b-a).normalized()
        G[k] += [put(rev('garter', [(.074, -.016), (.084, -.014), (.088, .0), (.084, .014), (.074, .016)], m, 28), frame(a.lerp(b, t), d)) for t, m in ((.35, 'Velvet_Red'),)]
    if prop == 'adder':
        G['Body'] += [put(o, Matrix.Translation((0, -.330, .430)) @ Matrix.Rotation(math.radians(8), 4, 'X')) for o in adding_machine()]
    return G, off
QHOLD = dict(pts=[(SH, .0, .715), (.285, -.030, .620), (.315, -.120, .530), (.265, -.230, .475), (.205, -.290, .470)], fingers=(-.35, -.85, .25), thumb_dir=(.05, -.25, 1), curl=(.35, .40, .45), thumb=.3)
def quill(ex={}, L=QHOLD, Rp=QHOLD, prop='adder'):
    B, off = quill_body(L, Rp, prop); return character(QUILL_SP, QUILL, ex, Vector((0, .03, .79)), 1.0, B, shoulder(off), (0, .22, .28))

# ======================================================================================================
# Mops -- lanky rabbit getaway driver
# ======================================================================================================
MOPS = dict(fur='Fur_Fawn', dark='Fur_Brown', light='Fur_Cream', iris='Iris_Violet', irisdeg=38, lid='Fur_Fawn', browm='Fur_Brown', jaw='Fur_Cream')
def mops_paint(f, E, ER, st):
    light = lambda p: -U(.03, ell((0, 0, HZ-.105), (.140, 9, .100)), cap((.08, 0, .900), (.22, 0, .915), .090, .060))(wrap(p))
    return [(light, 'Fur_Cream')]
def mops_ears(s, st):
    if s > 0: pts = [(.075, .04, 1.21), (.10, .05, 1.38), (.125, .06, 1.56), (.13, .07, 1.70)]
    else: pts = [(.075, .04, 1.21), (.10, .05, 1.36), (.17, .03, 1.45), (.27, -.01, 1.40), (.33, -.03, 1.31)]
    return flat_ear(s, pts, [.060, .068, .062, .050, .010] if s < 0 else [.060, .068, .060, .010], 'Fur_Fawn', 'Skin_Pink', 'Fur_Cream', 2.4, (0, 1, 0) if s > 0 else (0, .8, .6), .020, .0060, 1100)
def buck(P, y=-.318, z=.882, w=.024, h=.036):
    P['Head'] += [box('tooth', (w, .012, h), 'Tooth', (x, y, z), (8, 0, 0), bv=.006) for x in (-w*.56, w*.56)]
def mops_extra(P, f, st, ex):
    P['Head'] += [box('tooth', (.024, .012, .036), 'Tooth', (x, -.318, .882), (8, 0, 0), bv=.006) for x in (-.0135, .0135)]
MOPS_SP = dict(skull=lambda st: gskull(head=(.245, .240, .250), hc=(0, .02, 1.05), cheek=((.14, -.06, .93), (.150, .140, .115)), snout=((0, -.13, 1.015), (0, -.272, .982), .074, .055)),
               eye=(.110, -.172, 1.060), er=.090, paint=mops_paint, ears=mops_ears, nose=lambda st: pnose((0, -.335, .998), .78, .82, 'Skin_Pink'), lid0=46,
               pads=lr(ell((.044, -.280, .935), (.080, .078, .060))), brow=([(.036, 1.160), (.075, 1.182), (.130, 1.186), (.200, 1.150)], [.011, .018, .016, .003]), whiskers=WHISK, whiskdots=False, extra=mops_extra, teeth='none', box=((-.45, -.47, .74), (.45, .34, 1.40)), tris=7400)
def mops_body(L, Rp, prop='keys'):
    G = {}; lift = .11; off = (-.012, 0, lift-.005); up = Matrix.Translation((0, 0, lift))
    T0 = torso_field(hip=(.195, .175, .215, .405), chest=(.160, .140, .185, .625), neck=(.105, .092, .72, .84), sh=(.108, .705)); T = lambda P: T0(P-A3((0, 0, lift)))
    stripes = lambda P: .018-np.abs(np.abs(P[:, 0])-.062)
    B = [sculpt('torso', T, (-.32, -.3, .28), (.32, .3, 1.0), .0080, 'Leather_Red', 2400, [(stripes, 'Fabric_White'), (lambda P: .006-np.abs(P[:, 0])-(P[:, 1] > -.05), 'SteelDark')])]
    B += [put(hug('collar', T0, .770, [(-.010, -.01), (-.006, .016), (.012, .030), (.036, .034), (.058, .020), (.064, .004), (.054, -.01)], 'Leather_Red', 48, 0, .02), up), put(hug('hem', T0, .318, [(-.026, -.01), (-.026, .010), (.024, .012), (.026, -.01)], 'Fabric_Navy', 64, 18), up)]
    q = onto(T, [(-.115, -.4, .66+lift)], .004)[0]; F = frame(q, Vector((-.3, -1, .1)).normalized(), (1, 0, 0)); B += [put(o, F) for o in (lathe('np', [(0, .004), (.046, .004), (.050, 0), (0, 0)], 'Enamel_White', n=28), xform(text('7', .056, .006, 'Plastic_Red'), (0, 0, .006), (-90, 0, 0)))]
    # driving goggles hanging round the neck and a long scarf
    G0 = goggles(lambda P: T0(P), (0, .03, .78), -2, 2, 'Gem_Blue', 'Leather_Brown', 'Chrome', .072, .40); B += [put(o, up) for o in G0]
    sc = [put(hug('scarf', T0, .815, [(-.030, -.02), (-.030, .012), (-.012, .034), (.016, .036), (.032, .016), (.034, -.02)], 'Fabric_White', 40), up)]
    sc.append(R.thick(add_mesh('tailsc', [[(x0+u*.050*(1-.2*v), y0, z0) for u in np.linspace(-1, 1, 5)] for v, (x0, y0, z0) in zip(np.linspace(0, 1, 7), spline([(.04, .14, .80+lift), (.08, .20, .70+lift), (.14, .24, .56+lift), (.20, .28, .44+lift)], 2))], 'Fabric_White', closed=False, angle=70), .014))
    for o in sc[-1:]:
        for v in o.data.vertices: v.co.x += .0*v.co.z
    B += sc
    lg, tr = legs('Fabric_Navy', None, 'Leather_Brown', w=.95);
    for o in lg:
        if o.name.startswith('trousers'):
            for v in o.data.vertices: v.co.z = v.co.z*(1+lift/.30) if v.co.z < .30 else v.co.z+lift
    B += lg
    G['Body'] = B; G['Tail'] = [sculpt('puff', U(.02, ell((0, .20, .36), (.075, .070, .072)), *[ell((.04*math.cos(a), .22+.02*math.sin(a*2), .36+.04*math.sin(a)), (.04, .04, .04)) for a in np.linspace(0, 6.28, 6, endpoint=False)]), (-.14, .08, .24), (.14, .34, .48), .0055, 'Fur_Cream', 500)]
    sl = dict(R0=.074, R1=.064, R2=.050, off=off, scale=1.10)
    def band(arm, pose, side):
        p = pose['pts']; a = Vector((side*(p[1][0]+off[0]), p[1][1]+off[1], p[1][2]+off[2])); b = Vector((side*(p[2][0]+off[0]), p[2][1]+off[1], p[2][2]+off[2])); return [put(rev('sb', [(.070, -.022), (.078, -.020), (.079, .020), (.070, .022)], 'Fabric_White', 28), frame(a.lerp(b, .55), (b-a).normalized()))]
    G['ArmL'], ML = limb2(1, L, 'Leather_Red', 'Fur_Fawn', 1.0, None, dict(palm='LeatherTan', fingers='Fur_Fawn', cuff='Leather'), cuffm='Fabric_Navy', **sl); G['ArmL'] += band(G['ArmL'], L, 1)
    G['ArmR'], MR = limb2(-1, Rp, 'Leather_Red', 'Fur_Fawn', 1.0, None, dict(palm='LeatherTan', fingers='Fur_Fawn', cuff='Leather'), cuffm='Fabric_Navy', **sl); G['ArmR'] += band(G['ArmR'], Rp, -1)
    if prop == 'keys': G['ArmR'] += [put(o, MR @ Matrix.Translation((.030, -.090, .150))) for o in keyring()]
    return G, off, lift
def mops(ex={}, L=R.HIP, Rp=R.POINT, prop='keys'):
    B, off, lift = mops_body(L, Rp, prop); return character(MOPS_SP, MOPS, ex, Vector((0, .03, .84+lift)), 1.0, B, shoulder(off), (0, .20, .36))

# ======================================================================================================
# Bolt -- squirrel mechanic
# ======================================================================================================
BOLT = dict(fur='Fur_Rust', dark='Fur_Brown', light='Fur_Cream', iris='Iris_Green', irisdeg=38, lid='Fur_Rust', browm='Fur_Brown', jaw='Fur_Cream')
def bolt_paint(f, E, ER, st):
    light = lambda p: -U(.03, ell((0, 0, HZ-.112), (.128, 9, .092)), cap((.08, 0, .905), (.22, 0, .915), .082, .050))(wrap(p))
    ring = lr(ell(E, (ER+.022, ER+.030, ER+.022)))
    return [(light, 'Fur_Cream'), (lambda P: -ring(P), 'Fur_Ginger')]
def bolt_ears(s, st):
    P = flat_ear(s, [(.150, .05, 1.20), (.180, .06, 1.30), (.195, .07, 1.37)], [.062, .044, .006], 'Fur_Rust', 'Fur_Ginger', None, 2.0, (0, 1, 0), .016)
    P += [sculpt('tuft', U(.01, *[chain([(s*.19, .07, 1.33), (s*(.20+.02*k), .07+.01*k, 1.42), (s*(.21+.04*k), .08, 1.48+.02*k)], [.026, .018, .002], 5) for k in (-1, 0, 1)]), (min(s*.1, s*.32), -.03, 1.25), (max(s*.1, s*.32), .17, 1.55), .0050, 'Fur_Brown', 360)]
    return P
BOLT_SP = dict(skull=lambda st: gskull(head=(.255, .240, .238), hc=(0, .02, 1.045), cheek=((.14, -.05, .93), (.158, .145, .120)), snout=((0, -.14, 1.02), (0, -.300, .980), .068, .048),
                                      tufts=[([(.15, -.02, .93), (.26, -.01, .90), (.33, .02, .85)], [.075, .050, .003])]),
               eye=(.110, -.172, 1.052), er=.088, paint=bolt_paint, ears=bolt_ears, nose=lambda st: pnose((0, -.340, 1.005), .85, .85), lid0=46,
               teeth='none', extra=lambda P, f, st, ex: (buck(P, -.300, .884, .021, .032), P['Head'].extend(welding_mask((0, -.07, 1.300), (0, -.55, .84))+[tube('hb', [Vector(q) for q in radial(f, (0, .03, 1.12), band_dirs(30, np.linspace(0, 6.28, 41)[:-1], 0), off=.008)[0]], .016, 'Leather', 8, closed=True, smooth_pts=2)]+[put(lathe('piv', [(.030, 0), (.026, .016), (0, .020)], 'SteelDark', n=12), frame(Vector(radial(f, (0, .03, 1.12), band_dirs(30, [t], 0), off=.012)[0][0]), (s, 0, .3))) for s, t in ((1, 0.0), (-1, math.pi))])), tris=7400)
def bushy(pts, radii, m, under, seed=4):
    """Big S-curve tail: a soft core with layered pointed locks."""
    rnd = np.random.default_rng(seed); core = chain(pts, radii, 8); Q = np.array(spline(pts, 8)); locks = []
    for i in range(1, len(Q)-1, 2):
        t = Q[min(i+1, len(Q)-1)]-Q[i-1]; t /= np.linalg.norm(t); rr = float(np.interp(i/(len(Q)-1), np.linspace(0, 1, len(radii)), radii))
        for k in range(6):
            a = rnd.uniform(0, 6.28); n = np.cross(t, (1, 0, 0)); n /= np.linalg.norm(n); b = np.cross(t, n); d = n*math.cos(a)+b*math.sin(a); p0 = Q[i]+d*rr*.60; p1 = Q[i]+d*rr*1.02+t*rr*.75
            locks.append(chain([tuple(p0), tuple(p1)], [rr*.34, .003], 3))
    f = U(.03, core, *locks); lo = Q.min(0)-max(radii)*1.6; hi = Q.max(0)+max(radii)*1.6
    return [sculpt('tail', f, lo, hi, .0080, m, 3600, [(lambda P: P[:, 2]-1.02-.25*(P[:, 1]-.30), under)] if under else [])]
def bolt_body(L, Rp, prop='spanner'):
    G = {}; off = (0, 0, -.005)
    T = torso_field(hip=(.215, .195, .220, .385), chest=(.170, .150, .155, .595))
    B = [sculpt('torso', T, (-.32, -.3, .2), (.32, .3, .9), .0080, 'Fabric_White', 2200)]
    B += [hug('collar', T, .790, [(-.016, -.01), (-.012, .012), (.002, .018), (.016, .016), (.022, .006), (.022, -.01)], 'Fabric_White', 48, 0, .02)]
    oil = holes([(.06, -.19, .50), (-.10, -.18, .36), (.14, -.12, .24), (-.08, -.17, .16), (.12, .14, .45)], [.030, .022, .026, .020, .028])
    lg, tr = legs('Fabric_Oily', 'Fabric_Navy', 'Leather', w=1.0)
    for o in lg:
        if o.name.startswith('trousers'): R.recolour(o, lambda P: oil(P)+0*P[:, 0], [(oil, 'Oil_Stain')]) if False else None
    B += lg
    bib = overall_bib(T, True, w=.150, m='Fabric_Oily'); B.append(bib); B.append(overall_bib(T, False, z1=.56, w=.13, m='Fabric_Oily')); B += straps(T, 'Fabric_Oily', .115)
    B += [sphere('oil', 1, 'Oil_Stain', tuple(onto(grow(T, .016), [(x, -.4, z)], .001)[0]), (r, .004, r*.8)) for x, z, r in ((.07, .50, .026), (-.09, .38, .020), (.03, .58, .012))]
    B += [sphere('oil', 1, 'Oil_Stain', tuple(onto(tr, [(x, -.4, z)], .001)[0]), (r, .004, r*.8)) for x, z, r in ((.15, .17, .024), (-.12, .22, .018))]
    for s in (-1, 1): q = onto(T, [(s*.115, -.4, .630)], .030)[0]; B.append(button(q, Vector((s*.1, -1, .25)).normalized(), .017, 'Steel'))
    pc = onto(T, [(0, -.4, .52)], .026)[0]; B.append(put(sculpt('pocket', rbox((0, 0, 0), (.13, .10, .016), .010), (-.09, -.07, -.03), (.09, .07, .03), .004, 'Fabric_Navy', 260), frame(pc, (0, -1, .12), (1, 0, 0))))
    B += [put(o, frame(pc, (0, -1, .12), (1, 0, 0))) for o in (cyl('drv', .009, .09, 'Plastic_Red', (-.03, .030, .010), (0, 0, -6), n=8, bv=.002), cyl('drv', .004, .05, 'Steel', (-.033, .090, .010), (0, 0, -6), n=6, bv=.001))]
    rg = onto(tr, [(.17, .1, .23)], .012)[0]; B.append(put(R.thick(add_mesh('rag', [[(x, 0, -z+.012*math.sin(x*60+z*20)) for x in np.linspace(-.045, .045, 6)] for z in np.linspace(0, .16, 7)], 'Fabric_Red', closed=False, angle=70), .006), frame(rg, (1, .3, 0), (0, 0, 1))))
    G['Body'] = B
    G['Tail'] = bushy([(0, .14, .30), (0, .32, .30), (0, .45, .50), (0, .42, .78), (0, .32, .98), (0, .34, 1.14), (0, .46, 1.20)], [.075, .110, .140, .145, .125, .090, .030], 'Fur_Rust', 'Fur_Ginger')
    sl = dict(R0=.078, R1=.068, R2=.052, off=off)
    G['ArmL'], ML = limb2(1, L, 'Fabric_White', 'Fur_Rust', .30, 'Fabric_White', dict(palm='Fur_Brown'), **sl)
    G['ArmR'], MR = limb2(-1, Rp, 'Fabric_White', 'Fur_Rust', .30, 'Fabric_White', dict(palm='Fur_Brown'), **sl)
    if prop == 'spanner':
        w = wrench(.34)
        for o in w:
            for i, q in enumerate(o.data.materials):
                if q.name == 'Plastic_Red': o.data.materials[i] = mat('Plastic_Blue')
        G['ArmR'] += in_fist(MR, w, .06)
    return G, off
def bolt(ex={}, L=R.HIP, Rp=CARRY, prop='spanner'):
    B, off = bolt_body(L, Rp, prop); return character(BOLT_SP, BOLT, ex, Vector((0, .03, .80)), 1.04, B, shoulder(off), (0, .14, .30))

# ======================================================================================================
# Velvet -- sleek cat croupier
# ======================================================================================================
VELVET = dict(fur='Fur_Ink', dark='Fur_Ink', light='Fur_White', iris='Iris_Green', irisdeg=46, slit=.38, lid='Fur_Ink', browm='Fur_Mid', jaw='Fur_White', whiskm='Fur_White')
def velvet_paint(f, E, ER, st):
    light = lambda p: -U(.03, ell((0, 0, HZ-.112), (.110, 9, .086)), cap((.06, 0, .905), (.14, 0, .925), .070, .045))(wrap(p))
    return [(light, 'Fur_White')]
def velvet_ears(s, st):
    return flat_ear(s, [(.135, .045, 1.195), (.185, .055, 1.315), (.215, .060, 1.405)], [.080, .052, .006], 'Fur_Ink', 'Skin_Pink', 'Fur_Mid', 2.3, (0, 1, 0), .020, .0058, 900)
def velvet_extra(P, f, st, ex):
    P['Head'] += visor(f, (0, .03, 1.14), 24, 4, 'Plastic_Red', 'Enamel_Black', .14, 18, 66, 'Gold')
VELVET_SP = dict(skull=lambda st: gskull(head=(.250, .235, .225), hc=(0, .02, 1.045), cheek=((.135, -.05, .935), (.150, .138, .112)), snout=((0, -.13, 1.01), (0, -.270, .980), .066, .050),
                                        tufts=[([(.15, -.02, .935), (.27, -.02, .905), (.355, .01, .86)], [.070, .046, .003]), ([(.13, -.03, .89), (.22, -.03, .855), (.29, -.01, .80)], [.058, .040, .003])]),
                 eye=(.112, -.170, 1.052), er=.092, paint=velvet_paint, ears=velvet_ears, nose=lambda st: pnose((0, -.322, 1.000), .70, .70, 'Pink'), lid0=34, tilt0=6,
                 pads=lr(ell((.040, -.276, .935), (.070, .072, .052))), whiskers=WHISK, whiskdots=True, teeth='fang', extra=velvet_extra, tris=7400)
def velvet_body(L, Rp, prop='cards'):
    G = {}; lift = .05; off = (-.008, 0, lift-.005); up = Matrix.Translation((0, 0, lift))
    T0 = torso_field(hip=(.200, .180, .215, .395), chest=(.168, .148, .172, .615), neck=(.108, .095, .71, .83), sh=(.112, .705)); T = lambda P: T0(P-A3((0, 0, lift)))
    B = [sculpt('torso', T, (-.32, -.3, .24), (.32, .3, .95), .0080, 'Fabric_White', 2200)]
    V = vest(T0, 'Fabric_Red', .30, .74, .62, .014); V.data.transform(up); B.append(V)
    for z in (.35, .41, .47): q = onto(grow(T0, .014), [(.0, -.4, z)], .004)[0]; b = button(q+Vector((0, 0, lift)), Vector((0, -1, 0)), .012, 'Gold'); B.append(b)
    B += [put(o, up) for o in bowtie((0, -.128, .775), 'Enamel_Black', .9, 'Enamel_Black')]
    B.append(put(hug('collar', T0, .775, [(-.010, -.01), (-.006, .012), (.010, .022), (.028, .020), (.040, .006), (.040, -.01)], 'Fabric_White', 48, 0, .02), up))
    lg, tr = legs('Velvet', None, 'Enamel_Black', w=.95)
    for o in lg:
        if o.name.startswith('trousers'):
            for v in o.data.vertices: v.co.z = v.co.z*(1+lift/.30) if v.co.z < .30 else v.co.z+lift
    B += lg; G['Body'] = B
    G['Tail'] = [tube('tail', [(0, .15, .34), (.02, .32, .26), (.10, .46, .34), (.12, .52, .56), (.06, .50, .76), (-.02, .44, .84)], .04, 'Fur_Ink', 14, radii=[.050, .046, .042, .040, .036, .020], smooth_pts=6)]
    o = G['Tail'][0]; o.data.materials.append(mat('Fur_White'))
    for p in o.data.polygons:
        if (p.center-Vector((-.02, .44, .84))).length < .08: p.material_index = 1
    sl = dict(R0=.074, R1=.064, R2=.050, off=off, scale=1.10)
    G['ArmL'], ML = limb2(1, L, 'Fabric_White', 'Fur_Ink', 1.0, None, dict(palm='Fur_Ink'), cuffm='Fabric_White', **sl)
    G['ArmR'], MR = limb2(-1, Rp, 'Fabric_White', 'Fur_Ink', 1.0, None, dict(palm='Fur_Ink'), cuffm='Fabric_White', **sl)
    for k, side, p in (('ArmL', 1, L), ('ArmR', -1, Rp)):
        a = Vector((side*(p['pts'][1][0]+off[0]), p['pts'][1][1], p['pts'][1][2]+off[2])); b = Vector((side*(p['pts'][2][0]+off[0]), p['pts'][2][1], p['pts'][2][2]+off[2])); d = (b-a).normalized()
        G[k].append(put(torus('garter', .070, .008, 'Gold', n=28, k=6), frame(a.lerp(b, .35), d)))
    if prop == 'cards': G['ArmR'] += card_fan(MR @ Matrix.Translation((.046, -.074, .080)))
    return G, off, lift
def velvet(ex={}, L=R.HIP, Rp=R.COIN, prop='cards'):
    B, off, lift = velvet_body(L, Rp, prop); return character(VELVET_SP, VELVET, ex, Vector((0, .03, .83+lift)), .98, B, shoulder(off), (0, .15, .34))

# ======================================================================================================
# Pip & Squeak -- mouse twins, pneumatic-tube runners
# ======================================================================================================
MOUSE = dict(fur='Fur_Mouse', dark='Fur_Brown', light='Fur_Cream', iris='Iris_Brown', irisdeg=46, lid='Fur_Mouse', browm='Fur_Brown', jaw='Fur_Cream', whiskm='Fur_Cream')
def mouse_paint(f, E, ER, st):
    light = lambda p: -U(.03, ell((0, 0, HZ-.112), (.120, 9, .088)), cap((.06, 0, .905), (.18, 0, .925), .070, .045))(wrap(p))
    return [(light, 'Fur_Cream')]
def pillbox(m='Fabric_Blue', band='Gold', top='Plastic_Red', c=(.04, .0, 1.255), tilt=(-8, 14, 0)):
    M = Matrix.Translation(c) @ Euler([math.radians(a) for a in tilt]).to_matrix().to_4x4()
    P = [rev('pill', [(.150, .0), (.156, .010), (.156, .100), (.150, .110), (.0, .114)], m, 40), rev('pb', [(.157, .012), (.160, .014), (.160, .040), (.157, .042)], band, 40), lathe('pt', [(0, .114), (.03, .116), (.032, .122), (0, .126)], top, n=16)]
    P += [R.thick(add_mesh('peak', [[(r*math.sin(a), -r*math.cos(a), .012-.04*(r-.15)) for a in np.radians(np.linspace(-60, 60, 13))] for r in (.150, .175, .205)], 'Enamel_Black', closed=False, angle=50), .008)]
    P += [tube('chin', [(.15*math.cos(a), .15*math.sin(a)*.2-.0, -.01-.24*math.sin(a)) for a in np.linspace(0.05, math.pi-.05, 9)], .005, band, 5, smooth_pts=2)] if False else []
    return [put(o, M) for o in P]
def mouse_head_sp(cap_col, iris):
    return dict(skull=lambda st: gskull(head=(.252, .238, .238), hc=(0, .02, 1.05), cheek=((.13, -.05, .935), (.135, .132, .108)), snout=((0, -.14, 1.02), (0, -.335, .978), .066, .034)),
                eye=(.104, -.176, 1.062), er=.096, paint=mouse_paint, nose=lambda st: [sphere('nose', 1, 'Pink', (0, -.362, .986), (.030, .026, .026), u=20, v=14)], lid0=46,
                brow=([(.040, 1.168), (.080, 1.188), (.130, 1.190), (.190, 1.160)], [.011, .016, .015, .003]),
                ears=lambda s, st: round_ear(s, (.225, .055, 1.255), (.135, .028, .125), (-10, 30, 0), 'Fur_Mouse', 'Skin_Tail', None, .45, .74, .0065, 800),
                pads=lr(ell((.040, -.290, .935), (.064, .080, .050))), whiskers=WHISK, whiskdots=True, teeth='none',
                extra_teeth=lambda: [box('tooth', (.018, .010, .030), 'Tooth', (x, -.300, .885), (8, 0, 0), bv=.005) for x in (-.010, .010)],
                extra=lambda P, f, st, ex: P['Head'].extend(pillbox({'Plastic_Red': 'Fabric_Red', 'Plastic_Yellow': 'Fabric_Mustard'}.get(cap_col, 'Fabric_Blue'), 'Gold', cap_col)), tris=7000)
def mouse_body(L, Rp, prop, scarf):
    G = {}; off = (0, 0, -.005)
    T = torso_field(hip=(.205, .190, .215, .385), chest=(.165, .148, .155, .595))
    B = [sculpt('torso', T, (-.32, -.3, .2), (.32, .3, .9), .0080, 'Fabric_Blue', 2200, [(lambda P: .010-np.abs(P[:, 0]-.02)*(P[:, 1] < -.05), 'Fabric_Navy')])]
    B += [hug('collar', T, .795, [(-.016, -.01), (-.012, .014), (.006, .024), (.022, .020), (.028, .006), (.026, -.01)], 'Fabric_Navy', 48, 0, .02), hug('piping', T, .775, [(-.004, .006), (-.004, .016), (.004, .016), (.004, .006)], 'Gold', 48)]
    for x in (-.055, .085):
        for z in (.40, .49, .58, .67): q = onto(T, [(x, -.4, z)], .004)[0]; B.append(button(q, Vector((x*1.2, -1, 0)).normalized(), .013, 'Brass'))
    B += [hug('belt', T, .330, [(-.020, -.01), (-.020, .010), (.020, .010), (.020, -.01)], 'Leather_Brown', 56)]
    B += [prism('bk', rrect(.050, .040, .008, 2), .010, 'Brass', (0, -.205, .330), bv=.002, seg=1, holes=[rrect(.030, .020, .004, 2)])]
    st_ = onto(T, [(-.13, -.10, .74), (-.06, -.17, .62), (.06, -.19, .48), (.16, -.14, .36), (.22, -.04, .30)], .012); B.append(tube('sling', st_, .013, 'Leather_Brown', 8, smooth_pts=3))
    st2 = onto(T, [(-.13, .10, .74), (-.02, .17, .60), (.12, .17, .44), (.22, .06, .31)], .012); B.append(tube('sling', st2, .013, 'Leather_Brown', 8, smooth_pts=3))
    sp = Vector((.250, -.02, .27)); B += [put(sculpt('satchel', rbox((0, 0, 0), (.06, .17, .14), .018), (-.06, -.11, -.09), (.06, .11, .09), .004, 'Leather_Brown', 400), Matrix.Translation(sp)), box('flap', (.066, .175, .07), 'Leather', tuple(sp+Vector((0, 0, .045))), (0, 0, 0), bv=.012), button(sp+Vector((.034, 0, .02)), Vector((1, 0, 0)), .010, 'Brass')]
    B += [hug('scarf', T, .800, [(-.016, -.02), (-.016, .018), (.000, .032), (.020, .030), (.028, .014), (.030, -.02)], scarf, 40), put(sculpt('knot', ell((0, 0, 0), (.030, .022, .026)), (-.05, -.05, -.05), (.05, .05, .05), .003, scarf, 160), Matrix.Translation((.04, -.165, .775)))]
    B += [put(R.thick(add_mesh('sct', [[(x*(1-.4*v), 0, -v*.10) for x in np.linspace(-.022, .022, 5)] for v in np.linspace(0, 1, 5)], scarf, closed=False, angle=70), .007), frame((.05+k*.02, -.180, .765), (0, -1, .2), (1, 0, 0)) @ Matrix.Rotation(math.radians(-20+40*k), 4, 'Y')) for k in (0, 1)]
    lg, tr = legs('Fabric_Navy', None, 'Leather', w=.95); B += lg; G['Body'] = B
    G['Tail'] = [tube('tail', [(0, .15, .30), (.04, .32, .18), (.15, .46, .14), (.26, .48, .24), (.24, .40, .36), (.17, .40, .40)], .02, 'Skin_Tail', 10, radii=[.034, .026, .020, .014, .010, .004], smooth_pts=6)]
    sl = dict(R0=.078, R1=.068, R2=.052, off=off)
    G['ArmL'], ML = limb2(1, L, 'Fabric_Blue', 'Fur_Mouse', 1.0, None, dict(palm='Skin_Tail'), cuffm='Fabric_Navy', **sl)
    G['ArmR'], MR = limb2(-1, Rp, 'Fabric_Blue', 'Fur_Mouse', 1.0, None, dict(palm='Skin_Tail'), cuffm='Fabric_Navy', **sl)
    if prop == 'capsule': G['ArmR'] += in_fist(MR, capsule(), 0)
    return G, off
def twin(ex, L, Rp, prop, cap_col, scarf, iris):
    sp = mouse_head_sp(cap_col, iris); st = dict(MOUSE, iris=iris); B, off = mouse_body(L, Rp, prop, scarf); return character(sp, st, ex, Vector((0, .03, .80)), 1.10, B, shoulder(off))
TWINS = {'_A': dict(cap_col='Plastic_Red', scarf='Fabric_Red', iris='Iris_Brown', dx=-.34, yaw=12), '_B': dict(cap_col='Plastic_Yellow', scarf='Fabric_Mustard', iris='Iris_Brown', dx=.34, yaw=-12)}

# ======================================================================================================
# registry, assembly, portraits
# ======================================================================================================
def finish(G, piv, aux, fuse_map=None, q=24, suffix=''):
    o = {k: join(v, k+suffix) for k, v in G.items() if v}
    for k in o:
        if fuse_map and k in fuse_map: fuse(o[k], **fuse_map[k])
    if 'Body' in o: bake_ao([o['Body']], .20, q, ground=0)
    bake_ao([o['Head']], .14, q); me = o['Head'].data; c = me.color_attributes[0].data; E = aux['eyeL']; er = aux['er']
    for l in me.loops:
        p = A3(me.vertices[l.vertex_index].co); d = np.linalg.norm(A3((abs(p[0]), p[1], p[2]))-E)
        if d < er*1.5: v = c[l.index].color_srgb; c[l.index].color_srgb = (max(v[0], .70), v[1], v[2], 1)
    for k in o:
        if k not in ('Body', 'Head'): bake_ao([o[k]], {'Tail': .12, 'ArmL': .10, 'ArmR': .10, 'Jaw': .05}.get(k, .03), q)
    for k, p in piv.items():
        if k in o: o[k].data.transform(Matrix.Translation(-Vector(p))); o[k].location = p
    for k in ('BrowL', 'BrowR'):
        if k in o: v = o[k].data.vertices; c = sum((p.co for p in v), Vector())/len(v); o[k].data.transform(Matrix.Translation(-c)); o[k].location = c
    bpy.context.view_layer.update(); return {k+suffix: v for k, v in o.items()}

FUSE = {'Body': dict(Chrome='Steel', Ink='Leather', Rubber='Leather', BrassDark='Brass'), 'Head': dict(SteelDark='Ink')}
def dime_(ex={}, L=DCANE, Rp=R.DOWN, prop='cane'): return dime(ex, L, Rp, prop)
CAST = {
 'penny':  dict(fn=penny, size=.84, file='Penny', moods=('smile', 'talk', 'sly', 'wow', 'angry', 'sad'),
                arms={'smile': dict(L=R.HIP, Rp=CARRY), 'talk': dict(L=R.POINT, Rp=CARRY), 'wow': dict(L=R.CHEEK, Rp=R.CHEEK, prop=None), 'sly': dict(L=R.HIP, Rp=CARRY), 'sad': dict(L=R.CLASP, Rp=R.CLASP, prop=None), 'angry': dict(L=R.FIST, Rp=CARRY)}),
 'dime':   dict(fn=dime, size=.92, file='OldDime', moods=('smile', 'talk', 'sly', 'wow', 'angry', 'sad'), tearpos=(.150, -.268, .955),
                arms={'smile': dict(Rp=R.DOWN), 'talk': dict(Rp=R.POINT), 'sly': dict(Rp=R.COIN, prop='cane+coin'), 'wow': dict(L=R.CHEEK, Rp=R.CHEEK, prop=None), 'angry': dict(Rp=R.FIST), 'sad': dict(L=R.CLASP, Rp=R.CLASP, prop=None)}),
 'tater':  dict(fn=tater, size=.90, file='Tater', moods=('smile', 'talk', 'wow'), arms={'talk': dict(L=R.POINT), 'wow': dict(L=R.CHEEK, Rp=R.CHEEK, prop=None)}, frame=dict(zoom=1.06)),
 'quill':  dict(fn=quill, size=.82, file='Quill', moods=('smile', 'talk', 'wow'), arms={'talk': dict(L=R.POINT), 'wow': dict(L=R.CHEEK, Rp=R.CHEEK, prop=None)}, frame=dict(zoom=1.06)),
 'mops':   dict(fn=mops, size=.96, file='Mops', moods=('smile', 'talk', 'wow'), arms={'talk': dict(L=R.POINT, Rp=R.DOWN, prop=None), 'wow': dict(L=R.CHEEK, Rp=R.CHEEK, prop=None)}, frame=dict(zoom=1.22, shift=(0, 0, .09))),
 'bolt':   dict(fn=bolt, size=.80, file='Bolt', moods=('smile', 'talk', 'wow'), arms={'talk': dict(L=R.POINT), 'wow': dict(L=R.CHEEK, Rp=R.CHEEK, prop=None)}, frame=dict(zoom=1.08, shift=(0, 0, .02))),
 'velvet': dict(fn=velvet, size=.98, file='Velvet', moods=('smile', 'talk', 'wow'), arms={'talk': dict(L=R.POINT, Rp=R.COIN), 'wow': dict(L=R.CHEEK, Rp=R.CHEEK, prop=None)}, frame=dict(zoom=1.04)),
 'pip':    dict(fn=None, size=.52, file='PipSqueak', moods=('smile', 'talk', 'wow'), twins=True,
                arms={'smile': ({}, dict(Rp=SALUTE, prop=None)), 'talk': (dict(L=R.POINT), dict(Rp=SALUTE, prop=None)), 'wow': (dict(L=R.CHEEK, Rp=R.CHEEK, prop=None), dict(L=R.CHEEK, Rp=R.CHEEK, prop=None))}),
}
def make(who, ex={}, arms={}, q=24):
    c = CAST[who]; k = c['size']
    if c.get('twins'):
        o = {}; hms = []
        for i, (sfx, t) in enumerate(TWINS.items()):
            a = dict(L=R.HIP, Rp=CARRY, prop='capsule'); a.update(arms[i] if arms else ({}, dict(Rp=SALUTE, prop=None))[i])
            G, piv, Mh, aux = twin(ex, a['L'], a['Rp'], a['prop'], t['cap_col'], t['scarf'], t['iris']); oo = finish(G, piv, aux, FUSE, q, sfx); scale_all(oo, k)
            M = Matrix.Translation((t['dx'], 0, 0)) @ Matrix.Rotation(math.radians(t['yaw']), 4, 'Z')
            for v in oo.values(): v.data.transform(Matrix.Rotation(math.radians(t['yaw']), 4, 'Z')); v.location = M @ v.location
            bpy.context.view_layer.update(); o.update(oo); hms.append(M @ Matrix.Scale(k, 4) @ Mh)
        return o, hms
    G, piv, Mh, aux = c['fn'](ex, **arms); o = finish(G, piv, aux, FUSE, q); scale_all(o, k); return o, Matrix.Scale(k, 4) @ Mh

def sheet(name, o, look, d, size=(800, 800), lens=85, views=((0, 0), (-38, 8), (70, 8), (180, 10))):
    for i, (az, el) in enumerate(views):
        a, e = math.radians(az), math.radians(el); c = Vector(look)+Vector((-math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))*d; preview(f'{OUT}/{name}_{i}.png', c, look, lens, size)

def tear(o, hm, pos, sfx=''):
    E = Vector(pos); t = join([sphere('tear', .011, 'Gem_Clear', tuple(E), (1, .8, 1.15), u=20, v=14), cyl('tt', .0095, .020, 'Gem_Clear', tuple(E+Vector((0, 0, .016))), bv=0, n=20, r2=.001)], 'Tear'); t.data.transform(hm); t.parent = o['Head'+sfx]; t.matrix_parent_inverse = o['Head'+sfx].matrix_world.inverted()
def mood_shot(who, mood, path, q=4.0, spp=96, size=720):
    R.QUALITY = q; reset(); c = CAST[who]; ex, p = MOODS[mood]; ex = dict(ex); ex.update(c.get('ex', {}).get(mood, {}))
    o, hm = make(who, ex, c['arms'].get(mood, {}))
    if c.get('twins'):
        for i, sfx in enumerate(TWINS): rig2(o, sfx); act(o, p, sfx, c['size']*1.10)
        look = (hm[0] @ NLOOK + hm[1] @ NLOOK)/2+Vector((0, 0, .045)); s = hm[0].to_scale()[0]; cam = look+(NCAM-NLOOK)*s*1.88+Vector((.10, 0, .02))
        R.detail(); R.studio(path, tuple(cam), tuple(look), 88, (size, size), spp)
    else:
        rig2(o); act(o, p, '', hm.to_scale()[0])
        if mood == 'sad': tear(o, hm, c.get('tearpos', (.168, -.270, .960)))
        bpy.context.view_layer.update(); portrait(path, o, hm, q, spp, size, **c.get('frame', {}))
    R.QUALITY = 1.0


# ======================================================================================================
# AUDIT -- the Mint's machine: a hanging art-deco counting engine with one enormous lens eye
# ======================================================================================================
AE = Vector((0, -.56, 2.30)); AR = .60      # eye centre and radius
def yrev(name, prof, m, n=64, loc=(0, 0, 0), fn=None, angle=50):
    """Lathe about the Y axis (profile: (radius, y))."""
    o = rev(name, [(r, y) for r, y in prof], m, n, fn, angle=angle); o.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X')); o.data.transform(Matrix.Translation(loc)); return o
def deco_fin(r0, r1, w0, w1, a, y0, y1, m='Brass'):
    o = prism('fin', [(-w0/2, r0), (w0/2, r0), (w1/2, r1), (0, r1+.05), (-w1/2, r1)], y1-y0, m, bv=.012, seg=2)
    o.data.transform(Matrix.Translation((0, (y0+y1)/2, 0))); o.data.transform(Matrix.Rotation(-a, 4, 'Y')); o.data.transform(Matrix.Translation((0, 0, AE.z))); return o
def dial(i, a, rr=1.02, r=.165):
    c = Vector((AE.x+rr*math.sin(a), -.80, AE.z+rr*math.cos(a))); F = Matrix.Translation(c) @ Matrix.Rotation(math.radians(90), 4, 'X')
    face = [lathe('dface', [(0, 0), (r*.92, 0), (r*.92, -.010)], 'Paper', n=40)]
    face += [xform(text(str(k), r*.30, .006, 'Ink', 0), (r*.66*math.sin(2*math.pi*k/10), r*.66*math.cos(2*math.pi*k/10), .004), (-90, 0, 0)) for k in range(10)]
    for o in face[1:]: o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); o.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X'))
    face += [put(box('tick', (r*.035, .006, r*.10), 'Ink', (0, 0, r*.86), bv=0), Matrix.Rotation(2*math.pi*k/40, 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'X')) for k in range(40) if k % 4][:0]
    face += [lathe('hub', [(0, .030), (.030, .028), (.036, .010), (.036, 0)], 'Brass', n=16), xform(prism('needle', [(-.012, -.03), (.012, -.03), (.004, r*.80), (0, r*.86), (-.004, r*.80)], .008, 'Plastic_Red', bv=0), (0, .014, 0), (0, 0, 0))]
    face[-1].data.transform(Matrix.Rotation(math.radians(-90), 4, 'X'))
    o = join([put(q, F) for q in face], f'Dial{i}'); rim = put(lathe('drim', [(r*.90, -.03), (r*1.10, -.03), (r*1.14, .0), (r*1.08, .025), (r*.94, .022)], 'Brass', n=40), F)
    return o, rim, c
def audit_build(look=(0, 0), lid=0., pupil=1.0, iris='Glow_Teal', spins=None, cheek=False):
    G = {'Audit': [], 'Eye': [], 'Iris': [], 'Pupil': [], 'Lid': []}; A = G['Audit']
    # drum: black marble disc with a stepped brass bezel and the eye socket
    A.append(yrev('drum', [(.66, -.62), (1.18, -.62), (1.20, -.60), (1.20, .30), (.6, .40), (.001, .42)], 'Marble_Black', 96))
    A.append(yrev('bezel', [(1.17, -.58), (1.30, -.60), (1.34, -.66), (1.34, -.70), (1.28, -.74), (1.22, -.72), (1.17, -.66)], 'Brass', 96))
    A.append(yrev('step', [(.68, -.60), (.80, -.64), (.86, -.70), (.84, -.74), (.78, -.75), (.72, -.72)], 'Brass', 80))
    A.append(yrev('step2', [(.86, -.62), (.94, -.63), (.95, -.66), (.92, -.68), (.86, -.67)], 'BrassDark', 80))
    A.append(yrev('sock', [(.64, -.20), (.665, -.62), (.70, -.66)], 'Iron', 64))
    A += [yrev('ring', [(r, -.62), (r+.012, -.63), (r+.012, -.635), (r, -.64)], 'Brass', 96) for r in (1.06, 1.12)]
    for i in range(36):       # marquee bulbs round the rim
        t = 2*math.pi*i/36; p = Vector((1.27*math.sin(t), -.73, AE.z+1.27*math.cos(t))); A.append(put(lathe('bulb', [(.026, 0), (.028, .016), (.018, .034), (0, .038)], 'Glow_Amber', n=10), Matrix.Translation(p) @ Matrix.Rotation(math.radians(90), 4, 'X')))
    for o in A[:7]: o.data.transform(Matrix.Translation((0, 0, AE.z)))
    # sunburst of fins behind the drum
    for i in range(32):
        a = 2*math.pi*(i+.5)/32; L = 1.78 if i % 2 else 1.55; A.append(deco_fin(1.15, L, .16, .07 if i % 2 else .09, a, -.10+(.04 if i % 2 else 0), .16, 'Brass' if i % 2 else 'BrassDark'))
    A.append(yrev('back', [(.001, .44), (1.0, .40), (1.18, .30)], 'Marble_Black', 64, (0, 0, AE.z)))
    for i in range(8):       # brass meridians on the back
        t = 2*math.pi*i/8; A.append(tube('mer', [(math.sin(t)*r, y, AE.z+math.cos(t)*r) for r, y in ((1.19, .10), (1.15, .32), (.90, .415), (.50, .445), (.12, .455))], .022, 'Brass', 8, smooth_pts=3))
    A.append(yrev('boss', [(.001, .50), (.16, .49), (.20, .46), (.20, .42)], 'Brass', 32, (0, 0, AE.z)))
    # crown: stepped ziggurat, ceiling rose and cables
    z = AE.z+1.12
    for w, d, h, m in ((1.02, .78, .22, 'Marble_Black'), (.72, .60, .17, 'Marble_Black'), (.46, .44, .14, 'Marble_Black')):
        A += [box('zig', (w, d, h), m, (0, -.06, z+h/2), bv=.03), box('zt', (w+.05, d+.05, .045), 'Brass', (0, -.06, z+h-.010), bv=.012)]; z += h
    A += [yrev('rose', [(.001, .0), (.32, .0), (.36, .04), (.30, .08), (.12, .10), (.001, .10)], 'Brass', 48, (0, 0, 0))]; A[-1].data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); A[-1].data.transform(Matrix.Translation((0, -.06, z)))
    for x, y, k in ((-.30, -.20, 1), (.30, -.18, -1), (-.16, .16, 1), (.18, .20, -1), (0, .02, 0)):
        A.append(tube('cable', [(x*.8, y*.6-.06, z-.30), (x*1.1, y-.06, z+.10), (x*1.5+k*.10, y*1.3-.06, z+.32), (x*1.7+k*.08, y*1.5-.06, z+.50)], .05, 'Rubber', 10, smooth_pts=4))
        A.append(lathe('cl', [(.065, 0), (.065, .07), (.055, .08)], 'Brass', (x*1.1, y-.06, z+.12), n=14))
    A.append(yrev('ceil', [(.001, .0), (.62, .0), (.62, .06), (.001, .06)], 'Iron', 48)); A[-1].data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); A[-1].data.transform(Matrix.Translation((0, -.06, z+.50)))
    # finial below: inverted steps, a ticker-tape slot spilling paper and a pendant lamp
    z = AE.z-1.10
    for w, d, h in ((.86, .70, .20), (.56, .52, .16), (.32, .34, .14)):
        A += [box('fin', (w, d, h), 'Marble_Black', (0, -.06, z-h/2), bv=.03), box('ft', (w+.05, d+.05, .040), 'Brass', (0, -.06, z-.012), bv=.012)]; z -= h
    A += [lathe('pend', [(.001, z), (.10, z), (.12, z-.06), (.06, z-.20), (.001, z-.34)], 'Brass', n=32), lathe('plamp', [(.05, z-.18), (.07, z-.24), (.04, z-.31), (.001, z-.33)], 'Glow_Amber', n=20)]
    zs = AE.z-1.30; A.append(box('slot', (.36, .06, .04), 'Iron', (0, -.42, zs), bv=.01))
    rows = [[(x, -.43-.10*math.sin(t*1.3)-.05*t, zs-.02-.16*t) for x in (-.13, .13)] for t in np.linspace(0, 4.2, 22)]
    A.append(R.thick(add_mesh('tape', rows, 'Paper', closed=False, angle=70), .006))
    # speaker grilles either side
    for s in (-1, 1):
        g = [box('spk', (.16, .34, .66), 'Marble_Black', (s*1.30, -.08, AE.z), bv=.05)] + [box('bar', (.03, .30, .60), 'Brass', (s*1.385, -.08+k*.055, AE.z), bv=.008) for k in range(-2, 3)] + [box('cap', (.20, .38, .05), 'Brass', (s*1.30, -.08, AE.z+v*.33), bv=.015) for v in (-1, 1)]
        A += g
    # brow hood: a deco eyebrow plate over the eye (fixed)
    A.append(put(R.thick(add_mesh('hood', [[(r*math.cos(t), -.74-.05*(r-.70)/.25, AE.z+r*math.sin(t)) for t in np.linspace(math.radians(25), math.radians(155), 25)] for r in (.70, .80, .90, .95)], 'Brass', closed=False, angle=40), .05), Matrix()))
    # name plate
    A += [box('plate', (.80, .04, .16), 'Brass', (0, -.72, AE.z-.86), bv=.015), xform(text('A·U·D·I·T', .085, .016, 'Enamel_Black', 0), (0, -.748, AE.z-.86))]
    # dials (spinning) in brass rims
    D = {}
    for i in range(8):
        a = 2*math.pi*(i+.5)/8; o, rim, c = dial(i, a); A.append(rim); D[f'Dial{i}'] = (o, c)
        if spins: o.data.transform(Matrix.Translation(-c)); o.data.transform(Matrix.Rotation(math.radians(spins[i]), 4, 'Y')); o.data.transform(Matrix.Translation(c))
    # the eye: a lens barrel (Eye) with glowing aperture (Iris), pupil and a brass shutter lid
    E = G['Eye']; E += [yrev('ball', [(.001, .62), (.30, .54), (.52, .32), (.60, .0), (.52, -.30), (.42, -.42)], 'Iron', 64), yrev('barrel', [(.42, -.40), (.54, -.44), (.56, -.50), (.52, -.52), (.46, -.50)], 'Brass', 64)]
    E += [yrev('lensrim', [(.46, -.50), (.44, -.53), (.40, -.535), (.38, -.52)], 'Chrome', 64)]
    E += [yrev('glint', [(.055, -.530), (.001, -.536)], 'Eye_White', 16, (-.15, 0, .17)), yrev('glint', [(.025, -.530), (.001, -.536)], 'Eye_White', 12, (.13, 0, -.12))]
    I = G['Iris']; I += [yrev('iris', [(.42, -.46), (.30, -.485), (.20, -.495), (.16, -.50)], iris, 64)]
    for k in range(12): a = 2*math.pi*k/12; I.append(put(box('blade', (.010, .012, .22), 'Iron', (0, 0, 0), bv=0), Matrix.Translation((0, -.49, 0)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((.06, 0, .30)) @ Matrix.Rotation(math.radians(28), 4, 'Y')))
    Pp = G['Pupil']; Pp += [yrev('pupil', [(.165*pupil, -.495), (.10*pupil, -.508), (.001, -.512)], 'Eye_Pupil', 48), yrev('pring', [(.175*pupil, -.494), (.165*pupil, -.499)], iris, 48)]
    for k in ('Eye', 'Iris', 'Pupil'):
        for o in G[k]: o.data.transform(Matrix.Translation(AE))
    # lid: brass shutter shell, hinged on X through the eye centre; rests folded up into the hood
    rows = []
    for e in np.linspace(0, 1, 9):
        el = math.radians(20+110*e); rows.append([(AR*1.10*math.cos(t)*math.cos(el)*0+AR*1.10*math.cos(t), -AR*1.10*math.sin(t)*math.cos(el), AR*1.10*math.sin(t)*math.sin(el)) for t in np.linspace(math.radians(5), math.radians(175), 25)])
    lo = R.thick(add_mesh('lid', rows, 'Brass', closed=False, angle=40), .035); L = [lo, tube('lidlip', [Vector(p) for p in rows[0]], .030, 'BrassDark', 8, smooth_pts=2)]
    for o in L: o.data.transform(Matrix.Rotation(math.radians(lid), 4, 'X')); o.data.transform(Matrix.Translation(AE))
    G['Lid'] = L
    if cheek:      # portrait only: a happy lower shutter
        c = put(R.thick(add_mesh('cheek', [[(AR*1.08*math.cos(t), -AR*1.08*math.sin(t)*math.cos(math.radians(el)), -AR*1.08*math.sin(t)*math.sin(math.radians(el))) for t in np.linspace(math.radians(10), math.radians(170), 25)] for el in np.linspace(8, 70, 7)], 'Brass', closed=False, angle=40), .03), Matrix.Translation(AE)); G['Audit'].append(c)
    for k in ('Eye', 'Iris', 'Pupil'):
        for o in G[k]: o.data.transform(Matrix.Translation(-AE)); o.data.transform(Euler((math.radians(look[1]), 0, math.radians(look[0]))).to_matrix().to_4x4()); o.data.transform(Matrix.Translation(AE))
    return G, D
def audit_make(**kw):
    G, D = audit_build(**kw); o = {k: join(v, k) for k, v in G.items() if v}
    for k, (d, c) in D.items(): o[k] = d
    bake_ao([o['Audit']], .45, 16)
    for k in o:
        if k != 'Audit': bake_ao([o[k]], .10, 10)
    for k in ('Eye', 'Lid'): o[k].data.transform(Matrix.Translation(-AE)); o[k].location = AE
    for k in ('Iris', 'Pupil'): c = Vector((AE.x, AE.y-.49, AE.z)); o[k].data.transform(Matrix.Translation(-c)); o[k].location = c
    for k, (d, c) in D.items(): o[k].data.transform(Matrix.Translation(-c)); o[k].location = c
    bpy.context.view_layer.update(); return o
AUDIT_MOODS = {'talk': dict(look=(-6, 2), lid=-8, pupil=1.0), 'angry': dict(look=(4, -3), lid=-48, pupil=.62, iris='Glow_Red'), 'smile': dict(look=(3, 4), lid=-22, pupil=1.18, cheek=True)}
def audit_portrait(mood, path, spp=96, size=720):
    reset(); a = AUDIT_MOODS[mood]; rnd = np.random.default_rng(len(mood)); o = audit_make(spins=list(rnd.uniform(0, 360, 8)), **a)
    if mood == 'angry':
        o['Lid'].rotation_euler.y = math.radians(-9)
        for m in bpy.data.materials:
            if m.name == 'Glow_Amber': m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = srgb('#FF4A30')
    for m in bpy.data.materials:
        if m.name.startswith('Glow'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.2 if 'Amber' in m.name else 4.0
    bpy.context.view_layer.update(); R.detail(); R.studio(path, (-1.55, -8.6, 1.75), (0, -.4, 2.22), 88, (size, size), spp)

if __name__ == '__main__':
    WHO = [w for w in os.environ.get('WHO', '').split(',') if w] or list(CAST); V = os.environ.get('VIEW', ''); ONLY = [w for w in os.environ.get('ONLY', '').split(',') if w]
    UI = R.UI; VIEWS = [tuple(float(x) for x in v.split(':')) for v in os.environ.get('VIEWS', '').split(',') if v]
    if 'audit' in WHO:
        WHO.remove('audit')
        if V == 'mood':
            for m in (ONLY or AUDIT_MOODS): audit_portrait(m, f'{OUT}/audit_{m}.png', 24, 560)
        elif V:
            reset(); o = audit_make(); n = {k: tris(v) for k, v in o.items()}; print('audit TRIS', n, sum(n.values()), 'HEIGHT', round(height(o), 3))
            sheet('audit', o, (0, -.3, 2.2), 11, (800, 900), views=VIEWS or ((0, 0), (-38, -8), (75, 0), (180, 0)))
        else:
            reset(); o = audit_make(); export('Audit', list(o.values()), 'Props')
            for k in o: print('ORIGIN audit', k, tuple(round(v, 4) for v in o[k].location), tris(o[k]))
            for m in AUDIT_MOODS: audit_portrait(m, f'{UI}/audit_{m}.png')
    for who in WHO:
        c = CAST[who]
        if V == 'mood':
            for m in (ONLY or c['moods']): mood_shot(who, m, f'{OUT}/{who}_{m}.png', 1.5, 24, 560)
            continue
        reset(); o, hm = make(who); n = {k: tris(v) for k, v in o.items()}; print(who, 'TRIS', n, sum(n.values()), 'HEIGHT', round(height(o), 3))
        if V == 'body': [rig2(o, s_) for s_ in (TWINS if c.get('twins') else [''])]; hh = height(o); sheet(who, o, (0, 0, hh*.48), hh*2.9*(1.3 if c.get('twins') else 1), (800, 800), views=VIEWS or ((0, 0), (-38, 8), (70, 8), (180, 10)))
        elif V == 'face':
            if isinstance(hm, list): hm = hm[0]
            [rig2(o, s_) for s_ in (TWINS if c.get('twins') else [''])]; f = hm @ Vector((0, -.05, 1.06)); sheet(who, o, tuple(f), 2.0*hm.to_scale()[0], (800, 700), views=VIEWS or ((0, 0), (-38, 12), (40, 4), (85, 0)))
        elif not V:
            export(c['file'], list(o.values()), 'Cast')
            for k in o: print('ORIGIN', who, k, tuple(round(v, 4) for v in o[k].location), tris(o[k]))
            for m in c['moods']: mood_shot(who, m, f"{UI}/{c.get('portrait', who)}_{m}.png")
