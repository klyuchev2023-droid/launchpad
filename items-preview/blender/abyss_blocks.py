"""Свои блоки бездны: текстуры, модели, и замена ими ванильных в мире и постройках."""
import json, os, random, glob
from PIL import Image
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'; D = R + 'data/eternalsnow/'; A = R + 'assets/eternalsnow/'
def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), ensure_ascii=False, indent=1)
rnd = random.Random(5)
# Текстуры в духе ванильных: мало оттенков (5 на блок), крупные пятна, свет сверху-слева.
def pal(*h): return [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for x in h]
def img(fill=(0, 0, 0, 0)): return Image.new('RGBA', (16, 16), fill)
def noise(p, weights=(1, 3, 6, 3, 1), stretch=2):
    """Короткие горизонтальные штрихи, как у камня."""
    im = img()
    for y in range(16):
        x = 0; off = rnd.randrange(16)
        while x < 16:
            n = rnd.randint(1, stretch + 1); c = rnd.choices(p, weights)[0]
            for k in range(x, min(16, x + n)): im.putpixel(((k + off) % 16, y), c)
            x += n
    return im
def dots(im, c, n, shadow=None):
    for _ in range(n):
        x, y = rnd.randrange(1, 15), rnd.randrange(1, 15); im.putpixel((x, y), c)
        if shadow: im.putpixel((x, y + 1), shadow)
    return im
def brick(p, rects, crack=False):
    im = img(p[0])
    for x0, y0, x1, y1 in rects:
        for y in range(y0, y1):
            for x in range(x0, x1):
                c = rnd.choices(p[1:4], (2, 6, 2))[0]
                if y == y0 or x == x0: c = p[4]
                if y == y1 - 1 or x == x1 - 1: c = p[1]
                im.putpixel((x % 16, y), c)
    if crack:
        for x, y in ((3, 1), (4, 2), (4, 3), (5, 3), (6, 4), (6, 5), (12, 8), (11, 9), (11, 10), (10, 11), (9, 11), (11, 11), (12, 12), (13, 13)):
            im.putpixel((x, y), p[0]); im.putpixel((x + 1, y), p[4])
    return im
def cells(p, pts, edge=True):
    """Грани кристаллов: многоугольные ячейки с бликом и тенью."""
    im = img(); own = {}
    for x in range(16):
        for y in range(16):
            own[(x, y)] = min(range(len(pts)), key=lambda i: min(abs(x - pts[i][0]), 16 - abs(x - pts[i][0])) + min(abs(y - pts[i][1]), 16 - abs(y - pts[i][1])))
    tone = [rnd.choice((1, 2, 3)) for _ in pts]
    for (x, y), i in own.items():
        c = p[tone[i]]
        if edge and own[((x - 1) % 16, y)] != i or edge and own[(x, (y - 1) % 16)] != i: c = p[min(4, tone[i] + 1)]
        if own[((x + 1) % 16, y)] != i and own[(x, (y + 1) % 16)] != i: c = p[0]
        im.putpixel((x, y), c)
    for i, (x, y) in enumerate(pts[::2]): im.putpixel((x, y), p[4])
    return im
tex = {}
STONE = pal('4a4272', '574e84', '635993', '7066a1', '8076b1')
SOIL = pal('33213f', '41294f', '4e325e', '5c3c6d', '6f4a80')
TURF = pal('5a32a8', '6f42c4', '8555da', '9c6cea', 'bd92ff')
tex['abyss_stone'] = noise(STONE, stretch=3)
tex['abyss_soil'] = dots(noise(SOIL, stretch=1), SOIL[4], 7, SOIL[0])
tex['abyss_grass_top'] = dots(noise(TURF, (2, 3, 5, 3, 1), 1), (124, 240, 226, 255), 5, TURF[0])
side = tex['abyss_soil'].copy()
for x, h in enumerate((4, 3, 3, 5, 4, 3, 4, 6, 4, 3, 3, 4, 5, 3, 4, 3)):
    for y in range(h): side.putpixel((x, y), tex['abyss_grass_top'].getpixel((x, y)))
    side.putpixel((x, h), SOIL[0])
tex['abyss_grass_side'] = side
BR = pal('2e2752', '5d5290', '6d61a3', '7b6fb3', '968bca')
tex['abyss_bricks'] = brick(BR, ((0, 0, 15, 7), (8, 8, 23, 15), (0, 8, 7, 15)))
tex['abyss_bricks'] = brick(BR, ((0, 0, 16, 8), (8, 8, 24, 16)))
tex['abyss_cracked_bricks'] = brick(BR, ((0, 0, 16, 8), (8, 8, 24, 16)), True)
tex['abyss_tiles'] = brick(pal('201a3c', '3f3668', '4a4078', '554a87', '6d62a2'), ((0, 0, 8, 8), (8, 0, 16, 8), (0, 8, 8, 16), (8, 8, 16, 16)))
PI = pal('6d5aa0', '9a87c8', 'b3a2dc', 'c6b8ea', 'e2d8fa')
def column(p, gem):
    im = img()
    for x, k in enumerate((1, 4, 3, 2, 0, 4, 3, 2, 2, 1, 0, 4, 3, 2, 1, 0)):
        for y in range(16):
            im.putpixel((x, y), p[max(0, min(4, k + rnd.choice((0, 0, 0, 0, -1, 1))))] if k else p[0])
    for x in range(16):
        for y, k in ((0, 4), (1, 2), (2, 0), (13, 4), (14, 2), (15, 0)): im.putpixel((x, y), p[k])
    for x, y in ((7, 7), (8, 7), (7, 8), (8, 8)): im.putpixel((x, y), gem)
    im.putpixel((7, 7), (255, 255, 255, 255))
    return im
