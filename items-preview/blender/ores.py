"""Руды бездны, инструменты, шахты и подземелья."""
import json, os, glob, math, random, numpy as np
from PIL import Image
import mc_blocks_lib as mc
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
A, D, MD = R + 'assets/eternalsnow/', R + 'data/eternalsnow/', R + 'data/minecraft/'
exec(open('/home/claude/work/sc/structures.py').read().split('# ---------- заброшенная крепость')[0].replace('rnd = ', 'rnd_ = '))
M = 'eternalsnow:'
def jl(p): return json.load(open(p))
rnd = random.Random(41)
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255

# ---------- текстуры ----------
stone = np.array(Image.open(A + 'textures/block/abyss_stone.png').convert('RGB').resize((32, 32), Image.NEAREST), float) / 255
def save(path, im): Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(path)
GEMS = {'abyssite': ('#0b5c66', '#17b8b0', '#7ff5dd', '#e4fff8'), 'starsteel': ('#6b3c10', '#d8952a', '#ffd76a', '#fff6d0')}
for name, (edge, mid, light, hi) in GEMS.items():
    im = stone.copy()
    for cx, cy, r in ((8, 7, 5), (23, 10, 4), (13, 21, 4), (25, 25, 5), (4, 27, 3)):
        for y in range(32):
            for x in range(32):
                d = (abs(x - cx) + abs(y - cy) * 1.15)
                if d <= r + 1: im[y, x] = rgb(edge)
                if d <= r: im[y, x] = rgb(light if (x - cx) + (y - cy) < -1 else mid)
                if d <= r * .35 and x <= cx and y <= cy: im[y, x] = rgb(hi)
    save(A + 'textures/block/%s_ore.png' % name, im)
    b = np.zeros((32, 32, 3))
    for y in range(32):
        for x in range(32):
            tile = ((x % 16) + (y % 16)) / 30
            c = rgb(light) * (1 - tile) + rgb(mid) * tile
            if min(x % 16, y % 16) == 0: c = rgb(hi)
            if max(x % 16, y % 16) == 15: c = rgb(edge)
            b[y, x] = c * (1 + rnd.uniform(-.03, .03))
    save(A + 'textures/block/%s_block.png' % name, b)

