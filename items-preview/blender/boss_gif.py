"""GIF анимаций боссов: читает готовые bin и текстуры и повторяет расчёт игры."""
import struct, math, sys, bpy, mathutils, numpy as np
from PIL import Image, ImageDraw, ImageFont
import hdpaint as hp
from mobs import rot
A = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/'
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)

def load(v):
    b = open(A + 'boss3d/%s.bin' % v, 'rb').read(); o = 0
    def u(f):
        nonlocal o
        r = struct.unpack_from(f, b, o); o += struct.calcsize(f); return r
    TW, TH = u('>ii'); scale, off, l1, l2 = u('>ffff'); nodes = []
    for _ in range(u('>i')[0]):
        par, leg, head, mv = u('>iBBB'); base = u('>9f'); boxes = [u('>6fii') for _ in range(u('>i')[0])]
        clips = np.array(u('>%df' % (9 * 40 * 7))).reshape(7, 40, 9) if mv else None
        nodes.append((par, base, boxes, clips))
    return TW, TH, nodes

def verts(nodes, clip, frame):
    world = []; out = []
    for par, base, boxes, clips in nodes:
        p = base if clips is None else clips[clip][frame]
        def tf(q, p=p, par=par):
            q = rot((q[0] * p[6], q[1] * p[7], q[2] * p[8]), p[3:6]); q = (q[0] + p[0], q[1] + p[1], q[2] + p[2])
            return world[par](q) if par >= 0 else q
        world.append(tf)
        for bx in boxes:
            for c in hp.corners(*bx[:6]):
                q = tf(c); out.append((-q[0], q[2], 24 - q[1]))
    return out

def setup(v, size):
    TW, TH, nodes = load(v)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.cycles.transparent_max_bounces = 12; sc.render.use_persistent_data = True
    img = bpy.data.images.load(A + 'textures/entity/boss3d/%s.png' % v)
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    t = N('ShaderNodeTexImage'); t.image = img
    em = N('ShaderNodeEmission'); L(t.outputs['Color'], em.inputs['Color'])
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L(geo.outputs['True Normal'], dot.inputs[0]); dot.inputs[1].default_value = mathutils.Vector((-.35, -.55, .75)).normalized()
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.3; mr.inputs['To Min'].default_value = .55; mr.inputs['To Max'].default_value = 1.12
    L(dot.outputs['Value'], mr.inputs['Value']); L(mr.outputs['Result'], em.inputs['Strength'])
    o = N('ShaderNodeOutputMaterial'); L(em.outputs[0], o.inputs[0])
    vs = verts(nodes, 0, 0)
    FACE = ((0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (4, 5, 1, 0), (3, 2, 6, 7))
    polys = []; uvs = []; i = 0
    for par, base, boxes, clips in nodes:
        for bx in boxes:
            x, y, z, w, h, d, U, V = bx
            dims = [max(1, math.ceil(q - 1e-4)) for q in (w, h, d)]
            for (u, vv, fw, fh), f in zip([r for r, *_ in hp.boxfaces([0] * 8, (U, V), dims, None)], FACE):
                polys.append(tuple(i + k for k in f))
                uvs += [(u / TW, 1 - vv / TH), ((u + fw) / TW, 1 - vv / TH), ((u + fw) / TW, 1 - (vv + fh) / TH), (u / TW, 1 - (vv + fh) / TH)]
            i += 8
    me = bpy.data.meshes.new('g'); me.from_pydata(vs, [], polys); me.update(); me.materials.append(m)
    lay = me.uv_layers.new()
    for k, p in enumerate(uvs): lay.data[k].uv = p
    sc.collection.objects.link(bpy.data.objects.new('g', me))
    a = np.array(vs); lo, hi = a.min(0), a.max(0); mid = (lo + hi) / 2
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(hi - lo) * 1.45
    co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
    az, el = math.radians(28), math.radians(10)
    d = mathutils.Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    co.location = mathutils.Vector(mid) + d * 300; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.clip_end = 1000
    sc.camera = co; sc.render.resolution_x = sc.render.resolution_y = size; sc.render.filepath = '/tmp/claude-0/show/_g.png'
    def draw(clip, frame):
        flat = np.array(verts(nodes, clip, frame), np.float32).ravel()
        me.vertices.foreach_set('co', flat); me.update()
        bpy.ops.render.render(write_still=True)
        return Image.open('/tmp/claude-0/show/_g.png').convert('RGBA')
    return draw

def gif(v, label, clips, out, size=320, step=2):
    draw = setup(v, size); frames = []
    for clip, name in clips:
        for f in range(0, 40, step):
            im = Image.new('RGBA', (size, size + 26), (58, 40, 108, 255)); im.alpha_composite(draw(clip, f))
            ImageDraw.Draw(im).text((size // 2, size + 12), label + ': ' + name, font=F, fill=(255, 255, 255), anchor='mm')
            frames.append(im.convert('P', palette=Image.ADAPTIVE))
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=50 * step, loop=0)

if __name__ == '__main__':
    gif(sys.argv[1], sys.argv[2], [(2, 'появление'), (3, 'удар'), (4, 'заклинание'), (5, 'вихрь'), (6, 'ярость'), (1, 'ходьба')], sys.argv[3])
