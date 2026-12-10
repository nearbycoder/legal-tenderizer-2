"""Sheriff Hoyt is only ever a voice on the radio, so the website's cast card shows his radio: a 1950s police set
with a sheriff's star, a glowing dial, an antenna and a handset on a coiled cord.
  blender -b -P art/brand/radio.py -- OUT_DIR [pixels] [samples]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import raccoon as R
from common import *
args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]; PX = int(args[1]) if len(args) > 1 else 1000; SPP = int(args[2]) if len(args) > 2 else 160

reset()
W, D, H = 1.30, .62, .80
box('body', (W, D, H), 'Enamel_Teal', (0, 0, H / 2 + .06), bv=.09, seg=6)
box('band', (W + .02, D + .02, .07), 'Chrome', (0, 0, .14), bv=.03, seg=3)
box('lid', (W - .08, D - .08, .05), 'Gunmetal', (0, 0, H + .085), bv=.02)
for x in (-.52, .52):                     # rubber feet
    for y in (-.2, .2): cyl('foot', .06, .06, 'Rubber', (x, y, .03))
# the speaker: chrome bars over a dark cloth
box('cloth', (.56, .02, .50), 'Leather', (-.30, -D / 2 - .005, .50), bv=.01)
box('frame', (.62, .03, .56), 'Chrome', (-.30, -D / 2 - .012, .50), bv=.02)
box('hole', (.54, .04, .48), 'Leather', (-.30, -D / 2 - .02, .50), bv=.01)
for i in range(7): box('bar', (.52, .03, .022), 'Chrome', (-.30, -D / 2 - .035, .30 + i * .066), bv=.008)
# the dial: amber glass with a needle
cyl('dialrim', .19, .05, 'Brass', (.33, -D / 2 - .01, .58), (90, 0, 0), bv=.012, n=48)
cyl('dial', .16, .05, 'Glow_Amber', (.33, -D / 2 - .02, .58), (90, 0, 0), bv=.005, n=48)
for a in range(-60, 61, 20):
    x, z = .33 + .13 * math.sin(math.radians(a)), .58 + .13 * math.cos(math.radians(a))
    box('tick', (.012, .01, .035), 'Ink', (x, -D / 2 - .05, z), (0, -a, 0), bv=0)
box('needle', (.012, .01, .15), 'Enamel_Coral', (.36, -D / 2 - .055, .62), (0, 18, 0), bv=0)
for x in (.22, .44):                      # knobs
    cyl('knob', .055, .07, 'Enamel_Cream', (x, -D / 2 - .03, .24), (90, 0, 0), bv=.015, n=32)
    cyl('cap', .03, .02, 'Chrome', (x, -D / 2 - .07, .24), (90, 0, 0), bv=.005, n=24)
box('lamp', (.07, .03, .07), 'Glow_Coral', (.33, -D / 2 - .02, .80), bv=.02)
# the sheriff's star on the band
star = []
for i in range(10):
    r = .15 if i % 2 == 0 else .064; a = math.radians(90 + i * 36)
    star.append((r * math.cos(a), r * math.sin(a)))
import bmesh
bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in star]; f = bm.faces.new(vs)
r = bmesh.ops.extrude_face_region(bm, geom=[f]); [v.co.__setitem__(1, -.03) for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]
me = bpy.data.meshes.new('star'); bm.to_mesh(me); o = bpy.data.objects.new('star', me); bpy.context.scene.collection.objects.link(o)
o.data.materials.append(mat('Gold')); o.location = (0, -D / 2 - .03, .14)
sphere('stud', .03, 'Gold', (0, -D / 2 - .065, .14), u=16, v=10)
# antenna and handle
cyl('abase', .05, .06, 'Chrome', (.50, .16, H + .12))
tube('ant', [(.50, .16, H + .14), (.62, .22, H + .95)], .014, 'Chrome', 10)
sphere('tip', .035, 'Chrome', (.62, .22, H + .97))
tube('handle', [(-.42, 0, H + .1), (-.42, 0, H + .26), (-.20, 0, H + .30), (.02, 0, H + .26), (.02, 0, H + .1)], .03, 'Leather', 12, smooth_pts=6)
# the handset on its hook, with a coiled cord
cyl('hook', .03, .10, 'Chrome', (-W / 2 - .03, -.05, .62), (0, 90, 0))
box('mic', (.16, .12, .34), 'Rubber', (-W / 2 - .14, -.10, .54), (0, 0, -8), bv=.05, seg=4)
cyl('grill', .05, .03, 'Chrome', (-W / 2 - .15, -.17, .62), (90, 0, -8), bv=.008, n=24)
pts = [(-W / 2 - .14 + .045 * math.cos(t * 2.2), -.10 + .045 * math.sin(t * 2.2), .36 - t * .011) for t in [i * .25 for i in range(0, 96)]]
pts += [(-W / 2 - .02, -.05, -.70 + .9)]
tube('cord', pts, .012, 'Rubber', 8)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    for p in o.data.polygons: p.use_smooth = True
bake_ao([o for o in bpy.data.objects if o.type == 'MESH'], .12, 16)
R.studio(f'{OUT}/radio.png', (-1.15, -4.6, 1.55), (-.05, 0, .70), 78, (PX, PX), SPP)
print('radio done')