def cap(p, gem):
    im = noise(p, (0, 2, 6, 2, 0), 1)
    for x in range(16):
        for y in range(16):
            r = int(max(abs(x - 7.5), abs(y - 7.5)))
            if r in (7, 4): im.putpixel((x, y), p[0] if x + y > 15 else p[4])
            if r == 6 or r == 2: im.putpixel((x, y), p[1])
            if r == 0: im.putpixel((x, y), gem)
    return im
tex['abyss_pillar'] = column(PI, (110, 236, 224, 255)); tex['abyss_pillar_top'] = cap(PI, (110, 236, 224, 255))
LOG = pal('1d2444', '2c3763', '38477a', '465791', '5d70ad')
def bark():
    im = img()
    for x in range(16):
        base_ = (1, 2, 3, 2, 0, 2, 3, 4, 1, 0, 2, 3, 2, 1, 3, 0)[x]
        for y in range(16):
            im.putpixel((x, y), LOG[max(0, min(4, base_ + rnd.choice((0, 0, 0, -1, 1))))])
    for x, y0 in ((2, 3), (7, 10), (11, 1)):
        for y in range(y0, y0 + 4): im.putpixel((x, y), (120, 214, 236, 255))
    return im
tex['abyss_log'] = bark(); tex['abyss_log_top'] = cap(LOG, (150, 225, 250, 255))
LV = pal('52207a', '7a31a8', '9d44c8', 'be62e0', 'e79cf8')
leaves = img()
for x in range(16):
    for y in range(16):
        if rnd.random() < .16: continue
        leaves.putpixel((x, y), LV[1])
for _ in range(34):
    x, y = rnd.randrange(16), rnd.randrange(16); k = rnd.choice((2, 2, 3, 3, 4))
    for dx, dy, d in ((0, 0, 0), (1, 0, -1), (0, 1, -1), (-1, 0, 0), (1, 1, -2)):
        leaves.putpixel(((x + dx) % 16, (y + dy) % 16), LV[max(0, k + d)])
tex['abyss_leaves'] = leaves
GL = pal('8a3fb4', 'd878e8', 'f2a8f4', 'ffd8f6', 'fffbe8')
lamp = cells(GL, ((3, 3), (11, 2), (7, 7), (14, 9), (2, 11), (10, 13)), edge=False)
for x in range(16):
    for y in range(16):
        d = max(abs(x - 7.5), abs(y - 7.5))
        if d < 3.5: lamp.putpixel((x, y), GL[4] if d < 2 else GL[3])
        if d > 7: lamp.putpixel((x, y), GL[0])
tex['abyss_lamp'] = lamp
CY = pal('1f6f96', '34a8c4', '52cddc', '83e8ea', 'e4ffff')
tex['abyss_crystal_block'] = cells(CY, ((2, 2), (8, 1), (13, 4), (4, 7), (10, 8), (15, 11), (1, 13), (7, 13), (12, 14)))
cl = img()
for cx, h, hw, lean in ((8, 13, 2, 0), (4, 9, 1, -1), (12, 10, 1, 1), (2, 5, 1, -1), (14, 6, 1, 1)):
    for k in range(h):
        x0 = cx + (lean * k) // 5; wd = hw if k < h - 3 else max(0, hw - 1) if k < h - 1 else 0
        for x in range(x0 - wd, x0 + wd + 1):
            if 0 <= x < 16: cl.putpixel((x, 15 - k), CY[4] if k == h - 1 else CY[3] if x < x0 else CY[2] if x == x0 else CY[0])
tex['abyss_cluster'] = cl
for n, im in tex.items(): im.save(A + 'textures/block/%s.png' % n)

E = 'eternalsnow:block/'
BLOCKS = {'abyss_stone': 'Камень бездны', 'abyss_soil': 'Почва бездны', 'abyss_grass': 'Дёрн бездны', 'abyss_bricks': 'Кирпичи бездны',
          'abyss_cracked_bricks': 'Треснувшие кирпичи бездны', 'abyss_tiles': 'Плитка бездны', 'abyss_pillar': 'Колонна бездны',
          'abyss_log': 'Ствол бездны', 'abyss_leaves': 'Крона бездны', 'abyss_lamp': 'Фонарь бездны', 'abyss_crystal_block': 'Кристалл бездны',
          'abyss_cluster': 'Росток кристалла бездны'}
