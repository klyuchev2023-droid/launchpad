"""Показ мира бездны: настоящие блоки, постройки (nbt), животные и босс мода, собранные в Blender. Не снимок из игры."""
import gzip, struct, math, random, sys, numpy as np, bpy, mathutils
from PIL import Image
import boss_gif
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
TB = R + 'assets/eternalsnow/textures/block/'
rnd = random.Random(12)

def read_nbt(path):
    b = gzip.open(path).read(); o = 0
    def take(f):
        nonlocal o
        v = struct.unpack_from('>' + f, b, o); o += struct.calcsize('>' + f); return v[0]
    def string():
        nonlocal o
        n = take('H'); s = b[o:o + n].decode('utf-8'); o += n; return s
    def val(t):
        nonlocal o
        if t in (1, 2, 3, 4, 5, 6): return take({1: 'b', 2: 'h', 3: 'i', 4: 'q', 5: 'f', 6: 'd'}[t])
        if t == 8: return string()
        if t == 9:
            it = take('b'); return [val(it) for _ in range(take('i'))]
        if t == 10:
            d = {}
            while True:
                tt = take('b')
                if not tt: return d
                k = string(); d[k] = val(tt)
        n = take('i'); return [take({7: 'b', 11: 'i', 12: 'q'}[t]) for _ in range(n)]
    t = take('b'); string(); return val(t)

W = {}
def stamp(name, ox, oy, oz):
    n = read_nbt(R + 'data/eternalsnow/structure/%s.nbt' % name)
    pal = [(p['Name'].split(':')[-1], p.get('Properties', {})) for p in n['palette']]
    for bl in n['blocks']:
        x, y, z = bl['pos']; nm, pr = pal[bl['state']]; p = (x + ox, y + oy, z + oz)
        if nm == 'air': W.pop(p, None)
        else: W[p] = nm

def island(cx, cz, r, top, depth):
    k = [rnd.uniform(.82, 1.14) for _ in range(14)]
    for x in range(int(cx - r - 3), int(cx + r + 4)):
        for z in range(int(cz - r - 3), int(cz + r + 4)):
            a = (math.atan2(z - cz, x - cx) / math.tau * 14) % 14; i = int(a)
            d = math.hypot(x - cx, z - cz) / (r * (k[i] + (k[(i + 1) % 14] - k[i]) * (a - i)))
            if d > 1: continue
            W[(x, top, z)] = 'abyss_grass'
            for j in range(1, max(1, int((1 - d) ** .7 * depth + rnd.randint(0, 2))) + 1):
                W[(x, top - j, z)] = 'abyss_soil' if j < 3 else 'abyss_stone'

def tree(x, y, z):
    h = rnd.randint(5, 7)
    for dy, rr in ((h - 3, 2), (h - 2, 2), (h - 1, 1), (h, 1)):
        for dx in range(-rr, rr + 1):
            for dz in range(-rr, rr + 1):
                if abs(dx) == rr and abs(dz) == rr and rnd.random() < .6: continue
                W[(x + dx, y + dy + 1, z + dz)] = 'verdant_leaves'
    for j in range(1, h): W[(x, y + j, z)] = 'verdant_log'

# главный остров: дом, озеро, колодец, деревья; вдали другие острова
island(0, 0, 25, 0, 14)
stamp('abyss_house', -21, -6, -17)
stamp('abyss_lake_2', 4, -4, -2)
stamp('abyss_well', 8, -6, -23)
for x, z in ((-20, 8), (-15, -18), (2, -15), (21, -3), (-8, -20), (18, 12), (-23, -3)): tree(x, 0, z)
island(-38, -34, 11, 6, 9); tree(-40, 6, -35); tree(-33, 6, -31)
island(36, -40, 13, 9, 10); stamp('abyss_crystal', 27, 8, -49)
island(2, -62, 9, -2, 8); tree(2, -2, -62)
for x, z in ((-7, 12), (14, -12), (-18, 14)):
    for j in range(1, rnd.randint(2, 4)): W[(x, j, z)] = 'abyss_crystal_block'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.cycles.transparent_max_bounces = 24
IM = {}; MATS = {}
def image(path):
    if path not in IM:
        im = bpy.data.images.load(path); IM[path] = im
    return IM[path]