def sprite(name, rows, colors):
    im = np.zeros((16, 16, 4), np.uint8)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in colors: im[y, x] = [int(colors[ch][i:i + 2], 16) for i in (1, 3, 5)] + [255]
    # тёмный контур, как у ванильных предметов
    solid = im[..., 3] > 0
    for y in range(16):
        for x in range(16):
            if not solid[y, x] and any(0 <= y + a < 16 and 0 <= x + b < 16 and solid[y + a, x + b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                im[y, x] = (28, 22, 30, 255)
    Image.fromarray(im, 'RGBA').save(A + 'textures/item/%s.png' % name)
def handle(g, n):
    for i in range(n):
        x, y = 2 + i, 13 - i
        g[y][x] = 's'
        if x + 1 < 16: g[y][x + 1] = 't'
def grid(): return [['.'] * 16 for _ in range(16)]
def px(g, pts, ch):
    for x, y in pts: g[y][x] = ch
def tool(kind):
    g = grid()
    if kind == 'sword':
        handle(g, 4); px(g, [(3, 9), (4, 10), (5, 11), (6, 12), (7, 13)], 'm'); px(g, [(6, 10), (5, 9)], 'd')
        for i in range(8):
            x, y = 6 + i, 9 - i
            g[y][x] = 'l'; g[y][x + 1] = 'm'; g[y + 1][x + 1] = 'd'
        px(g, [(14, 1)], 'h')
    else:
        handle(g, 10)
        if kind == 'pickaxe':
            px(g, [(4, 3), (5, 2), (6, 2), (7, 2), (8, 2), (9, 3), (10, 3), (11, 4), (12, 5), (12, 6), (13, 7), (13, 8), (13, 9), (12, 10)], 'm')
            px(g, [(5, 3), (6, 3), (7, 3), (8, 3), (9, 4), (10, 4), (11, 5), (11, 6), (12, 7), (12, 8), (12, 9)], 'd'); px(g, [(6, 2), (7, 2), (10, 3)], 'h')
        elif kind == 'axe':
            px(g, [(8, 2), (9, 2), (7, 3), (8, 3), (9, 3), (10, 3), (6, 4), (7, 4), (8, 4), (9, 4), (6, 5), (7, 5), (8, 5), (12, 5), (13, 6), (12, 6)], 'm')
            px(g, [(8, 2), (7, 3), (6, 4)], 'h'); px(g, [(8, 6), (9, 5), (10, 4), (11, 4), (11, 5), (12, 7)], 'd')
        elif kind == 'shovel':
            px(g, [(11, 1), (12, 1), (13, 1), (10, 2), (11, 2), (12, 2), (13, 2), (14, 2), (10, 3), (11, 3), (12, 3), (13, 3), (14, 3), (11, 4), (12, 4), (13, 4)], 'm')
            px(g, [(11, 1), (10, 2), (11, 2)], 'h'); px(g, [(14, 3), (13, 4), (12, 5), (10, 4)], 'd')
        else:
            px(g, [(7, 2), (8, 2), (9, 2), (10, 2), (11, 3), (12, 3), (12, 4), (13, 4)], 'm'); px(g, [(7, 3), (8, 3), (9, 3), (10, 3), (13, 5)], 'd'); px(g, [(8, 2), (9, 2)], 'h')
    return g
KINDS = ('sword', 'pickaxe', 'axe', 'shovel', 'hoe')
for name, (edge, mid, light, hi) in GEMS.items():
    for k in KINDS:
        sprite('%s_%s' % (name, k), tool(k), {'s': '#6a4a2c', 't': '#3f2a1a', 'm': mid, 'l': light, 'd': edge, 'h': hi})
gem = ['................', '................', '......hh........', '.....hllm.......', '....hllmmd......', '....llmmmd..hl..', '...hlmmmmd.hlmd.', '...llmmmdd.llmd.',
       '...lmmmmdd.lmmd.', '....mmmdd..mmdd.', '....mmddd...dd..', '.....ddd........', '................', '................', '................', '................']
raw = ['................', '................', '................', '.....mm.........', '....hllm...mm...', '...hllmmd.hlmd..', '...lmmmmddlmmd..', '....mmdd.mmmd...',
       '......hllmmdd...', '.....hllmmmd....', '.....lmmmmdd....', '......mddd......', '................', '................', '................', '................']
ingot = ['................', '................', '................', '................', '.........hhhh...', '.......hhllllm..', '.....hhllllmmmd.', '...hhllllmmmmdd.',
         '..hllllmmmmdddd.', '..mmmmmmmdddd...', '..dddddddd......', '................', '................', '................', '................', '................']
for n, rows, pal in (('abyssite', gem, GEMS['abyssite']), ('raw_starsteel', raw, GEMS['starsteel']), ('starsteel_ingot', ingot, GEMS['starsteel'])):
    sprite(n, rows, dict(zip('dmlh', pal)))

# ---------- модели, добыча, рецепты, метки, названия ----------
T_ = lambda n: M + 'block/' + n
for n in ('abyssite_ore', 'starsteel_ore', 'abyssite_block', 'starsteel_block'):
    w(A + 'blockstates/%s.json' % n, {'variants': {'': {'model': T_(n)}}}); w(A + 'models/block/%s.json' % n, {'parent': 'minecraft:block/cube_all', 'textures': {'all': T_(n)}})
    w(A + 'models/item/%s.json' % n, {'parent': T_(n)})
for n in ['abyssite', 'raw_starsteel', 'starsteel_ingot'] + ['%s_%s' % (m, k) for m in GEMS for k in KINDS]:
    w(A + 'models/item/%s.json' % n, {'parent': 'minecraft:item/%s' % ('handheld' if n.rsplit('_', 1)[-1] in KINDS else 'generated'), 'textures': {'layer0': M + 'item/' + n}})
def selfdrop(n): w(D + 'loot_table/blocks/%s.json' % n, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'conditions': [{'condition': 'minecraft:survives_explosion'}], 'entries': [{'type': 'minecraft:item', 'name': M + n}]}]})
selfdrop('abyssite_block'); selfdrop('starsteel_block')
silk = {'condition': 'minecraft:match_tool', 'predicate': {'predicates': {'minecraft:enchantments': [{'enchantments': 'minecraft:silk_touch', 'levels': {'min': 1}}]}}}
for ore, gemname in (('abyssite_ore', 'abyssite'), ('starsteel_ore', 'raw_starsteel')):
    w(D + 'loot_table/blocks/%s.json' % ore, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:alternatives', 'children': [
        {'type': 'minecraft:item', 'name': M + ore, 'conditions': [silk]},
        {'type': 'minecraft:item', 'name': M + gemname, 'functions': [{'function': 'minecraft:apply_bonus', 'enchantment': 'minecraft:fortune', 'formula': 'minecraft:ore_drops'},
                                                                      {'function': 'minecraft:explosion_decay'}]}]}]}]})
