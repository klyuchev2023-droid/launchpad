"""Картинка дракона из той же схемы, что и Java-модель."""
import bpy, json, math, mathutils
S = json.load(open('/tmp/claude-0/dragon.json'))
TEX = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/dragon/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
uv = {tuple(k): v for k, v in S['uv']}
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .7
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + 'dragon.png'); t.interpolation = 'Closest'
    g = n.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(TEX + 'dragon_glow.png'); g.interpolation = 'Closest'
    l.new(t.outputs['Color'], b.inputs['Base Color']); l.new(t.outputs['Alpha'], b.inputs['Alpha'])
    mix = n.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = 1
    l.new(g.outputs['Color'], mix.inputs['Color1']); l.new(g.outputs['Alpha'], mix.inputs['Color2'])
    l.new(mix.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.2
    return m
MAT = mat('d')
def mc(p): return mathutils.Vector((p[0], p[2], -p[1])) / 16   # оси Майнкрафта -> Blender
objs = {}
# поза взмаха
POSE = {'wing_l': (0, .15, .35), 'wing_r': (0, -.15, -.35), 'wingtip_l': (0, 0, .25), 'wingtip_r': (0, 0, -.25), 'jaw': (.45, 0, 0), 'head': (.35, 0, 0)}
world = {}
for name, parent, piv, rot, boxes in S['parts']:
    r = [a + b for a, b in zip(rot, POSE.get(name, (0, 0, 0)))]
    # порядок поворотов как в ModelPart: Z * Y * X
    M = mathutils.Matrix.Translation(mathutils.Vector(piv)) @ mathutils.Matrix.Rotation(r[2], 4, 'Z') @ mathutils.Matrix.Rotation(r[1], 4, 'Y') @ mathutils.Matrix.Rotation(r[0], 4, 'X')
    if parent: M = world[parent] @ M
    world[name] = M
    for x, y, z, w, h, d, m in boxes:
        W, H, D = math.ceil(w), math.ceil(h), math.ceil(d); u, v = uv[(W, H, D, m)]
        x1, y1, z1 = x + w, y + h, z + d
        V = [(x, y, z), (x1, y, z), (x1, y1, z), (x, y1, z), (x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1)]
        faces = [((1, 0, 4, 5), (u + D, v, W, D)), ((2, 3, 7, 6), (u + D + W, v, W, D)), ((0, 4, 7, 3), (u, v + D, D, H)),
                 ((1, 0, 3, 2), (u + D, v + D, W, H)), ((5, 1, 2, 6), (u + D + W, v + D, D, H)), ((4, 5, 6, 7), (u + 2 * D + W, v + D, W, H))]
        me = bpy.data.meshes.new(name)
        me.from_pydata([mc(M @ mathutils.Vector(p)) for p in V], [], [f for f, _ in faces]); me.update()
        layer = me.uv_layers.new()
        for i, (_, (fu, fv, fw, fh)) in enumerate(faces):
            for k, (a, b) in enumerate(((1, 0), (0, 0), (0, 1), (1, 1))):
                layer.data[i * 4 + k].uv = ((fu + a * fw) / 512, 1 - (fv + b * fh) / 512)
        me.materials.append(MAT); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.10, .30, .55, 1); bg.inputs['Strength'].default_value = .8
for e, rx, rz in ((3.0, 50, 30), (1.5, 70, -120)):
    li = bpy.data.lights.new('s', 'SUN'); li.energy = e; o = bpy.data.objects.new('s', li); sc.collection.objects.link(o); o.rotation_euler = (math.radians(rx), 0, math.radians(rz))
cam = bpy.data.cameras.new('c'); cam.lens = 60; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
target = mathutils.Vector((0, 0, -.3))
co.location = mathutils.Vector((9, -14, 11))
co.rotation_euler = (target - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.render.resolution_x, sc.render.resolution_y = 1400, 900
sc.view_settings.view_transform = 'Standard'
sc.render.filepath = '/tmp/claude-0/show/Дракон бездны.png'
bpy.ops.render.render(write_still=True)
