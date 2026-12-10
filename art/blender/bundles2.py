"""Per-wing pile bundles for the sequel, same size and atlas UV convention as bundle.py (L, W, T = .31, .135, .052, centred
on the origin, top face +Z, long axis X; UV0 into BillAtlas: top rows 0..892, long edge 900..1196, short edge 1204..1500).

Each file Models/Bundles/<Name>.fbx holds <Name>_LOD0 and <Name>_LOD1:
  Bundle_W1  cash in a sealed evidence bag: seal strip, outline seam, white evidence label, red tag on a string
  Bundle_W2  a brick of twenties with a violet paper strap
  Bundle_W3  a casino-strapped bundle (black band, gold edges, gold and red seal);  Chips_W3: three 8-chip stacks in the same box
  Bundle_W4  a short stack of uncut sheets: 2x2 notes per sheet on top, a loose top sheet askew
  Bundle_W5  a gold-banded brick with a seal

Part encoding for the non-bill pieces (the LT/Bundle shader only knows bills):
  * submesh/material: bill faces use 'Money' (atlas UVs exactly as bundle.py); every extra part has its own palette material
  * UV1 (second channel) .x = part id: 0 bill, 1 plastic bag, 2 paper label, 3 tag (red), 4 strap/band, 5 gold, 6 chip body, 7 chip insert
    UV1 .y = 0; extra parts' UV0 is pinned to (0.5, 0.001) so an atlas lookup lands on plain paper
  * colour attribute 'Tint' (sRGB) = the part's suggested albedo (white on bill faces); 'Col' is all white (no baked AO)
Run:  blender -b --factory-startup -P art/blender/bundles2.py     (BUNDLE_PREVIEW=<png> also renders a line-up)"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
import pal_wings

L, W, T = .31, .135, .052
PART = {'Money': 0, 'Plastic_Bag': 1, 'Paper_Label': 2, 'Paper_TagRed': 3, 'Paper_Strap20': 4, 'Paper_StrapCasino': 4, 'Ink': 2, 'Gold_Rich': 5, 'Gold_Pale': 5,
        'Plastic_Red': 6, 'Plastic_Green': 6, 'Plastic_Black': 6, 'Plastic_White': 7, 'Rope': 3}

def block(name, sx=1, sy=1, sz=1, nx=6, ny=2, bev=.0035, warp=True, tiles=(1, 1)):
    """bundle.py's bill brick, optionally scaled (sx, sy, sz) and with the top face tiled (tx, ty) notes (uncut sheets)."""
    l, w, t = L*sx, W*sy, T*sz
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(l, w, t), verts=bm.verts)
    if nx > 1: bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).x) > l*.9], cuts=nx-1, use_grid_fill=True)
    if ny > 1: bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).y) > w*.9], cuts=ny-1, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(me, name, 'Money')
    if bev: bevel(o, bev, 1, 50)
    me = o.data; uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; tx, ty = tiles
    for p in me.polygons:
        n = p.normal; cc = p.center
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; u = c.x/l+.5; v = c.y/w+.5; s = c.z/t+.5
            if abs(n.z) > .5:
                if tx > 1 or ty > 1:     # which note of the sheet this face belongs to, then local coordinates inside it
                    i, j = min(tx-1, int((cc.x/l+.5)*tx)), min(ty-1, int((cc.y/w+.5)*ty)); u = min(1, max(0, u*tx-i)); v = min(1, max(0, v*ty-j))
                uv.data[li].uv = (u if n.z > 0 else 1-u, 1-892/2048+v*892/2048)
            elif abs(n.y) > .5: uv.data[li].uv = (u, 1-1196/2048+.004+s*(296/2048-.008))
            else: uv.data[li].uv = (v*892/2048*.98+.003, 1-1500/2048+.004+s*(296/2048-.008))
    if warp:
        for vv in me.vertices:
            x = vv.co.x/(l/2); pinch = math.exp(-(x*2.6)**2); vv.co.z *= 1.12-.26*pinch; vv.co.y *= 1-.035*pinch; vv.co.z += .006*x*x
    return smooth(o, 30)

def ztop(x, sz=1.0, sx=1.0):
    """Height of the warped LOD0 top surface at x."""
    u = x/(L*sx/2); return T*sz/2*(1.12-.26*math.exp(-(u*2.6)**2))+.006*u*u
def part(o):
    """Pin an extra part's UV0 to plain paper in the atlas."""
    me = o.data; uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for d in uv.data: d.uv = (.5, .001)
    return o