def shaped(name, pattern, key): w(D + 'recipe/%s.json' % name, {'type': 'minecraft:crafting_shaped', 'pattern': pattern, 'key': {k: {'item': v} for k, v in key.items()}, 'result': {'id': M + name, 'count': 1}})
PAT = {'sword': ['X', 'X', 'S'], 'pickaxe': ['XXX', ' S ', ' S '], 'axe': ['XX', 'XS', ' S'], 'shovel': ['X', 'S', 'S'], 'hoe': ['XX', ' S', ' S']}
for m, x in (('abyssite', M + 'abyssite'), ('starsteel', M + 'starsteel_ingot')):
    for k, pat in PAT.items():
        key = {'X': x}
        key['S'] = 'minecraft:stick'
        shaped('%s_%s' % (m, k), pat, key)
    shaped(m + '_block', ['XXX', 'XXX', 'XXX'], {'X': x})
    w(D + 'recipe/%s_from_block.json' % m, {'type': 'minecraft:crafting_shapeless', 'ingredients': [{'item': M + m + '_block'}], 'result': {'id': x, 'count': 9}})
for kind, t in (('smelting', 200), ('blasting', 100)):
    w(D + 'recipe/starsteel_ingot_%s.json' % kind, {'type': 'minecraft:' + kind, 'ingredient': {'item': M + 'raw_starsteel'}, 'result': {'id': M + 'starsteel_ingot'}, 'experience': 1.5, 'cookingtime': t})
def tag(kind, name, values):
    p = MD + 'tags/%s/%s.json' % (kind, name); old = jl(p)['values'] if os.path.exists(p) else []
    w(p, {'replace': False, 'values': old + [v for v in values if v not in old]})
tag('block', 'mineable/pickaxe', [M + n for n in ('abyssite_ore', 'starsteel_ore', 'abyssite_block', 'starsteel_block')])
tag('block', 'needs_iron_tool', [M + 'abyssite_ore', M + 'abyssite_block']); tag('block', 'needs_diamond_tool', [M + 'starsteel_ore', M + 'starsteel_block'])
for k in KINDS: tag('item', k + 's', [M + m + '_' + k for m in GEMS])
names = {'block.eternalsnow.abyssite_ore': ('Руда абиссита', 'Abyssite Ore'), 'block.eternalsnow.starsteel_ore': ('Руда звёздной стали', 'Starsteel Ore'),
         'block.eternalsnow.abyssite_block': ('Блок абиссита', 'Block of Abyssite'), 'block.eternalsnow.starsteel_block': ('Блок звёздной стали', 'Block of Starsteel'),
         'item.eternalsnow.abyssite': ('Абиссит', 'Abyssite'), 'item.eternalsnow.raw_starsteel': ('Сырая звёздная сталь', 'Raw Starsteel'), 'item.eternalsnow.starsteel_ingot': ('Слиток звёздной стали', 'Starsteel Ingot')}
