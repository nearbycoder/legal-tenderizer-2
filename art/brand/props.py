"""Renders the machines for the website's pillar cards, on transparent backgrounds.
  blender -b -P art/brand/props.py -- OUT_DIR [Name ...]
Materials come from the FBX by name and are rebuilt from art/blender/common.py's palette."""
import bpy, sys, math, os
from mathutils import Vector
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, ROOT + '/art/blender')
import common
for m in ('pal_cast', 'pal_machines', 'pal_wings'):
    try: __import__(m)
    except Exception as e: print('palette', m, e)
args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
# name: (fbx, yaw degrees, camera elevation degrees, pixels)
SHOTS = {
    'Dozer': ('Props/Dozer.fbx', 35, 22, 900), 'Harvester': ('Props/Harvester.fbx', 35, 22, 900),
    'Claw': ('Props/Claw.fbx', 25, 12, 1600), 'Drone': ('Props/Drone.fbx', 30, 18, 1100),
    'Gus5': ('Props/Gus5.fbx', 20, 10, 1000), 'Gus5Front': ('Props/Gus5.fbx', 6, 6, 1200),
    'Cannon': ('Player/Cannon.fbx', -60, 20, 800), 'Vacuum': ('Player/Vacuum.fbx', -60, 20, 800),
    'Shovel': ('Player/Shovel.fbx', -50, 20, 800), 'Bucket': ('Player/Bucket.fbx', 30, 25, 700), 'Conveyor': ('Props/Conveyor.fbx', 40, 30, 1300),
    'Nickel': ('Props/Nickel.fbx', 20, 8, 900), 'Audit': ('Props/Audit.fbx', 15, 8, 900),
    'FreightLift': ('Props/FreightLift.fbx', 25, 12, 900), 'VaultDoor': ('Props/VaultDoor.fbx', 20, 8, 900),
}
names = args[1:] or list(SHOTS)


def fix_materials():
    for m in list(bpy.data.materials):
        base = m.name.split('.')[0]
        if base in common.PALETTE:
            hx, metal, smooth, em = common.PALETTE[base]
            m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
            if not b: continue
            for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
            b.inputs['Base Color'].default_value = common.srgb(hx); b.inputs['Metallic'].default_value = metal
            b.inputs['Roughness'].default_value = 1 - smooth
            if em:
                b.inputs['Emission Color'].default_value = common.srgb(hx); b.inputs['Emission Strength'].default_value = em
        else:
            print('MAT?', m.name)


for name in names:
    fbx, yaw, elev, px = SHOTS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f'{common.MODELS}/{fbx}')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in meshes:   # keep only the best LOD
        if 'LOD' in o.name and 'LOD0' not in o.name: bpy.data.objects.remove(o)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    fix_materials()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 128; sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.cycles.device = 'GPU'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = True
    except Exception: pass
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (1, .9, .82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    lo = Vector((1e9,) * 3); hi = -lo
    for o in meshes:
        for c in o.bound_box:
            v = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, v)); hi = Vector(map(max, hi, v))
    ctr = (lo + hi) / 2; size = (hi - lo).length
    def light(d, e, s, col):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e * size * size; l.size = size * s; l.color = col
        ob = bpy.data.objects.new('l', l); ob.location = ctr + Vector(d) * size * 1.6; sc.collection.objects.link(ob)
        ob.rotation_euler = (ctr - ob.location).to_track_quat('-Z', 'Y').to_euler()
    light((-1, -1.2, 1.3), 55, .8, (1, .93, .82)); light((1.4, -.4, .5), 18, .8, (.75, .85, 1)); light((.3, 1.5, 1), 60, .8, (1, .8, .6))
    cam = bpy.data.cameras.new('c'); cam.lens = 50; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    yr, er = math.radians(yaw), math.radians(elev)
    d = Vector((math.sin(yr) * math.cos(er), -math.cos(yr) * math.cos(er), math.sin(er)))
    co.location = ctr + d * size * 1.9; co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = sc.render.resolution_y = px
    # frame it tightly: fit the bounds to the view
    cam.lens = 50 * 1.9 / 1.45
    sc.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
