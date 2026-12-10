"""Renders Gus's five forms for the website's evolution row, in the same studio as his portraits.
  blender -b -P art/brand/evo.py -- OUT_DIR [pixels] [samples] [forms]
Every form is shot from one wide camera, so the growth is real and nothing is cropped, and without the portrait's
confetti, which reads as specks at this size. Writes evo1.png ... evo5.png on transparent backgrounds."""
import bpy, sys, os
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import gus2
Gm = gus2.Gm
args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
PX = int(args[1]) if len(args) > 1 else 1200
SPP = int(args[2]) if len(args) > 2 else 160
ONLY = [int(v) for v in args[3].split(',')] if len(args) > 3 else [1, 2, 3, 4, 5]

# the portrait camera's direction, pulled back to fit GUSZILLA's lamps, spikes and wheels
LOOK = Vector((0, -.3, 2.55))
CAM = LOOK + Vector((-3.25, -12.8, -.63)).normalized() * 17.5
LENS = 62
real = Gm.studio


def wide(path, cam, look, lens, size=(720, 720), spp=96, **kw):
    for o in [o for o in bpy.data.objects if o.name.startswith('cf')]: bpy.data.objects.remove(o)
    real(path, tuple(CAM), tuple(LOOK), LENS, (PX, PX), SPP, **kw)


Gm.studio = gus2.studio = wide
for lv in ONLY:
    path = f'{OUT}/evo{lv}.png'
    if lv == 1: Gm.mood('happy', path)
    else: gus2.mood2(lv, 'happy', path)
print('evo done')
