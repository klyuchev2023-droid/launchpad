"""Меч творца (только креатив): объёмная JSON-модель + гладкий атлас материалов + проверочный рендер."""
import json, math, random
from PIL import Image, ImageDraw
A = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/'
# материалы: (тёмный, средний, светлый)
M = {'blade': ((30, 150, 170), (90, 240, 220), (224, 255, 250)), 'edge': ((150, 240, 250), (232, 255, 255), (255, 255, 255)),
     'core': ((160, 40, 190), (255, 90, 230), (255, 210, 250)), 'gold': ((160, 96, 20), (246, 190, 60), (255, 240, 170)),
     'dark': ((28, 14, 58), (66, 36, 122), (130, 90, 200)), 'gem': ((110, 0, 90), (240, 50, 170), (255, 190, 230)),
     'star': ((250, 240, 180), (255, 252, 220), (255, 255, 255))}
names = list(M); S = 16
tex = Image.new('RGBA', (64, 32))
rnd = random.Random(7)
for i, n in enumerate(names):
    lo, mid, hi = M[n]
    for x in range(S):
        for y in range(S):
            t = (x + y) / (2 * S - 2)                       # свет сверху-слева
            c = [hi[k] + (mid[k] - hi[k]) * t * 2 for k in range(3)] if t < .5 else [mid[k] + (lo[k] - mid[k]) * (t - .5) * 2 for k in range(3)]
            if abs((x - y * .6) - 5) < 1.2 and n in ('blade', 'gold', 'gem', 'dark'): c = [(c[k] + hi[k]) / 2 for k in range(3)]
            tex.putpixel((i % 4 * S + x, i // 4 * S + y), tuple(int(v) for v in c) + (255,))
tex.save(A + 'textures/item/creator_sword_3d.png')
B = []
def box(x0, y0, x1, y1, t, col): B.append(((x0, y0, 8 - t / 2), (x1, y1, 8 + t / 2), col))
# клинок: широкий, со ступенчатым остриём, светлые лезвия и розовая жила
box(6.2, 9, 9.8, 25, .9, 'blade')
box(5.4, 10, 6.2, 23.5, .6, 'edge'); box(9.8, 10, 10.6, 23.5, .6, 'edge')
box(6.6, 25, 9.4, 27, .8, 'blade'); box(7.0, 27, 9.0, 28.6, .7, 'blade'); box(7.45, 28.6, 8.55, 30.2, .55, 'edge')
box(5.9, 23.5, 6.6, 25.8, .55, 'edge'); box(9.4, 23.5, 10.1, 25.8, .55, 'edge')
box(7.6, 10, 8.4, 24.5, 1.15, 'core'); box(7.75, 24.5, 8.25, 26.8, 1.05, 'core')
for y in (13, 17, 21): box(7.1, y, 8.9, y + .7, 1.2, 'core')
# гарда: крылья
box(5, 7.4, 11, 9.6, 2.0, 'gold')
for s in (-1, 1):
    def w(x0, y0, x1, y1, t, c): box(*(sorted((8 + s * x0, 8 + s * x1))[0:1]), y0, sorted((8 + s * x0, 8 + s * x1))[1], y1, t, c)
    w(3, 8.0, 5.2, 10.0, 1.5, 'gold'); w(5.2, 9.0, 6.8, 11.4, 1.2, 'gold'); w(6.6, 10.8, 7.8, 13.6, .9, 'gold'); w(7.4, 13.2, 8.1, 15.0, .6, 'edge')
    w(3.4, 6.6, 5.0, 8.0, 1.0, 'dark'); w(5.0, 7.6, 6.2, 9.0, .8, 'dark')
box(6.8, 7.0, 9.2, 10.0, 2.5, 'dark'); box(7.25, 7.5, 8.75, 9.5, 2.9, 'gem'); box(7.45, 8.7, 7.95, 9.25, 3.05, 'star')
# рукоять с обмоткой
box(7.2, -1, 8.8, 7, 1.4, 'dark')
for y in (0, 1.8, 3.6, 5.4): box(7.05, y, 8.95, y + .7, 1.7, 'gold')
# навершие
box(6.6, -3, 9.4, -1, 2.0, 'gold'); box(7.3, -4.4, 8.7, -3, 1.4, 'gem'); box(7.7, -5.2, 8.3, -4.4, .8, 'star')
# звёздочки у клинка
for x, y in ((3.2, 19), (12.4, 24), (12.0, 14), (3.8, 27.5)):
    box(x, y, x + .9, y + .9, .5, 'star'); box(x + .3, y - .7, x + .6, y + 1.6, .3, 'star'); box(x - .7, y + .3, x + 1.6, y + .6, .3, 'star')

FACES = {'north': lambda a, b: [(b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2])],
         'south': lambda a, b: [(a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], a[1], b[2]), (a[0], a[1], b[2])],
         'west': lambda a, b: [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (a[0], a[1], b[2]), (a[0], a[1], a[2])],
         'east': lambda a, b: [(b[0], b[1], b[2]), (b[0], b[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])],
         'up': lambda a, b: [(a[0], b[1], a[2]), (b[0], b[1], a[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])],
         'down': lambda a, b: [(a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2])]}
