"""Preview only: rebuilds a wing from its exported FBX files exactly as layout.json says SceneBuilder should, places the props in
dressing.json, lights it like hall.py (game-style materials, no bounce, haze) and renders views. Nothing here is exported.
  WING=1 VIEWS="hall,pit,lobby" [MONEY=0|1] [GUS=1] [W=1280] [SPP=48] blender -b -P art/blender/wings_preview.py
  -> $LT_PREVIEW/w<n>_<view>.png"""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from common import *
import pal_wings, hall
from hall import put, lamp, lin, gamemat
import numpy as np
OUT = os.environ.get('LT_PREVIEW', '/tmp'); W = int(os.environ.get('W', 1280)); SPP = int(os.environ.get('SPP', 48)); N = int(os.environ.get('WING', 1))
MONEY = os.environ.get('MONEY', '0') == '1'; GUS = os.environ.get('GUS', '1') == '1'
ENV = os.path.join(MODELS, 'Env', f'W{N}'); LAY = json.load(open(os.path.join(ENV, 'layout.json'))); HL = LAY['half']; D = LAY['drop']; T = LAY['floorTile']; LV = len(HL)
DRS = json.load(open(os.path.join(ENV, 'dressing.json'))) if os.path.exists(os.path.join(ENV, 'dressing.json')) else {'props': [], 'lights': []}
H, CEIL, LZ, LX, LC = 32., 13., -48., 16., 6.5
E = f'Env/W{N}/'
AMB = {1: ('#7f97a8', '#55697a', '#2e3640', '#3b5566'), 2: ('#b08a62', '#7a5a40', '#3a2a20', '#6a4a30'), 3: ('#a77ab8', '#6a3b7a', '#2a1636', '#5a2a6a'), 4: ('#86b096', '#4f7a5e', '#1e3326', '#3e6a4c'), 5: ('#c9a66a', '#8a6a3a', '#3a2a16', '#7a5a30')}
hall.SKY, hall.EQU, hall.GRD, hall.FOG = [srgb(h) for h in AMB[N]]      # the wing's ambient, as Wing.cs gives the game
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def LY(l): return -D*(l+1)

