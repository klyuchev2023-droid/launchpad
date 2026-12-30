"""HD-текстуры боссов: у каждого кубика своё место в развёртке, цвет и тени по форме. Геометрия и анимации из export.py без изменений."""
import sys, math
src = open('/home/claude/work/sc/export.py').read()
a = src.index('    # текстуры\n'); b = src.index("    # двоичный файл модели")
HD = r'''    # текстуры
    bpy.context.view_layer.update()
    inv2 = r.matrix_world.inverted()
    meshes = [[c for c in o.children if c.type == 'MESH'] for o, _ in order]
    keys = []
    for i in range(len(order)):
        for x, y, z, w, h, d, m in boxes[i]:
            keys.append((i, len(keys), max(2, math.ceil(2 * (w + d) - 1e-4)), max(1, math.ceil(d + h - 1e-4))))
    for TW, TH in ((128, 64), (128, 128), (256, 128), (256, 256), (512, 256), (512, 512)):
        uvs = {}; x = y = row = 0; ok = True
        for i, k, bw, bh in sorted(keys, key=lambda t: (-t[3], -t[2])):
            if x + bw > TW: x, y, row = 0, y + row, 0
            if bw > TW or y + bh > TH: ok = False; break
            uvs[k] = (x, y); x += bw; row = max(row, bh)
        if ok: break
    assert ok, v
    faces = []; k = 0; matinfo = {}
    for i, (o, _) in enumerate(order):
        hidden = min(o.matrix_world.to_scale()) * 16 <= .01
        for (x, y, z, w, h, d, m), c in zip(boxes[i], meshes[i]):
            cs = [tuple(inv2 @ (c.matrix_world @ vert.co)) for vert in c.data.vertices]
            base_c, var, is_glow = colour(v, mats[m])
            matinfo[mats[m]] = (base_c, style(mats[m], is_glow), is_glow)
            faces += hp.boxfaces(cs, uvs[k], (w, h, d), mats[m], hidden); k += 1
    R = 8 if max(TW, TH) <= 256 else 4
    scale = min(1.0, old_height(v) / (bottom - top))
    FACES_OUT[v] = (faces, TW, TH, R, matinfo)
    CUR.clear(); CUR.update(uvs=uvs, W=TW, H=TH)
'''
src = src[:a] + HD + src[b:]
src = src.replace("out+=struct.pack('>iiffff',CW*COLS,H,scale", "out+=struct.pack('>iiffff',CUR['W'],CUR['H'],scale")
src = src.replace("    out=bytearray()\n", "    out=bytearray()\n    nbox=[0]\n")
old = "            out+=struct.pack('>6fii',x,y,z,w,h,d,(m%COLS)*CW,(m//COLS)*CH)"
assert old in src
src = src.replace("            assert 2*(w+d)<=CW and d+h<=CH,(v,w,h,d)\n", "")
src = src.replace(old, "            out+=struct.pack('>6fii',x,y,z,w,h,d,*CUR['uvs'][nbox[0]]); nbox[0]+=1")
def style(name, glow):
    n = name.lower()
    if glow: return 'glow'
    for st, keys in (('wood', ('wood', 'bark', 'stem')), ('metal', ('gold', 'iron', 'steel', 'silver')), ('crystal', ('ice', 'ruby', 'lapis', 'eob', 'obs')),
                     ('stone', ('stone', 'neth', 'ab', 'sand', 'bone', 'dark')), ('fur', ('fur', 'leaf', 'moss')), ('cloth', ('robe', 'cloth', 'linen'))):
        if any(n.startswith(k) or n.startswith('l' + k) for k in keys): return st
    return 'soft'
import hdpaint as hp
g = {'__file__': '/home/claude/work/sc/export.py', 'hp': hp, 'style': style, 'CUR': {}, 'FACES_OUT': {}, 'math': math, '__name__': 'x'}
sys.argv = ['export.py', '/home/claude/work/mod/eternalsnow/src']
exec(compile(src, 'export_hd', 'exec'), g)
import pickle
pickle.dump(g['FACES_OUT'], open('/tmp/claude-0/show/bossfaces.pkl', 'wb'))
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/boss3d/'
for v, (faces, TW, TH, R, mi) in g['FACES_OUT'].items():
    img, glow = hp.paint(faces, TW, TH, R, mi)
    img.save(T + v + '.png'); glow.save(T + v + '_glow.png'); print(v, img.size, flush=True)
print('done')