els = []
for a, b, col in B:
    i = names.index(col); u, v = i % 4 * 4, i // 4 * 8
    els.append({'from': [round(q, 3) for q in a], 'to': [round(q, 3) for q in b], 'shade': col in ('blade', 'gold', 'dark'),
                'faces': {f: {'uv': [u + .25, v + .5, u + 3.75, v + 7.5], 'texture': '#k'} for f in FACES}})
def d(r, t, s): return {'rotation': r, 'translation': t, 'scale': [s, s, s]}
GUI = [15, -25, -45]
model = {'textures': {'k': 'eternalsnow:item/creator_sword_3d', 'particle': 'eternalsnow:item/creator_sword_3d'}, 'gui_light': 'front',
         'elements': els, 'display': {
             'gui': d(GUI, [-2.1, -2.1, 0], .59),
             'thirdperson_righthand': d([0, -90, 0], [0, 7, .5], .85), 'thirdperson_lefthand': d([0, 90, 0], [0, 7, .5], .85),
             'firstperson_righthand': d([0, -90, 20], [1.13, 5, 1.13], .68), 'firstperson_lefthand': d([0, 90, -20], [1.13, 5, 1.13], .68),
             'ground': d([0, 0, 0], [0, 3, 0], .5), 'fixed': d([0, 180, -45], [-2, -2, 0], .65)}}
json.dump(model, open(A + 'models/item/creator_sword.json', 'w'))

def rot(p, rx, ry, rz):   # как в игре: сначала Z, потом Y, потом X
    x, y, z = p
    c, s = math.cos(rz), math.sin(rz); x, y = x * c - y * s, x * s + y * c
    c, s = math.cos(ry), math.sin(ry); x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(rx), math.sin(rx); y, z = y * c - z * s, y * s + z * c
    return x, y, z
def render(r, t, scale, S=640):
    r = [math.radians(v) for v in r]; polys = []
    def tf(p): q = rot([(p[i] - 8) * scale for i in range(3)], *r); return [q[i] + t[i] for i in range(3)]
    for a, b, col in B:
        cen = tf([(a[i] + b[i]) / 2 for i in range(3)])
        lo, mid, hi = M[col]
        for f, fn in FACES.items():
            v = [tf(p) for p in fn(a, b)]
            fc = [sum(p[i] for p in v) / 4 for i in range(3)]
            n = [fc[i] - cen[i] for i in range(3)]; L = math.sqrt(sum(q * q for q in n)) or 1
            if n[2] <= .001: continue
            k = .78 + .3 * n[2] / L + .14 * n[1] / L
            polys.append((fc[2], [(S / 2 + p[0] * S / 16, S / 2 - p[1] * S / 16) for p in v], tuple(min(255, int(c * k)) for c in mid)))
    im = Image.new('RGB', (S, S), (58, 40, 108)); g = ImageDraw.Draw(im)
    for _, pts, c in sorted(polys, key=lambda q: q[0]): g.polygon(pts, fill=c)
    return im
out = Image.new('RGB', (1300, 640), (40, 30, 70))
out.paste(render(GUI, (-2.2, -2.2, 0), .62), (0, 0)); out.paste(render([8, 35, 0], (0, -1.5, 0), .4), (660, 0))
out.save('/tmp/claude-0/show/Меч творца.png')

# обычный размер в руке
for _k, _v in model['display'].items():
    if _k.startswith('thirdperson'): _v['scale'] = [0.42] * 3; _v['translation'] = [0, 3.5, 0.5]
    if _k.startswith('firstperson'): _v['scale'] = [0.36] * 3; _v['translation'] = [1.13, 2.4, 1.13]
    if _k == 'ground': _v['scale'] = [0.28] * 3
json.dump(model, open(A + 'models/item/creator_sword.json', 'w'))
