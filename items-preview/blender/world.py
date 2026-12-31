"""Мир бездны как отдельный Майнкрафт: зелёное небо и свет, зелёное дерево, озёра, животные, кровать, компас дома, заброшенные постройки."""
import json, os, random, math
import numpy as np
from PIL import Image, ImageDraw
import mc_blocks_lib as mc
import crisp, hd_mobs, hdpaint as hp
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'; D = R + 'data/eternalsnow/'; A = R + 'assets/eternalsnow/'; MD = R + 'data/minecraft/'
M = 'eternalsnow:'; rnd = random.Random(12)
def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), ensure_ascii=False, indent=1)
def jl(p): return json.load(open(p))
rgb = mc.rgb

# ---------- текстуры блоков ----------
S = 32
LOG = mc.pal('3c3424', '5c5034', '8a7a50'); PL = mc.pal('5f8a46', '82b25c', 'b6da84'); LV = mc.pal('1f7a46', '38b05c', '94ee84')
prof = np.repeat(np.array([0, .2, .1, -.2, -.02, .18, .28, -.24, -.06, .08, .22, -.16, .02, .2, -.26, .04]), 2)
v = .5 + np.tile(prof, (S, 1)) * .9 + mc.stretch(mc.n(16, 5, 70), .22)
col = mc.put(v, LOG)
for x, y0, ln in ((6, 4, 8), (18, 18, 10), (27, 2, 6)):
    for y in range(y0, y0 + ln): col[y % S, x] = rgb('9af27a')
mc.save('verdant_log', col)
yy, xx = mc.yy, mc.xx
ring = np.hypot(xx - 15.5, yy - 15.5) * .5 + np.maximum(np.abs(xx - 15.5), np.abs(yy - 15.5)) * .5 + mc.stretch(mc.n(5, 5, 71), 1.0)
v = .5 + .2 * np.sign(np.sin(ring * 1.35)) * np.abs(np.sin(ring * 1.35)) ** .4 + mc.stretch(mc.n(16, 16, 72, 1), .1)
col = mc.put(v, PL); m = np.maximum(np.abs(xx - 15.5), np.abs(yy - 15.5)); col[m > 13] = mc.put(.4 + mc.stretch(mc.n(16, 16, 73, 1), .3), LOG)[m > 13]
mc.save('verdant_log_top', col)
v = .55 + mc.stretch(mc.n(3, 14, 74), .24) + mc.stretch(mc.n(9, 16, 75, 1), .1)
for k in range(4):
    y = k * 8; v[y] += .16; v[y + 7] -= .3; x = (5, 21, 12, 28)[k]; v[y:y + 8, x] -= .28; v[y:y + 8, x + 1] += .14
    for nx in ((x + 3) % 32, (x - 3) % 32): v[y + 3, nx] -= .3
mc.save('verdant_planks', mc.put(v, PL))
r = np.random.default_rng(76)
col = np.zeros((S, S, 3)); col[:] = LV[1]; al = (mc.n(8, 8, 77) > .34).astype(float)
for _ in range(85):
    x, y = r.integers(S), r.integers(S); k = r.integers(2, 6)
    for dx, dy, d in ((0, 0, 1), (1, 0, 1), (0, 1, 0), (1, 1, 0), (2, 1, -1), (1, 2, -1), (-1, 0, 0)):
        col[(y + dy) % S, (x + dx) % S] = LV[min(7, max(0, k + d))]; al[(y + dy) % S, (x + dx) % S] = 1
for _ in range(7):
    x, y = r.integers(S - 1), r.integers(S - 1); col[y:y + 2, x:x + 2] = rgb('e8ffb0'); al[y:y + 2, x:x + 2] = 1
mc.save('verdant_leaves', col, al)
im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
d.line([(16, 31), (16, 14)], fill=(92, 80, 52, 255), width=3); d.line([(16, 22), (9, 16)], fill=(92, 80, 52, 255), width=2); d.line([(16, 20), (23, 13)], fill=(92, 80, 52, 255), width=2)
for x, y, rr in ((16, 8, 7), (8, 14, 5), (24, 11, 5), (15, 16, 4)):
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(56, 176, 92, 255)); d.ellipse([x - rr + 1, y - rr + 1, x + 1, y + 1], fill=(148, 238, 132, 255)); d.point((x + 2, y + 2), fill=(232, 255, 176, 255))
im.save(A + 'textures/block/verdant_sapling.png')

# кровать: одеяло, подушка, дерево
def cloth(name, base, hi, lo, seed, stripes=False):
    p = mc.pal(lo, base, hi); v = .52 + mc.stretch(mc.n(8, 8, seed), .14) + mc.stretch(mc.n(16, 16, seed + 1, 1), .1)
    if stripes: v[6:9] += .3; v[24:27] += .3
    v[:2] += .2; v[-2:] -= .25; v[:, :2] += .12; v[:, -2:] -= .2
    mc.save(name, mc.put(v, p))
cloth('abyss_bed_blanket', '2fae74', '9af2b4', '1a6a52', 80, True)
cloth('abyss_bed_pillow', 'e8f0ff', 'ffffff', 'b0bce0', 82)

# значки
def icon(name, draw):
    im = Image.new('RGBA', (32, 32)); draw(ImageDraw.Draw(im)); im.save(A + 'textures/item/%s.png' % name)
def bed_icon(d):
    d.polygon([(2, 17), (18, 9), (30, 15), (14, 24)], fill=(47, 174, 116, 255), outline=(20, 80, 62, 255))
    d.polygon([(18, 9), (24, 6), (30, 9), (30, 15)], fill=(236, 244, 255, 255), outline=(150, 160, 200, 255))
    d.polygon([(2, 17), (14, 24), (14, 27), (2, 20)], fill=(92, 80, 52, 255)); d.polygon([(14, 24), (30, 15), (30, 18), (14, 27)], fill=(130, 178, 92, 255))
    for x, y in ((3, 21), (13, 27), (28, 18)): d.rectangle([x, y, x + 2, y + 3], fill=(60, 52, 34, 255))
