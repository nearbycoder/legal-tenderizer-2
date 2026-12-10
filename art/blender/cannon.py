"""The Money Cannon: first-person tool for the Paws pillar. Built on the Vacuum's frame so it fits the same hand rig:
origin = rear top handle grip, barrel along -Y on the axis z = -.135, left-hand foregrip where the Vacuum's is,
muzzle at (0, -.60, -.135) (ViewModel's Vacuum nozzle sits at (0, -.55, -.12)). The player sees the left flank (+X) and the tail.
Objects: Cannon (body), Cannon_Drum (revolving magazine, spins about the barrel axis), Cannon_Led (emissive), Muzzle (bore disc at the tip).
Run: blender -b --factory-startup -P art/blender/cannon.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
import pal_machines  # noqa: F401

AZ = -.135
def L(prof, m, n=36, ang=40, name='c'): return lathe(name, [(r, f) for r, f in prof], m, (0, 0, AZ), (90, 0, 0), n, angle=ang)      # (radius, forward)
def S(a, f, r=0): return Vector((r*math.cos(rad(a)), -f, AZ+r*math.sin(rad(a))))                                                    # a = 0 is the player's side (+X), 90 is up

if want('Cannon'):
    reset(); P, D, LED, MZ = [], [], [], []; R_ = random.Random(6); CO, CR, CD = 'Enamel_Coral', 'Enamel_Cream', 'Enamel_CoralDark'
    # ---- tail: domed brass cap with the intake port, coral compressor housing, louvres
    P += [L([(0, -.214), (.030, -.213), (.060, -.205), (.085, -.190), (.100, -.176), (.104, -.168)], 'Brass', 40), L([(.104, -.168), (.112, -.160), (.1165, -.140), (.1165, -.010), (.1165, .120), (.113, .160), (.104, .172)], CO, 48)]
    P += [L([(.1165, z-.006), (.1200, z-.004), (.1205, z), (.1200, z+.004), (.1165, z+.006)], 'Gold', 48) for z in (-.150, .150)]
    P += [L([(.1168, -.118), (.1174, -.116), (.1174, .104), (.1168, .106)], CO, 48, name='sh')]; stripes(P[-1], 48, lambda i: i % 12 in (5, 6), CR)
    for k in range(5): P.append(xform(box('lv', (.006, .060, .010), 'Gunmetal', (0, 0, 0), bv=.003, seg=1), S(-34+7*k, -.02, .1172), (0, 34-7*k, 0)))
    P += [L([(0, -.222), (.024, -.222), (.028, -.214), (.028, -.205)], 'Gunmetal', 20)]
    for i in range(8):     # cast ribs on the tail dome, rivets round its rim
        a = TAU*(i+.5)/8; P.append(tube('cr', [(r*math.cos(a), -f+.0, AZ+r*math.sin(a)) for r, f in ((.034, -.214), (.062, -.206), (.087, -.192), (.103, -.172))], .0045, 'Gold', 5, smooth_pts=2))
    P += [rivet(.004, S(360*i/16+11, -.163, .1085), (math.cos(rad(360*i/16+11)), .5, math.sin(rad(360*i/16+11))), 'Gold', 6) for i in range(16)]
    # intake hose: brass elbow off the cap, corrugated hose dropping away behind the hand
    P += [tube('ie', [(0, .214, AZ), (0, .236, AZ-.004), (0, .252, AZ-.030), (0, .256, AZ-.060)], .026, 'Brass', 16, smooth_pts=3), lathe('iec', [(.024, -.006), (.034, -.006), (.036, 0), (.034, .006), (.024, .006)], 'Gold', (0, .256, AZ-.060), (0, 0, 0), 20)]
    P += [hose('ih', [(0, .256, AZ-.064), (0, .262, AZ-.14), (.01, .29, -.38), (.03, .34, -.58), (.05, .40, -.80)], .030, 'Rubber', 22, .16, 12)]
    P += [L([(.1166, -.050), (.1200, -.048), (.1205, -.030), (.1200, -.012), (.1166, -.010)], 'LeatherTan', 40)]     # leather wrap under the palm
    # ---- carry handle and trigger, same frame as the Vacuum so the right hand grips it the same way
    H = [(0, .068, -.030), (0, .070, -.006), (0, .058, .012), (0, .030, .0205), (0, -.005, .0225), (0, -.045, .0215), (0, -.090, .013), (0, -.130, -.008), (0, -.146, -.031)]
    P.append(tube('hd', H, .010, 'Brass', 12, smooth_pts=3, radii=[.0125, .0115, .0105, .0100, .0100, .0100, .0105, .0115, .0125]))
    P.append(hose('hg', [(0, .050, .0150), (0, .028, .0208), (0, -.005, .0225), (0, -.040, .0218), (0, -.064, .0188)], .0150, 'Rubber', 8, .10, 11, taper=lambda t: 1-.10*abs(2*t-1)**4))
    P += [torus('hc', .0135, .0030, 'Gold', p, r, 12, 5) for p, r in (((0, .0525, .0142), (58, 0, 0)), ((0, -.0675, .0182), (102, 0, 0)))]
    P += [box('ft', (.034, .040, .012), 'Brass', (0, .072, -.0225), (-4, 0, 0), .005, 2), box('ff', (.032, .026, .016), 'Brass', (0, -.1485, -.0285), bv=.005, seg=2)]+[screw(.0042, (s*.011, .078, -.0165), (0, 0, 1), 'Steel', n=8) for s in (-1, 1)]
    P.append(tube('tr', [(0, -.062, .012), (0, -.072, .000), (0, -.068, -.012), (0, -.058, -.018)], .0048, CO, 7, smooth_pts=2, radii=[.0052, .0056, .0052, .0040]))
    # ---- instruments on the player's side: pressure gauge, name plate, LED ladder
    d = Vector((.78, .46, .34)).normalized(); gp = S(8, -.103, .117); P += dial(.032, gp+d*.016, d, roll=0, needle=-20, depth=.032)
    g = text('PAYDAY', .019, .004, CR); P.append(deform(g, lambda v: S(48+v.x/.1172*57.3, .040+v.z, .1176-v.y*.8)))
    P += [deform(prism('npl', rrect(.090, .028, .008, 2), .003, CD, bv=0), lambda v: S(48+v.x/.1172*57.3, .040+v.z, .1170-v.y*.8))]
    LED += [box('led', (.006, .010, .006), 'Glow_Mint', S(a, .0835, .1175), (0, -a, 0), .002, 1) for a in (24, 31, 38)]+[box('led', (.006, .010, .006), 'Glow_Coral', S(a, .0835, .1175), (0, -a, 0), .002, 1) for a in (45, 52)]
    P += [tube('ledr', [S(a, .0835-.009, .1182) for a in range(20, 57, 6)], .002, 'Gold', 4), tube('ledr', [S(a, .0835+.009, .1182) for a in range(20, 57, 6)], .002, 'Gold', 4)]
    # ---- bearing collars either side of the drum
    P += [L([(.104, .172), (.104, .176), (.110, .178), (.110, .186), (.098, .188)], 'Brass', 40), L([(.096, .338), (.110, .340), (.110, .348), (.100, .352), (.080, .360), (.060, .366)], 'Brass', 40)]
    P += [L([(.098, .186), (.098, .342)], 'Iron', 32)]       # spindle the drum turns on
    # ---- revolving drum magazine: six glass chambers, each showing a rolled wad of notes
    f0, f1, DR = .190, .336, .130; fc = (f0+f1)/2
    D += [L([(.096, f0), (.112, f0), (DR-.004, f0+.004), (DR, f0+.012), (DR, f1-.012), (DR-.004, f1-.004), (.112, f1), (.096, f1)], 'Brass', 48)]
    D += [L([(DR, f0+.004), (DR+.006, f0+.008), (DR+.006, f0+.016), (DR, f0+.020)], 'Gold', 48), L([(DR, f1-.020), (DR+.006, f1-.016), (DR+.006, f1-.008), (DR, f1-.004)], 'Gold', 48)]
    for i in range(6):
        a = 60*i+30; c = S(a, fc, DR+.001); n = Vector((math.cos(rad(a)), 0, math.sin(rad(a))))
        D += [aim(torus('cw', .040, .0065, 'Gold', n=24, k=6), c, n), aim(disc(.039, 'Velvet_Green', (0, 0, -.004), (0, 0, 1), 16), c, n), aim(mesh('cg', [(.039*math.cos(TAU*k/16), .039*math.sin(TAU*k/16), .002) for k in range(16)]+[(0, 0, .008)], [(16, k, (k+1) % 16) for k in range(16)], 'Glass', 40, False), c, n)]
        b = bill(.062, .044, curl(.014), 0, t=.0008); xform(b, rot=(0, 0, 0)); D.append(aim(xform(b, rot=(-90, 0, R_.uniform(0, 360))), c-n*.002, n, R_.uniform(0, 360)))
        D += [xform(box('fl', (.008, f1-f0-.05, .006), 'BrassDark', bv=.002, seg=1), S(a+30, fc, DR+.001), (0, -(a+30)+90, 0))]
        D += [rivet(.0045, S(a+30, f, DR+.002), (math.cos(rad(a+30)), 0, math.sin(rad(a+30))), 'Gold', 6) for f in (f0+.018, f1-.018)]
    D += [L([(.040, f0+.002), (.096, f0+.002)], 'Gunmetal', 32), L([(.096, f1-.002), (.040, f1-.002)], 'Gunmetal', 32)]
    # ---- barrel: chrome with coral cooling fins, gold bands, a bead sight on a top rib
    P += [L([(.056, .360), (.060, .362), (.060, .482), (.056, .486)], 'Chrome', 32)]
    P += [L([(.060, f-.004), (.082, f-.003), (.084, f), (.082, f+.003), (.060, f+.004)], CO, 32) for f in (.385, .405, .425)]+[L([(.060, f-.006), (.064, f-.005), (.065, f), (.064, f+.005), (.060, f+.006)], 'Gold', 32) for f in (.450, .470)]
    P += [box('rib', (.010, .13, .012), 'Brass', S(90, .43, .066), bv=.003, seg=1), sphere('bead', .007, 'Gold', S(90, .49, .078), u=10, v=6), box('bp', (.006, .012, .014), 'Brass', S(90, .49, .069), bv=.002, seg=1)]
    # ---- flared bell with scalloped lip and four deco fins
    br = lambda v: .060+.012*v+.062*v**2.2          # blunderbuss flare, no petals
    def bell(k, dz):
        def g(u, v): a = TAU*u; r = br(v)-k; return (r*math.cos(a), -(.484+.118*v-dz*v), AZ+r*math.sin(a))
        return g
    P += [grid('bo', bell(0, 0), 40, 8, CO, closed_u=True, ang=70), grid('bi', bell(.0030, .0015), 40, 8, 'Gunmetal', closed_u=True, ang=70, flip=True)]
    P += [tube('brim', [bell(-.004, 0)(i/40, 1) for i in range(40)], .009, 'Gold', 8, True), tube('brim2', [bell(-.001, 0)(i/40, .55) for i in range(40)], .004, 'Gold', 6, True)]
    for i in range(8): P.append(tube('bb', [Vector(bell(-.0016, 0)(((i+.5)/8), v)) for v in (.06, .30, .55)], .0024, 'Gold', 5))
    for i in range(16): a = TAU*(i+.5)/16; P.append(rivet(.0042, Vector(bell(-.001, 0)(((i+.5)/16), .80)), (math.cos(a), -.5, math.sin(a)), 'Gold', 6))
    for i in range(4):
        a = 45+90*i; fn = prism('fin', [(.0, 0), (.060, 0), (.120, .030), (.110, .040), (.0, .012)], .004, 'Brass', bv=.0015, seg=1)
        xform(fn, rot=(0, -a, 0)); xform(fn, rot=(0, 0, 90)); P.append(xform(fn, S(a, .372, .060)))
    MZ += [disc(.057, 'Iron', (0, -.489, AZ), (0, -1, 0), 16)]     # dark bore at the throat; the object's origin is the bell mouth
    # ---- left-hand foregrip in the Vacuum's spot, strut up into the front collar
    gx = Vector((-.43, .49, .72)).normalized(); gc = Vector((.127, -.297, -.190)); a0, a1 = gc-gx*.052, gc+gx*.050
    P.append(hose('fg', [a0, gc, a1], .0175, 'Rubber', 6, .10, 10)); P += [aim(lathe('fc', [(0, -.004), (.016, -.004), (.0205, .000), (.0205, .006), (.017, .010), (0, .012)], 'Brass', n=16), a1-gx*.002, gx), aim(lathe('fc', [(0, -.004), (.016, -.004), (.0205, .000), (.0205, .006), (.016, .012), (0, .015)], 'Brass', n=16), a0+gx*.002, -gx)]
    P.append(tube('fa', [a1+gx*.004, a1+gx*.018+Vector((-.004, .004, 0)), (.085, -.335, AZ-.030), (.070, -.346, AZ-.010)], .0085, 'Brass', 10, smooth_pts=4, radii=[.0085, .0085, .0095, .012]))
    P += [aim(lathe('fac', [(.016, -.01), (.020, -.008), (.020, .008), (.016, .010)], 'Gold', n=14), (.070, -.346, AZ-.010), (1, 0, -.4))]
    objs = pack({'Cannon': P, 'Cannon_Drum': D, 'Cannon_Led': LED, 'Muzzle': MZ}, {'Cannon_Drum': (0, -fc, AZ), 'Muzzle': (0, -.602, AZ)})
    O = {o.name: o for o in objs}; bake_ao([O['Cannon'], O['Cannon_Led'], O['Muzzle']], .10, 40); bake_ao([O['Cannon_Drum']], .10, 40, others=[O['Cannon']])
    ship('Cannon', objs, 'Player')
    sheet('Cannon', [((.52, .55, .22), (0, -.15, -.12)), ((.75, -.60, .25), (0, -.22, -.12)), ((.0, .70, .05), (0, 0, -.13)), ((.20, -1.05, .08), (0, -.25, -.13))], (800, 640))
    fp('Cannon_fp', 'Vacuum', objs, extra=[((.35, .25, .25), (.02, -.05, -.06)), ((.35, -.75, .10), (.06, -.28, -.16))])