for k, ru, en in (('sword', 'меч', 'Sword'), ('pickaxe', 'кирка', 'Pickaxe'), ('axe', 'топор', 'Axe'), ('shovel', 'лопата', 'Shovel'), ('hoe', 'мотыга', 'Hoe')):
    fem = k in ('pickaxe', 'shovel', 'hoe')
    names['item.eternalsnow.abyssite_' + k] = (('Абисситовая ' if fem else 'Абисситовый ') + ru, 'Abyssite ' + en)
    names['item.eternalsnow.starsteel_' + k] = (('Звёздная ' if fem else 'Звёздный ') + ru, 'Starsteel ' + en)
for i, lang in enumerate(('ru_ru', 'en_us')):
    p = A + 'lang/%s.json' % lang; d = jl(p); d.update({k: v[i] for k, v in names.items()}); w(p, d)

# ---------- жилы в мире ----------
BIOMES = ('abyss', 'abyss_thicket', 'abyss_crystal_fields', 'abyss_mushroom_valley')
for ore, size, count, lo, hi in (('abyssite_ore', 7, 22, 4, 130), ('starsteel_ore', 4, 8, 4, 80)):
    w(D + 'worldgen/configured_feature/%s.json' % ore, {'type': 'minecraft:ore', 'config': {'size': size, 'discard_chance_on_air_exposure': 0.0,
        'targets': [{'state': {'Name': M + ore}, 'target': {'predicate_type': 'minecraft:block_match', 'block': M + 'abyss_stone'}}]}})
    w(D + 'worldgen/placed_feature/%s.json' % ore, {'feature': M + ore, 'placement': [{'type': 'minecraft:count', 'count': count}, {'type': 'minecraft:in_square'},
        {'type': 'minecraft:height_range', 'height': {'type': 'minecraft:uniform', 'min_inclusive': {'absolute': lo}, 'max_inclusive': {'absolute': hi}}}, {'type': 'minecraft:biome'}]})
for b in BIOMES:
    p = D + 'worldgen/biome/%s.json' % b; o = jl(p)
    while len(o['features']) < 7: o['features'].append([])
    o['features'][6] += [M + n for n in ('abyssite_ore', 'starsteel_ore') if M + n not in o['features'][6]]; w(p, o)

# ---------- шахта ----------
STONE, PLANK, LOG, LAMP, BRICK = M + 'abyss_stone', M + 'verdant_planks', M + 'verdant_log[axis=y]', M + 'abyss_lamp', M + 'abyss_bricks'
def wall():
    q = rnd.random()
    return M + 'abyssite_ore' if q < .07 else M + 'starsteel_ore' if q < .085 else 'coal_ore' if q < .11 else STONE
def rooms(t, boxes):
    """Сначала стенки всех помещений, потом воздух — поэтому проходы между ними открыты."""
    for x0, z0, x1, z1, h, st in boxes: t.fill(x0 - 1, 0, z0 - 1, x1 + 1, h + 1, z1 + 1, st)
    for x0, z0, x1, z1, h, st in boxes: t.fill(x0, 1, z0, x1, h, z1, 'air')
def shaft(t, c, z, top):
    t.walls(c - 2, 4, z - 2, c + 2, top, z + 2, STONE)
    t.fill(c - 1, 1, z - 1, c + 1, top + 4, z + 1, 'air')
    for y in range(1, top + 1):
        t.set(c, y, z - 2, STONE); t.set(c, y, z - 1, 'ladder[facing=south,waterlogged=false]')