icon('abyss_bed', bed_icon)
def compass_icon(d):
    d.ellipse([2, 2, 29, 29], fill=(246, 190, 60, 255), outline=(140, 88, 20, 255))
    d.ellipse([5, 5, 26, 26], fill=(28, 20, 64, 255), outline=(255, 232, 150, 255))
    d.polygon([(16, 7), (19, 16), (13, 16)], fill=(120, 255, 170, 255)); d.polygon([(16, 25), (19, 16), (13, 16)], fill=(200, 90, 230, 255))
    d.ellipse([14, 14, 18, 18], fill=(255, 255, 255, 255)); d.point((9, 9), fill=(255, 255, 255, 255)); d.point((23, 21), fill=(180, 255, 250, 255))
icon('home_compass', compass_icon)

# ---------- модели блоков ----------
def state(n, o): w(A + 'blockstates/%s.json' % n, o)
def model(n, o): w(A + 'models/block/%s.json' % n, o)
def item(n, o): w(A + 'models/item/%s.json' % n, o)
T_ = lambda n: M + 'block/' + n
for n in ('verdant_planks', 'verdant_leaves'):
    state(n, {'variants': {'': {'model': T_(n)}}}); model(n, {'parent': 'minecraft:block/cube_all', 'textures': {'all': T_(n)}}); item(n, {'parent': T_(n)})
state('verdant_log', {'variants': {'axis=y': {'model': T_('verdant_log')}, 'axis=x': {'model': T_('verdant_log'), 'x': 90, 'y': 90}, 'axis=z': {'model': T_('verdant_log'), 'x': 90}}})
model('verdant_log', {'parent': 'minecraft:block/cube_column', 'textures': {'end': T_('verdant_log_top'), 'side': T_('verdant_log')}}); item('verdant_log', {'parent': T_('verdant_log')})
state('verdant_sapling', {'variants': {'stage=0': {'model': T_('verdant_sapling')}, 'stage=1': {'model': T_('verdant_sapling')}}})
model('verdant_sapling', {'parent': 'minecraft:block/cross', 'textures': {'cross': T_('verdant_sapling')}})
item('verdant_sapling', {'parent': 'minecraft:item/generated', 'textures': {'layer0': T_('verdant_sapling')}})
def cube(a, b, tex): return {'from': list(a), 'to': list(b), 'faces': {f: {'texture': tex} for f in ('north', 'south', 'east', 'west', 'up', 'down')}}
TX = {'wood': T_('verdant_planks'), 'blanket': T_('abyss_bed_blanket'), 'pillow': T_('abyss_bed_pillow'), 'particle': T_('verdant_planks')}
def legs(z): return [cube((0, 0, z), (3, 3, z + 3), '#wood'), cube((13, 0, z), (16, 3, z + 3), '#wood')]
# головой на север
model('abyss_bed_head', {'textures': TX, 'elements': legs(0) + [cube((0, 3, 0), (16, 5, 16), '#wood'), cube((0.5, 5, 1), (15.5, 8.6, 16), '#pillow'),
    cube((2, 8.6, 2), (14, 10, 8), '#pillow'), cube((0.3, 8.3, 9), (15.7, 9.1, 16), '#blanket'), cube((0, 3, -0.01), (16, 14, 1.5), '#wood')]})
model('abyss_bed_foot', {'textures': TX, 'elements': legs(13) + [cube((0, 3, 0), (16, 5, 16), '#wood'), cube((0.3, 5, 0), (15.7, 9.1, 15), '#blanket'), cube((0, 3, 14.5), (16, 10, 16.01), '#wood')]})
var = {}
for f, rot in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
    for part in ('head', 'foot'):
        for occ in ('true', 'false'):
            var['facing=%s,occupied=%s,part=%s' % (f, occ, part)] = {'model': T_('abyss_bed_' + part), 'y': rot}
state('abyss_bed', {'variants': var})
item('abyss_bed', {'parent': 'minecraft:item/generated', 'textures': {'layer0': M + 'item/abyss_bed'}})
item('home_compass', {'parent': 'minecraft:item/generated', 'textures': {'layer0': M + 'item/home_compass'}})
for n in ('abyss_cow', 'abyss_sheep', 'abyss_pig', 'abyss_chicken'):
    item(n + '_spawn_egg', {'parent': 'minecraft:item/template_spawn_egg'})

# ---------- добыча, рецепты, метки ----------
boom = [{'condition': 'minecraft:survives_explosion'}]
def drop(n, entry=None, cond=None):
    w(D + 'loot_table/blocks/%s.json' % n, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'conditions': cond or boom,
        'entries': [{'type': 'minecraft:item', 'name': entry or M + n}]}]})
for n in ('verdant_log', 'verdant_planks', 'verdant_sapling'): drop(n)
drop('abyss_bed', cond=boom + [{'condition': 'minecraft:block_state_property', 'block': M + 'abyss_bed', 'properties': {'part': 'head'}}])
shears = {'condition': 'minecraft:match_tool', 'predicate': {'items': 'minecraft:shears'}}
w(D + 'loot_table/blocks/verdant_leaves.json', {'type': 'minecraft:block', 'pools': [
    {'rolls': 1, 'entries': [{'type': 'minecraft:alternatives', 'children': [
        {'type': 'minecraft:item', 'name': M + 'verdant_leaves', 'conditions': [shears]},
        {'type': 'minecraft:item', 'name': M + 'verdant_sapling', 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.08}]}]}]},
    {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.05}], 'entries': [{'type': 'minecraft:item', 'name': 'minecraft:apple'}]},
    {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.04}], 'entries': [{'type': 'minecraft:item', 'name': 'minecraft:stick'}]}]})
def mob_loot(n, items):
    pools = [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': i, 'functions': [
        {'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': lo, 'max': hi}}] + ([{'function': 'minecraft:furnace_smelt',
        'conditions': [{'condition': 'minecraft:entity_properties', 'entity': 'this', 'predicate': {'flags': {'is_on_fire': True}}}]}] if meat else [])}]} for i, lo, hi, meat in items]
    w(D + 'loot_table/entities/%s.json' % n, {'type': 'minecraft:entity', 'pools': pools})
