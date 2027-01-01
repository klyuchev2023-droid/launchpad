"""Дракон бездны: одна схема частей -> Java-модель, текстура и картинка-превью."""
import json, os, math, sys, numpy as np
from PIL import Image
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
J = '/home/claude/work/mod/eternalsnow/src/main/java/com/eternalsnow/'
A, D = R + 'assets/eternalsnow/', R + 'data/eternalsnow/'
TW = TH = 512

# часть: имя, родитель, точка вращения (от родителя), угол, коробки [(x,y,z,w,h,d,материал)]
P = []
def part(name, parent, pivot, boxes=(), rot=(0, 0, 0)): P.append((name, parent, pivot, rot, list(boxes)))
part('body', None, (0, 6, 0), [(-9, -8, -15, 18, 15, 30, 'skin'), (-7, 7, -13, 14, 2, 26, 'belly')] +
     [(-1, -12, z, 2, 4, 5, 'spike') for z in (-12, -4, 4, 11)])
prev, piv = 'body', (0, -4, -14)
for i, (w, h) in enumerate(((10, 10), (9, 9), (8, 8), (7, 7))):
    part('neck%d' % i, prev, piv, [(-w / 2, -h / 2, -8, w, h, 8, 'skin'), (-w / 2 + 1, h / 2, -7, w - 2, 1, 7, 'belly'), (-1, -h / 2 - 3, -6, 2, 3, 3, 'spike')],
         (-.22 if i < 2 else .24, 0, 0))
    prev, piv = 'neck%d' % i, (0, 0, -8)
part('head', prev, piv, [(-6, -6, -10, 12, 10, 11, 'skin'), (-4, -2, -20, 8, 4, 10, 'skin'), (-4, -4, -20, 2, 2, 3, 'skin'), (2, -4, -20, 2, 2, 3, 'skin'),
                         (-6.5, -4, -9, 1, 3, 4, 'eye'), (5.5, -4, -9, 1, 3, 4, 'eye'), (-4, 2, -19, 1, 2, 1, 'tooth'), (3, 2, -19, 1, 2, 1, 'tooth'), (-4, 2, -15, 1, 2, 1, 'tooth'), (3, 2, -15, 1, 2, 1, 'tooth')])
part('jaw', 'head', (0, 3, -8), [(-4, 0, -11, 8, 3, 12, 'belly'), (-3, -2, -10, 1, 2, 1, 'tooth'), (2, -2, -10, 1, 2, 1, 'tooth'), (-3, -2, -6, 1, 2, 1, 'tooth'), (2, -2, -6, 1, 2, 1, 'tooth')], (.12, 0, 0))
for s, n in ((-1, 'l'), (1, 'r')):
    part('horn_' + n, 'head', (s * 4, -6, -2), [(-1.5, -1.5, 0, 3, 3, 8, 'horn')], (.5, s * .25, 0))
    part('horn2_' + n, 'horn_' + n, (0, 0, 8), [(-1, -1, 0, 2, 2, 7, 'horn')], (.35, s * .1, 0))
prev, piv = 'body', (0, -3, 15)
for i in range(8):
    w = 10 - i
    part('tail%d' % i, prev, piv, [(-w / 2, -w / 2, 0, w, w, 9, 'skin'), (-.5, -w / 2 - 3, 2, 1, 3, 4, 'spike')], (-.1 if i < 3 else .07, 0, 0))
    prev, piv = 'tail%d' % i, (0, 0, 9)
