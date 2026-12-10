"""Full-body renders of the cast for the website, in the same studio and poses as their portraits.
  blender -b -P art/brand/bodies.py -- OUT_DIR WIDTH HEIGHT SAMPLES who:mood[:yaw] ...
The portrait camera is turned to frame the whole character instead of the head. 'nickel' comes from raccoon.py,
everyone else from cast.py. Writes OUT_DIR/body_<who>_<mood>.png on a transparent background."""
import bpy, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import raccoon as R
import cast
args = sys.argv[sys.argv.index('--') + 1:]
OUT, W, H, SPP = args[0], int(args[1]), int(args[2]), int(args[3])
JOBS = args[4:]
real = R.studio
YAW = [0.0]


def whole(path, cam, look, lens, size=(720, 720), spp=96, key=1.0):
    lo = Vector((1e9,) * 3); hi = -lo
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.hide_render: continue
        for c in o.bound_box:
            v = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, v)); hi = Vector(map(max, hi, v))
    ctr = (lo + hi) / 2
    d = Vector(cam) - Vector(look); d.z = d.length * .12; d = Matrix.Rotation(math.radians(YAW[0]), 3, 'Z') @ d.normalized()
    lens = 70; half_v = math.atan(18 / lens) * (min(W, H) / max(W, H) if W > H else 1)
    half_h = math.atan(18 / lens) * (1 if W >= H else W / H)
    ext = hi - lo; need = max(ext.z / 2 / math.tan(half_v), max(ext.x, ext.y) / 2 / math.tan(half_h)) * 1.06
    real(path, tuple(ctr + d * need), tuple(ctr), lens, (W, H), SPP, key)


R.studio = whole
for job in JOBS:
    who, mood, *yaw = job.split(':'); YAW[0] = float(yaw[0]) if yaw else 0.0
    path = f'{OUT}/body_{who}_{mood}.png'
    if who == 'nickel': R.mood(mood, path, 4.0, SPP, W)
    else: cast.mood_shot(who, mood, path, 4.0, SPP, W)
print('bodies done')