mob_loot('abyss_cow', [('minecraft:beef', 1, 3, True), ('minecraft:leather', 0, 2, False)])
mob_loot('abyss_pig', [('minecraft:porkchop', 1, 3, True)])
mob_loot('abyss_chicken', [('minecraft:chicken', 1, 1, True), ('minecraft:feather', 0, 2, False)])
def shapeless(n, ing, res, c=1): w(D + 'recipe/%s.json' % n, {'type': 'minecraft:crafting_shapeless', 'ingredients': ing, 'result': {'id': res, 'count': c}})
def shaped(n, pat, key, res, c=1): w(D + 'recipe/%s.json' % n, {'type': 'minecraft:crafting_shaped', 'pattern': pat, 'key': key, 'result': {'id': res, 'count': c}})
shapeless('verdant_planks', [{'item': M + 'verdant_log'}], M + 'verdant_planks', 4)
shapeless('abyss_log_planks', [{'item': M + 'abyss_log'}], M + 'verdant_planks', 4)
shaped('abyss_bed', ['WWW', 'PPP'], {'W': {'tag': 'minecraft:wool'}, 'P': {'item': M + 'verdant_planks'}}, M + 'abyss_bed')
shaped('home_compass', [' I ', 'ICI', ' I '], {'I': {'item': 'minecraft:iron_ingot'}, 'C': {'item': M + 'abyss_crystal_block'}}, M + 'home_compass')
def tag(kind, name, values):
    p = MD + 'tags/%s/%s.json' % (kind, name)
    old = jl(p)['values'] if os.path.exists(p) else []
    w(p, {'replace': False, 'values': old + [v for v in values if v not in old]})
for k in ('block', 'item'):
    tag(k, 'planks', [M + 'verdant_planks']); tag(k, 'logs', [M + 'verdant_log', M + 'abyss_log']); tag(k, 'logs_that_burn', [M + 'verdant_log'])
    tag(k, 'leaves', [M + 'verdant_leaves']); tag(k, 'saplings', [M + 'verdant_sapling']); tag(k, 'beds', [M + 'abyss_bed'])
tag('block', 'dirt', [M + 'abyss_grass', M + 'abyss_soil'])
tag('block', 'animals_spawnable_on', [M + 'abyss_grass'])
tag('block', 'mineable/axe', [M + n for n in ('verdant_log', 'verdant_planks', 'abyss_bed', 'abyss_log')])
tag('block', 'mineable/hoe', [M + 'verdant_leaves', M + 'abyss_leaves'])
tag('block', 'mineable/pickaxe', [M + n for n in ('abyss_stone', 'abyss_bricks', 'abyss_cracked_bricks', 'abyss_tiles', 'abyss_pillar')])
tag('block', 'mineable/shovel', [M + 'abyss_soil', M + 'abyss_grass'])

# ---------- деревья и озёра ----------
prov = lambda n, **p: {'type': 'minecraft:simple_state_provider', 'state': dict({'Name': n}, **({'Properties': p} if p else {}))}
w(D + 'worldgen/configured_feature/verdant_tree.json', {'type': 'minecraft:tree', 'config': {
    'trunk_provider': prov(M + 'verdant_log', axis='y'), 'dirt_provider': prov(M + 'abyss_soil'), 'force_dirt': False, 'ignore_vines': True,
    'foliage_provider': prov(M + 'verdant_leaves'),
    'trunk_placer': {'type': 'minecraft:straight_trunk_placer', 'base_height': 5, 'height_rand_a': 2, 'height_rand_b': 1},
    'foliage_placer': {'type': 'minecraft:blob_foliage_placer', 'radius': 2, 'offset': 0, 'height': 3},
    'minimum_size': {'type': 'minecraft:two_layers_feature_size', 'limit': 1, 'lower_size': 0, 'upper_size': 1}, 'decorators': []}})
w(D + 'worldgen/placed_feature/verdant_tree.json', {'feature': M + 'verdant_tree', 'placement': [
    {'type': 'minecraft:count', 'count': 3}, {'type': 'minecraft:in_square'}, {'type': 'minecraft:heightmap', 'heightmap': 'WORLD_SURFACE_WG'},
    {'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:would_survive', 'state': {'Name': M + 'verdant_sapling', 'Properties': {'stage': '0'}}}},
    {'type': 'minecraft:biome'}]})
# ---------- небо, свет, животные ----------
p = D + 'worldgen/biome/abyss.json'; b = jl(p)
f = b['features']
f[1] = []
if M + 'verdant_tree' not in f[9]: f[9].append(M + 'verdant_tree')
b['effects'].update(sky_color=0x2a78b0, fog_color=0x8fc4d8, water_color=0x2fb8c8, water_fog_color=0x0b4a3a, grass_color=0x63d06a, foliage_color=0x49c25a)
b['effects']['particle'] = {'options': {'type': 'minecraft:happy_villager'}, 'probability': 0.0012}
b['creature_spawn_probability'] = 0.2
b['spawners']['creature'] = [{'type': M + n, 'weight': wt, 'minCount': 3, 'maxCount': 4} for n, wt in (('abyss_sheep', 12), ('abyss_pig', 10), ('abyss_chicken', 10), ('abyss_cow', 8))]
w(p, b)
p = D + 'dimension_type/abyss.json'; o = jl(p)
o.pop('fixed_time', None); o.update(has_skylight=True, effects='minecraft:overworld', ambient_light=0.08, bed_works=True)
w(p, o)

# ---------- названия ----------
NAMES = {'block.eternalsnow.verdant_log': ('Ствол зелёного древа', 'Verdant Log'), 'block.eternalsnow.verdant_planks': ('Зелёные доски', 'Verdant Planks'),
         'block.eternalsnow.verdant_leaves': ('Листва зелёного древа', 'Verdant Leaves'), 'block.eternalsnow.verdant_sapling': ('Саженец зелёного древа', 'Verdant Sapling'),
         'block.eternalsnow.abyss_bed': ('Кровать бездны', 'Abyss Bed'), 'item.eternalsnow.home_compass': ('Компас дома', 'Home Compass')}
