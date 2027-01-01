"""Мебель: модели, рецепты, названия."""
import json, os, numpy as np
from PIL import Image
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
A, D, MD = R + 'assets/eternalsnow/', R + 'data/eternalsnow/', R + 'data/minecraft/'
M = 'eternalsnow:'
def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), ensure_ascii=False, indent=1)
def jl(p): return json.load(open(p, encoding='utf-8'))
# абажур: тканевый, с рамкой; выключенный тусклее
for name, base, edge in (('lamp_shade_on', (255, 222, 150), (214, 150, 70)), ('lamp_shade_off', (176, 160, 136), (112, 92, 72))):
    rng = np.random.default_rng(7); im = np.zeros((16, 16, 3))
    for y in range(16):
        for x in range(16):
            glow = 1 - .012 * ((x - 7.5) ** 2 + (y - 11) ** 2) ** .8
            im[y, x] = np.array(base) * (glow if name.endswith('on') else 1) * (1 - .05 * (x % 3 == 0)) * (1 + rng.uniform(-.02, .02))
    im[8] = edge; im[14] = edge
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(A + 'textures/block/%s.png' % name)

def el(a, b, tex='#w'):
    # uv берётся автоматически по размерам коробки
    return {'from': list(a), 'to': list(b), 'faces': {f: {'texture': tex} for f in ('north', 'south', 'west', 'east', 'up', 'down')}}
def model(name, elements, textures):
    w(A + 'models/block/%s.json' % name, {'parent': 'minecraft:block/block', 'textures': textures, 'elements': elements})
ROT = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
def facing(name):
    w(A + 'blockstates/%s.json' % name, {'variants': {'facing=' + f: dict({'model': M + 'block/' + name}, **({'y': r} if r else {})) for f, r in ROT.items()}})
def item(name): w(A + 'models/item/%s.json' % name, {'parent': M + 'block/' + name})
def drop(name): w(D + 'loot_table/blocks/%s.json' % name, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'conditions': [{'condition': 'minecraft:survives_explosion'}], 'entries': [{'type': 'minecraft:item', 'name': M + name}]}]})
def shaped(name, pattern, key, count=1):
    w(D + 'recipe/%s.json' % name, {'type': 'minecraft:crafting_shaped', 'pattern': pattern, 'key': {k: {'item': v} for k, v in key.items()}, 'result': {'id': M + name, 'count': count}})

CHAIR = [el((2, 7, 2), (14, 9, 14)), el((3, 9, 3), (13, 10, 12), '#c')] + [el((x, 0, z), (x + 2, 7, z + 2), '#l') for x in (2, 12) for z in (2, 12)] + \
        [el((2, 9, 12), (4, 16, 14), '#l'), el((12, 9, 12), (14, 16, 14), '#l'), el((4, 13, 12), (12, 15, 14)), el((4, 10, 12), (12, 11, 14))]
TABLE = [el((0, 14, 0), (16, 16, 16)), el((2, 12, 2), (14, 14, 14), '#l')] + [el((x, 0, z), (x + 3, 14, z + 3), '#l') for x in (1, 12) for z in (1, 12)]
SHELF = [el((0, 5, 8), (16, 7, 16)), el((2, 0, 14), (4, 5, 16), '#l'), el((12, 0, 14), (14, 5, 16), '#l'), el((2, 3, 11), (4, 5, 14), '#l'), el((12, 3, 11), (14, 5, 14), '#l')]
def lamp_model(name, shade, tex):
    model(name, [el((4, 0, 4), (12, 2, 12)), el((7, 2, 7), (9, 9, 9), '#l'), el((3, 8, 3), (13, 15, 13), '#s'), el((6, 15, 6), (10, 16, 10), '#l')], dict(tex, s=shade))

WOODS = {'oak': ('minecraft:block/oak_planks', 'minecraft:block/stripped_oak_log', 'minecraft:block/red_wool', 'minecraft:oak_planks', ('дубовый', 'дубовая', 'Oak')),
         'verdant': (M + 'block/verdant_planks', M + 'block/verdant_log', 'minecraft:block/cyan_wool', M + 'verdant_planks', ('изумрудный', 'изумрудная', 'Verdant'))}
names = {}
for wood, (planks, log, cloth, plank_item, (he, she, en)) in WOODS.items():
    tex = {'particle': planks, 'w': planks, 'l': log}
    model(wood + '_chair', CHAIR, dict(tex, c=cloth)); facing(wood + '_chair')
    model(wood + '_table', TABLE, tex); w(A + 'blockstates/%s_table.json' % wood, {'variants': {'': {'model': M + 'block/%s_table' % wood}}})
    model(wood + '_shelf', SHELF, tex); facing(wood + '_shelf')
    lamp_model(wood + '_lamp', M + 'block/lamp_shade_on', tex); lamp_model(wood + '_lamp_off', M + 'block/lamp_shade_off', tex)
    w(A + 'blockstates/%s_lamp.json' % wood, {'variants': {'lit=true': {'model': M + 'block/%s_lamp' % wood}, 'lit=false': {'model': M + 'block/%s_lamp_off' % wood}}})
    for kind in ('chair', 'table', 'shelf', 'lamp'):
        item('%s_%s' % (wood, kind)); drop('%s_%s' % (wood, kind))
    s = 'minecraft:stick'
    shaped(wood + '_chair', ['P  ', 'PPP', 'S S'], {'P': plank_item, 'S': s})
    shaped(wood + '_table', ['PPP', 'S S', 'S S'], {'P': plank_item, 'S': s})
    shaped(wood + '_shelf', ['PPP', 'S S'], {'P': plank_item, 'S': s}, 2)
    shaped(wood + '_lamp', ['WWW', ' T ', ' P '], {'W': 'minecraft:white_wool', 'T': 'minecraft:torch', 'P': plank_item})
    names.update({wood + '_chair': (he.capitalize() + ' стул', en + ' Chair'), wood + '_table': (he.capitalize() + ' стол', en + ' Table'),
                  wood + '_lamp': (she.capitalize() + ' лампа', en + ' Lamp'), wood + '_shelf': (she.capitalize() + ' полка', en + ' Shelf')})
for i, lang in enumerate(('ru_ru', 'en_us')):
    p = A + 'lang/%s.json' % lang; d = jl(p); d.update({'block.eternalsnow.' + k: v[i] for k, v in names.items()}); w(p, d)
p = MD + 'tags/block/mineable/axe.json'; o = jl(p); o['values'] += [M + n for n in names if M + n not in o['values']]; w(p, o)
print('furniture ok')
