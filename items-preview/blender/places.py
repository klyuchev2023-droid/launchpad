"""Три новых места бездны: чаща, кристальные поля, грибная долина. Блоки, деревья, биомы."""
import json, os, glob, math, numpy as np
from PIL import Image
import mc_blocks_lib as mc
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
A, D, MD = R + 'assets/eternalsnow/', R + 'data/eternalsnow/', R + 'data/minecraft/'
M = 'eternalsnow:'
def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), ensure_ascii=False, indent=1)
def jl(p): return json.load(open(p, encoding='utf-8'))
yy, xx = mc.yy, mc.xx
def pal(*c): return mc.pal(*[x.lstrip("#") for x in c])

# ---------- текстуры 32x32 ----------
def bark(name, dark, mid, light, seed):
    p = pal(dark, mid, light)
    v = .5 + mc.stretch(mc.n(3, 14, seed), .3) + mc.stretch(mc.n(9, 16, seed + 1, 1), .12)
    v = v.T
    mc.save(name, mc.put(v, p))
    ring = np.maximum(np.abs(xx - 15.5), np.abs(yy - 15.5)) + mc.stretch(mc.n(5, 5, seed + 2), 1.0)
    top = mc.put(.55 + .22 * np.sin(ring * 1.3) + mc.stretch(mc.n(16, 16, seed + 3, 1), .1), pal(mid, light, '#f4f4e8'))
    m = np.maximum(np.abs(xx - 15.5), np.abs(yy - 15.5)) > 13; top[m] = mc.put(v, p)[m]
    mc.save(name + '_top', top)
def leaves(name, dark, mid, light, seed, holes=.16):
    a = mc.n(8, 8, seed); b = mc.n(16, 16, seed + 1, 1)
    v = .5 + mc.stretch(a, .35) + mc.stretch(b, .25)
    alpha = (b + a * .4 > np.quantile(b + a * .4, holes)).astype(float)
    mc.save(name, mc.put(v, pal(dark, mid, light)), alpha)
def sapling(name, stem, mid, light, cap):
    im = np.zeros((32, 32, 4))
    def box(x0, y0, x1, y1, c): im[y0:y1, x0:x1] = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] + [1]
    box(15, 16, 18, 31, stem)
    if cap:
        for y, hw in ((6, 4), (8, 7), (10, 10), (12, 11), (14, 9)): box(16 - hw, y, 16 + hw, y + 2, mid)
        for x, y in ((10, 11), (19, 9), (15, 13), (22, 12)): box(x, y, x + 3, y + 2, light)
    else:
        for x, y, c in ((13, 5, light), (9, 10, mid), (18, 9, mid), (13, 12, mid), (7, 17, light), (19, 16, light), (11, 21, mid), (18, 22, mid)):
            box(x, y, x + 7, y + 5, c); box(x + 2, y - 2, x + 5, y, c)
    Image.fromarray((im * 255).astype(np.uint8), 'RGBA').save(A + 'textures/block/%s.png' % name)

bark('thicket_log', '#1c3b34', '#2f5b48', '#477a58', 301); leaves('thicket_leaves', '#0f5c46', '#1e8a62', '#46b884', 305, .12)
bark('crystal_log', '#7f8fc4', '#b9cbee', '#e9f4ff', 311); leaves('crystal_leaves', '#2f9fd0', '#6fdcf0', '#d8fdff', 315, .22)
bark('glowshroom_stem', '#b9a98e', '#ded2bc', '#f6efde', 321)
cap = .5 + mc.stretch(mc.n(5, 5, 331), .3) + mc.stretch(mc.n(16, 16, 332, 1), .12)
col = mc.put(cap, pal('#9a2f86', '#d24aa8', '#f07cc4'))
for cx, cy, r in ((7, 8, 4), (23, 6, 3), (18, 19, 5), (5, 25, 3), (28, 27, 3)):
    d = np.hypot(xx - cx, yy - cy); col[d < r] = mc.put(.6 + mc.stretch(mc.n(16, 16, 333, 1), .2), pal('#e8c8f4', '#fdeaff', '#ffffff'))[d < r]