for n, ru, en in (('abyss_cow', 'Корова бездны', 'Abyss Cow'), ('abyss_sheep', 'Овца бездны', 'Abyss Sheep'), ('abyss_pig', 'Свинья бездны', 'Abyss Pig'), ('abyss_chicken', 'Курица бездны', 'Abyss Chicken')):
    NAMES['entity.eternalsnow.' + n] = (ru, en); NAMES['item.eternalsnow.%s_spawn_egg' % n] = ('Яйцо призыва: ' + ru, en + ' Spawn Egg')
for i, lang in enumerate(('ru_ru', 'en_us')):
    p = A + 'lang/%s.json' % lang; d = jl(p); d.update({k: v[i] for k, v in NAMES.items()}); w(p, d)

# ---------- постройки ----------
exec(open('/home/claude/work/sc/structures.py').read().split('# ---------- заброшенная крепость')[0].replace('rnd = ', 'rnd_ = '))
def loot_chest(name, rolls, items):
    loot(name, rolls, items)
loot('abyss_house', (5, 8), [('bread', 15, 2, 5), ('wheat_seeds', 14, 3, 8), ('carrot', 10, 2, 5), ('potato', 10, 2, 5), ('bucket', 8, 1, 1), ('iron_ingot', 12, 2, 6),
    ('wheat', 10, 3, 6), ('white_wool', 8, 2, 4), (M + 'verdant_sapling', 12, 1, 3), (M + 'home_compass', 5, 1, 1), (M + 'quantum_ingot', 5, 1, 2), ('shears', 6, 1, 1)])
def island(t, c, r, y):
    for x in range(c - r, c + r + 1):
        for z in range(c - r, c + r + 1):
            d = math.hypot(x - c, z - c) / r
            if d > 1.02: continue
            deep = max(1, int((1 - min(d, 1)) ** .7 * y) + rnd.randint(0, 2))
            t.set(x, y, z, M + 'abyss_grass')
            for k in range(1, deep + 1):
                if y - k >= 0: t.set(x, y - k, z, M + ('abyss_soil' if k < 3 else 'abyss_stone'))
def house():
    t = T(); c = 9; y = 6; P = M + 'verdant_planks'; L = M + 'verdant_log[axis=y]'
    t.fill(1, y + 1, 1, 17, y + 9, 17, 'air'); island(t, c, 9, y)
    t.fill(5, y, 5, 13, y, 12, P)
    t.walls(5, y + 1, 5, 13, y + 4, 12, P)
    for x, z in ((5, 5), (13, 5), (5, 12), (13, 12)): t.fill(x, y + 1, z, x, y + 4, z, L)
    for i in range(5):
        for z in range(4, 14):
            for x in (4 + i, 14 - i):
                if rnd.random() < .84: t.set(x, y + 4 + i, z, M + ('abyss_tiles' if i % 2 else 'verdant_planks'))
    for z in (5, 12):
        for i in range(1, 4): t.fill(5 + i, y + 4 + i, z, 13 - i, y + 4 + i, z, P)
    t.fill(9, y + 1, 5, 9, y + 2, 5, 'air')
    for x, z in ((5, 8), (13, 8), (7, 12), (11, 12)): t.set(x, y + 2, z, 'air')
    t.set(6, y + 1, 11, M + 'abyss_bed[facing=west,part=head,occupied=false]'); t.set(7, y + 1, 11, M + 'abyss_bed[facing=west,part=foot,occupied=false]')
    t.chest(12, y + 1, 11, 'abyss_house'); t.set(12, y + 1, 6, 'crafting_table'); t.set(12, y + 1, 7, 'furnace')
    t.set(6, y + 1, 6, 'cobweb'); t.set(9, y + 4, 9, M + 'abyss_lamp')
    for x in (2, 3):
        for z in range(7, 11): t.set(x, y, z, 'farmland[moisture=7]'); t.set(x, y + 1, z, 'wheat[age=%d]' % rnd.randint(2, 7))
    t.fill(1, y, 7, 1, y, 10, 'water[level=0]')
    for z in range(7, 11): t.set(0, y, z, M + 'abyss_stone')
    t.set(1, y, 6, M + 'abyss_stone'); t.set(1, y, 11, M + 'abyss_stone'); t.fill(1, y - 1, 7, 1, y - 1, 10, M + 'abyss_stone')
    t.save('abyss_house')
def camp():
    t = T(); c = 7; y = 5
    t.fill(1, y + 1, 1, 13, y + 6, 13, 'air'); island(t, c, 7, y)
    t.set(c, y + 1, c, 'campfire[lit=false,signal_fire=false,waterlogged=false,facing=north]')
    for x, z in ((5, 7), (9, 7), (7, 9)): t.set(x, y + 1, z, M + 'verdant_log[axis=%s]' % ('z' if z == 7 else 'x'))
    for z in range(2, 6):
        for i, col in enumerate(('lime_wool', 'lime_wool', 'green_wool')):
            for x in (4 + i, 10 - i): t.set(x, y + 1 + i, z, col)
    t.set(7, y + 3, 2, 'green_wool'); t.chest(7, y + 1, 3, 'abyss_house', 'south'); t.set(10, y + 1, 10, 'barrel[facing=up,open=false]')
    t.save('abyss_camp')
def well():
    t = T(); c = 6; y = 6; B_ = M + 'abyss_bricks'
    t.fill(1, y + 1, 1, 11, y + 7, 11, 'air'); island(t, c, 6, y)
    t.fill(4, y - 3, 4, 8, y + 1, 8, B_); t.fill(5, y - 2, 5, 7, y, 7, 'water[level=0]'); t.fill(5, y + 1, 5, 7, y + 1, 7, 'air')
    for x, z in ((4, 4), (8, 4), (4, 8), (8, 8)): t.fill(x, y + 2, z, x, y + 3, z, M + 'verdant_log[axis=y]')
    t.fill(4, y + 4, 4, 8, y + 4, 8, M + 'verdant_planks'); t.fill(5, y + 5, 5, 7, y + 5, 7, M + 'verdant_planks'); t.set(6, y + 3, 6, M + 'abyss_lamp')
    t.save('abyss_well')