def build():
    bay = LAY['lamps'].get('bay', {}); bc = hexc(bay.get('color', '#FFC88A')); bi = bay.get('intensity', 5.5)
    for i in range(8):
        c = -28+i*8
        def wb(p, yaw):
            put(E+'WallBay', p, yaw); t = math.radians(yaw)
            for s in (-1.8, 1.8): lamp((p[0]+s*math.cos(t)+.75*math.sin(t), 7.8, p[2]-s*math.sin(t)+.75*math.cos(t)), bc, bi)
        wb((c, 0, H), 180); wb((H, 0, c), -90); wb((-H, 0, c), 90)
        if abs(c) > 16: wb((c, 0, -H), 0)
        put(E+'Header', (-14+i*4, 0, -H), 0)
    for l in range(LV):
        h = HL[l]; y = LY(l); inner = HL[l+1] if l+1 < LV else 0
        for i in range(int(round(h))):
            c = -h+1+i*2; r = E+f'Riser{l}'
            put(r, (c, y, h), 180); put(r, (c, y, -h), 0); put(r, (h, y, c), -90); put(r, (-h, y, c), 90)
        n = int(round(2*h/T))
        for i in range(n):
            for j in range(n):
                x, z = -h+T/2+T*i, -h+T/2+T*j
                if max(abs(x), abs(z)) < inner: continue
                put(E+f'Floor{l}', (x, y, z))
        k = l % 4; s0 = 15 if l == 0 else h-1
        put(E+f'Stair{l}', ((-s0, y+D, -h), (h, y+D, -(h-1)), (h-1, y+D, h), (-h, y+D, h-1))[k], (0, -90, 180, 90)[k])
    skip = LAY.get('ceilingSkip')
    for x in range(16):
        for z in range(16):
            px, pz = -30+x*4, -30+z*4
            if skip and abs(px) < skip and abs(pz) < skip: continue
            put(E+'Ceiling', (px, CEIL-.3, pz), (x+z) % 2*90)
    for i in range(8): put(E+'LobbyWall', (-14+i*4, 0, LZ))
    for i in range(4): put(E+'LobbyWall', (-LX, 0, LZ+2+i*4), 90); put(E+'LobbyWall', (LX, 0, LZ+2+i*4), -90); put(E+'Rail', (9+i*2, 0, -32.25))
    for i in range(2): put(E+'Rail', (-7+i*2, 0, -32.25))
    for x in range(16):
        for z in range(8): put(E+'FloorLobby', (-15+x*2, 0, LZ+1+z*2))
    for x in range(8):
        for z in range(4): put(E+'LobbyCeil', (-14+x*4, LC, LZ+2+z*4))
    lc = hexc(LAY['lamps'].get('lobby', {}).get('color', '#FFD69E'))
    for x in range(4):
        for z in range(2): lamp((-12+x*8, LC-.5, LZ+4+z*8), lc, 46, spot=125, sh=x in (1, 2) and z == 0)
    for p in DRS['props']: put(DRS['model'], p['pos'], p['yaw'], only=p['name'], sh=p.get('shadows', True))
    for l in DRS['lights']:
        if l.get('type') == 'Spot': lamp(l['pos'], hexc(l['color']), l['intensity'], at=l.get('at'), ang=l.get('angle', 60), sh=l.get('shadow', False))
        else: lamp(l['pos'], hexc(l['color']), l['intensity'])
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = float(os.environ.get('SUN', 1.4))*math.pi; sun.color = lin(*hexc(LAY['lamps'].get('key', {}).get('color', '#FFEACC')))[:3]; sun.angle = .01; o = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(o); o.visible_glossy = False
    a, b = math.radians(46), math.radians(38); d = Vector((-math.sin(b)*math.cos(a), -math.cos(b)*math.cos(a), -math.sin(a))); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if GUS:
        put('Props/Shredder', (0, 0, -46.75), 0, sh=True); put('Props/Nickel', (4.4, 0, -44.6), 20, sh=True, scale=1.12)

def money(n=150000):
    """Loose bundles heaped over the top level like a fresh wing (MONEY=1)."""
    rng = np.random.default_rng(4); x = rng.uniform(-H, H, n); z = rng.uniform(-H, H, n); y = np.array([hall.dunes(a, b) for a, b in zip(x, z)])
    base = np.array([(sx*.155, sy*.0675, sz*.026) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]); e = np.stack([rng.normal(0, .2, n), rng.normal(0, .2, n), rng.uniform(0, 6.28, n)], 1)
    cx, sx_ = np.cos(e[:, 0]), np.sin(e[:, 0]); cy, sy_ = np.cos(e[:, 1]), np.sin(e[:, 1]); cz, sz_ = np.cos(e[:, 2]), np.sin(e[:, 2])
    Rm = np.empty((n, 3, 3)); Rm[:, 0] = np.stack([cz*cy, cz*sy_*sx_-sz_*cx, cz*sy_*cx+sz_*sx_], 1); Rm[:, 1] = np.stack([sz_*cy, sz_*sy_*sx_+cz*cx, sz_*sy_*cx-cz*sx_], 1); Rm[:, 2] = np.stack([-sy_, cy*sx_, cy*cx], 1)
    V = np.einsum('nij,vj->nvi', Rm, base) + np.stack([-x, -z, y], 1)[:, None, :]
    Fc = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)]); faces = (Fc[None]+np.arange(n)[:, None, None]*8).reshape(-1, 4)
    me = bpy.data.meshes.new('money'); me.vertices.add(n*8); me.vertices.foreach_set('co', V.reshape(-1).astype('f4')); me.loops.add(len(faces)*4); me.loops.foreach_set('vertex_index', faces.reshape(-1).astype('i4')); me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', (np.arange(len(faces))*4).astype('i4')); me.update(); me.validate()
    att = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); att.data.foreach_set('color_srgb', np.tile([1, 0, .5, 1], len(me.loops)).astype('f4'))
    PALETTE['MoneyPile'] = ('#6CC83A', 0, .3, 0); me.materials.append(gamemat('MoneyPile')); link(me, 'money')
    g = 64; vs = [(-(-H+2*H*i/g), -(-H+2*H*j/g)) for j in range(g+1) for i in range(g+1)]; vs = [(a, b, hall.dunes(-a, -b)-.04) for a, b in vs]
    me = bpy.data.meshes.new('u'); me.from_pydata(vs, [], [(j*(g+1)+i, j*(g+1)+i+1, (j+1)*(g+1)+i+1, (j+1)*(g+1)+i) for j in range(g) for i in range(g)]); PALETTE['MoneyUnder'] = ('#2E7A22', 0, .2, 0); me.materials.append(gamemat('MoneyUnder')); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color_srgb', np.tile([.8, 0, .5, 1], len(me.loops)).astype('f4')); link(me, 'u')