mc.save('glowshroom_cap', col)
sapling('thicket_sapling', '#4a3a28', '#1e8a62', '#46b884', False)
sapling('crystal_sapling', '#b9cbee', '#6fdcf0', '#d8fdff', False)
sapling('glowshroom_sapling', '#ded2bc', '#d24aa8', '#fdeaff', True)

# ---------- модели, добыча, названия ----------
T = lambda n: M + 'block/' + n
def cube_all(n):
    w(A + 'blockstates/%s.json' % n, {'variants': {'': {'model': T(n)}}}); w(A + 'models/block/%s.json' % n, {'parent': 'minecraft:block/cube_all', 'textures': {'all': T(n)}})
    w(A + 'models/item/%s.json' % n, {'parent': T(n)})
def pillar(n):
    w(A + 'blockstates/%s.json' % n, {'variants': {'axis=y': {'model': T(n)}, 'axis=x': {'model': T(n), 'x': 90, 'y': 90}, 'axis=z': {'model': T(n), 'x': 90}}})
    w(A + 'models/block/%s.json' % n, {'parent': 'minecraft:block/cube_column', 'textures': {'end': T(n + '_top'), 'side': T(n)}}); w(A + 'models/item/%s.json' % n, {'parent': T(n)})
def plant(n):
    w(A + 'blockstates/%s.json' % n, {'variants': {'stage=0': {'model': T(n)}, 'stage=1': {'model': T(n)}}})
    w(A + 'models/block/%s.json' % n, {'parent': 'minecraft:block/cross', 'textures': {'cross': T(n)}})
    w(A + 'models/item/%s.json' % n, {'parent': 'minecraft:item/generated', 'textures': {'layer0': T(n)}})
