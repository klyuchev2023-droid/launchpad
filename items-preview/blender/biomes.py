"""Три биома мода на основе ванильных (данные из misode/mcmeta, 1.21.1)."""
import json, os
R = '/home/claude/work/mod/eternalsnow/src/main/resources'; D = R + '/data/eternalsnow/'; A = R + '/assets/eternalsnow/'
def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), ensure_ascii=False, indent=1)
def load(n): return json.load(open('/tmp/claude-0/mc/%s.json' % n))
B = lambda n: {'Name': n}
def placed(n, feature, placement): w(D + 'worldgen/placed_feature/%s.json' % n, {'feature': feature, 'placement': placement})
def conf(n, o): w(D + 'worldgen/configured_feature/%s.json' % n, o)
sq = {'type': 'minecraft:in_square'}; bio = {'type': 'minecraft:biome'}
def count(n): return {'type': 'minecraft:count', 'count': n}
anyh = {'type': 'minecraft:height_range', 'height': {'type': 'minecraft:uniform', 'min_inclusive': {'above_bottom': 0}, 'max_inclusive': {'absolute': 60}}}
AIR = {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}
def cluster(facing): return {'Name': 'minecraft:amethyst_cluster', 'Properties': {'facing': facing, 'waterlogged': 'false'}}
def simple(state, preds):
    return {'type': 'minecraft:simple_block', 'config': {'to_place': {'type': 'minecraft:simple_state_provider', 'state': state}}}

# кристальные пещеры: друзы на полу и потолке, жилы аметиста и кальцита
def scan(direction, dy):
    return [count(110), sq, anyh, {'type': 'minecraft:environment_scan', 'direction_of_search': direction, 'target_condition': {'type': 'minecraft:solid'},
            'allowed_search_condition': AIR, 'max_steps': 12},
            {'type': 'minecraft:random_offset', 'xz_spread': 0, 'y_spread': dy},
            {'type': 'minecraft:block_predicate_filter', 'predicate': AIR}, bio]
conf('cave_crystal_up', simple(cluster('up'), []))
conf('cave_crystal_down', simple(cluster('down'), []))
placed('cave_crystal_up', 'eternalsnow:cave_crystal_up', scan('down', 1))
placed('cave_crystal_down', 'eternalsnow:cave_crystal_down', scan('up', -1))
def ore(state, size):
    return {'type': 'minecraft:ore', 'config': {'size': size, 'discard_chance_on_air_exposure': 0.0, 'targets': [
        {'state': B(state), 'target': {'predicate_type': 'minecraft:tag_match', 'tag': 'minecraft:stone_ore_replaceables'}},
        {'state': B(state), 'target': {'predicate_type': 'minecraft:tag_match', 'tag': 'minecraft:deepslate_ore_replaceables'}}]}}
for n, st, size, c in (('cave_amethyst', 'minecraft:amethyst_block', 24, 40), ('cave_calcite', 'minecraft:calcite', 33, 20), ('cave_lamps', 'minecraft:sea_lantern', 4, 30)):
    conf(n, ore(st, size)); placed(n, 'eternalsnow:' + n, [count(c), sq, anyh, bio])

# светящийся лес: фонарики в листве и на земле
conf('glow_leaves', {'type': 'minecraft:ore', 'config': {'size': 6, 'discard_chance_on_air_exposure': 0.0,
     'targets': [{'state': B('minecraft:shroomlight'), 'target': {'predicate_type': 'minecraft:tag_match', 'tag': 'minecraft:leaves'}}]}})
placed('glow_leaves', 'eternalsnow:glow_leaves', [count(120), sq, {'type': 'minecraft:height_range', 'height': {'type': 'minecraft:uniform',
       'min_inclusive': {'absolute': 64}, 'max_inclusive': {'absolute': 110}}}, bio])