def material(path, shade, colour=None, alpha=1.0, crop=False):
    key = (path, round(shade, 2), colour, alpha)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); em.inputs['Strength'].default_value = shade
    tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader'); o = N('ShaderNodeOutputMaterial')
    if path:
        t = N('ShaderNodeTexImage'); t.image = image(path); t.interpolation = 'Closest'
        L(t.outputs['Color'], em.inputs['Color']); L(t.outputs['Alpha'], mix.inputs[0])
    else:
        lin = lambda v: (v / 255) ** 2.2
        em.inputs['Color'].default_value = (lin(colour[0]), lin(colour[1]), lin(colour[2]), 1); mix.inputs[0].default_value = alpha
    L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], o.inputs[0])
    MATS[key] = m; return m

class Mesh:
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.m = []; s.mats = []
    def quad(s, pts, mat, uv=((0, 1), (1, 1), (1, 0), (0, 0))):
        i = len(s.v); s.v += pts; s.f.append((i, i + 1, i + 2, i + 3)); s.uv += list(uv)
        if mat not in s.mats: s.mats.append(mat)
        s.m.append(s.mats.index(mat))
    def make(s):
        me = bpy.data.meshes.new('g'); me.from_pydata(s.v, [], s.f); me.update()
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m)
        lay = me.uv_layers.new()
        lay.data.foreach_set('uv', np.array(s.uv, np.float32).ravel())
        sc.collection.objects.link(bpy.data.objects.new('g', me))

TEX = {'abyss_grass': ('abyss_grass_top', 'abyss_grass_side', 'abyss_soil'), 'verdant_log': ('verdant_log_top', 'verdant_log', 'verdant_log_top'),
       'abyss_log': ('abyss_log_top', 'abyss_log', 'abyss_log_top'), 'abyss_pillar': ('abyss_pillar_top', 'abyss_pillar', 'abyss_pillar_top')}
import os
VAN = {'water': (40, 190, 200), 'lime_wool': (112, 190, 40), 'green_wool': (84, 110, 30), 'white_wool': (234, 236, 236), 'chest': (168, 122, 52),
       'barrel': (132, 98, 56), 'campfire': (110, 80, 46), 'torch': (255, 214, 90), 'lantern': (255, 214, 120), 'sea_pickle': (130, 200, 70)}
DIRS = (((0, 1, 0), 1.0, [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)]), ((0, 0, 1), .82, [(0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)]),
        ((1, 0, 0), .66, [(1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)]), ((-1, 0, 0), .7, [(0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)]),
        ((0, -1, 0), .45, [(0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0)]))
THIN = {'torch': (.4, .6), 'lantern': (.3, .5), 'sea_pickle': (.3, .4), 'campfire': (0, .4), 'chest': (.07, .88)}
def solid(n): return n is not None and n not in THIN and n not in ('water', 'verdant_leaves') and 'bed' not in n
terrain = Mesh(); seen_unknown = set()
for (x, y, z), n in W.items():
    lo, hi = THIN.get(n, (0, 1))
    top = .5 if n == 'abyss_bed' else .88 if n == 'water' else None
    for d, shade, quad in DIRS:
        nb = W.get((x + d[0], y + d[1], z + d[2]))
        if n == 'water' and (nb == 'water' or (solid(nb))): continue
        if solid(nb) and n not in THIN and n != 'abyss_bed': continue
        pts = []
        for a, b, c in quad:
            if n in THIN: a, c = (a * (1 - 2 * lo) + lo) if n not in ('campfire',) else a, (c * (1 - 2 * lo) + lo) if n not in ('campfire',) else c; b = b * hi
            if top and b == 1: b = top
            pts.append((x + a, -(z + c), y + b))
        if n in VAN: mat = material(None, shade * (1.25 if n in ('torch', 'lantern') else 1), VAN[n], .62 if n == 'water' else 1.0)
        elif n == 'abyss_bed': mat = material(TB + ('abyss_bed_blanket.png' if d[1] == 1 else 'verdant_planks.png'), shade)
        else:
            names = TEX.get(n, (n, n, n)); name = names[0] if d[1] == 1 else names[2] if d[1] == -1 else names[1]
            if not os.path.exists(TB + name + '.png'):
                seen_unknown.add(name); name = 'verdant_planks' if 'verdant' in name or 'planks' in name else 'abyss_stone'
            mat = material(TB + name + '.png', shade)
        terrain.quad(pts, mat)
terrain.make()

# ---------- животные ----------
import show_animals_lib as al
def ground(x, z):
    return max((p[1] for p, n in W.items() if p[0] == int(math.floor(x)) and p[2] == int(math.floor(z)) and n != 'verdant_leaves'), default=0) + 1