boom = [{'condition': 'minecraft:survives_explosion'}]
def drop(n): w(D + 'loot_table/blocks/%s.json' % n, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'conditions': boom, 'entries': [{'type': 'minecraft:item', 'name': M + n}]}]})
def leaf_drop(n, sap):
    w(D + 'loot_table/blocks/%s.json' % n, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:alternatives', 'children': [
        {'type': 'minecraft:item', 'name': M + n, 'conditions': [{'condition': 'minecraft:match_tool', 'predicate': {'items': 'minecraft:shears'}}]},
        {'type': 'minecraft:item', 'name': M + sap, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': .08}]}]}]}]})
LOGS = ('thicket_log', 'crystal_log', 'glowshroom_stem'); LEAVES = ('thicket_leaves', 'crystal_leaves', 'glowshroom_cap'); SAPS = ('thicket_sapling', 'crystal_sapling', 'glowshroom_sapling')
for l, lv, s in zip(LOGS, LEAVES, SAPS):
    pillar(l); cube_all(lv); plant(s); drop(l); drop(s); leaf_drop(lv, s)
    w(D + 'recipe/%s_planks.json' % l, {'type': 'minecraft:crafting_shapeless', 'ingredients': [{'item': M + l}], 'result': {'id': M + 'verdant_planks', 'count': 4}})
def tag(kind, name, values):
    p = MD + 'tags/%s/%s.json' % (kind, name); old = jl(p)['values'] if os.path.exists(p) else []
    w(p, {'replace': False, 'values': old + [v for v in values if v not in old]})
for k in ('block', 'item'):
    tag(k, 'logs', [M + n for n in LOGS]); tag(k, 'logs_that_burn', [M + n for n in LOGS]); tag(k, 'leaves', [M + n for n in LEAVES[:2]]); tag(k, 'saplings', [M + n for n in SAPS])
tag('block', 'mineable/axe', [M + n for n in LOGS + ('glowshroom_cap',)]); tag('block', 'mineable/hoe', [M + n for n in LEAVES[:2]])
tag('block', 'animals_spawnable_on', ['minecraft:moss_block', 'minecraft:mycelium', 'minecraft:calcite'])
NAMES = {'thicket_log': ('Ствол чащи', 'Thicket Log'), 'thicket_leaves': ('Листва чащи', 'Thicket Leaves'), 'thicket_sapling': ('Саженец чащи', 'Thicket Sapling'),
         'crystal_log': ('Кристальный ствол', 'Crystal Log'), 'crystal_leaves': ('Кристальная крона', 'Crystal Leaves'), 'crystal_sapling': ('Кристальный саженец', 'Crystal Sapling'),
         'glowshroom_stem': ('Ножка светогриба', 'Glowshroom Stem'), 'glowshroom_cap': ('Шляпка светогриба', 'Glowshroom Cap'), 'glowshroom_sapling': ('Росток светогриба', 'Glowshroom Sprout')}
for i, lang in enumerate(('ru_ru', 'en_us')):
    p = A + 'lang/%s.json' % lang; d = jl(p); d.update({'block.eternalsnow.' + k: v[i] for k, v in NAMES.items()}); w(p, d)

# ---------- деревья ----------
prov = lambda n, **pr: {'type': 'minecraft:simple_state_provider', 'state': dict({'Name': n}, **({'Properties': pr} if pr else {}))}
two = {'type': 'minecraft:two_layers_feature_size', 'limit': 1, 'lower_size': 0, 'upper_size': 1}
def tree(name, log, leaf, trunk, foliage, size=two):
    w(D + 'worldgen/configured_feature/%s.json' % name, {'type': 'minecraft:tree', 'config': {
        'trunk_provider': prov(M + log, axis='y'), 'dirt_provider': prov(M + 'abyss_soil'), 'force_dirt': False, 'ignore_vines': True,
        'foliage_provider': prov(M + leaf), 'trunk_placer': trunk, 'foliage_placer': foliage, 'minimum_size': size, 'decorators': []}})
# чаща: высокие ели с тёмной кроной
tree('thicket_tree', 'thicket_log', 'thicket_leaves', {'type': 'minecraft:straight_trunk_placer', 'base_height': 8, 'height_rand_a': 4, 'height_rand_b': 2},
     {'type': 'minecraft:spruce_foliage_placer', 'radius': 3, 'offset': 1, 'trunk_height': 2})
# кристальное: кривой ствол и плоские кроны
tree('crystal_tree', 'crystal_log', 'crystal_leaves', {'type': 'minecraft:forking_trunk_placer', 'base_height': 5, 'height_rand_a': 2, 'height_rand_b': 2},
     {'type': 'minecraft:acacia_foliage_placer', 'radius': 2, 'offset': 0})
# светогриб: ножка и широкая плоская шляпка
tree('glowshroom_tree', 'glowshroom_stem', 'glowshroom_cap', {'type': 'minecraft:straight_trunk_placer', 'base_height': 4, 'height_rand_a': 3, 'height_rand_b': 1},
     {'type': 'minecraft:bush_foliage_placer', 'radius': 3, 'offset': 1, 'height': 2})
def placed(name, feature, count, extra=()):
    w(D + 'worldgen/placed_feature/%s.json' % name, {'feature': feature, 'placement': [
        {'type': 'minecraft:count', 'count': count}, {'type': 'minecraft:in_square'}, {'type': 'minecraft:heightmap', 'heightmap': 'WORLD_SURFACE_WG'}] + list(extra) + [{'type': 'minecraft:biome'}]})
def on(block): return [{'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:matching_blocks', 'offset': [0, -1, 0], 'blocks': block}}]
placed('thicket_tree', M + 'thicket_tree', 9, on('minecraft:moss_block'))
placed('crystal_tree', M + 'crystal_tree', 3, on('minecraft:calcite'))
placed('glowshroom_tree', M + 'glowshroom_tree', 4, on('minecraft:mycelium'))
def patch(name, block, tries, floor, count):
    w(D + 'worldgen/configured_feature/%s.json' % name, {'type': 'minecraft:random_patch', 'config': {'tries': tries, 'xz_spread': 7, 'y_spread': 3, 'feature': {
        'feature': {'type': 'minecraft:simple_block', 'config': {'to_place': prov(block)}},
        'placement': [{'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:all_of', 'predicates': [
            {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}, {'type': 'minecraft:matching_blocks', 'offset': [0, -1, 0], 'blocks': floor}]}}]}}})
    placed(name, M + name, count)