def patch(n, state, c, tries):
    conf(n, {'type': 'minecraft:random_patch', 'config': {'tries': tries, 'xz_spread': 6, 'y_spread': 2, 'feature': {
        'feature': simple(state, []), 'placement': [{'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:all_of',
        'predicates': [AIR, {'type': 'minecraft:matching_block_tag', 'tag': 'minecraft:dirt', 'offset': [0, -1, 0]}]}}]}}})
    placed(n, 'eternalsnow:' + n, [count(c), sq, {'type': 'minecraft:heightmap', 'heightmap': 'MOTION_BLOCKING_NO_LEAVES'}, bio])
patch('glow_ground', {'Name': 'minecraft:verdant_froglight', 'Properties': {'axis': 'y'}}, 2, 5)
patch('glow_crystals', cluster('up'), 2, 10)

sp = lambda t, w_, a, b: {'type': t, 'weight': w_, 'minCount': a, 'maxCount': b}
def biome(name, base, add, effects, temp=None, monsters=(), creatures=()):
    d = load(base)
    for step, f in add: d['features'][step] += [x if ':' in x else 'eternalsnow:' + x for x in f]
    d['effects'].update(effects)
    if temp is not None: d['temperature'] = temp
    d['spawners']['monster'] += list(monsters); d['spawners']['creature'] += list(creatures)
    w(D + 'worldgen/biome/%s.json' % name, d)
    return d

ws = biome('eternal_winter', 'snowy_taiga', [], {'sky_color': 0x9fb8e8, 'fog_color': 0xc8d8f0, 'water_color': 0x3a5fb0,
    'grass_color': 0xbfd8d8, 'foliage_color': 0x9fc4c4, 'particle': {'options': {'type': 'minecraft:snowflake'}, 'probability': 0.012}},
    temp=-0.8, monsters=[sp('minecraft:stray', 60, 2, 4), sp('eternalsnow:quantum_skeleton', 8, 1, 2)], creatures=[sp('minecraft:polar_bear', 4, 1, 2)])
ws['features'][4] += ['minecraft:ice_spike', 'minecraft:ice_patch']
w(D + 'worldgen/biome/eternal_winter.json', ws)
biome('glowing_forest', 'forest', [(9, ['glow_leaves', 'glow_ground', 'glow_crystals'])], {'sky_color': 0x3a4a8c, 'fog_color': 0x2c6e78,
    'water_color': 0x2ee6d0, 'water_fog_color': 0x0b4a50, 'grass_color': 0x2f8f7a, 'foliage_color': 0x3fd6b0,
    'particle': {'options': {'type': 'minecraft:end_rod'}, 'probability': 0.0015}})
cc = load('dripstone_caves')
cc['features'][2] = ['minecraft:amethyst_geode']; cc['features'][7] = []
cc['features'][6] += ['eternalsnow:cave_amethyst', 'eternalsnow:cave_calcite', 'eternalsnow:cave_lamps']
cc['features'][9] += ['eternalsnow:cave_crystal_up', 'eternalsnow:cave_crystal_down']
cc['effects']['fog_color'] = 0xb59ae8
w(D + 'worldgen/biome/crystal_caves.json', cc)

tag = R + '/data/minecraft/tags/worldgen/biome/'
w(tag + 'is_overworld.json', {'values': ['eternalsnow:eternal_winter', 'eternalsnow:glowing_forest', 'eternalsnow:crystal_caves']})
w(tag + 'is_forest.json', {'values': ['eternalsnow:glowing_forest']})
w(tag + 'is_taiga.json', {'values': ['eternalsnow:eternal_winter']})
for lang, names in (('ru_ru', ['Биом вечной зимы', 'Светящийся лес', 'Кристальные пещеры']), ('en_us', ['Eternal Winter', 'Glowing Forest', 'Crystal Caves'])):
    p = A + 'lang/%s.json' % lang; d = json.load(open(p))
    for k, v in zip(('eternal_winter', 'glowing_forest', 'crystal_caves'), names): d['biome.eternalsnow.' + k] = v
    w(p, d)
print('ok')