def mine():
    t = T(); c = 14; top = 16
    rooms(t, [(c - 1, 1, c + 1, 27, 3, wall), (1, c - 1, 27, c + 1, 3, wall)])
    for i in (3, 7, 11, 17, 21, 25):
        for s in (-1, 1):
            t.fill(c + s, 1, i, c + s, 2, i, 'oak_fence'); t.fill(i, 1, c + s, i, 2, c + s, 'oak_fence')
        t.fill(c - 1, 3, i, c + 1, 3, i, PLANK); t.fill(i, 3, c - 1, i, 3, c + 1, PLANK)
        t.set(c, 2, i, 'lantern[hanging=true,waterlogged=false]'); t.set(i, 2, c, 'lantern[hanging=true,waterlogged=false]')
    for i in range(2, 27):
        if i not in (12, 13, 14, 15, 16):
            t.set(c, 1, i, 'rail[shape=north_south,waterlogged=false]'); t.set(i, 1, c, 'rail[shape=east_west,waterlogged=false]')
    for x, z in ((c - 1, 2), (c + 1, 26), (2, c + 1), (26, c - 1)): t.set(x, 3, z, 'cobweb')
    t.chest(c + 1, 1, 1, 'abyss_mine', 'west'); t.chest(27, 1, c + 1, 'abyss_mine', 'west'); t.chest(c - 1, 1, 27, 'abyss_mine', 'east')
    t.spawner(1, 1, c, M + 'abyss_eye'); t.set(c - 1, 1, 1, 'crafting_table'); t.set(c - 1, 1, 2, 'furnace')
    shaft(t, c, c, top)
    # надшахтный домик
    t.fill(c - 3, top + 1, c - 3, c + 3, top + 6, c + 3, 'air')
    t.fill(c - 3, top, c - 3, c + 3, top, c + 3, PLANK); t.fill(c - 1, top, c - 1, c + 1, top, c + 1, 'air')
    t.set(c, top, c - 1, 'ladder[facing=south,waterlogged=false]')
    for x in (c - 3, c + 3):
        for z in (c - 3, c + 3): t.fill(x, top + 1, z, x, top + 4, z, LOG)
    t.fill(c - 3, top + 5, c - 3, c + 3, top + 5, c + 3, PLANK); t.fill(c - 2, top + 6, c - 2, c + 2, top + 6, c + 2, PLANK)
    t.set(c, top + 4, c, LAMP)
    t.save('abyss_mine')

