"""Renders the sequel's logo pieces in the first logo's style (cream or mint face, gold rim, maroon outline and depth):
the big mint "2" and the MINT CONDITION ribbon.  blender -b -P art/brand/parts.py -- OUT_DIR
Each piece is rendered alone on a transparent background at PX pixels per Blender unit; art/brand/logo.py composites them."""
import bpy, sys, math, os
from mathutils import Vector

OUT = sys.argv[-1]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FONT = ROOT + '/game/Assets/Resources/Fonts/LilitaOne.ttf'
PX = 400          # pixels per Blender unit
TILT = 14         # degrees the camera looks down, so the maroon depth shows under each shape
ONLY = os.environ.get('ONLY', '')


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 160; sc.cycles.use_denoising = True
    try:
        sc.cycles.device = 'GPU'
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = True
    except Exception as e:
        print('cpu', e)
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; bg = N['Background']
    # a studio dome: warm bright top, dark maroon floor, so gold has something to reflect
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = .35; e[0].color = lin('#2a0c12'); e[1].position = .75; e[1].color = lin('#fff1d6')
    nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55
    def light(p, energy, size, col):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = energy; l.size = size; l.color = col[:3]
        o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o)
        o.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    light((-4, -3, 9), 1300, 5, lin('#fff4e0'))      # key, upper left
    light((6, -2, 5), 420, 4, lin('#ffe2b0'))        # warm fill, right
    light((0, 8, 4), 400, 8, lin('#ffd6a0'))         # back rim
    light((0, -6, 1.2), 160, 10, lin('#ffffff'))     # low front strip for the gold bevel
    return sc


