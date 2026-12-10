"""W2 Armored Depot: Ironclad Cash Logistics' warehouse. Hazard-yellow steel frames, Ironclad-green cladding, roller doors,
pallet racks of shrink-wrapped cash and sodium-orange light. Levels: LOADING BAY (dock face), SORTING FLOOR (pallet racks),
STRONGROOM (riveted armour plate), THE CAGE (heavy bars in front of cash cages)."""
from wings import *
from wing1 import box_, wheel, cage_fixture, duct

LAMPS = {'bay': {'color': '#FFA347', 'intensity': 6.5, 'range': 7, 'note': 'sodium wall packs at (+-1.8, 7.8, .75) in each bay'},
         'hall': {'color': '#FFB060'}, 'lobby': {'color': '#FFC680'}, 'key': {'color': '#FFD2A0'}}

def brick(loc, rz=0, s=1.0):
    """A strapped brick of twenties (same footprint as the pile bundle)."""
    return turn([cb((.31*s, .135*s, .052*s), 'Money', (0, 0, .026*s), c=.006), cb((.07*s, .139*s, .056*s), 'Paper_Manila', (0, 0, .026*s), c=0, hide='+x -x')], loc, (0, 0, rz))
def cash_pallet(w=1.2, d=1.0, layers=5, wrap=True, loc=(0, 0, 0), rz=0):
    """Pallet stacked with bricks, shrink-wrapped, with a strap."""
    P = [cb((w, d, .03), 'Wood_Pallet', (0, 0, .135), c=.004)] + [cb((w, .10, .10), 'Wood_Pallet', (0, y, .06), c=.006) for y in (-d/2+.05, 0, d/2-.05)] + [cb((.10, d, .02), 'Wood_Pallet', (x, 0, .01), c=.004) for x in (-w/2+.05, 0, w/2-.05)]
    h = layers*.11; P += [cb((w-.06, d-.06, h), 'Money', (0, 0, .15+h/2), c=.02)]
    for k in range(layers): P += [cb((w-.05, d-.05, .012), 'Paper_Manila', (0, 0, .15+.11*k+.055), c=0, hide='')]
    for x in (-w/2+.32, w/2-.32): P += [cb((.05, d-.03, h+.02), 'Paper_Manila', (x, 0, .15+h/2), c=.005)]
    if wrap: P += [cb((w-.02, d-.02, h+.04), 'Glass', (0, 0, .15+h/2), c=.04)]
    P += [cb((w+.004, .04, .01), 'Plastic_Black', (0, 0, .15+h+.024), c=0), cb((.04, d+.004, .01), 'Plastic_Black', (0, 0, .15+h+.024), c=0)]
    return turn(P, loc, (0, 0, rz))
def rack(w, d, h, levels, loc=(0, 0, 0), rz=0, fill=1.0):
    """Pallet rack: blue uprights with perforations, orange beams, cash pallets on each level."""
    P = []
    for x in (-w/2, w/2):
        for y in (-d/2, d/2): P += [cb((.08, .07, h), 'Enamel_DepotBlue', (x, y, h/2), c=.008)]
        P += [cb((.05, d, .05), 'Enamel_DepotBlue', (x, 0, z), c=.006) for z in (.15, h*.5, h-.1)] + [cyl('br', .02, math.hypot(d, h*.35), 'Enamel_DepotBlue', (x, 0, h*.33), (math.degrees(math.atan2(d, h*.35)), 0, 0), bv=0, n=6)]
    for k in range(levels):
        z = .05+k*(h-.2)/levels
        if k: P += [cb((w, .06, .12), 'Enamel_RackOrange', (0, y, z), c=.01) for y in (-d/2, d/2)] + [cb((w-.1, .04, .04), 'Steel_Galv', (0, y, z+.07), c=0) for y in (-d/4, d/4)]
        if random.random() < fill: P += cash_pallet(min(1.2, w*.42), d*.85, random.choice((3, 4, 5)), loc=(-w/4, 0, z+.07-.0))
        if random.random() < fill: P += cash_pallet(min(1.2, w*.42), d*.85, random.choice((3, 4, 5)), loc=(w/4, 0, z+.07-.0))
    return turn(P, loc, (0, 0, rz))
def roller(w, h, loc=(0, 0, 0), m='Enamel_Dock', y=.02):
    """Closed roller shutter: slats as a ribbed mould, bottom rail, guides, hood."""
    prof = []; z = 0; k = 0
    while z < h:
        prof += [(y, z), (y-.025, z+.01), (y-.025, z+.075), (y, z+.085)]; z += .09
    P = [mould(prof, w, m, ang=30), cb((w, .08, .09), 'SteelDark', (0, y-.04, .045), c=.015), cb((w*.18, .04, .05), 'Steel_Galv', (0, y-.08, .62), c=.01)]
    P += [cb((.14, .14, h+.1), 'SteelDark', (s*(w/2+.06), y-.02, (h+.1)/2), c=.015) for s in (-1, 1)] + [cb((w+.42, .5, .55), 'Enamel_DepotBlue', (0, y-.2, h+.30), c=.04)]
    return turn(P, loc)