part('tailtip', prev, piv, [(-7, -.5, -1, 14, 1, 6, 'spike'), (-4, -.5, 5, 8, 1, 4, 'spike'), (-1, -.5, 9, 2, 1, 4, 'spike')])
for s, n in ((-1, 'l'), (1, 'r')):
    X = lambda x, w: x if s > 0 else -x - w
    part('wing_' + n, 'body', (s * 9, -6, -8), [(X(0, 24), -2, -2, 24, 4, 4, 'bone'), (X(0, 24), 0, 2, 24, 0.5, 20, 'wing')])
    part('wingtip_' + n, 'wing_' + n, (s * 24, 0, 0), [(X(0, 28), -1.5, -1.5, 28, 3, 3, 'bone'), (X(0, 28), 0, 1.5, 28, 0.5, 20, 'wing'),
                                                   (X(0, 2), -1, 1, 2, 2, 19, 'bone'), (X(13, 2), -1, 1, 2, 2, 19, 'bone'), (X(27, 1), -3, -3, 1, 3, 3, 'tooth')])
    for z, front in ((-9, True), (9, False)):
        k = ('f' if front else 'b') + n
        part('leg_' + k, 'body', (s * 8, 4, z), [(-3, -2, -3, 6, 10, 7, 'skin')], (.5 if front else -.35, 0, 0))
        part('shin_' + k, 'leg_' + k, (0, 8, 0), [(-2, -1, -2, 4, 9, 4, 'skin'), (-3, 8, -6, 6, 2, 8, 'skin'), (-3, 8, -8, 1, 2, 2, 'tooth'), (-.5, 8, -8, 1, 2, 2, 'tooth'), (2, 8, -8, 1, 2, 2, 'tooth')],
             (.2 if front else .9, 0, 0))

# ---------- раскладка текстуры ----------
sizes = {}
boxes = []
for name, parent, piv, rot, bs in P:
    for b in bs:
        x, y, z, w, h, d, m = b
        W, H, Dp = math.ceil(w), math.ceil(h), math.ceil(d)
        sizes.setdefault((W, H, Dp, m), None)
cx = cy = shelf = 0
for key in sorted(sizes, key=lambda k: -(k[1] + k[2])):
    W, H, Dp, m = key; bw, bh = 2 * Dp + 2 * W, Dp + H
    if cx + bw > TW: cx, cy, shelf = 0, cy + shelf + 1, 0
    sizes[key] = (cx, cy); cx += bw + 1; shelf = max(shelf, bh)
assert cy + shelf <= TH, cy + shelf