def material(name, base, rough=.4, metal=0., top=None, axis='Y', lo=0., hi=1., coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if coat:
        b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .18
    if top:   # vertical gradient in object space, light at the top like the first logo's letters
        tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        mr = N.new('ShaderNodeMapRange'); nt.links.new(sep.outputs[axis], mr.inputs[0])
        mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi
        ramp = N.new('ShaderNodeValToRGB'); nt.links.new(mr.outputs[0], ramp.inputs[0])
        ramp.color_ramp.elements[0].color = lin(base); ramp.color_ramp.elements[1].color = lin(top)
        nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = lin(base)
    return m


def to_mesh(curve_obj):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(curve_obj.evaluated_get(dg))
    o = bpy.data.objects.new(curve_obj.name + '_m', me); bpy.context.scene.collection.objects.link(o)
    o.matrix_world = curve_obj.matrix_world.copy()
    bpy.data.objects.remove(curve_obj)
    return o


def text_curve(body, size, spacing=1.0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = body; c.font = bpy.data.fonts.load(FONT, check_existing=True)
    c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = spacing
    return c


def poly_curve(pts):
    c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, (x, y) in zip(s.points, pts): p.co = (x, y, 0, 1)
    s.use_cyclic_u = True
    return c


def layered(make, z, unit, face, rim, out, depth=.32, outline=.075, rimw=.034, name='s', face_bevel=.022):
    """One shape as three stacked slabs: maroon back with depth, gold rim, then the face. The wide maroon outline is
    added in 2D by art/brand/logo.py (a round dilation), because curve offsets spike at the font's sharp corners."""
    outline = .014
    made = []
    for nm, off, ext, bev, zz, mats in (
            ('out', (rimw + outline) * unit, depth * unit, .012 * unit, z - depth * unit, out),
            ('rim', rimw * unit, .03 * unit, .02 * unit, z + .01 * unit, rim),
            ('face', -.004 * unit, .02 * unit, face_bevel * unit, z + .065 * unit, face)):
        c = make()
        c.offset = off; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 5
        c.resolution_u = 24 if c.bl_rna.identifier == 'TextCurve' else 4
        o = bpy.data.objects.new(f'{name}_{nm}', c); bpy.context.scene.collection.objects.link(o)
        o.location.z = zz
        c.materials.append(mats)
        made.append(to_mesh(o))
    return made


def camera(sc, cx, cy, w, h):
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'
    o = bpy.data.objects.new('c', cam); sc.collection.objects.link(o); sc.camera = o
    t = math.radians(TILT)
    o.rotation_euler = (t, 0, 0)
    o.location = (cx, cy - 30 * math.sin(t), 30 * math.cos(t))
    cam.ortho_scale = max(w, h)
    sc.render.resolution_x = int(w * PX); sc.render.resolution_y = int(h * PX)
    cam.sensor_fit = 'AUTO'


def render(sc, name):
    sc.render.filepath = f'{OUT}/{name}.png'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    bpy.ops.render.render(write_still=True)


def mats():
    return dict(
        mint=material('mint', '#16a05c', .3, top='#8ff0b4', lo=-.8, hi=.9, coat=.5),
        cream=material('cream', '#e9b978', .38, top='#fff0d2', lo=-.16, hi=.16, coat=.25),
        gold=material('gold', '#e7a43a', .2, 1.),
        maroon=material('maroon', '#3c0a17', .42),
        ribbon=material('ribbon', '#0a4a33', .42, top='#17855c', lo=-.3, hi=.3, coat=.25),
        tail=material('tail', '#07372a', .5, top='#0f6146', lo=-.5, hi=.1),
        fold=material('fold', '#062a1d', .6),
    )


# ---------------------------------------------------------------- the "2"
if ONLY in ('', 'two'):
    sc = reset(); M = mats()
    layered(lambda: text_curve('2', 2.0), 0, 1.0, M['mint'], M['gold'], M['maroon'], depth=.36, outline=.085, rimw=.075, name='two',
            face_bevel=.03)
    camera(sc, 0, -.12, 2.1, 2.3)
    render(sc, 'two')

# ---------------------------------------------------------------- the ribbon
if ONLY in ('', 'ribbon'):
    sc = reset(); M = mats()
    W, H = 3.3, .52          # the main band
    TW, drop, notch = .62, .16, .2
    # band
    layered(lambda: poly_curve([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]), 0, .55, M['ribbon'], M['gold'],
            M['maroon'], depth=.25, outline=.07, rimw=.045, name='band', face_bevel=.01)
    for s in (-1, 1):   # tails tucked behind, lower, with a V notch; and the dark fold that joins them
        x0 = s * (W / 2 - .18); x1 = s * (W / 2 + TW)
        tail = [(x0, -H / 2 - drop), (x1, -H / 2 - drop), (x1 - s * notch, H / 2 - drop - H / 2 + H / 2 * 0), (x1, H / 2 - drop),
                (x0, H / 2 - drop)]
        tail = [(x0, -H / 2 - drop), (x1, -H / 2 - drop), (x1 - s * notch, -drop), (x1, H / 2 - drop), (x0, H / 2 - drop)]
        if s < 0: tail = tail[::-1]
        layered(lambda t=tail: poly_curve(t), -.2, .55, M['tail'], M['gold'], M['maroon'], depth=.2, outline=.07, rimw=.045,
                name='tail', face_bevel=.01)
        fold = [(x0, -H / 2), (s * W / 2, -H / 2), (x0, -H / 2 - drop)]
        if s < 0: fold = fold[::-1]
        c = poly_curve(fold); c.extrude = .01; o = bpy.data.objects.new('fold', c); sc.collection.objects.link(o); o.location.z = -.1
        c.materials.append(M['fold'])
    layered(lambda: text_curve('MINT CONDITION', .36, 1.06), .1, .3, M['cream'], M['gold'], M['maroon'], depth=.14, outline=.09,
            rimw=.055, name='txt', face_bevel=.012)
    camera(sc, 0, -.12, W + 2 * TW + .5, H + 2 * drop + .5)
    render(sc, 'ribbon')