def truss(L, h, m, loc=(0, 0, 0), panel_=1.0, r=.035, chord=.08):
    """Flat Warren truss along X (L long, h deep), front at y=0."""
    P = [cb((L, chord, chord), m, (0, 0, h/2-chord/2), c=.01, hide='+x -x'), cb((L, chord, chord), m, (0, 0, -h/2+chord/2), c=.01, hide='+x -x')]
    n = max(1, round(L/panel_)); p = L/n
    for i in range(n):
        x0 = -L/2+i*p; a, b = (x0, 0, -h/2+chord), (x0+p/2, 0, h/2-chord); c = (x0+p, 0, -h/2+chord); P += [tube('w', [a, b], r, m, 6), tube('w', [b, c], r, m, 6)]
    return turn(P, loc)

def register(L):
    D = L['drop']; F = L['floor']

    @piece('WallBay', .8, 22, WT)
    def wallbay():
        P = [mould([(.10, 0), (-.14, 0), (-.14, .86), (-.10, .9), (.0, .92)], 8, 'Stone_ConcreteWarm')]
        P += stripes(8, .26, .02, 'Hazard_Black', 'Enamel_Safety', (0, -.14, 1.05), k=.22)
        # corrugated cladding above a block dado, roller door in the middle
        P += [field(8, 2.0, 'Stone_ConcreteWarm', (0, .03, .92), edge=.2), mould([(.03, 2.92), (-.06, 2.92), (-.06, 3.02), (.0, 3.06)], 8, 'Enamel_Safety')]
        for s in (-1, 1): P.append(post(corr_prof(.93, .2, .035, x0=s*2.86-(0 if s > 0 else .93)), 3.06, 8.5, 'Enamel_Armor', (0, 0, 0)))
        P.append(post(corr_prof(5.72, .2, .035, -2.86), 6.38, 8.5, 'Enamel_Armor'))
        P += roller(5.2, 5.6, (0, 0, .0)) + [panel(5.2, .02, .002, 'Enamel_Safety', (0, -.015, 2.0), c=0)]
        P += [text('IRONCLAD', .34, .02, 'Enamel_Safety', (0, -.0, 4.5), .004)]
        for s in (-1, 1):
            P += stripes(.26, 5.6, .03, 'Hazard_Black', 'Enamel_Safety', (s*2.82, -.13, 2.8), k=.14, slope=.6)
            P += [cb((.34, .22, .5), 'Rubber', (s*1.9, -.11, .95), c=.04), cyl('bol', .11, 1.2, 'Enamel_Safety', (s*3.15, -.55, .6), bv=.02, n=16), cyl('bt', .115, .06, 'Hazard_Black', (s*3.15, -.55, .95), bv=.01, n=16)]
        # clerestory: dark wired-glass panes and steel mullions
        P += [field(8, 1.7, 'Screen_Dark', (0, .06, 8.55), edge=.1)] + [cb((.06, .10, 1.7), 'Enamel_DepotBlue', (-3.5+k*1.0, -.0, 9.4), c=.01, hide='+y') for k in range(8)] + [cb((8, .10, .08), 'Enamel_DepotBlue', (0, -.0, z), c=.012, hide='+y +x -x') for z in (8.55, 9.40, 10.25)]
        P += [lattice(8, 1.7, .12, .004, 'Steel_Wire', .04, 0, 8.55, 45, 1)]
        # steel portal columns (half each side), knee braces, eaves girder and truss
        for s in (-1, 1):
            P += [cb((.36, .40, 13), 'Enamel_Safety', (s*(4-.18), -.20, 6.5), c=.012, hide='+y -z +z', sharp='+x' if s > 0 else '-x'), cb((.04, .34, 13), 'Enamel_SafetyDark', (s*(4-.36), -.17, 6.5), c=0, hide='+y -z +z')]
            P += [cb((.50, .50, .30), 'Stone_ConcreteWarm', (s*(4-.25), -.25, .15), c=.03, hide='+y -z', sharp='+x' if s > 0 else '-x')] + bolt_row([s*(4-.08), s*(4-.30)], .32, .03, 'SteelDark', -.50)
            P += [tube('kb', [(s*3.62, -.3, 9.0), (s*2.2, -.3, 10.5)], .05, 'Enamel_Safety', 8)] + stripes(.36, .5, .012, 'Hazard_Black', 'Enamel_Safety', (s*(4-.18), -.40, 1.6), k=.1, bg=True)
        P += [cb((8, .5, .5), 'Enamel_Safety', (0, -.25, 10.75), c=.02, hide='+y +x -x')] + truss(8, 1.6, 'Enamel_DepotBlue', (0, -.6, 12.0), 1.0)
        P += [field(8, 2.5, 'Enamel_ArmorDark', (0, .04, 10.5), edge=.15)]
        for s in (-1.8, 1.8):
            P += [cb((.44, .30, .30), 'Enamel_ArmorDark', (s, -.15, 7.8), c=.03, hide='+y'), cb((.36, .06, .22), 'Glow_Sodium', (s, -.31, 7.78), c=.02)] + [cyl('cg', .008, .36, 'Steel_Galv', (s, -.36, 7.78+z), (0, 90, 0), bv=0, n=5) for z in (-.08, 0, .08)]
            P += [tube('cv', [(s-.2, -.15, 7.95), (s-.2, -.15, 8.4), (s-.2, -.10, 8.55)], .015, 'Rubber', 6)]
        return P

    @piece('Header', .8, 22, HT)
    def header():
        P = [mould([(.70, 7.20), (.70, 6.50), (-.40, 6.50), (-.40, 7.20)], 4, 'Enamel_Safety')]
        P += stripes(4, .34, .02, 'Hazard_Black', 'Enamel_Safety', (0, -.40, 6.85), k=.26)
        P += [cb((4, .16, .12), 'Enamel_SafetyDark', (0, -.32, 7.26), c=.01, hide='+x -x')]
        P.append(post(corr_prof(4, .2, .035, -2), 7.2, 10.4, 'Enamel_Armor'))
        for x in (-1.0, 1.0): P += [cb((.48, .34, .30), 'Enamel_ArmorDark', (x, -.17, 7.75), c=.03, hide='+y'), cb((.40, .06, .22), 'Glow_Sodium', (x, -.35, 7.73), c=.02)]
        P += [panel(3.4, .9, .05, 'Enamel_DepotBlue', (0, -.04, 9.1), c=.03), text('LOADING DOCK', .34, .02, 'Enamel_Safety', (0, -.09, 9.1), .004)] + bolt_row([-1.6, 1.6], 9.45, .03, 'Steel_Galv', -.09) + bolt_row([-1.6, 1.6], 8.75, .03, 'Steel_Galv', -.09)
        P += [cb((4, .5, .5), 'Enamel_Safety', (0, -.25, 10.75), c=.02, hide='+y +x -x')] + truss(4, 1.6, 'Enamel_DepotBlue', (0, -.6, 12.0), 1.0) + [field(4, 2.5, 'Enamel_ArmorDark', (0, .04, 10.5), edge=.15)]
        return P

    @piece('Ceiling', .5, 18, CT)
    def ceiling():
        """Corrugated roof deck between yellow I-beams on a 4 m grid, a sodium high-bay lamp in each bay."""
        P = []
        for k in range(4):
            q = [cb((4.0, .16, .02), 'Enamel_Safety', (0, -2+.08, -.12), c=.004), cb((4.0, .02, .36), 'Enamel_Safety', (0, -2+.01, .06), c=0, hide='+y')]
            for o in q: o.data.transform(Matrix.Rotation(math.radians(90*k), 4, 'Z'))
            P += q
        o = post(corr_prof(4, .25, .06, -2), -2, 2, 'Enamel_ArmorDark'); o.data.transform(Matrix.Translation((0, 0, 0))); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); o.data.transform(Matrix.Translation((0, 0, .30))); P.append(o)
        P += [cyl('rod', .015, .5, 'SteelDark', (0, 0, .05), bv=0, n=6), lathe('hb', [(.05, -.08), (.12, -.12), (.30, -.32), (.38, -.42), (.38, -.45), (.36, -.45), (.28, -.34), (.10, -.15), (0, -.12)], 'Enamel_DepotBlue', n=20), sphere('bl', .14, 'Glow_Sodium', (0, 0, -.36), (1, 1, .7), u=14, v=8)]
        return P

    @piece('LobbyWall', .6, 24, HT, ground=0)
    def lobbywall():
        P = [mould([(.1, 0), (-.12, 0), (-.12, .14), (-.06, .18), (0, .18)], 4, 'Stone_ConcreteWarm')] + stripes(4, .9, .02, 'Hazard_Black', 'Enamel_Safety', (0, 0, .63), k=.3)
        P += [field(4, 1.0, 'Stone_ConcreteWarm', (0, .03, 1.08), edge=.12), mould([(0, 2.08), (-.06, 2.08), (-.06, 2.2), (0, 2.2)], 4, 'Enamel_Safety')]
        P.append(post(corr_prof(4, .2, .035, -2), 2.2, 6.5, 'Enamel_Armor'))
        P += [cb((4, .12, .14), 'Enamel_DepotBlue', (0, -.07, 4.4), c=.01, hide='+y +x -x'), cb((4, .12, .14), 'Enamel_DepotBlue', (0, -.07, 6.2), c=.01, hide='+y +x -x')]
        for s in (-1, 1): P += [cb((.22, .28, 6.5), 'Enamel_Safety', (s*1.89, -.14, 3.25), c=.012, hide='+y', sharp='+x' if s > 0 else '-x')]
        P += [cb((.36, .16, .5), 'Plastic_White', (.9, -.08, 1.5), c=.02), panel(.24, .12, .005, 'Enamel_Coral', (.9, -.16, 1.62), c=.003)]
        P += pipe([(-2, -.12, 5.4), (2, -.12, 5.4)], .05, 'Enamel_Coral', 10) + [cb((.08, .14, .06), 'SteelDark', (x, -.07, 5.4), c=.008, hide='+y') for x in (-1, 1)]
        return P

    @piece('LobbyCeil', .4, 16, LCT)
    def lobbyceil():
        P = [cb((4, .2, .4), 'Enamel_DepotBlue', (0, -2+.1, .2), c=.01, hide='+x -x'), cb((4, .2, .4), 'Enamel_DepotBlue', (0, 2-.1, .2), c=.01, hide='+x -x')]
        for x in (-1.5, -.5, .5, 1.5): P += [cb((.12, 3.6, .22), 'Enamel_Safety', (x, 0, .30), c=.01)]
        o = post(corr_prof(4, .25, .05, -2), -2, 2, 'Enamel_ArmorDark'); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); o.data.transform(Matrix.Translation((0, 0, .45))); P.append(o)
        P += [cb((1.4, .40, .10), 'Enamel_ArmorDark', (0, 0, .14), c=.02), cb((1.3, .30, .03), 'Glow_Sodium', (0, 0, .08), c=.012)] + [cyl('ch', .008, .16, 'SteelDark', (s*.6, 0, .25), bv=0, n=5) for s in (-1, 1)]
        return P

    @piece('FloorLobby', .25, 16, FT(2), floor=.7)
    def floorlobby():
        """Dock slab: dark power-floated concrete, a steel-edged expansion joint on one side and tyre-worn panels."""
        P = [tile(0, 0, 2, 2, 'Stone_ConcreteDark', -.004, .004)] + [tile(x, y, .992, .992, 'Stone_ConcreteDock' if (x > 0) == (y > 0) else 'Stone_ConcreteDockB', 0, .006) for x in (-.5, .5) for y in (-.5, .5)]
        P += [inlay(rect(.05, 2.0, -.975, 0), 'Steel_Tread', .001, .004)]
        return P

    @piece('Rail', .25, 22, ((2, 0, 0), (-2, 0, 0)))
    def rail():
        P = []
        for s in (-1, 1): P += [cyl('b', .11, 1.0, 'Enamel_Safety', (s*.9, 0, .5), bv=.02, n=16), lathe('cap', [(.11, 1.0), (.09, 1.06), (0, 1.08)], 'Enamel_Safety', (s*.9, 0, 0), n=16), cyl('bt', .115, .08, 'Hazard_Black', (s*.9, 0, .78), bv=.01, n=16), cyl('bt', .115, .08, 'Hazard_Black', (s*.9, 0, .55), bv=.01, n=16)]
        P += pipe([(-1, 0, .92), (1, 0, .92)], .04, 'Enamel_Safety', 10) + pipe([(-1, 0, .46), (1, 0, .46)], .03, 'Enamel_Safety', 10)
        return P

    # ------------------------------------------------------------ levels
    @piece('Riser0', .4, 24, RT)     # LOADING BAY: dock face with bumpers and a leveller lip
    def riser0():
        P = [field(2, D, 'Stone_ConcreteWarm', (0, .06, 0), edge=.2)] + stripes(2, .5, .02, 'Hazard_Black', 'Enamel_Safety', (0, .06, D-.55), k=.18)
        for s in (-1, 1): P += [cb((.36, .24, .6), 'Rubber', (s*.55, -.06, D-1.25), c=.05), cb((.28, .06, .5), 'Rubber', (s*.55, -.19, D-1.25), c=.03)] + bolt_row([s*.55-.12, s*.55+.12], D-.98, .025, 'SteelDark', -.18)
        P += [panel(1.8, 1.4, .03, 'Stone_Concrete', (0, .06, 1.0), c=.02)] + [panel(.03, 1.4, .02, 'Stone_ConcreteDark', (x, .03, 1.0), c=0) for x in (-.45, .45)]
        P += [cb((.5, .05, .06), 'Enamel_Safety', (0, .0, 1.62), c=.01)]
        P += coping(D, [[(.06, -.32), (-.10, -.30), (-.14, -.26), (-.14, -.02), (-.12, .012), (.16, .012)], [(-.142, -.24), (-.144, -.24), (-.144, -.04), (-.142, -.04)]], ['Steel_Tread', 'Enamel_Safety'])
        return P

    @piece('Riser1', .45, 24, RT)    # SORTING FLOOR: pallet racking of cash
    def riser1():
        dp = .9; P = [field(2, D, 'Enamel_ArmorDark', (0, dp+.02, 0), edge=.2), raw([(-1, -.02, .01), (1, -.02, .01), (1, dp, .01), (-1, dp, .01)], [(0, 1, 2, 3)], 'Stone_ConcreteDark')]
        P += [o for o in rack(2.0, .9, D-.3, 3, (0, .42, 0))]
        P += coping(D, [[(dp, -.25), (-.10, -.25), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Enamel_DepotBlue']) + stripes(2, .12, .01, 'Hazard_Black', 'Enamel_Safety', (0, -.12, D-.13), k=.12)
        return P

    @piece('Riser2', .4, 24, RT)     # STRONGROOM: riveted armour plate
    def riser2():
        P = [field(2, D, 'Enamel_ArmorDark', (0, .08, 0), edge=.2)]
        for j, (z0, z1) in enumerate(((.1, 1.9), (2.0, 3.7))):
            P += [plate(cut(1.9, z1-z0, .08, 0, (z0+z1)/2), .07, 'Enamel_Armor', (0, .08, 0), c=.035)]
            P += [stud(.032, 'Steel_Galv', (x, .005, z), n=6) for x in [-.86+k*.172 for k in range(11)] for z in (z0+.06, z1-.06)] + [stud(.032, 'Steel_Galv', (x, .005, z0+(z1-z0)*k/6), n=6) for x in (-.88, .88) for k in range(1, 6)]
        P += [panel(1.0, .34, .02, 'Enamel_Safety', (0, .0, 2.8), c=.01), text('STRONGROOM', .16, .012, 'Hazard_Black', (0, -.02, 2.8), .002)]
        P += [cyl('hub', .22, .08, 'Steel_Galv', (0, -.03, 1.0), (90, 0, 0), bv=.02, n=24)] + [cb((.06, .05, .5), 'Steel_Galv', (0, -.09, 1.0), (0, a, 0), c=.015) for a in (0, 60, 120)]
        P += coping(D, [[(.08, -.3), (-.08, -.28), (-.12, -.22), (-.12, -.01), (-.10, .012), (.16, .012)]], ['Enamel_Armor']) + bolt_row([-.75, -.25, .25, .75], D-.15, .035, 'Steel_Galv', -.12)
        return P

    @piece('Riser3', .45, 24, RT)    # THE CAGE: heavy bars before stacked cash cages, a red warning light
    def riser3():
        dp = .8; P = [field(2, D, 'Enamel_ArmorDark', (0, dp+.02, 0), edge=.2), raw([(-1, -.02, .01), (1, -.02, .01), (1, dp, .01), (-1, dp, .01)], [(0, 1, 2, 3)], 'Stone_ConcreteDark')]
        for z in (.02, 1.32): P += cage_roll((0, .42, z))
        for k in range(9): x = -.89+k*.2225; P.append(cyl('bar', .03, D-.4, 'Steel_Galv', (x, -.06, (D-.4)/2+.2), bv=.006, n=10))
        P += [cb((2, .12, .16), 'Enamel_Armor', (0, -.06, z), c=.02, hide='+x -x') for z in (.2, D/2+.1, D-.3)] + bolt_row([-.9, -.45, 0, .45, .9], D/2+.1, .03, 'Steel_Galv', -.125)
        P += [cb((.2, .12, .14), 'SteelDark', (0, -.06, D-.6), c=.02), lathe('lt', [(.08, 0), (.08, .06), (.06, .14), (0, .16)], 'Glow_TailRed', (0, -.08, D-.53), n=14)]
        P += coping(D, [[(dp, -.36), (-.12, -.36), (-.14, -.32), (-.14, -.01), (-.12, .012), (.16, .012)]], ['Enamel_Armor'])
        return P

    T = F
    @piece('Floor0', .25, 16, FT(T), floor=.7)    # LOADING BAY: power-floated concrete, 1 m
    def floor0(): return [tile(0, 0, 1, 1, 'Stone_ConcreteDark', -.004, .004), tile(0, 0, .994, .994, 'Stone_ConcreteDock', 0, .004)]
    @piece('Floor1', .25, 16, FT(T), floor=.7)    # SORTING FLOOR: green epoxy with a yellow lane edge
    def floor1(): return [tile(0, 0, 1, 1, 'Stone_ConcreteDeep', -.006, .004), tile(0, 0, .99, .99, 'Enamel_ArmorDark', 0, .006)]
    @piece('Floor2', .25, 16, FT(T), floor=.7)    # STRONGROOM: armour floor plates, riveted
    def floor2():
        P = [tile(0, 0, 1, 1, 'SteelDark', -.006, .004), tile(0, 0, .97, .97, 'Enamel_Armor', 0, .02)]
        P += [xform(stud(.025, 'Steel_Galv', n=6, h=.5, rings=0), (x, y, .002), (-90, 0, 0)) for x in (-.42, 0, .42) for y in (-.42, .42)] + [xform(stud(.025, 'Steel_Galv', n=6, h=.5, rings=0), (x, 0, .002), (-90, 0, 0)) for x in (-.42, .42)]
        return P
    @piece('Floor3', .25, 16, FT(T), floor=.7)    # THE CAGE: steel bar grating over a dark sump
    def floor3():
        P = [tile(0, 0, 1, 1, 'Ink', -.06, .004)] + [cb((1.0, .012, .05), 'Steel_Tread', (0, -.5+.025+k*.05, -.025), c=0) for k in range(20)] + [cb((.02, 1.0, .03), 'Steel_Tread', (x, 0, -.025), c=0) for x in (-.4, -.1, .2)]
        return P

    @piece('Stair0', .4, 24)
    def stair0(): return stair(D, 'Stone_ConcreteWarm', 'Enamel_Safety', 'Stone_ConcreteDark', None, None, 'Stone_ConcreteDark', 'pipe', 'Enamel_Safety')
    @piece('Stair1', .4, 24)
    def stair1(): return stair(D, 'Steel_Tread', 'Enamel_Safety', 'Enamel_DepotBlue', None, None, 'Enamel_DepotBlue', 'pipe', 'Enamel_Safety')
    @piece('Stair2', .4, 24)
    def stair2(): return stair(D, 'Steel_Tread', 'Enamel_Safety', 'Enamel_Armor', None, None, 'Enamel_ArmorDark', 'pipe', 'Enamel_Safety')
    @piece('Stair3', .4, 24)
    def stair3(): return stair(D, 'Steel_Tread', 'Glow_TailRed', 'Enamel_ArmorDark', None, None, 'Enamel_ArmorDark', 'pipe', 'Enamel_Armor')

    dressing_w2(L)

def cage_roll(loc=(0, 0, 0), rz=0, full=1.0):
    """Wheeled roll cage of cash bricks, 1.0 x .7 x 1.25."""
    P = [cb((.98, .68, .05), 'Steel_Galv', (0, 0, .14), c=.006)] + [cyl('w', .05, .04, 'Rubber', (x, y, .05), (90, 0, 0), bv=.005, n=10) for x in (-.42, .42) for y in (-.26, .26)]
    for x in (-.48, .48):
        for y in (-.33, .33): P.append(cyl('p', .014, 1.1, 'Steel_Galv', (x, y, .70), bv=0, n=6))
    for k in range(4): z = .3+k*.3; P += [cyl('r', .01, .96, 'Steel_Galv', (0, y, z), (0, 90, 0), bv=0, n=5) for y in (-.33, .33)] + [cyl('r', .01, .66, 'Steel_Galv', (x, 0, z), (90, 0, 0), bv=0, n=5) for x in (-.48, .48)]
    h = 1.0*full; P += [cb((.9, .6, h*.9), 'Money', (0, 0, .17+h*.45), c=.02)] + [cb((.92, .62, .01), 'Paper_Manila', (0, 0, .17+h*.9*k/6), c=0) for k in range(1, 6)]
    P += [cb((.92, .64, .03), 'Steel_Galv', (0, 0, 1.25), c=.005)]
    return turn(P, loc, (0, 0, rz))

def truck():
    """Ironclad armoured cash truck, ~7.2 x 2.5 x 3.1 m. Front at -Y, origin on the ground at the middle."""
    P = []; W_ = 2.45
    # armoured box
    P += [cb((W_, 4.6, 2.3), 'Enamel_Armor', (0, .95, 1.95), c=.10), cb((W_+.02, 4.62, .26), 'Gold', (0, .95, 1.55), c=.02), cb((W_+.03, 4.63, .06), 'Enamel_ArmorDark', (0, .95, 1.36), c=.01)]
    for s in (-1, 1):
        P += turn([text('IRONCLAD', .40, .02, 'Gold', (0, -.003, 0), .004)], (s*(W_/2+.004), 1.0, 2.35), (0, 0, 90 if s > 0 else -90))
        P += turn([text('CASH LOGISTICS', .15, .012, 'Enamel_Cream', (0, -.003, 0), .002)], (s*(W_/2+.004), 1.0, 2.02), (0, 0, 90 if s > 0 else -90))
        P += [cb((.03, .16, .10), 'Ink', (s*(W_/2+.01), y, 1.85), c=.02) for y in (-.6, 2.4)] + [cb((.04, .5, .4), 'Screen_Dark', (s*(W_/2+.01), -.9, 2.3), c=.05)]
        for y in (-.8+k*.62 for k in range(7)): P.append(stud(.028, 'Steel_Galv', (s*(W_/2+.01), y, 1.18), (0, 0, 90 if s > 0 else -90), n=6))
    # rear doors
    P += [cb((W_-.2, .05, 1.9), 'Enamel_ArmorDark', (0, 3.26, 1.95), c=.03), cb((.03, .06, 1.8), 'Ink', (0, 3.29, 1.95), c=0)] + [cb((.06, .08, .3), 'Chrome', (s*.2, 3.32, 1.95), c=.02) for s in (-1, 1)] + [cb((.08, .06, .5), 'SteelDark', (s*1.05, 3.30, z), c=.02) for s in (-1, 1) for z in (1.3, 2.6)]
    P += [cb((.4, .04, .12), 'Glow_TailRed', (s*.95, 3.27, 1.0), c=.03) for s in (-1, 1)] + [cb((W_, .3, .2), 'Plastic_Black', (0, 3.25, .7), c=.04)]
    # cab
    cab = [(-3.3, .55), (-3.3, 1.35), (-3.0, 1.45), (-2.65, 2.55), (-1.4, 2.65), (-1.35, .55)]
    o = prism('cab', cab, W_-.05, 'Enamel_Armor', bv=.08, seg=2); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z')); P.append(o)
    P += [raw([(-(W_-.2)/2, -3.04, 1.52), ((W_-.2)/2, -3.04, 1.52), ((W_-.25)/2, -2.70, 2.45), (-(W_-.25)/2, -2.70, 2.45)], [(0, 1, 2, 3)], 'Screen_Dark')]
    for s in (-1, 1): P.append(raw([(s*((W_-.05)/2+.004), y, z) for y, z in ((-2.80, 1.55), (-2.55, 2.42), (-1.55, 2.48), (-1.55, 1.55))], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'Screen_Dark'))
    P += [cb((W_-.1, .12, .5), 'Chrome', (0, -3.33, .95), c=.04), cb((W_, .3, .26), 'Plastic_Black', (0, -3.38, .62), c=.05)] + [cb((.36, .06, .22), 'Glow_Headlight', (s*.85, -3.32, 1.20), c=.04) for s in (-1, 1)]
    P += [cb((.20, .08, .12), 'Enamel_Safety', (s*1.05, -3.30, .95), c=.02) for s in (-1, 1)] + [cb(((W_-.6), .3, .12), 'Enamel_ArmorDark', (0, -2.0, 2.71), c=.03)] + [cb((.2, .2, .12), 'Enamel_Safety', (x, -2.0, 2.82), c=.04) for x in (-.7, 0, .7)]
    for s in (-1, 1): P += [cb((.05, .3, .22), 'Plastic_Black', (s*(W_/2+.12), -2.8, 2.0), c=.02), tube('ma', [(s*(W_/2-.02), -2.75, 2.0), (s*(W_/2+.12), -2.8, 2.0)], .015, 'Plastic_Black', 6)]
    for y, dual in ((-2.3, False), (1.4, True), (2.5, True)):
        for s in (-1, 1):
            P += wheel(.50, .34, (s*(W_/2-.14), y, .5))
            P.append(xform(arc([(.56, 0), (.56, -.05), (.62, -.05), (.62, 0)], 'Plastic_Black', 0, 180, 16), (s*(W_/2+.0), y, .48), (0, 0, 90 if s > 0 else -90)))
    P += [cb((W_-.3, 6.2, .3), 'Plastic_Black', (0, -.1, .55), c=.04)]
    return P

def dressing_w2(L):
    D = L['drop']; HL = L['half']

    @dressing
    def props():
        S = {}
        def add(name, parts, at, box=None, note=None, **kw): S[name] = dict(parts=parts, at=at, **({'box': box} if box else {}), **({'note': note} if note else {}), **kw)
        t = text('ARMORED DEPOT', 1.3, .16, 'Enamel_Safety', (0, -.17, 0), .03); w = width(t)+2.4
        P = [t, plate(notch(w, 2.1, .2), .30, 'Enamel_DepotBlue', (0, .30, 0), c=.04)] + stripes(w-.5, .2, .01, 'Hazard_Black', 'Enamel_Safety', (0, -.02, -.82), k=.2) + stripes(w-.5, .2, .01, 'Hazard_Black', 'Enamel_Safety', (0, -.02, .82), k=.2)
        P += bulbs([-w/2+.5+k*.6 for k in range(int((w-1)/.6)+1)], 1.18, .06, 'Glow_Sodium', -.02) + bulbs([-w/2+.5+k*.6 for k in range(int((w-1)/.6)+1)], -1.18, .06, 'Glow_Sodium', -.02)
        P += [disc(.62, .14, 'Enamel_Armor', (0, -.05, 1.65), n=6, c=.04), disc(.48, .05, 'Gold', (0, -.19, 1.65), n=6, c=.02), text('IC', .36, .04, 'Enamel_Armor', (0, -.24, 1.64), .006)]
        add('Sign_Wing', P, [((0, 9.25, H-1.0), 180)], note='in front of the +z eaves girder')
        for l, n in enumerate(('LOADING BAY', 'SORTING FLOOR', 'STRONGROOM', 'THE CAGE')):
            t = text(n, .58, .08, 'Hazard_Black', (0, -.09, 0), .012); w = width(t)+1.0
            P = [t, plate(notch(w, 1.05, .12), .18, 'Enamel_Safety', (0, .16, 0), c=.03)] + [stud(.04, 'SteelDark', (s*(w/2-.12), -.03, z), n=6) for s in (-1, 1) for z in (-.36, .36)]
            h = HL[l]; y = -D*(l+1)
            add(f'Sign_L{l}', P, [((0, y+D*.62, h-.38), 180)] if l < len(HL)-1 else [((h-.85, y+D*.62, 0), -90)], note='on the riser of its level')
        add('ArmoredTruck', truck(), [((-10.6, 0, -39.0), 180), ((-HL[1]+3.6, -D*2, 6), 0)], box=[2.6, 3.0, 7.4], boxc=[0, 1.5, -.5], note='hero vehicle; one in the dock, one revealed on SORTING FLOOR')
        add('CashPallet', cash_pallet(), [((13.6, 0, -46.9), 8), ((14.2, 0, -45.4), -14), ((HL[2]-1.2, -D*3, -6), 90), ((HL[2]-1.2, -D*3, -4.6), 80)], box=[1.2, .8, 1.0])
        add('RollCage', cage_roll(), [((-14.6, 0, -33.6), 20), ((-13.4, 0, -33.8), -6), ((-HL[3]+1.0, -D*4, -3), 90), ((-HL[3]+1.0, -D*4, -1.8), 95), ((-HL[3]+1.0, -D*4, -.6), 88)], box=[1.0, 1.3, .7])
        add('PalletRack', rack(2.7, 1.1, 3.6, 3), [((HL[1]-.8, -D*2, -10), -90), ((HL[1]-.8, -D*2, -7.2), -90), ((HL[1]-.8, -D*2, -4.4), -90)], box=[2.8, 3.6, 1.1], note='pit reveal on SORTING FLOOR')
        P = [cb((.55, 1.2, .08), 'Enamel_RackOrange', (0, .3, .08), c=.01)] + [cb((.2, 1.1, .06), 'Enamel_RackOrange', (s*.17, .35, .05), c=.01) for s in (-1, 1)] + [cyl('w', .08, .06, 'Plastic_Black', (0, -.25, .08), (0, 90, 0), bv=.01, n=12)]
        P += [cb((.22, .18, .45), 'Enamel_RackOrange', (0, -.35, .35), c=.03), tube('h', [(0, -.4, .55), (0, -.55, 1.15)], .025, 'Enamel_RackOrange', 8), cb((.36, .05, .05), 'Rubber', (0, -.56, 1.17), c=.02)]
        add('PalletJack', P, [((12.2, 0, -44.9), 30)], box=[.6, 1.2, 1.6])
        P = [lathe('cone', [(.22, 0), (.22, .03), (.16, .04), (.04, .72), (0, .73)], 'Enamel_RackOrange', n=16), cb((.44, .44, .03), 'Plastic_Black', (0, 0, .015), c=.008)]
        P += [lathe('band', [(.135, .36), (.105, .48)], 'Plastic_White', n=16)]
        add('Cone', P, [((-6.5, 0, -33.2), 0), ((-7.6, 0, -33.6), 0), ((6.8, 0, -33.3), 0), ((-HL[0]+2.5, -D, 8), 0), ((HL[1]-2.4, -D*2, 3), 0)])
        P = [cb((.4, .2, .5), 'Enamel_DepotBlue', (0, -.1, 0), c=.03, hide='+y'), cb((.32, .02, .18), 'Screen_Dark', (0, -.205, .1), c=.01), text('IN', .06, .005, 'Glow_Mint', (0, -.215, .1), .001), cb((.5, .06, .7), 'Wood_Pallet', (.6, -.03, 0), c=.01)]
        P += [cb((.06, .02, .12), 'Paper_Manila', (.42+k*.07, -.07, z), c=0) for k in range(6) for z in (-.15, .15)]
        add('TimeClock', P, [((15.95, 1.5, -37.0), -90)], note='wall-mounted at its centre')
        P = [cb((.2, .3, .3), 'SteelDark', (0, -.15, 0), c=.02, hide='+y'), tube('arm', [(0, -.3, 0), (0, -.9, .05), (.3, -1.3, .0)], .025, 'Enamel_Safety', 8, smooth_pts=3), lathe('hd', [(.05, 0), (.16, -.12), (.16, -.18), (0, -.15)], 'Enamel_Safety', (.3, -1.3, 0), (90, 0, 0), n=16), disc(.13, .01, 'Glow_Headlight', (.3, -1.45, 0), n=12, c=.003)]
        add('DockLight', P, [((-15.95, 3.2, -34.6), 90), ((15.95, 3.2, -46.6), -90)], note='swing-arm dock lamp; spot light #FFF2CC down-forward')
        P = [cb((.5, .5, 1.0), 'Enamel_DepotBlue', (0, 0, .5), c=.03), cb((.5, .52, .1), 'Hazard_Black', (0, 0, .95), c=.01), cb((.4, .02, .3), 'Screen_Dark', (0, -.26, .7), c=.01)] + [lathe('dr', [(.29, 0), (.29, .88), (.27, .9), (0, .9)], 'Enamel_RackOrange', (x, .9, 0), n=16) for x in (-.33, .33)]
        add('FuelDrums', P[3:], [((15.0, 0, -33.5), 0), ((HL[3]-.6, -D*4, 4), 0)], box=[1.3, .9, .6])
        return S, w2_lights(L)

def w2_lights(L):
    D = L['drop']; HL = L['half']; out = []
    for x, z in ((-16, -16), (16, -16), (-16, 16), (16, 16), (0, 0), (0, 16), (0, -16), (16, 0), (-16, 0)): out.append({'pos': [x, 11.4, z], 'color': '#FF9D45', 'intensity': 55, 'range': 22, 'type': 'Point'})
    out += [{'pos': [-10.6, 2.8, -36.5], 'color': '#FFF2CC', 'intensity': 8, 'range': 6, 'type': 'Point'}, {'pos': [-15.0, 3.3, -34.6], 'color': '#FFF2CC', 'intensity': 30, 'range': 8, 'type': 'Spot', 'at': [-13.5, 0, -35], 'angle': 70}]
    for l in range(1, len(HL)): out.append({'pos': [0, -D*(l+1)+3.2, 0], 'color': '#FFA347' if l < 3 else '#FF4030', 'intensity': 40, 'range': HL[l]*1.4, 'type': 'Point'})
    return out