rng = np.random.default_rng(5)
tex = np.zeros((TH, TW, 4)); glow = np.zeros((TH, TW, 4))
def c(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
SKIN = [c('1a2449'), c('223061'), c('2d427a'), c('3f66a4')]
def paint(m, u, v, w, h, face):
    for py in range(h):
        for px in range(w):
            a = 1.0; g = False
            if m == 'skin':
                # чешуя рядами со сдвигом
                row = py // 3; sx = (px + (row % 2) * 2) % 4; sy = py % 3
                col = SKIN[1] if (row * 7 + (px + (row % 2) * 2) // 4 * 3) % 5 else SKIN[0]
                if sy == 0: col = SKIN[2]
                if sy == 2 and sx in (0, 3): col = SKIN[0]
                if sy == 0 and sx == 1: col = SKIN[3]
            elif m == 'belly':
                col = c('8a6cc8') if py % 4 else c('5a4496')
                if py % 4 == 1: col = c('b49ae8')
            elif m == 'spike': col = c('58e8e0') * (.6 + .5 * (1 - py / max(h, 1))); g = True
            elif m == 'horn': col = c('e8e0c8') if px % 3 else c('b0a488')
            elif m == 'tooth': col = c('f4f0e0')
            elif m == 'bone': col = c('34508a') if py % 3 else c('4f7ec0')
            elif m == 'eye': col = c('ffef60') if py != 1 else c('ff9020'); g = True
            else:  # перепонка крыла
                col = c('5a2c8c') * (1 - .35 * (py / max(h, 1))) + c('b040c0') * .35 * (py / max(h, 1))
                if abs((px % 14) - 7 + py * .18 % 3 - 1) < .7: col = c('8a58c8'); g = True
                # рваный нижний край
                if face in ('top', 'bottom') and py > h - 4 - 3 * math.sin((px % 14) / 14 * math.pi): a = 0
            if m == 'wing' and face not in ('top', 'bottom'): a = 0
            col = np.clip(col * (1 + rng.uniform(-.07, .07)), 0, 1)
            tex[v + py, u + px] = [*col, a]
            if g and a: glow[v + py, u + px] = [*col, 1]
for (W, H, Dp, m), (u, v) in sizes.items():
    for face, fu, fv, fw, fh in (('top', u + Dp, v, W, Dp), ('bottom', u + Dp + W, v, W, Dp), ('east', u, v + Dp, Dp, H),
                                 ('north', u + Dp, v + Dp, W, H), ('west', u + Dp + W, v + Dp, Dp, H), ('south', u + 2 * Dp + W, v + Dp, W, H)):
        paint(m, fu, fv, fw, fh, face)
os.makedirs(A + 'textures/entity/dragon', exist_ok=True)
for im, n in ((tex, 'dragon'), (glow, 'dragon_glow')):
    Image.fromarray((im * 255).astype(np.uint8), 'RGBA').save(A + 'textures/entity/dragon/%s.png' % n)

# ---------- Java ----------
f = lambda v: '%sf' % (round(float(v), 3))
out = ['package com.eternalsnow;', '', '// Собрано скриптом dragon.py из схемы частей.', 'import net.minecraft.client.model.ModelData;', 'import net.minecraft.client.model.ModelPartBuilder;',
       'import net.minecraft.client.model.ModelPartData;', 'import net.minecraft.client.model.ModelTransform;', 'import net.minecraft.client.model.TexturedModelData;', '',
       'final class DragonParts {', '    private DragonParts() {', '    }', '', '    static TexturedModelData create() {', '        ModelData data = new ModelData();', '        ModelPartData root = data.getRoot();']
for name, parent, piv, rot, bs in P:
    chain = 'ModelPartBuilder.create()'
    for x, y, z, w, h, d, m in bs:
        u, v = sizes[(math.ceil(w), math.ceil(h), math.ceil(d), m)]
        chain += '\n                .uv(%d, %d).cuboid(%s)' % (u, v, ', '.join(map(f, (x, y, z, w, h, d))))
    out.append('        ModelPartData %s = %s.addChild("%s", %s,\n                ModelTransform.of(%s));' % (name, parent or 'root', name, chain, ', '.join(map(f, piv + rot))))
out += ['        return TexturedModelData.of(data, %d, %d);' % (TW, TH), '    }', '}', '']
open(J + 'DragonParts.java', 'w').write('\n'.join(out))
json.dump({'parts': [list(p) for p in P], 'uv': [[list(k), list(v)] for k, v in sizes.items()]}, open('/tmp/claude-0/dragon.json', 'w'))
print('dragon ok', len(P))

# ---------- рог: картинка, рецепт, названия ----------
def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), ensure_ascii=False, indent=1)
def jl(p): return json.load(open(p))
from PIL import ImageDraw
def horn_icon():
    im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im)
    body = [(2, 12), (4, 14), (9, 13), (13, 9), (15, 3), (11, 2), (10, 6), (7, 10), (3, 10)]
    d.polygon(body, fill=(232, 224, 200, 255), outline=(40, 30, 50, 255))
    for a, b in (((5, 10), (7, 13)), ((9, 8), (12, 10)), ((11, 4), (14, 5))): d.line([a, b], fill=(88, 232, 224, 255), width=1)
    d.rectangle([1, 11, 3, 13], fill=(138, 88, 200, 255), outline=(40, 30, 50, 255))
    im.save(A + 'textures/item/dragon_horn.png')
horn_icon()
w(A + 'models/item/dragon_horn.json', {'parent': 'minecraft:item/handheld', 'textures': {'layer0': 'eternalsnow:item/dragon_horn'}})
w(D + 'recipe/dragon_horn.json', {'type': 'minecraft:crafting_shaped', 'pattern': [' S ', 'ABA', ' S '], 'key': {
    'S': {'item': 'eternalsnow:starsteel_ingot'}, 'A': {'item': 'eternalsnow:abyssite'}, 'B': {'item': 'minecraft:bone'}}, 'result': {'id': 'eternalsnow:dragon_horn', 'count': 1}})
for i, lang in enumerate(('ru_ru', 'en_us')):
    p = A + 'lang/%s.json' % lang; d = jl(p)
    d['item.eternalsnow.dragon_horn'] = ('Рог дракона', 'Dragon Horn')[i]; d['entity.eternalsnow.abyss_dragon'] = ('Дракон бездны', 'Abyss Dragon')[i]; w(p, d)