def animal(name, x, z, yaw):
    Wd, H, faces = al.got[name]; m = Mesh(); gy = ground(x, z)
    ca, sa = math.cos(yaw), math.sin(yaw)
    lowest = min(24 - c[1] for f, key in faces for c in f[1])
    path = al.A + name + '.png'
    for f, key in faces:
        if key[0].startswith('saddle'): continue
        (u, v, w, h), cs = f[0], f[1]
        pts = []
        for c in cs:
            px, py, pz = -c[0] / 16, c[2] / 16, (24 - c[1] - lowest) / 16
            pts.append((x + px * ca - py * sa, -z + px * sa + py * ca, gy + pz))
        shade = 1.0 if abs(pts[0][2] - pts[2][2]) < .05 else .82
        m.quad(pts, material(path, shade), ((u / Wd, 1 - v / H), ((u + w) / Wd, 1 - v / H), ((u + w) / Wd, 1 - (v + h) / H), (u / Wd, 1 - (v + h) / H)))
    m.make()
for n, x, z, yaw in (('abyss_cow', -4.5, 9, .7), ('abyss_cow', -9, 5, 1.6), ('abyss_sheep', 1, 13.5, -.3), ('abyss_sheep', -12, 11, .4),
                     ('abyss_pig', 6.5, 16, -.8), ('abyss_chicken', -2, 17, .3), ('abyss_chicken', -.3, 18.5, -.6), ('abyss_horse', 17, 9, -1.0),
                     ('abyss_wolf', -13.5, 17, .8), ('abyss_rabbit', 3, 19.5, -.4), ('abyss_fox', 11, 17.5, -1.2)):
    animal('abyss_' + n.split('_')[1] if False else n, x, z, yaw)

# ---------- босс вдали ----------
TW, TH, nodes = boss_gif.load('emerald')
vs = np.array(boss_gif.verts(nodes, 0, 0)); zlo = vs[:, 2].min(); k = 7.0 / (vs[:, 2].max() - zlo)
path = R + 'assets/eternalsnow/textures/entity/boss3d/emerald.png'
boss = Mesh(); i = 0
FACE = ((0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (4, 5, 1, 0), (3, 2, 6, 7))
bx0, bz0 = 15, -11; by0 = ground(bx0, bz0); ca, sa = math.cos(-.35), math.sin(-.35)
for par, base, boxes, clips in nodes:
    for bx in boxes:
        x, y, z, w, h, d, U, V = bx
        dims = [max(1, math.ceil(q - 1e-4)) for q in (w, h, d)]
        for (u, vv, fw, fh), f in zip([r for r, *_ in boss_gif.hp.boxfaces([0] * 8, (U, V), dims, None)], FACE):
            pts = []
            for t in f:
                q = vs[i + t]; px, py, pz = q[0] * k, q[1] * k, (q[2] - zlo) * k
                pts.append((bx0 + px * ca - py * sa, -bz0 + px * sa + py * ca, by0 + pz))
            boss.quad(pts, material(path, .95), ((u / TW, 1 - vv / TH), ((u + fw) / TW, 1 - vv / TH), ((u + fw) / TW, 1 - (vv + fh) / TH), (u / TW, 1 - (vv + fh) / TH)))
        i += 8
boss.make()

cam = bpy.data.cameras.new('c'); cam.lens = 33; cam.clip_end = 1000
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
CLOSE = len(sys.argv) > 1
pos = mathutils.Vector((3, -34, 9) if CLOSE else (3, -46, 19)); look = mathutils.Vector((0, -10, 1.5) if CLOSE else (-1, 6, 2.5))
cam.lens = 40 if CLOSE else 33
co.location = pos; co.rotation_euler = (look - pos).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.filepath = '/tmp/claude-0/show/_w.png'
bpy.ops.render.render(write_still=True)
fg = Image.open('/tmp/claude-0/show/_w.png').convert('RGBA')
t = np.linspace(0, 1, 1080)[:, None, None]
sky = np.array((66, 205, 126)) * (1 - t) + np.array((200, 248, 208)) * t
bg = Image.fromarray(np.repeat(sky, 1920, 1).astype(np.uint8)).convert('RGBA'); bg.alpha_composite(fg)
bg.convert('RGB').save('/tmp/claude-0/show/Мир бездны %s.png' % ('вблизи' if CLOSE else 'общий вид'))
print('ok', len(W), seen_unknown)