def pond(name, r, seed):
    """Маленькое озеро: чаша с водой, дно и берег закрыты, поэтому вода не вытекает."""
    t = T(); c = r + 2; y = 4; q = random.Random(seed)
    k = [q.uniform(.82, 1.12) for _ in range(12)]
    def rad(x, z): a = (math.atan2(z - c, x - c) / math.tau * 12) % 12; i = int(a); return r * (k[i] + (k[(i + 1) % 12] - k[i]) * (a - i))
    for x in range(2 * c + 1):
        for z in range(2 * c + 1):
            d = math.hypot(x - c, z - c) / rad(x, z)
            if d < .99:
                deep = 3 if d < .45 else 2 if d < .75 else 1
                for j in range(y - deep + 1, y + 1): t.set(x, j, z, 'water[level=0]')
                for j in range(0, y - deep + 1): t.set(x, j, z, M + ('abyss_soil' if j == y - deep else 'abyss_stone'))
                t.set(x, y + 1, z, 'air'); t.set(x, y + 2, z, 'air')
                if d < .6 and q.random() < .05: t.set(x, y - deep + 1, z, 'sea_pickle[pickles=%d,waterlogged=true]' % q.randint(1, 4))
            elif d < 1.45:
                for j in range(0, y): t.set(x, j, z, M + ('abyss_soil' if j > y - 3 else 'abyss_stone'))
                t.set(x, y, z, M + 'abyss_grass'); t.set(x, y + 1, z, 'air')
    t.save(name)
house(); camp(); well(); pond('abyss_lake', 4, 5); pond('abyss_lake_2', 6, 9)
structure('abyss_lake', [M + 'abyss'], 3, 1, 77013, height=-5, variants=['abyss_lake', 'abyss_lake_2'])
for name, spacing, sep, salt, lo, hi in (('abyss_house', 6, 3, 77010, 60, 100), ('abyss_camp', 7, 3, 77011, 55, 110), ('abyss_well', 9, 4, 77012, 55, 100)):
    structure(name, [M + 'abyss'], spacing, sep, salt, heightmap=None)
    p = D + 'worldgen/structure/%s.json' % name; o = jl(p)
    o['start_height'] = {'type': 'minecraft:uniform', 'min_inclusive': {'absolute': lo}, 'max_inclusive': {'absolute': hi}}; w(p, o)

# ---------- животные: чёткие текстуры под ванильные модели ----------
mul, F = crisp.mul, crisp.F
def beast(parts):
    """parts: (имя, uv, (x,y,z,w,h,d), pivot, поворот по X)"""
    out = [{'name': n, 'pivot': piv, 'rot': (rx, 0, 0), 'uv': [uv], 'cubes': [cu]} for n, uv, cu, piv, rx in parts]
    faces = []
    for p in out:
        cu = p['cubes'][0]
        cs = [hd_mobs.posed(out, p, v) for v in hp.corners(*cu)]
        faces += [(f, (p['name'], s)) for f, s in zip(hp.boxfaces(cs, p['uv'][0], cu[3:], 'b', p['name'].startswith(('saddle', 'legf'))), crisp.SIDES)]
    return faces
H90 = math.pi / 2
def eyes(f, xs, y, c):
    for x in xs:
        f.rect(x, y, 1.6, 1.5, (16, 24, 40)); f.rect(x + .2, y + .2, .7, .7, c, True); f.rect(x + .9, y + .9, .4, .4, (255, 255, 255), True)
def spots(f, c, n):
    for _ in range(n):
        x, y = f.r.uniform(.3, max(.4, f.w - 2.4)), f.r.uniform(.3, max(.4, f.h - 2.4)); a = f.r.uniform(1.4, 2.6)
        f.poly([(x + a * .3, y), (x + a, y + a * .25), (x + a * .85, y + a), (x + a * .15, y + a * .8), (x, y + a * .35)], c)
        f.line([(x, y + a * .35), (x + a * .3, y), (x + a, y + a * .25)], mul(c, 1.35), .14)
def hoof(f, side, c):
    if side in ('north', 'south', 'east', 'west'):
        f.plate(0, f.h - 2.2, f.w, 2.2, c, .25, .2); f.line([(f.w / 2, f.h - 1.8), (f.w / 2, f.h)], mul(c, .5), .16)
def cow(f, key):
    part, side = key; hide, patch, horn = (70, 78, 140), (104, 232, 150), (236, 232, 205)
    if part.startswith('horn'):
        f.rect(0, 0, f.w, f.h, horn); f.line([(0, 1), (f.w, 1)], mul(horn, .7), .16); return
    if part == 'udder': f.plate(0, 0, f.w, f.h, (232, 132, 196), .25, .8); return
    f.facets(hide, 2.6, .07)
    if part == 'head':
        if side == 'north':
            f.poly([(2.4, 0), (5.6, 0), (4.6, 4), (3.4, 4)], (214, 228, 240)); eyes(f, (.8, 5.6), 2.4, (120, 255, 170))
            f.plate(1, 5, 6, 3, (214, 160, 204), .3, 1); f.rect(2, 6, .9, 1.1, (80, 40, 84)); f.rect(5.1, 6, .9, 1.1, (80, 40, 84))
        else: spots(f, patch, 2)
    elif part == 'body': spots(f, patch, 6 if f.w * f.h > 100 else 3)
    else: spots(f, patch, 1); hoof(f, side, (40, 34, 66))
