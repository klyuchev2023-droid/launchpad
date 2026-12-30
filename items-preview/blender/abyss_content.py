"""Содержимое бездны: крепость с боссом, башни, руины, великие кристаллы, светящиеся деревья."""
import json, math, random
exec(open('/home/claude/work/sc/structures.py').read().split('# ---------- заброшенная крепость')[0])
rnd = random.Random(11)
M = 'eternalsnow:'

# свои блоки вместо ванильных во всех постройках бездны
SWAP = {'polished_blackstone_bricks': 'abyss_bricks', 'cracked_polished_blackstone_bricks': 'abyss_cracked_bricks', 'deepslate_tiles': 'abyss_tiles',
        'cracked_deepslate_tiles': 'abyss_cracked_bricks', 'gilded_blackstone': 'abyss_lamp', 'blackstone': 'abyss_stone', 'deepslate': 'abyss_stone',
        'crying_obsidian': 'abyss_crystal_block', 'obsidian': 'abyss_tiles', 'purpur_block': 'abyss_pillar', 'purpur_pillar': 'abyss_pillar',
        'polished_blackstone': 'abyss_tiles', 'polished_blackstone_brick_wall': 'abyss_bricks', 'purple_stained_glass': 'abyss_leaves',
        'sea_lantern': 'abyss_lamp', 'shroomlight': 'abyss_lamp', 'soul_lantern': 'abyss_lamp', 'end_rod': 'abyss_cluster',
        'amethyst_block': 'abyss_crystal_block', 'polished_deepslate_slab': 'abyss_tiles', 'soul_soil': 'abyss_soil', 'sculk': 'abyss_grass'}
_set = T.set
def _swap_set(self, x, y, z, st, nbt=None):
    name = st.split('[')[0].replace('minecraft:', '')
    if name in SWAP:
        st = M + SWAP[name] + ('[axis=y]' if SWAP[name] == 'abyss_pillar' else '')
    _set(self, x, y, z, st, nbt)
T.set = _swap_set

loot('abyss', (4, 7), [('diamond', 14, 1, 3), (M + 'quantum_ingot', 14, 1, 3), ('ender_pearl', 12, 2, 5), ('crying_obsidian', 10, 2, 5),
    ('golden_apple', 8, 1, 2), (M + 'teleport_scroll', 6, 1, 2), ('experience_bottle', 10, 3, 9), ('netherite_scrap', 3, 1, 1)])
loot('abyss_vault', (7, 10), [('diamond', 18, 3, 7), (M + 'quantum_ingot', 18, 3, 6), ('netherite_scrap', 10, 1, 3), (M + 'stone_heart', 6, 1, 1),
    ('enchanted_golden_apple', 4, 1, 1), ('totem_of_undying', 4, 1, 1), ('elytra', 2, 1, 1), (M + 'infinite_ingot', 2, 1, 1), ('experience_bottle', 10, 8, 20)])

def item(i): return {'id': 'minecraft:' + i, 'count': 1}
def guard(kind, name, hp, hand, chest_=None, helmet=None):
    e = {'id': 'minecraft:' + kind, 'CustomName': json.dumps({'text': name, 'color': 'light_purple'}, ensure_ascii=False),
         'Health': float(hp), 'attributes': [{'id': 'minecraft:generic.max_health', 'base': Dbl(hp)}],
         'HandItems': [item(hand), {}], 'HandDropChances': [0.0, 0.0],
         'ArmorItems': [{}, {}, item(chest_) if chest_ else {}, item(helmet) if helmet else {}], 'ArmorDropChances': [0.0, 0.0, 0.0, 0.0]}
    return e
KNIGHT = guard('wither_skeleton', 'Рыцарь бездны', 50, 'netherite_sword', 'netherite_chestplate', 'netherite_helmet')
ARCHER = guard('skeleton', 'Лучник пустоты', 36, 'bow', 'chainmail_chestplate', 'netherite_helmet')
BRUTE = guard('zombie', 'Пожиратель пустоты', 60, 'netherite_axe', 'diamond_chestplate', 'netherite_helmet')