for n in BLOCKS:
    state = {'variants': {'': {'model': E + n}}}
    if n in ('abyss_pillar', 'abyss_log'):
        model = {'parent': 'minecraft:block/cube_column', 'textures': {'end': E + n + '_top', 'side': E + n}}
        state = {'variants': {'axis=y': {'model': E + n}, 'axis=x': {'model': E + n, 'x': 90, 'y': 90}, 'axis=z': {'model': E + n, 'x': 90}}}
    elif n == 'abyss_grass':
        model = {'parent': 'minecraft:block/cube_bottom_top', 'textures': {'top': E + 'abyss_grass_top', 'side': E + 'abyss_grass_side', 'bottom': E + 'abyss_soil'}}
    elif n == 'abyss_cluster':
        model = {'parent': 'minecraft:block/cross', 'textures': {'cross': E + n}}
    else:
        model = {'parent': 'minecraft:block/cube_all', 'textures': {'all': E + n}}
    w(A + 'blockstates/%s.json' % n, state); w(A + 'models/block/%s.json' % n, model)
    w(A + 'models/item/%s.json' % n, {'parent': 'minecraft:item/generated', 'textures': {'layer0': E + n}} if n == 'abyss_cluster' else {'parent': E + n})
    w(D + 'loot_table/blocks/%s.json' % n, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'eternalsnow:' + n}],
        'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
p = R + 'data/minecraft/tags/block/mineable/pickaxe.json'; d = json.load(open(p))
d['values'] += [v for v in ('eternalsnow:' + n for n in BLOCKS) if v not in d['values']]; w(p, d)
p = A + 'lang/ru_ru.json'; d = json.load(open(p)); d.update({'block.eternalsnow.' + k: v for k, v in BLOCKS.items()}); d['entity.eternalsnow.abyss_portal'] = 'Портал бездны'; w(p, d)
p = A + 'lang/en_us.json'; d = json.load(open(p)); d.update({'block.eternalsnow.' + k: k.replace('_', ' ').title() for k in BLOCKS}); d['entity.eternalsnow.abyss_portal'] = 'Abyss Portal'; w(p, d)

# ---------- мир бездны из своих блоков ----------
S = lambda n: {'Name': 'eternalsnow:' + n}
p = D + 'worldgen/noise_settings/abyss.json'; o = json.load(open(p))
o['default_block'] = S('abyss_stone')
def depth(add): return {'type': 'minecraft:stone_depth', 'offset': add, 'surface_type': 'floor', 'add_surface_depth': False, 'secondary_depth_range': 0}
def rule(n): return {'type': 'minecraft:block', 'result_state': S(n)}
def cond(c, r): return {'type': 'minecraft:condition', 'if_true': c, 'then_run': r}
o['surface_rule'] = {'type': 'minecraft:sequence', 'sequence': [cond(depth(0), rule('abyss_grass')), cond(depth(3), rule('abyss_soil'))]}
w(p, o)
def ore(state, size):
    return {'type': 'minecraft:ore', 'config': {'size': size, 'discard_chance_on_air_exposure': 0.0, 'targets': [
        {'state': {'Name': state}, 'target': {'predicate_type': 'minecraft:block_match', 'block': 'eternalsnow:abyss_stone'}}]}}
w(D + 'worldgen/configured_feature/abyss_quantum_ore.json', ore('eternalsnow:quantum_ore', 5))
w(D + 'worldgen/configured_feature/abyss_glow.json', ore('eternalsnow:abyss_lamp', 6))
w(D + 'worldgen/configured_feature/abyss_crying.json', ore('eternalsnow:abyss_crystal_block', 10))
p = D + 'worldgen/configured_feature/abyss_crystals.json'; o = json.load(open(p))
o['config']['feature']['feature']['config']['to_place']['state'] = S('abyss_cluster')
o['config']['feature']['placement'] = [{'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:all_of', 'predicates': [
    {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}, {'type': 'minecraft:solid', 'offset': [0, -1, 0]}]}}]
w(p, o)
for name, hat, decor in (('abyss_tree_purple', 'abyss_leaves', 'abyss_lamp'), ('abyss_tree_blue', 'abyss_crystal_block', 'abyss_lamp'), ('abyss_tree_dark', 'abyss_leaves', 'abyss_crystal_block')):
    p = D + 'worldgen/configured_feature/%s.json' % name; o = json.load(open(p))
    o['config'].update(valid_base_block=S('abyss_grass'), stem_state={'Name': 'eternalsnow:abyss_log', 'Properties': {'axis': 'y'}}, hat_state=S(hat), decor_state=S(decor))
    w(p, o)
p = D + 'worldgen/configured_feature/abyss_spikes.json'; o = json.load(open(p))
o['config']['layers'][0]['provider']['state'] = S('abyss_crystal_block'); o['config']['layers'][1]['provider']['state'] = S('abyss_cluster'); w(p, o)
p = D + 'dimension_type/abyss.json'; o = json.load(open(p)); o['ambient_light'] = 0.85; w(p, o)
p = D + 'worldgen/biome/abyss.json'; b = json.load(open(p)); b['effects'].update(sky_color=0x3a1f78, fog_color=0x6a4fb0)
b['effects']['particle']['probability'] = 0.006; w(p, b)
print('ok')