def pig(f, key):
    part, side = key; skin = (226, 122, 206)
    if part == 'snout':
        f.plate(0, 0, f.w, f.h, (244, 160, 222), .25, .5)
        if side == 'north': f.rect(.6, 1, .8, 1.1, (90, 36, 100)); f.rect(2.6, 1, .8, 1.1, (90, 36, 100))
        return
    f.facets(skin, 2.8, .06)
    if part == 'head':
        if side == 'north': eyes(f, (.5, 5.9), 2.6, (150, 255, 210))
        if side == 'up':
            for x, h in ((2.5, 2.6), (4, 3.6), (5.5, 2.6)): f.spike(x, 6, 1.3, h, (110, 240, 220), True)
        if side in ('east', 'west'): f.plate(2.5, .2, 3, 2.6, mul(skin, .82), .25, 1)
    elif part == 'body':
        spots(f, (168, 82, 190), 4)
        if side == 'up' or side == 'north': pass
    else: hoof(f, side, (112, 52, 130))
def sheep(f, key):
    part, side = key; skin, face = (232, 224, 248), (112, 92, 164)
    if part == 'head':
        f.facets(skin, 2.2, .05)
        if side == 'north':
            f.plate(.4, .6, 5.2, 5.2, face, .3, 1.4); eyes(f, (.9, 3.5), 2.0, (140, 255, 160)); f.poly([(2.4, 4.3), (3.6, 4.3), (3, 5.1)], (236, 150, 200))
        elif side in ('east', 'west'): f.plate(5.2, 1.2, 2.2, 3.2, face, .25, 1)
    elif part == 'body': f.facets(skin, 2.2, .06)
    else:
        f.facets(skin, 2.0, .05); hoof(f, side, face)
def chicken(f, key):
    part, side = key; feather = (214, 250, 232)
    if part == 'beak': f.plate(0, 0, f.w, f.h, (246, 196, 70), .2, .4); return
    if part == 'wattle': f.plate(0, 0, f.w, f.h, (222, 70, 150), .2, .6); return
    if part.startswith('leg'):
        if side == 'down' or side == 'up': f.rect(0, 0, f.w, f.h, (240, 180, 60))
        else:
            f.rect(1, 0, 1, f.h, (240, 180, 60)); f.rect(0, f.h - 1, f.w, 1, (240, 180, 60)); f.line([(1, 2), (2, 2)], (150, 100, 30), .15)
        return
    f.tufts(feather, 1.2)
    if part == 'head':
        if side == 'north': eyes(f, (0, 2.4), 1.0, (120, 255, 190))
        if side == 'up': f.spike(2, 2.4, 1.4, 2, (110, 240, 180), True)
        if side in ('east', 'west'): f.rect(1, 1.2, .9, .9, (16, 24, 40))
    elif part.startswith('wing'):
        f.line([(0, f.h - .4), (f.w, f.h - .4)], (96, 220, 170), .6)
legs4 = lambda uv, cu, pts: [('leg%d' % i, uv, cu, p, 0) for i, p in enumerate(pts)]
crisp.assemble(64, 32, beast([('head', (0, 0), (-4, -4, -6, 8, 8, 6), (0, 4, -8), 0), ('horn1', (22, 0), (-5, -5, -4, 1, 3, 1), (0, 4, -8), 0), ('horn2', (22, 0), (4, -5, -4, 1, 3, 1), (0, 4, -8), 0),
    ('body', (18, 4), (-6, -10, -7, 12, 18, 10), (0, 5, 2), H90), ('udder', (52, 0), (-2, 2, -8, 4, 6, 1), (0, 5, 2), H90)] + legs4((0, 16), (-2, 0, -2, 4, 12, 4), [(-4, 12, 7), (4, 12, 7), (-4, 12, -6), (4, 12, -6)])), cow, 'abyss_cow', '_glow')
crisp.assemble(64, 32, beast([('head', (0, 0), (-4, -4, -8, 8, 8, 8), (0, 12, -6), 0), ('snout', (16, 16), (-2, 0, -9, 4, 3, 1), (0, 12, -6), 0), ('body', (28, 8), (-5, -10, -7, 10, 16, 8), (0, 11, 2), H90)]
    + legs4((0, 16), (-2, 0, -2, 4, 6, 4), [(-3, 18, 7), (3, 18, 7), (-3, 18, -5), (3, 18, -5)])), pig, 'abyss_pig', '_glow')
crisp.assemble(64, 32, beast([('head', (0, 0), (-3, -4, -6, 6, 6, 8), (0, 6, -8), 0), ('body', (28, 8), (-4, -10, -7, 8, 16, 6), (0, 5, 2), H90)]
    + legs4((0, 16), (-2, 0, -2, 4, 12, 4), [(-3, 12, 7), (3, 12, 7), (-3, 12, -5), (3, 12, -5)])), sheep, 'abyss_sheep', '_glow')
crisp.assemble(64, 32, beast([('head', (0, 0), (-2, -6, -2, 4, 6, 3), (0, 15, -4), 0), ('beak', (14, 0), (-2, -4, -4, 4, 2, 2), (0, 15, -4), 0), ('wattle', (14, 4), (-1, -2, -3, 2, 2, 2), (0, 15, -4), 0),
    ('body', (0, 9), (-3, -4, -3, 6, 8, 6), (0, 16, 0), H90), ('leg0', (26, 0), (-1, 0, -3, 3, 5, 3), (-2, 19, 1), 0), ('leg1', (26, 0), (-1, 0, -3, 3, 5, 3), (1, 19, 1), 0),
    ('wing0', (24, 13), (0, 0, -3, 1, 4, 6), (-4, 13, 0), 0), ('wing1', (24, 13), (-1, 0, -3, 1, 4, 6), (4, 13, 0), 0)]), chicken, 'abyss_chicken', '_glow')

# ---------- ещё животные: лошадь, волк, кролик, лиса ----------
def horse(f, key):
    part, side = key; hide, mane, leather = (86, 196, 160), (236, 255, 244), (124, 76, 46)
    if part.startswith('saddle'):
        f.plate(0, 0, f.w, f.h, leather, .25, .6); f.line([(0, f.h * .7), (f.w, f.h * .7)], (246, 190, 60), .3); return
    if part in ('mane', 'tail'):
        f.facets(mane, 1.6, .08); return
    f.facets(hide, 3.2, .06)
    if part == 'head' and side in ('east', 'west'): f.rect(f.w / 2 - 1, 1, 1.8, 1.6, (16, 24, 40)); f.rect(f.w / 2 - .6, 1.2, .7, .7, (255, 200, 255), True)
    elif part == 'mouth' and side == 'north': f.rect(.6, 1, .8, 1.2, (30, 70, 70)); f.rect(2.6, 1, .8, 1.2, (30, 70, 70))
    elif part == 'body' and f.w * f.h > 90: spots(f, (188, 244, 220), 5)
    elif part.startswith('leg'): hoof(f, side, (40, 60, 78))
