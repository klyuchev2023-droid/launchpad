"""Показ мобов с HD-текстурами (рендер в Blender)."""
import math, bpy, mathutils, sys
from PIL import Image, ImageDraw, ImageFont
import hdpaint as hp, mobs, quantum_tex as q, hd_mobs, crisp
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)

def render(faces, tex_path, W, H, size=(420, 460), az=32, el=14, out='/tmp/claude-0/show/_m.png'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    img = bpy.data.images.load(tex_path)
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    t = N('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L(geo.outputs['True Normal'], dot.inputs[0]); dot.inputs[1].default_value = mathutils.Vector((-.35, -.55, .75)).normalized()
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.3; mr.inputs['To Min'].default_value = .55; mr.inputs['To Max'].default_value = 1.12
    L(dot.outputs['Value'], mr.inputs['Value'])
    em = N('ShaderNodeEmission'); L(t.outputs['Color'], em.inputs['Color']); L(mr.outputs['Result'], em.inputs['Strength'])
    tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(t.outputs['Alpha'], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    o = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs[0])
    verts, polys, uvs = [], [], []
    for (u, v, w, h), c, *_ in faces:
        n = len(verts); verts += [(-p[0], p[2], 24 - p[1]) for p in c]
        polys.append((n, n + 1, n + 2, n + 3))
        uvs += [(u / W, 1 - v / H), ((u + w) / W, 1 - v / H), ((u + w) / W, 1 - (v + h) / H), (u / W, 1 - (v + h) / H)]
    me = bpy.data.meshes.new('g'); me.from_pydata(verts, [], polys); me.update(); me.materials.append(m)
    lay = me.uv_layers.new()
    for i, p in enumerate(uvs): lay.data[i].uv = p
    sc.collection.objects.link(bpy.data.objects.new('g', me))
    import numpy as np
    vs = np.array(verts); mid = (vs.max(0) + vs.min(0)) / 2
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(vs.max(0) - vs.min(0)) * 1.35
    co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
    a, e = math.radians(az), math.radians(el)
    d = mathutils.Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    co.location = mathutils.Vector(mid) + d * 100; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    return Image.open(out).convert('RGBA')

def sheet(items, out, cols):
    W, H = 420, 510; rows = (len(items) + cols - 1) // cols
    s = Image.new('RGBA', (W * cols, H * rows), (58, 40, 108, 255)); d = ImageDraw.Draw(s)
    for i, (label, im) in enumerate(items):
        x, y = i % cols * W, i // cols * H; s.alpha_composite(im, (x, y)); d.text((x + W // 2, y + 484), label, font=F, fill=(255, 255, 255), anchor='mm')
    s.convert('RGB').save(out)

if __name__ == '__main__':
    items = []
    for name, label in (('abyss_golem', 'Голем бездны'), ('abyss_hound', 'Зверь бездны'), ('abyss_eye', 'Око бездны')):
        cls, parts = mobs.MOBS[name]; uv, W = mobs.pack(parts); faces = []; i = 0
        for p in parts:
            if p['name'].startswith('orbit'): p['rot'] = (0, int(p['name'][-1]) * 1.5708 + .8, 0)
        for p in parts:
            for c in p['cubes']:
                cs = [hd_mobs.posed(parts, p, q_) for q_ in hp.corners(*c[:6])]
                faces += hp.boxfaces(cs, uv[i], tuple(math.ceil(v) for v in c[3:6]), c[6]); i += 1
        items.append((label, render(faces, mobs.T + name + '.png', W, W)))
    for name, label, parts, H in (('quantum_zombie', 'Квантовый зомби', q.zm, 64), ('quantum_skeleton', 'Квантовый скелет', q.sk, 32),
                                  ('quantum_creeper', 'Квантовый крипер', q.cr, 32), ('quantum_silverfish', 'Квантовая чешуйница', q.sf + crisp.fins(), 32)):
        faces = []
        for p in parts:
            x, y, z, w, h, d = p['cubes'][0][:6]
            faces += hp.boxfaces([hd_mobs.posed(parts, p, q_) for q_ in hp.corners(x, y, z, w, h, d)], p['uv'][0], (w, h, d), 'b')
        items.append((label, render(faces, mobs.T + name + '.png', 64, H)))
    sheet(items, '/tmp/claude-0/show/Новые мобы HD.png', 4)