def bx(size, m, loc=(0, 0, 0), rot=(0, 0, 0), bv=0): return part(box('b', size, m, loc, rot, bv=bv, seg=1))
def cy(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0), n=12): return part(cyl('c', r, h, m, loc, rot, bv=0, n=n))
def band(w, m, x=0, pad=.003, sz=1.0, warp=True):
    """Paper/metal band wrapped round the brick at x (sits on the pinch of the warped LOD0)."""
    zt = T*sz/2*(1.12-.26*math.exp(-(x/(L/2)*2.6)**2) if warp else 1)
    return bx((w, W*(1-.035*math.exp(-(x/(L/2)*2.6)**2) if warp else 1)+2*pad, 2*zt+2*pad), m, (x, 0, 0))

def tag(o_name, LOD=0):
    """Encode parts (UV1 = part id) and the suggested-colour attribute on a finished object."""
    o = bpy.data.objects[o_name]; me = o.data
    uv1 = me.uv_layers.new(name='Part'); tint = me.color_attributes.new('Tint', 'BYTE_COLOR', 'CORNER'); col = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    for p in me.polygons:
        mn = me.materials[p.material_index].name; pid = PART.get(mn, 0); hx = PALETTE[mn][0].lstrip('#'); c = (1, 1, 1, 1) if mn == 'Money' else tuple(int(hx[i:i+2], 16)/255 for i in (0, 2, 4)) + (1,)
        for li in p.loop_indices: uv1.data[li].uv = (pid, 0); tint.data[li].color_srgb = c; col.data[li].color_srgb = (1, 1, 1, 1)
    return o

def finish_(name, P):
    o = join([p for p in P if p], name); tag(name); return o

# --------------------------------------------------------------- the wings
def w1(lod):
    """Evidence bag: bills inside a sealed bag (seal strip at +x, seam outline), label on top, red tag on a string."""
    if lod: return [block('a', .9, .94, .94, 1, 1, 0, False), bx((.03, W, .006), 'Plastic_Bag', (.14, 0, -.0)), bx((.11, .085, .003), 'Paper_Label', (-.04, 0, T*.47+.0015)), bx((.05, .03, .003), 'Paper_TagRed', (.12, .03, T*.47+.003), (0, 0, 20))]
    P = [block('a', .9, .94, .94, 6, 2, .0035, True)]; zl = ztop(-.045, .94, .9); zg = ztop(.10, .94, .9)
    P += [bx((.032, W*1.0, .008), 'Plastic_Bag', (.155-.016, 0, .0)), bx((.026, W*1.0+.002, .010), 'Plastic_Bag', (-.155+.013, 0, .0))]
    for s in (-1, 1): P.append(bx((L*.9, .004, .006), 'Plastic_Bag', (-.004, s*(W*.94/2+.001), 0)))
    P += [bx((.115, .088, .002), 'Paper_Label', (-.045, -.002, zl+.0006), (0, 0, 1)), bx((.115, .018, .0024), 'Paper_TagRed', (-.045, .035, zl+.0012), (0, 0, 1))]
    P += [bx((.06, .002, .0026), 'Ink', (-.05, k*.014-.02, zl+.0013)) for k in range(3)]
    P += [bx((.05, .032, .003), 'Paper_TagRed', (.10, .038, zg+.0035), (0, 0, 24)), cy(.004, .004, 'Plastic_White', (.083, .03, zg+.0055), n=6)]
    P.append(part(tube('str', [(.083, .03, zg+.006), (.11, .02, zg+.003), (.14, .0, .006)], .0012, 'Rope', 4)))
    return P
def w2(lod):
    if lod: return [block('a', 1, 1, 1, 1, 1, 0, False), band(.04, 'Paper_Strap20', 0, .002, warp=False)]
    return [block('a'), band(.038, 'Paper_Strap20', 0, .0015)]
def w3(lod):
    if lod: return [block('a', 1, 1, 1, 1, 1, 0, False), band(.05, 'Paper_StrapCasino', 0, .002, warp=False), cy(.018, .004, 'Gold_Rich', (0, 0, T/2+.003), n=8)]
    zt = ztop(0)
    return [block('a'), band(.05, 'Paper_StrapCasino', 0, .0015)] + [band(.006, 'Gold_Rich', s*.025, .0022) for s in (-1, 1)] + [cy(.019, .004, 'Gold_Rich', (0, 0, zt+.0035), n=16), cy(.013, .0045, 'Plastic_Red', (0, 0, zt+.0042), n=12)]