def wolf(f, key):
    part, side = key; fur = (222, 236, 242)
    f.facets(fur, 2.0, .06)
    if part == 'head' and side == 'north': eyes(f, (.6, 3.8), 1.8, (90, 240, 200))
    elif part == 'nose' and side == 'north': f.rect(.5, 0, 2, 1.3, (28, 40, 60))
    elif part.startswith('ear') and side == 'north': f.rect(.4, .4, f.w - .8, f.h - .4, (70, 196, 170))
    elif part == 'mane' and side in ('up', 'east', 'west'): spots(f, (110, 214, 190), 3)
    elif part.startswith('leg'): hoof(f, side, (92, 152, 156))
def rabbit(f, key):
    part, side = key; fur = (184, 238, 158)
    f.facets(fur, 1.8, .06)
    if part == 'head' and side == 'north': eyes(f, (0, 3.4), 1.2, (255, 140, 220))
    elif part == 'head' and side in ('east', 'west'): f.rect(1, 1, 1.2, 1.2, (16, 24, 40))
    elif part == 'nose': f.rect(0, 0, f.w, f.h, (232, 110, 190))
    elif part.startswith('ear') and side == 'north': f.rect(.4, .6, 1.2, f.h - 1, (236, 140, 204))
    elif part == 'tail': f.facets((246, 255, 240), 1.2, .05)
def fox(f, key):
    part, side = key; fur, white = (50, 196, 184), (238, 255, 248)
    f.facets(fur, 2.0, .07)
    if part == 'head' and side == 'north': f.poly([(0, f.h), (0, 3.4), (3, f.h - 1.4)], white); f.poly([(f.w, f.h), (f.w, 3.4), (f.w - 3, f.h - 1.4)], white); eyes(f, (.9, 5.5), 2.2, (255, 214, 90))
    elif part == 'nose': f.facets(white, 1.2, .04); f.rect(f.w / 2 - .7, 0, 1.4, 1, (24, 36, 54)) if side == 'north' else None
    elif part.startswith('ear') and side == 'north': f.rect(.4, .4, 1.2, 1.4, (24, 60, 78))
    elif part == 'body' and side == 'north': f.rect(0, 0, f.w, f.h, white)
    elif part == 'tail' and side in ('east', 'west', 'north', 'south'): f.rect(0, f.h - 2.5, f.w, 2.5, white)
    elif part.startswith('leg'): hoof(f, side, (24, 60, 78))
def P(n, uv, cu, piv, rx=0): return (n, uv, cu, piv, rx)
crisp.assemble(64, 64, beast([
    P('body', (0, 32), (-5, -8, -17, 10, 10, 22), (0, 11, 5)), P('neck', (0, 35), (-2.05, -6, -2, 4, 12, 7), (0, 4, -12), .52),
    P('head', (0, 13), (-3, -11, -2, 6, 5, 7), (0, 4, -12), .52), P('mane', (56, 36), (-1, -11, 5.01, 2, 16, 2), (0, 4, -12), .52),
    P('mouth', (0, 25), (-2, -11, -7, 4, 5, 5), (0, 4, -12), .52), P('ear0', (19, 16), (.55, -13, 4, 2, 3, 1), (0, 4, -12), .52),
    P('ear1', (19, 16), (-2.55, -13, 4, 2, 3, 1), (0, 4, -12), .52), P('tail', (42, 36), (-1.5, 0, 0, 3, 14, 4), (0, 6, 7), .52),
    P('saddle', (26, 0), (-5, -8, -9, 10, 9, 9), (0, 11, 5)), P('saddle_head', (1, 1), (-3, -11, -1.9, 6, 5, 6), (0, 4, -12), .52),
    P('saddle_mouth', (19, 0), (-2, -11, -4, 4, 5, 2), (0, 4, -12), .52), P('saddle_ring', (29, 5), (2, -9, -6, 1, 2, 2), (0, 4, -12), .52)]
    + legs4((48, 21), (-2, -1.01, -1, 4, 11, 4), [(-3, 14, 7), (3, 14, 7), (-3, 14, -10), (3, 14, -10)])), horse, 'abyss_horse', '_glow')
crisp.assemble(64, 32, beast([P('head', (0, 0), (-2, -3, -2, 6, 6, 4), (-1, 13.5, -7)), P('ear0', (16, 14), (-2, -5, 0, 2, 2, 1), (-1, 13.5, -7)),
    P('ear1', (16, 14), (2, -5, 0, 2, 2, 1), (-1, 13.5, -7)), P('nose', (0, 10), (-.5, -.001, -5, 3, 3, 4), (-1, 13.5, -7)),
    P('body', (18, 14), (-3, -2, -3, 6, 9, 6), (0, 14, 2), H90), P('mane', (21, 0), (-3, -3, -3, 8, 6, 7), (-1, 14, -3), H90),
    P('tail', (9, 18), (0, 0, -1, 2, 8, 2), (-1, 12, 8), .63)]
    + legs4((0, 18), (0, 0, -1, 2, 8, 2), [(-2.5, 16, 7), (.5, 16, 7), (-2.5, 16, -4), (.5, 16, -4)])), wolf, 'abyss_wolf', '_glow')
