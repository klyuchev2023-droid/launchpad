"""Картинка животных бездны: берёт те же грани, что и текстуры, и рисует их в 3D."""
import math, sys, numpy as np, bpy, mathutils
from PIL import Image, ImageDraw, ImageFont
import crisp
got = {}
crisp.assemble = lambda W, H, faces, draw, name, suffix: got.__setitem__(name, (W, H, faces))
src = open('world.py').read()
import hd_mobs, hdpaint as hp
ns = {'crisp': crisp, 'hd_mobs': hd_mobs, 'hp': hp, 'math': math}
a = src.index('# ---------- животные: чёткие'); b = src.index("print('world ok')") if "print('world ok')" in src else src.index('# ---------- ещё животные')
exec(src[a:b], ns)
a = src.index('# ---------- ещё животные'); b = src.index('for n, ru, en in ((\'abyss_horse\'', a)
exec(src[a:b], ns)
A = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/'
def shot(name):
    W, H, faces = got[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.cycles.transparent_max_bounces = 12
    img = bpy.data.images.load(A + name + '.png')
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    t = N('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Closest'
    em = N('ShaderNodeEmission'); L(t.outputs['Color'], em.inputs['Color'])
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L(geo.outputs['True Normal'], dot.inputs[0]); dot.inputs[1].default_value = mathutils.Vector((-.35, -.55, .75)).normalized()
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.3; mr.inputs['To Min'].default_value = .6; mr.inputs['To Max'].default_value = 1.12
    L(dot.outputs['Value'], mr.inputs['Value']); L(mr.outputs['Result'], em.inputs['Strength'])
    tr = N('ShaderNodeBsdfTransparent'); mix = N('ShaderNodeMixShader'); o = N('ShaderNodeOutputMaterial')
    L(t.outputs['Alpha'], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], o.inputs[0])
    vs = []; polys = []; uvs = []
    for f, key in faces:
        if key[0].startswith('saddle'): continue
        (u, v, w, h), cs = f[0], f[1]
        i = len(vs); vs += [(-c[0], c[2], 24 - c[1]) for c in cs]
        polys.append((i, i + 1, i + 2, i + 3))
        uvs += [(u / W, 1 - v / H), ((u + w) / W, 1 - v / H), ((u + w) / W, 1 - (v + h) / H), (u / W, 1 - (v + h) / H)]
    me = bpy.data.meshes.new('g'); me.from_pydata(vs, [], polys); me.update(); me.materials.append(m)
    lay = me.uv_layers.new()
    for k, p in enumerate(uvs): lay.data[k].uv = p
    sc.collection.objects.link(bpy.data.objects.new('g', me))
    q = np.array(vs); lo, hi = q.min(0), q.max(0); mid = (lo + hi) / 2
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(hi - lo) * 1.35; cam.clip_end = 1000
    co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
    az, el = math.radians(52), math.radians(16)
    d = mathutils.Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    co.location = mathutils.Vector(mid) + d * 300; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    sc.render.resolution_x = sc.render.resolution_y = 420; sc.render.filepath = '/tmp/claude-0/show/_a.png'
    bpy.ops.render.render(write_still=True)
    return Image.open('/tmp/claude-0/show/_a.png').convert('RGBA')
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
out = Image.new('RGBA', (1680, 920), (58, 40, 108, 255))
for i, (n, label) in enumerate((('abyss_cow', 'Корова'), ('abyss_sheep', 'Овца'), ('abyss_pig', 'Свинья'), ('abyss_chicken', 'Курица'),
                                  ('abyss_horse', 'Лошадь'), ('abyss_wolf', 'Волк'), ('abyss_rabbit', 'Кролик'), ('abyss_fox', 'Лиса'))):
    x, y = i % 4 * 420, i // 4 * 460
    out.alpha_composite(shot(n), (x, y)); ImageDraw.Draw(out).text((x + 210, y + 440), label, font=F, fill=(255, 255, 255), anchor='mm')
out.save('/tmp/claude-0/show/Животные бездны.png')