def bricks(): return rnd.choices(['polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'deepslate_tiles', 'gilded_blackstone'], [68, 18, 12, 2])[0]
def rock(): return rnd.choices(['blackstone', 'deepslate', 'crying_obsidian', M + 'quantum_ore'], [50, 42, 5, 3])[0]

def base(t, c, r, y, top):
    """Летающая скала радиуса r с плоским верхом на высоте y."""
    for x in range(c - r, c + r + 1):
        for z in range(c - r, c + r + 1):
            d = math.hypot(x - c, z - c) / r
            if d > 1.02: continue
            deep = max(1, int((1 - min(d, 1)) ** .7 * y) + rnd.randint(0, 2))
            t.set(x, y, z, top() if callable(top) else top)
            for k in range(1, deep + 1):
                if y - k >= 0: t.set(x, y - k, z, rock())

def citadel():
    t = T(); c = 24; R = 23; y = 14
    t.fill(1, y + 1, 1, 47, y + 20, 47, 'air')
    base(t, c, R, y, bricks)
    # площадки у всех четырёх ворот (сюда приводит ключ)
    for x0, z0, x1, z1 in ((21, 0, 27, 8), (21, 40, 27, 48), (0, 21, 8, 27), (40, 21, 48, 27)):
        t.fill(x0, y, z0, x1, y, z1, 'polished_blackstone')
        t.fill(x0, y + 1, z0, x1, y + 4, z1, 'air')
    lo, hi = 8, 40
    t.walls(lo, y + 1, lo, hi, y + 7, hi, bricks)
    for i in range(lo, hi + 1, 2):
        for x, z in ((i, lo), (i, hi), (lo, i), (hi, i)): t.set(x, y + 8, z, 'polished_blackstone_brick_wall')
    for x0, z0, x1, z1 in ((22, lo, 26, lo), (22, hi, 26, hi), (lo, 22, lo, 26), (hi, 22, hi, 26)):
        t.fill(x0, y + 1, z0, x1, y + 4, z1, 'air')
    for cx in (lo, hi):
        for cz in (lo, hi):
            t.fill(cx - 3, y + 1, cz - 3, cx + 3, y + 13, cz + 3, bricks)
            t.fill(cx - 2, y + 9, cz - 2, cx + 2, y + 11, cz + 2, 'purple_stained_glass')
            t.fill(cx - 1, y + 9, cz - 1, cx + 1, y + 11, cz + 1, 'sea_lantern')
            for i, k in enumerate((14, 15, 16)): t.fill(cx - 2 + i, y + k, cz - 2 + i, cx + 2 - i, y + k, cz + 2 - i, 'crying_obsidian')
            t.fill(cx, y + 17, cz, cx, y + 19, cz, 'end_rod[facing=up]')
    # круг вызова и колонны
    for x in range(14, 35):
        for z in range(14, 35):
            d = math.hypot(x - c, z - c)
            if 8.5 <= d < 10 or 3.5 <= d < 4.6: t.set(x, y, z, 'crying_obsidian')
            elif d < 3.5: t.set(x, y, z, 'obsidian')
    for x, z in ((14, 14), (34, 14), (14, 34), (34, 34)):
        t.fill(x, y + 1, z, x, y + 7, z, 'purpur_pillar[axis=y]'); t.set(x, y + 8, z, 'shroomlight')
    t.entity(c, y + 1, c, {'id': M + 'abyss_keeper', 'PersistenceRequired': True})
    for x, z, g in ((13, 24, M + 'abyss_golem'), (35, 24, M + 'abyss_golem'), (24, 13, M + 'abyss_eye'), (24, 35, M + 'abyss_hound')): t.spawner(x, y + 1, z, g)
    # сокровищницы в углах двора
    for x, z in ((12, 18), (36, 18), (12, 30), (36, 30)):
        t.chest(x, y + 1, z, 'abyss_vault'); t.set(x, y + 1, z - 1, 'soul_lantern[hanging=false]'); t.set(x, y + 1, z + 1, 'soul_lantern[hanging=false]')
    for x, z in ((22, 2), (26, 2), (22, 46), (26, 46), (2, 22), (2, 26), (46, 22), (46, 26)):
        t.set(x, y + 1, z, 'polished_blackstone_brick_wall'); t.set(x, y + 2, z, 'soul_lantern[hanging=false]')
    t.save('abyss_citadel')

def tower():
    t = T(); c = 8; y = 8
    t.fill(1, y + 1, 1, 15, y + 25, 15, 'air')
    base(t, c, 7, y, 'blackstone')
    mobs = [M + 'abyss_hound', M + 'abyss_eye', M + 'abyss_golem']
    for f in range(3):
        a = y + f * 7
        t.walls(4, a + 1, 4, 12, a + 6, 12, lambda: rnd.choices(['obsidian', 'crying_obsidian', 'purpur_block'], [60, 12, 28])[0])
        t.fill(4, a + 7, 4, 12, a + 7, 12, 'purpur_block')
        for x, z in ((8, 4), (8, 12), (4, 8), (12, 8)): t.fill(x, a + 3, z, x, a + 4, z, 'purple_stained_glass')
        t.spawner(8, a + 1, 8, mobs[f]); t.chest(8, a + 1, 11 if f % 2 == 0 else 5, 'abyss_vault' if f == 2 else 'abyss', 'north' if f % 2 == 0 else 'south')
        lx, face, back = (5, 'east', 4) if f % 2 == 0 else (11, 'west', 12)
        for yy in range(a + 1, a + 8): t.set(back, yy, 7, 'purpur_block'); t.set(lx, yy, 7, 'ladder[facing=%s]' % face)
    t.fill(7, y + 1, 4, 9, y + 3, 4, 'air')
    for x, z in ((4, 4), (4, 12), (12, 4), (12, 12)): t.fill(x, y + 22, z, x, y + 24, z, 'end_rod[facing=up]')
    t.chest(8, y + 22, 8, 'abyss_vault')
    t.save('abyss_tower')

def ruins(name, mob):
    t = T(); c = 9; y = 7
    t.fill(2, y + 1, 2, 16, y + 9, 16, 'air')
    base(t, c, 9, y, lambda: rnd.choices(['deepslate_tiles', 'cracked_deepslate_tiles', 'soul_soil', 'sculk'], [45, 25, 18, 12])[0])
    for i in range(8):
        a = i * math.pi / 4; x, z = c + round(6 * math.cos(a)), c + round(6 * math.sin(a)); h = rnd.randint(2, 7)
        t.fill(x, y + 1, z, x, y + h, z, 'purpur_pillar[axis=y]')
        if h > 4: t.set(x, y + h + 1, z, 'soul_lantern[hanging=false]')
    t.fill(c - 2, y + 1, c - 2, c + 2, y + 1, c + 2, 'polished_deepslate_slab[type=bottom,waterlogged=false]')
    t.set(c, y + 1, c, 'crying_obsidian'); t.chest(c, y + 2, c, 'abyss')
    t.spawner(c - 3, y + 1, c, mob)
    t.save(name)

def crystal(name, mat, glow):
    t = T(); c = 7; y = 8
    base(t, c, 6, y, 'blackstone')
    for dx, dz, h, r, lx, lz in ((0, 0, 17, 2.4, .12, .05), (-4, 2, 9, 1.4, -.28, .15), (3, -3, 11, 1.5, .24, -.22), (3, 4, 6, 1.1, .3, .3)):
        for k in range(h):
            rr = r * (1 - (k / h) ** 2) + .3
            px, pz = c + dx + lx * k, c + dz + lz * k
            for x in range(int(px - 3), int(px + 4)):
                for z in range(int(pz - 3), int(pz + 4)):
                    d = math.hypot(x - px, z - pz)
                    if d <= rr and x >= 0 and z >= 0:
                        t.set(x, y + 1 + k, z, glow if d < .8 and k % 3 == 1 else mat)
    t.save(name)

citadel(); tower(); ruins('abyss_ruins', M + 'abyss_hound'); ruins('abyss_ruins_2', M + 'abyss_eye')
crystal('abyss_crystal', 'amethyst_block', 'sea_lantern'); crystal('abyss_crystal_2', 'purple_stained_glass', 'shroomlight')

def floating(name, spacing, sep, salt, lo, hi, variants=None):
    structure(name, [M + 'abyss'], spacing, sep, salt, heightmap=None, variants=variants)
    p = D + 'worldgen/structure/%s.json' % name; o = json.load(open(p))
    o['start_height'] = {'type': 'minecraft:uniform', 'min_inclusive': {'absolute': lo}, 'max_inclusive': {'absolute': hi}}
    w(p, o)
floating('abyss_citadel', 16, 8, 77001, 70, 80)
floating('abyss_tower', 9, 4, 77002, 55, 110)
floating('abyss_ruins', 6, 3, 77003, 45, 120, ['abyss_ruins', 'abyss_ruins_2'])
floating('abyss_crystal', 5, 2, 77004, 40, 140, ['abyss_crystal', 'abyss_crystal_2'])
w(D + 'tags/worldgen/structure/abyss_citadel.json', {'values': [M + 'abyss_citadel']})

# светящиеся деревья и кристальные столбики на островах бездны
B = lambda n, **p: dict({'Name': 'minecraft:' + n}, **({'Properties': p} if p else {}))
new = []
def feature(name, cfg, placement):
    w(D + 'worldgen/configured_feature/%s.json' % name, cfg)
    w(D + 'worldgen/placed_feature/%s.json' % name, {'feature': M + name, 'placement': placement})
    new.append(M + name)
def surface(n): return [{'type': 'minecraft:count', 'count': n}, {'type': 'minecraft:in_square'},
                        {'type': 'minecraft:heightmap', 'heightmap': 'WORLD_SURFACE_WG'}, {'type': 'minecraft:biome'}]
for name, floor, stem, hat, decor in (
        ('abyss_tree_purple', 'blackstone', B('purpur_pillar', axis='y'), B('purple_stained_glass'), B('shroomlight')),
        ('abyss_tree_blue', 'soul_soil', B('polished_basalt', axis='y'), B('light_blue_stained_glass'), B('sea_lantern')),
        ('abyss_tree_dark', 'sculk', B('crying_obsidian'), B('amethyst_block'), B('pearlescent_froglight', axis='y'))):
    feature(name, {'type': 'minecraft:huge_fungus', 'config': {'valid_base_block': B(floor), 'stem_state': stem, 'hat_state': hat,
            'decor_state': decor, 'replaceable_blocks': {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}, 'planted': False}}, surface(5))
air = {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}
prov = lambda st: {'type': 'minecraft:simple_state_provider', 'state': st}
feature('abyss_spikes', {'type': 'minecraft:block_column', 'config': {'direction': 'up', 'allowed_placement': air, 'prioritize_tip': True, 'layers': [
    {'height': {'type': 'minecraft:uniform', 'min_inclusive': 1, 'max_inclusive': 5}, 'provider': prov(B('amethyst_block'))},
    {'height': 1, 'provider': prov(B('amethyst_cluster', facing='up', waterlogged='false'))}]}},
    surface(10)[:3] + [{'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:solid', 'offset': [0, -1, 0]}}, {'type': 'minecraft:biome'}])
p = D + 'worldgen/biome/abyss.json'; b = json.load(open(p))
b['features'][9] = ['eternalsnow:abyss_crystals'] + new
b['effects'].update(sky_color=0x12002a, fog_color=0x2a1058)
b['effects']['particle']['probability'] = 0.012
w(p, b)
p = D + 'dimension_type/abyss.json'; o = json.load(open(p)); o['ambient_light'] = 0.45; w(p, o)
print('ok')