crisp.assemble(64, 32, beast([P('foot0', (26, 24), (-1, 5.5, -3.7, 2, 1, 7), (3, 17.5, 3.7)), P('foot1', (8, 24), (-1, 5.5, -3.7, 2, 1, 7), (-3, 17.5, 3.7)),
    P('haunch0', (30, 15), (-1, 0, 0, 2, 4, 5), (3, 17.5, 3.7), -.35), P('haunch1', (16, 15), (-1, 0, 0, 2, 4, 5), (-3, 17.5, 3.7), -.35),
    P('body', (0, 0), (-3, -2, -10, 6, 5, 10), (0, 19, 8), -.35), P('front0', (8, 15), (-1, 0, -1, 2, 7, 2), (3, 17, -1), -.17),
    P('front1', (0, 15), (-1, 0, -1, 2, 7, 2), (-3, 17, -1), -.17), P('head', (32, 0), (-2.5, -4, -5, 5, 4, 5), (0, 16, -1)),
    P('ear0', (52, 0), (-2.5, -9, -1, 2, 5, 1), (0, 16, -1)), P('ear1', (58, 0), (.5, -9, -1, 2, 5, 1), (0, 16, -1)),
    P('tail', (52, 6), (-1.5, -1.5, 0, 3, 3, 2), (0, 20, 7)), P('nose', (32, 9), (-.5, -2.5, -5.5, 1, 1, 1), (0, 16, -1))]), rabbit, 'abyss_rabbit', '_glow')
crisp.assemble(48, 32, beast([P('head', (1, 5), (-3, -2, -5, 8, 6, 6), (-1, 16.5, -3)), P('ear0', (8, 1), (-3, -4, -4, 2, 2, 1), (-1, 16.5, -3)),
    P('ear1', (15, 1), (3, -4, -4, 2, 2, 1), (-1, 16.5, -3)), P('nose', (6, 18), (-1, 2.01, -8, 4, 2, 3), (-1, 16.5, -3)),
    P('body', (24, 15), (-3, 3.999, -3.5, 6, 11, 6), (0, 16, -6), H90), P('tail', (30, 0), (-2, 0, -1, 4, 9, 5), (0, 17, 8), H90),
    P('legf0', (13, 24), (2, .5, -1, 2, 6, 2), (-5, 17.5, 7)), P('legf1', (4, 24), (2, .5, -1, 2, 6, 2), (-1, 17.5, 7)),
    P('legf2', (13, 24), (2, .5, -1, 2, 6, 2), (-5, 17.5, 0)), P('legf3', (4, 24), (2, .5, -1, 2, 6, 2), (-1, 17.5, 0))]), fox, 'abyss_fox', '_glow')
for n, ru, en in (('abyss_horse', 'Лошадь бездны', 'Abyss Horse'), ('abyss_wolf', 'Волк бездны', 'Abyss Wolf'), ('abyss_rabbit', 'Кролик бездны', 'Abyss Rabbit'), ('abyss_fox', 'Лиса бездны', 'Abyss Fox')):
    item(n + '_spawn_egg', {'parent': 'minecraft:item/template_spawn_egg'})
    for i, lang in enumerate(('ru_ru', 'en_us')):
        p = A + 'lang/%s.json' % lang; d = jl(p)
        d['entity.eternalsnow.' + n] = (ru, en)[i]; d['item.eternalsnow.%s_spawn_egg' % n] = ('Яйцо призыва: ' + ru, en + ' Spawn Egg')[i]; w(p, d)
mob_loot('abyss_horse', [('minecraft:leather', 0, 2, False)])
mob_loot('abyss_rabbit', [('minecraft:rabbit', 0, 1, True), ('minecraft:rabbit_hide', 0, 1, False)])
p = D + 'worldgen/biome/abyss.json'; b = jl(p)
have = {s['type'] for s in b['spawners']['creature']}
for n, wt, lo, hi in (('abyss_horse', 6, 2, 4), ('abyss_wolf', 4, 2, 3), ('abyss_rabbit', 8, 2, 3), ('abyss_fox', 5, 1, 2)):
    if M + n not in have: b['spawners']['creature'].append({'type': M + n, 'weight': wt, 'minCount': lo, 'maxCount': hi})
w(p, b)

# ---------- босс бездны: значки, рецепт, названия ----------
def call_icon(d):
    d.ellipse([3, 3, 28, 28], fill=(246, 190, 60, 255), outline=(120, 76, 20, 255)); d.ellipse([7, 7, 24, 24], fill=(18, 74, 62, 255))
    d.polygon([(16, 6), (22, 16), (16, 26), (10, 16)], fill=(48, 240, 136, 255), outline=(10, 90, 60, 255)); d.polygon([(16, 8), (16, 16), (11, 16)], fill=(210, 255, 232, 255))
icon('abyss_call', call_icon)
def aheart_icon(d):
    for box_ in ([3, 6, 17, 20], [15, 6, 29, 20]): d.ellipse(box_, fill=(32, 180, 112, 255))
    d.polygon([(3, 15), (29, 15), (16, 30)], fill=(32, 180, 112, 255)); d.polygon([(16, 9), (22, 17), (16, 26), (10, 17)], fill=(120, 255, 190, 255))
    d.ellipse([6, 9, 11, 13], fill=(225, 255, 240, 255)); d.line([(16, 2), (16, 9)], fill=(246, 190, 60, 255), width=3)
icon('abyss_heart', aheart_icon)
for n in ('abyss_call', 'abyss_heart'): item(n, {'parent': 'minecraft:item/generated', 'textures': {'layer0': M + 'item/' + n}})
shaped('abyss_call', [' C ', 'LQL', ' C '], {'C': {'item': M + 'abyss_crystal_block'}, 'L': {'item': M + 'verdant_log'}, 'Q': {'item': M + 'quantum_ingot'}}, M + 'abyss_call')
for i, lang in enumerate(('ru_ru', 'en_us')):
    p = A + 'lang/%s.json' % lang; d = jl(p)
    for k, v in (('item.eternalsnow.abyss_call', ('Зов бездны', 'Abyss Call')), ('item.eternalsnow.abyss_heart', ('Сердце бездны', 'Heart of the Abyss')),
                 ('entity.eternalsnow.emerald_lord', ('Изумрудный владыка', 'Emerald Lord'))): d[k] = v[i]
    w(p, d)
print('animals ok')
exec(open('/home/claude/work/sc/animals_mc.py').read(), {'__name__': 'animals_mc'})