def chips(lod):
    """Three stacks of eight chips filling the bundle box; rim inserts are a separate white material."""
    P = []; r = .048; n = 8 if lod else 12; h = T/8
    for k, m in enumerate(('Plastic_Red', 'Plastic_Green', 'Plastic_Black')):
        x = (k-1)*.102; tilt = (0, 0, 0)
        if lod: P.append(cy(r, T, m, (x, 0, 0), n=8)); continue
        bm = bmesh.new(); rings = []
        for j in range(9):
            z = -T/2+j*h; rr = r*(1 if j % 1 == 0 else 1); rings.append([bm.verts.new((x+rr*math.cos(2*math.pi*i/n)+.0015*math.sin(j*1.7), rr*math.sin(2*math.pi*i/n)+.0015*math.cos(j*2.3), z)) for i in range(n)])
        F = []
        for j in range(8):
            for i in range(n): F.append((bm.faces.new((rings[j][i], rings[j][(i+1) % n], rings[j+1][(i+1) % n], rings[j+1][i])), 1 if (i+j) % 4 == 0 else 0))
        top = bm.faces.new(rings[8]); bot = bm.faces.new(list(reversed(rings[0])))
        me = bpy.data.meshes.new('ch');
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(me, 'ch', m); o.data.materials.append(mat('Plastic_White'))
        for p, (f, mi) in zip(o.data.polygons, F): p.material_index = mi
        part(o); P.append(o)
        P += [cy(r*.66, .0012, 'Plastic_White', (x+.0015*math.sin(8*1.7), .0015*math.cos(8*2.3), T/2+.0006), n=16), cy(r*.56, .0016, m, (x+.0015*math.sin(8*1.7), .0015*math.cos(8*2.3), T/2+.0008), n=16)]
    return P
def w4(lod):
    """Uncut sheets: 2x2 notes per sheet on top, a loose top sheet slightly askew, sheet edges from the atlas."""
    if lod: return [block('a', 1, 1, 1, 2, 2, 0, False, (2, 2))]
    a = block('a', 1, 1, .86, 2, 2, .002, False, (2, 2)); b = block('b', .985, .97, .05, 2, 2, 0, False, (2, 2)); xform(b, (.004, -.002, T*.43+T*.025+.0006), (0, 0, 2.2))
    return [a, b]
def w5(lod):
    if lod: return [block('a', 1, 1, 1, 1, 1, 0, False), band(.07, 'Gold_Rich', 0, .002, warp=False)]
    zt = ztop(0)
    return [block('a'), band(.07, 'Gold_Rich', 0, .0015)] + [band(.004, 'Gold_Pale', s*.037, .0025) for s in (-1, 1)] + [cy(.022, .004, 'Gold_Pale', (0, 0, zt+.004), n=20), cy(.015, .0045, 'Gold_Rich', (0, 0, zt+.0046), n=6)]

SETS = {'Bundle_W1': w1, 'Bundle_W2': w2, 'Bundle_W3': w3, 'Chips_W3': chips, 'Bundle_W4': w4, 'Bundle_W5': w5}
if __name__ == '__main__':
    out = os.environ.get('BUNDLE_PREVIEW')
    for name, fn in SETS.items():
        reset(); objs = [finish_(f'{name}_LOD{k}', fn(k)) for k in (0, 1)]
        for o in objs: print('BUNDLE', o.name, sum(len(p.vertices)-2 for p in o.data.polygons))
        export(name, objs, 'Bundles')
    if out:      # line-up of LOD0s (the preview colours the bill flat green; the atlas lives in Unity)
        reset(); row = []
        for k, (name, fn) in enumerate(SETS.items()):
            o = finish_(name, fn(0)); xform(o, ((k-2.5)*.4, 0, T/2)); row.append(o)
            o2 = finish_(name+'b', fn(0)); xform(o2, ((k-2.5)*.4+.03, .05, T*1.5+.002), (0, 0, 14))
        bpy.ops.mesh.primitive_plane_add(size=6); fl = bpy.context.object; fl.data.materials.append(mat('Marble_Black')); c = fl.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
        for d in c.data: d.color_srgb = (1, 1, 1, 1)
        preview(out, cam=(0, -2.3, 1.25), look=(0, 0, .03), lens=32, size=(1400, 700), bg='#2A2230')