def views():
    b = LY(LV-1); V = {'lobby': ((0, 1.7, -42), (0, 3.4, 0), 72), 'hall': ((2, 3.4, -24), (-4, 5.4, 20), 72), 'wall': ((8, 4.2, 8), (30, 6.5, 22), 72), 'bay': ((4, 5, 18), (4, 6.5, 32), 62),
         'back': ((6, 4.5, 14), (-1, 5.5, -32), 72), 'up': ((0, 4, -10), (0, 13, 14), 72), 'left': ((2, 1.7, -42), (-16, 2.2, -42), 72), 'right': ((0, 1.7, -41), (16, 2.0, -42), 72), 'lup': ((0, 1.7, -35), (0, 5, -44), 80),
         'pit': ((-14, 2, -30), (4, b*.6, 8), 76), 'pit2': ((22, 3, -24), (-4, b*.65, 6), 76), 'over': ((27, 11.5, -27), (-2, b*.7, 8), 74), 'stair': ((-5, .6, -27), (-12, -2.2, -31), 66), 'header': ((0, 3, -18), (0, 9.5, -32), 64), 'ceil': ((6, 6, 6), (12, 13, 14), 70)}
    for l in range(LV):
        h = HL[l]; y = LY(l); ni = HL[l+1] if l+1 < LV else 0; V[f'l{l}'] = ((h*.55, y+1.7, -h*.5), (-(ni*.3), y+1.2, ni+.5 if ni else 0), 74)
        V[f'r{l}'] = ((h*.25, y+1.7, h-5.5), (h*.25-3, y+D*.55, h), 64)
    return V
if __name__ == '__main__':
    reset(); build()
    if MONEY: money()
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'METAL'
    cy = sc.cycles; cy.device = 'GPU'; cy.samples = SPP; cy.use_denoising = True; cy.max_bounces = 3; cy.diffuse_bounces = 0; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.sample_clamp_indirect = 4; cy.use_light_tree = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.01, .007, .01, 1)
    sc.view_settings.view_transform = 'ACES 1.3'; sc.view_settings.exposure = float(os.environ.get('EV', .5)); sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True; sc.render.resolution_x = W; sc.render.resolution_y = W*9//16
    VV = views(); extra = json.loads(os.environ.get('CAMS', '{}'))
    VV.update({k: tuple(v) for k, v in extra.items()})
    for v in os.environ.get('VIEWS', 'hall').split(','):
        p, at, fov = VV[v]; c = bpy.data.cameras.new(v); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); c.clip_start = .05; c.clip_end = 300; o = bpy.data.objects.new(v, c); sc.collection.objects.link(o); o.location = (-p[0], -p[2], p[1]); o.rotation_euler = (Vector((-at[0], -at[2], at[1]))-o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
        sc.render.filepath = f'{OUT}/w{N}_{v}{os.environ.get("TAG", "")}.png'; bpy.ops.render.render(write_still=True); print('VIEW', v)
