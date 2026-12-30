"""Объёмный Ключ бездны: JSON-модель из кубиков (3D в инвентаре, в руке и на земле) и проверочный рендер."""
import json, math
from PIL import Image, ImageDraw
A = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/'
C = {'purple': (132, 66, 214), 'dark': (78, 34, 136), 'light': (186, 128, 250), 'gold': (240, 180, 52), 'gold2': (255, 224, 128),
     'teal': (40, 214, 206), 'teal2': (150, 255, 240), 'pupil': (18, 6, 38), 'white': (255, 255, 255)}
names = list(C)
tex = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
for i, n in enumerate(names):
    tex.paste(C[n] + (255,), ((i % 4) * 4, (i // 4) * 4, (i % 4) * 4 + 4, (i // 4) * 4 + 4))
tex.save(A + 'textures/item/abyss_key_3d.png')
B = []
def box(x0, y0, x1, y1, t, col): B.append(((x0, y0, 8 - t / 2), (x1, y1, 8 + t / 2), col))
# кольцо: тонкий обод с дыркой внутри
box(6.5, 15, 9.5, 16, 1, 'light'); box(6.5, 8, 9.5, 9, 1, 'dark')
box(4.5, 10.5, 5.5, 13.5, 1, 'light'); box(10.5, 10.5, 11.5, 13.5, 1, 'purple')
box(5.5, 13.5, 6.5, 15, 1, 'light'); box(9.5, 13.5, 10.5, 15, 1, 'purple')
box(5.5, 9, 6.5, 10.5, 1, 'purple'); box(9.5, 9, 10.5, 10.5, 1, 'dark')
# глаз в середине на тонких держателях
box(7.75, 13.25, 8.25, 15, 0.6, 'gold'); box(7.75, 9, 8.25, 10.75, 0.6, 'gold')
box(6.75, 10.75, 9.25, 13.25, 1.1, 'teal'); box(7.25, 11.25, 8.75, 12.75, 1.2, 'teal2')
box(7.8, 10.9, 8.2, 13.1, 1.3, 'pupil'); box(7.0, 12.5, 7.5, 13.0, 1.35, 'white')
box(7.5, 16, 8.5, 16.8, 0.8, 'gold')
# тонкий стержень, ободки, бородка
box(7.5, -0.5, 8.5, 8, 0.9, 'purple'); box(7, 7, 9, 8, 1.3, 'gold'); box(7.15, 5.75, 8.85, 6.25, 1.2, 'gold2')
box(8.5, 0, 10.75, 0.8, 0.8, 'purple'); box(10, 0.8, 10.75, 1.6, 0.8, 'light'); box(8.5, 2.2, 10, 3, 0.8, 'purple')
box(7.6, -1.3, 8.4, -0.5, 0.7, 'gold')

FACES = {'north': lambda a, b: [(b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2])],
         'south': lambda a, b: [(a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], a[1], b[2]), (a[0], a[1], b[2])],
         'west': lambda a, b: [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (a[0], a[1], b[2]), (a[0], a[1], a[2])],
         'east': lambda a, b: [(b[0], b[1], b[2]), (b[0], b[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])],
         'up': lambda a, b: [(a[0], b[1], a[2]), (b[0], b[1], a[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])],
         'down': lambda a, b: [(a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2])]}
els = []
for a, b, col in B:
    i = names.index(col); uv = [i % 4 * 4 + 1, i // 4 * 4 + 1, i % 4 * 4 + 3, i // 4 * 4 + 3]
    els.append({'from': list(a), 'to': list(b), 'faces': {f: {'uv': uv, 'texture': '#k'} for f in FACES}})
def d(r, t, s): return {'rotation': r, 'translation': t, 'scale': [s, s, s]}
GUI = [10, -20, 45]
model = {'textures': {'k': 'eternalsnow:item/abyss_key_3d', 'particle': 'eternalsnow:item/abyss_key_3d'}, 'gui_light': 'side',
         'elements': els, 'display': {
             'gui': d(GUI, [0, 0, 0], 0.95),
             'thirdperson_righthand': d([0, -90, -170], [0, 4, 0.5], 0.75), 'thirdperson_lefthand': d([0, 90, 170], [0, 4, 0.5], 0.75),
             'firstperson_righthand': d([0, -90, 160], [1.13, 3.2, 1.13], 0.6), 'firstperson_lefthand': d([0, 90, -160], [1.13, 3.2, 1.13], 0.6),
             'ground': d([0, 0, 0], [0, 2, 0], 0.5), 'fixed': d([0, 180, 45], [0, 0, 0], 0.9)}}
json.dump(model, open(A + 'models/item/abyss_key.json', 'w'))

# проверка: как значок выглядит в инвентаре
def rot(p, rx, ry, rz):
    x, y, z = p
    c, s = math.cos(rz), math.sin(rz); x, y = x * c - y * s, x * s + y * c
    c, s = math.cos(ry), math.sin(ry); x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(rx), math.sin(rx); y, z = y * c - z * s, y * s + z * c
    return x, y, z
def render(r, scale, S=640):
    r = [math.radians(v) for v in r]; polys = []
    for a, b, col in B:
        for f, fn in FACES.items():
            v = [rot(((p[0] - 8) * scale, (p[1] - 8) * scale, (p[2] - 8) * scale), *r) for p in fn(a, b)]
            u = [v[1][i] - v[0][i] for i in range(3)]; w = [v[3][i] - v[0][i] for i in range(3)]
            n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            L = math.sqrt(sum(q * q for q in n)) or 1
            n = [q / L for q in n]
            cen = rot([(( a[i] + b[i]) / 2 - 8) * scale for i in range(3)], *r)
            fc = [sum(p[i] for p in v) / 4 for i in range(3)]
            if sum(n[i] * (fc[i] - cen[i]) for i in range(3)) < 0: n = [-q for q in n]
            if n[2] <= 0.001: continue
            k = max(0.45, min(1.1, 0.5 + 0.55 * n[2] + 0.2 * n[1] - 0.1 * n[0]))
            polys.append((fc[2], [(S / 2 + p[0] * S / 16, S / 2 - p[1] * S / 16) for p in v], tuple(min(255, int(c * k)) for c in C[col])))
    im = Image.new('RGB', (S, S), (139, 139, 139)); g = ImageDraw.Draw(im)
    for _, pts, c in sorted(polys, key=lambda t: t[0]): g.polygon(pts, fill=c)
    return im
out = Image.new('RGB', (1300, 640), (90, 90, 90))
out.paste(render(GUI, 0.95), (0, 0)); out.paste(render([10, 40, 0], 0.85), (660, 0))
out.save('/tmp/claude-0/show/Ключ бездны 3D.png')