# ---------- подземелье с ловушками ----------
def brick(): return rnd.choices([BRICK, M + 'abyss_cracked_bricks', M + 'abyss_tiles'], [60, 25, 15])[0]
def dungeon():
    t = T(); c = 7; top = 14
    rooms(t, [(c - 2, 36, c + 2, 40, 3, brick),       # вход
              (c - 1, 26, c + 1, 35, 3, brick),       # коридор со стрелами
              (c - 5, 15, c + 5, 24, 4, brick),       # зал стражей
              (c - 1, 10, c + 1, 14, 3, brick),       # узкий проход
              (c - 4, 2, c + 4, 8, 4, brick)])        # сокровищница
    t.fill(c - 1, 1, 25, c + 1, 3, 25, 'air'); t.fill(c - 1, 1, 9, c + 1, 3, 9, 'air')
    # стрелы: плиты у стен, раздатчики в стенах; середина безопасна не везде
    for i, z in enumerate((33, 31, 29, 27)):
        s = -1 if i % 2 else 1
        for dx in (s, 0): t.set(c + dx, 1, z, 'stone_pressure_plate[powered=false]')
        t.set(c + 2 * s, 1, z, 'dispenser[facing=%s,triggered=false]' % ('west' if s > 0 else 'east'),
              {'id': 'minecraft:dispenser', 'LootTable': M + 'chests/abyss_trap'})
    # зал: две клетки стражей и колонны
    for x in (c - 3, c + 3):
        for z in (17, 22): t.fill(x, 1, z, x, 4, z, M + 'abyss_pillar[axis=y]')
    t.spawner(c - 5, 1, 19, M + 'abyss_hound'); t.spawner(c + 5, 1, 19, M + 'abyss_golem')
    t.chest(c - 5, 1, 24, 'abyss_dungeon', 'east')
    for x, z in ((c - 4, 15), (c + 4, 16), (c - 2, 23), (c + 5, 23)): t.set(x, 3, z, 'cobweb')
    # проход: взрывчатка под плитами
    for x, z in ((c, 12), (c - 1, 11), (c + 1, 13)):
        t.set(x, 1, z, 'stone_pressure_plate[powered=false]'); t.fill(x, -0, z, x, 0, z, brick())
    # сокровищница: первый сундук-обманка, настоящие сзади
    t.set(c, 1, 5, 'trapped_chest[facing=south,type=single,waterlogged=false]', {'id': 'minecraft:trapped_chest', 'LootTable': M + 'chests/abyss_trap'})
    for x in (c - 3, c + 3): t.chest(x, 1, 2, 'abyss_treasure', 'south')
    t.chest(c, 1, 2, 'abyss_treasure', 'south')
    t.set(c - 4, 1, 2, M + 'starsteel_block'); t.set(c + 4, 1, 2, M + 'abyssite_block')
    for x, z in ((c - 3, 5), (c + 3, 5), (c - 3, 19), (c + 3, 19), (c, 38)): t.set(x, 5 if z < 30 else 4, z, LAMP)
    # взрывчатка лежит слоем ниже пола: сдвигаем всё вверх на 1
    t.b = {(x, y + 1, z): v for (x, y, z), v in t.b.items()}
    for x, z in ((c, 12), (c - 1, 11), (c + 1, 13), (c, 5)): t.set(x, 0, z, 'tnt[unstable=false]')
    for x in range(c - 5, c + 6):
        for z in range(1, 15):
            if (x, 0, z) not in t.b: t.set(x, 0, z, STONE)
    base = top + 1
    t.walls(c - 2, 5, 36, c + 2, base, 40, BRICK)
    t.fill(c - 1, 2, 37, c + 1, base + 4, 39, 'air')
    for y in range(2, base + 1):
        t.set(c, y, 36, BRICK); t.set(c, y, 37, 'ladder[facing=south,waterlogged=false]')
    # развалины над входом
    t.fill(c - 4, base + 1, 34, c + 4, base + 5, 42, 'air')
    t.fill(c - 3, base, 35, c + 3, base, 41, brick); t.fill(c - 1, base, 37, c + 1, base, 39, 'air')
    t.set(c, base, 37, 'ladder[facing=south,waterlogged=false]')
    for x, z, h in ((c - 3, 35, 4), (c + 3, 35, 2), (c - 3, 41, 3), (c + 3, 41, 4)):
        t.fill(x, base + 1, z, x, base + h, z, M + 'abyss_pillar[axis=y]'); t.set(x, base + h + 1, z, LAMP)
    t.save('abyss_dungeon')
mine(); dungeon()
ALL = [M + b for b in BIOMES]
for name, spacing, sep, salt, depth in (('abyss_mine', 12, 5, 77020, 16), ('abyss_dungeon', 16, 7, 77021, 15)):
    structure(name, ALL, spacing, sep, salt, height=-depth, step='surface_structures')
loot('abyss_mine', (4, 7), [(M + 'abyssite', 12, 1, 4), (M + 'raw_starsteel', 5, 1, 2), ('torch', 15, 4, 16), ('bread', 12, 1, 4), ('coal', 12, 2, 8),
    ('iron_ingot', 10, 2, 5), ('rail', 10, 4, 12), ('iron_pickaxe', 4, 1, 1), ('tnt', 4, 1, 3)])
loot('abyss_trap', (3, 5), [('arrow', 10, 6, 16)])
loot('abyss_dungeon', (4, 6), [(M + 'abyssite', 12, 2, 5), ('golden_apple', 6, 1, 2), ('iron_ingot', 12, 2, 6), ('arrow', 10, 4, 16), ('bread', 10, 2, 5), ('ender_pearl', 6, 1, 3)])
loot('abyss_treasure', (6, 9), [(M + 'starsteel_ingot', 10, 1, 3), (M + 'abyssite', 14, 3, 8), ('diamond', 12, 2, 5), ('emerald', 10, 3, 8), ('gold_ingot', 12, 3, 8),
    ('enchanted_golden_apple', 2, 1, 1), ('totem_of_undying', 3, 1, 1), (M + 'starsteel_sword', 2, 1, 1), ('netherite_scrap', 5, 1, 2)])
print('ores ok')