patch('thicket_ferns', 'minecraft:fern', 64, 'minecraft:moss_block', 5)
patch('crystal_shards', M + 'abyss_cluster', 24, 'minecraft:calcite', 3)
patch('shroom_small', 'minecraft:red_mushroom', 40, 'minecraft:mycelium', 3)

# ---------- биомы ----------
base = jl(D + 'worldgen/biome/abyss.json')
def biome(name, sky, fog, water, feats):
    b = json.loads(json.dumps(base))
    b['features'][9] = feats
    b['effects'].update(sky_color=sky, fog_color=fog, water_color=water)
    b['effects'].pop('particle', None)
    w(D + 'worldgen/biome/%s.json' % name, b)
    return b
biome('abyss_thicket', 0x1f6a8c, 0x6fae9c, 0x2a9a7a, [M + 'thicket_tree', M + 'thicket_ferns'])
biome('abyss_crystal_fields', 0x3a86c8, 0xbfe6f4, 0x54d8f0, [M + 'abyss_crystals', M + 'crystal_tree', M + 'abyss_spikes', M + 'crystal_shards'])
biome('abyss_mushroom_valley', 0x4a5aa8, 0xc8a8d8, 0x8a6ad8, [M + 'glowshroom_tree', M + 'shroom_small'])
def pt(t, h): return {'temperature': t, 'humidity': h, 'continentalness': 0, 'erosion': 0, 'weirdness': 0, 'depth': 0, 'offset': 0}
dim = jl(D + 'dimension/abyss.json')
dim['generator']['biome_source'] = {'type': 'minecraft:multi_noise', 'biomes': [
    {'biome': M + 'abyss', 'parameters': pt(0, 0)}, {'biome': M + 'abyss_thicket', 'parameters': pt(-.1, .45)},
    {'biome': M + 'abyss_crystal_fields', 'parameters': pt(-.45, -.2)}, {'biome': M + 'abyss_mushroom_valley', 'parameters': pt(.45, -.1)}]}
w(D + 'dimension/abyss.json', dim)
NEW = [M + 'abyss_thicket', M + 'abyss_crystal_fields', M + 'abyss_mushroom_valley']
for p in glob.glob(D + 'tags/worldgen/biome/*.json'):
    o = jl(p)
    if M + 'abyss' in o['values']:
        o['values'] += [n for n in NEW if n not in o['values']]; w(p, o)
ns = jl(D + 'worldgen/noise_settings/abyss.json')
if 'mycelium' not in json.dumps(ns['surface_rule']):
    def ground(biome_, block):
        return {'type': 'minecraft:condition', 'if_true': {'type': 'minecraft:biome', 'biome_is': [M + biome_]}, 'then_run': {
            'type': 'minecraft:condition', 'if_true': {'type': 'minecraft:stone_depth', 'offset': 0, 'surface_type': 'floor', 'add_surface_depth': False, 'secondary_depth_range': 0},
            'then_run': {'type': 'minecraft:block', 'result_state': {'Name': 'minecraft:' + block}}}}
    top = [ground('abyss_thicket', 'moss_block'), ground('abyss_crystal_fields', 'calcite')]
    m = ground('abyss_mushroom_valley', 'mycelium'); m['then_run']['then_run']['result_state']['Properties'] = {'snowy': 'false'}
    ns['surface_rule']['sequence'] = top + [m] + ns['surface_rule']['sequence']
    w(D + 'worldgen/noise_settings/abyss.json', ns)
print('places ok', sorted(glob.glob(D + 'tags/worldgen/biome/*.json'))[:3])
