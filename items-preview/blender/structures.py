"""Постройки мода: шаблоны .nbt, пулы, наборы структур и добыча сундуков."""
import gzip, io, json, os, random, struct, sys
R = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/mod/eternalsnow/src/main/resources'
D = R + '/data/eternalsnow/'

def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(o, open(p, 'w'), ensure_ascii=False, indent=1)

# ---------- NBT ----------
class Int(int): pass
class Dbl(float): pass
def tid(v):
    if isinstance(v, bool): return 1
    if isinstance(v, Dbl): return 6
    if isinstance(v, float): return 5
    if isinstance(v, int): return 3
    if isinstance(v, str): return 8
    if isinstance(v, list): return 9
    if isinstance(v, dict): return 10
    raise TypeError(v)
def ws(f, s):
    b = s.encode(); f.write(struct.pack('>H', len(b))); f.write(b)
def wv(f, v):
    t = tid(v)
    if t == 1: f.write(struct.pack('>b', v))
    elif t == 3: f.write(struct.pack('>i', v))
    elif t == 5: f.write(struct.pack('>f', v))
    elif t == 6: f.write(struct.pack('>d', v))
    elif t == 8: ws(f, v)
    elif t == 9:
        f.write(struct.pack('>bi', tid(v[0]) if v else 0, len(v)))
        for x in v: wv(f, x)
    else:
        for k, x in v.items():
            f.write(struct.pack('>b', tid(x))); ws(f, k); wv(f, x)
        f.write(b'\0')

def mc(n): return n if ':' in n else 'minecraft:' + n

class T:
    """Шаблон. Блок: 'имя' или 'имя[a=b,c=d]'. Незаданные клетки остаются как в мире."""
    def __init__(s): s.b = {}; s.e = []
    def set(s, x, y, z, st, nbt=None): s.b[(x, y, z)] = (st, nbt)
    def fill(s, x0, y0, z0, x1, y1, z1, st):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    s.set(x, y, z, st() if callable(st) else st)
    def walls(s, x0, y0, z0, x1, y1, z1, st):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                for z in (z0, z1): s.set(x, y, z, st() if callable(st) else st)
            for z in range(z0, z1 + 1):
                for x in (x0, x1): s.set(x, y, z, st() if callable(st) else st)
    def chest(s, x, y, z, table, facing='north', water=False):
        s.set(x, y, z, 'chest[facing=%s,waterlogged=%s]' % (facing, 'true' if water else 'false'),
              {'id': 'minecraft:chest', 'LootTable': 'eternalsnow:chests/' + table})
    def spawner(s, x, y, z, mob):
        s.set(x, y, z, 'spawner', {'id': 'minecraft:mob_spawner', 'SpawnData': {'entity': mob if isinstance(mob, dict) else {'id': mc(mob)},
                                   'custom_spawn_rules': {'block_light_limit': [0, 15], 'sky_light_limit': [0, 15]}},
                                   'MaxNearbyEntities': 6, 'RequiredPlayerRange': 14, 'SpawnCount': 3,
                                   'MinSpawnDelay': 200, 'MaxSpawnDelay': 600})
    def entity(s, x, y, z, nbt): s.e.append(((x, y, z), nbt))
    def save(s, name):
        xs = [p[0] for p in s.b]; ys = [p[1] for p in s.b]; zs = [p[2] for p in s.b]
        assert min(xs) >= 0 and min(ys) >= 0 and min(zs) >= 0, name
        pal, idx, blocks = [], {}, []
        for p, (st, nbt) in sorted(s.b.items()):
            if st not in idx:
                n, _, pr = st.partition('[')
                e = {'Name': mc(n)}
                if pr: e['Properties'] = dict(kv.split('=') for kv in pr[:-1].split(','))
                idx[st] = len(pal); pal.append(e)
            b = {'pos': list(p), 'state': idx[st]}
            if nbt: b['nbt'] = nbt
            blocks.append(b)
        ents = [{'pos': [Dbl(x + .5), Dbl(y), Dbl(z + .5)], 'blockPos': [x, y, z], 'nbt': n} for (x, y, z), n in s.e]
        root = {'DataVersion': 3955, 'size': [max(xs) + 1, max(ys) + 1, max(zs) + 1], 'palette': pal, 'blocks': blocks, 'entities': ents}
        f = io.BytesIO(); f.write(b'\x0a'); ws(f, ''); wv(f, root)
        os.makedirs(D + 'structure', exist_ok=True)
        open(D + 'structure/%s.nbt' % name, 'wb').write(gzip.compress(f.getvalue(), mtime=0))

# ---------- описание структуры для мира ----------
def structure(name, biomes, spacing, separation, salt, height=0, heightmap='WORLD_SURFACE_WG',
              adapt='none', step='surface_structures', variants=None):
    names = variants or [name]
    w(D + 'worldgen/template_pool/%s.json' % name, {'fallback': 'minecraft:empty', 'elements': [
        {'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'eternalsnow:' + n,
                                  'processors': 'minecraft:empty', 'projection': 'rigid'}} for n in names]})
    o = {'type': 'minecraft:jigsaw', 'biomes': '#eternalsnow:has_' + name, 'step': step, 'spawn_overrides': {},
         'terrain_adaptation': adapt, 'start_pool': 'eternalsnow:' + name, 'size': 1,
         'start_height': {'absolute': height}, 'max_distance_from_center': 80, 'use_expansion_hack': False}
    if heightmap: o['project_start_to_heightmap'] = heightmap
    w(D + 'worldgen/structure/%s.json' % name, o)
    w(D + 'worldgen/structure_set/%s.json' % name, {'structures': [{'structure': 'eternalsnow:' + name, 'weight': 1}],
        'placement': {'type': 'minecraft:random_spread', 'spacing': spacing, 'separation': separation, 'salt': salt}})
    w(D + 'tags/worldgen/biome/has_%s.json' % name, {'values': biomes})

def loot(name, rolls, items):
    ent = []
    for item, weight, lo, hi in items:
        e = {'type': 'minecraft:item', 'name': mc(item), 'weight': weight}
        if hi > 1: e['functions'] = [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': lo, 'max': hi}}]
        ent.append(e)
    w(D + 'loot_table/chests/%s.json' % name, {'type': 'minecraft:chest',
        'pools': [{'rolls': {'type': 'minecraft:uniform', 'min': rolls[0], 'max': rolls[1]}, 'entries': ent}]})

M = 'eternalsnow:'
loot('fortress', (4, 7), [('iron_ingot', 20, 2, 6), ('gold_ingot', 12, 1, 4), ('diamond', 6, 1, 3), ('bread', 15, 2, 5),
    ('golden_apple', 4, 1, 1), (M + 'quantum_ingot', 6, 1, 2), (M + 'teleport_scroll', 6, 1, 2)])
loot('tower', (3, 6), [('iron_ingot', 15, 2, 5), ('diamond', 8, 1, 2), ('blue_ice', 12, 2, 8), ('arrow', 15, 4, 12),
    (M + 'quantum_ingot', 8, 1, 2), ('ender_pearl', 8, 1, 3)])
loot('tower_top', (6, 8), [('diamond', 15, 2, 5), (M + 'quantum_ingot', 15, 2, 4), (M + 'stone_heart', 5, 1, 1),
    ('enchanted_golden_apple', 2, 1, 1), ('netherite_scrap', 6, 1, 2), ('ender_eye', 8, 1, 2)])
loot('labyrinth', (3, 5), [('iron_ingot', 15, 1, 5), ('diamond', 5, 1, 2), ('torch', 15, 4, 12), ('bread', 12, 1, 4),
    ('crying_obsidian', 8, 1, 3), (M + 'quantum_ingot', 5, 1, 2)])
loot('labyrinth_center', (6, 8), [('diamond', 15, 2, 5), ('crying_obsidian', 12, 4, 6), ('ender_eye', 10, 1, 2),
    (M + 'quantum_ingot', 12, 2, 4), (M + 'stone_heart', 4, 1, 1), ('netherite_scrap', 5, 1, 2)])
loot('village', (3, 6), [('emerald', 15, 1, 5), ('bread', 20, 2, 6), ('snowball', 10, 4, 16), ('coal', 15, 2, 8), ('spruce_log', 10, 3, 8)])
loot('temple', (5, 8), [('gold_ingot', 15, 2, 7), ('diamond', 8, 1, 3), ('prismarine_crystals', 12, 3, 9), ('heart_of_the_sea', 2, 1, 1),
    ('nautilus_shell', 6, 1, 2), (M + 'quantum_ingot', 10, 1, 3), ('emerald', 12, 2, 6), ('turtle_helmet', 3, 1, 1)])
loot('island', (3, 6), [('diamond', 8, 1, 2), ('gold_ingot', 12, 1, 4), ('ender_pearl', 10, 1, 3), ('feather', 12, 3, 9),
    (M + 'quantum_ingot', 8, 1, 2), (M + 'teleport_scroll', 8, 1, 3)])

rnd = random.Random(7)
def stone(): return rnd.choices(['stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks', 'cobblestone'], [60, 18, 14, 8])[0]

# ---------- заброшенная крепость ----------
def fortress():
    t = T(); N = 32
    t.fill(0, 1, 0, N, 14, N, 'air')
    t.fill(0, 0, 0, N, 0, N, lambda: rnd.choice(['cobblestone', 'mossy_cobblestone', 'gravel', 'coarse_dirt', 'cobblestone']))
    t.walls(3, 1, 3, N - 3, 6, N - 3, stone)
    for i in range(3, N - 2, 2):
        for x, z in ((i, 3), (i, N - 3), (3, i), (N - 3, i)): t.set(x, 7, z, 'stone_brick_wall')
    for _ in range(45):  # проломы
        t.set(rnd.choice([3, N - 3]), rnd.randint(4, 6), rnd.randint(8, N - 8), 'air')
    for cx in (3, N - 3):
        for cz in (3, N - 3):
            t.fill(cx - 3, 1, cz - 3, cx + 3, 11, cz + 3, 'air')
            t.walls(cx - 3, 1, cz - 3, cx + 3, 11, cz + 3, stone)
            t.fill(cx - 2, 6, cz - 2, cx + 2, 6, cz + 2, 'spruce_planks')
            for d in (-3, -1, 1, 3):
                for x, z in ((cx + d, cz - 3), (cx + d, cz + 3), (cx - 3, cz + d), (cx + 3, cz + d)): t.set(x, 12, z, stone())
            door = cx + (3 if cx < N // 2 else -3)
            t.fill(door, 1, cz, door, 2, cz, 'air')
            for y in range(1, 7): t.set(cx, y, cz - 2, 'ladder[facing=south]')
            t.fill(cx, 1, cz - 3, cx, 6, cz - 3, 'stone_bricks')
            t.set(cx + 2, 7, cz + 2, 'cobweb')
    t.chest(2, 7, 2, 'fortress'); t.chest(N - 2, 7, N - 2, 'fortress')
    t.fill(14, 1, 3, 18, 4, 3, 'air')  # ворота
    for x in (15, 17): t.fill(x, 4, 3, x, 4, 3, 'iron_bars')
    t.walls(10, 1, 14, 22, 8, 24, stone); t.fill(10, 9, 14, 22, 9, 24, stone)
    t.fill(15, 1, 14, 17, 3, 14, 'air')
    for x in (12, 20):
        for z in (17, 21):
            t.fill(x, 1, z, x, 8, z, 'chiseled_stone_bricks'); t.set(x + 1, 4, z, 'soul_wall_torch[facing=east]')
        t.set(x, 5, 14, 'iron_bars')
    t.fill(15, 1, 15, 17, 1, 22, 'red_carpet')
    t.chest(15, 1, 23, 'fortress'); t.chest(16, 1, 23, 'tower_top'); t.chest(17, 1, 23, 'fortress')
    t.spawner(16, 1, 19, 'eternalsnow:quantum_skeleton'); t.spawner(8, 1, 9, 'zombie'); t.spawner(24, 1, 9, 'skeleton')
    for _ in range(40):
        x, z = rnd.randint(5, N - 5), rnd.randint(5, 12)
        t.set(x, 1, z, rnd.choice(['mossy_cobblestone', 'cobweb', 'cobblestone_slab', 'dead_bush', 'air']))
    t.save('abandoned_fortress')

# ---------- ледяная башня ----------
def tower():
    t = T(); c = 7; F = 7
    mobs = ['stray', 'eternalsnow:quantum_zombie', 'stray', 'eternalsnow:quantum_skeleton', 'eternalsnow:quantum_creeper']
    t.fill(1, 0, 1, 13, 0, 13, 'packed_ice')
    for f in range(5):
        y = f * F
        t.fill(2, y + 1, 2, 12, y + F - 1, 12, 'air')
        t.walls(1, y + 1, 1, 13, y + F - 1, 13, lambda: rnd.choices(['packed_ice', 'snow_block', 'blue_ice'], [70, 20, 10])[0])
        t.fill(1, y + F, 1, 13, y + F, 13, 'packed_ice'); t.walls(1, y + F, 1, 13, y + F, 13, 'blue_ice')
        for x, z in ((1, 1), (1, 13), (13, 1), (13, 13)): t.fill(x, y + 1, z, x, y + F, z, 'blue_ice')
        for x, z in ((c, 1), (c, 13), (1, c), (13, c)): t.fill(x, y + 3, z, x, y + 4, z, 'light_blue_stained_glass')
        for x, z in ((3, 3), (3, 11), (11, 3), (11, 11)): t.set(x, y + 1, z, 'sea_lantern')
        t.spawner(c, y + 1, c, mobs[f])
        t.chest(c, y + 1, 11 if f % 2 == 0 else 3, 'tower_top' if f == 4 else 'tower', 'north' if f % 2 == 0 else 'south')
        # лестница на следующий этаж: по очереди с разных сторон
        lx, face, back = (2, 'east', 1) if f % 2 == 0 else (12, 'west', 13)
        for yy in range(y + 1, y + F + 1):
            t.set(back, yy, 5, 'packed_ice'); t.set(lx, yy, 5, 'ladder[facing=%s]' % face)
    top = 5 * F
    for i in range(1, 14, 2):
        for x, z in ((i, 1), (i, 13), (1, i), (13, i)): t.fill(x, top + 1, z, x, top + 2, z, 'packed_ice')
    for x, z in ((1, 1), (1, 13), (13, 1), (13, 13)): t.fill(x, top + 1, z, x, top + 5, z, 'blue_ice'); t.set(x, top + 6, z, 'sea_lantern')
    t.chest(c, top + 1, c, 'tower_top')
    t.fill(6, 1, 1, 8, 3, 1, 'air')  # вход
    t.fill(6, 0, 0, 8, 0, 0, 'packed_ice'); t.fill(6, 1, 0, 8, 3, 0, 'air')
    t.save('ice_tower')

# ---------- подземный лабиринт ----------
def labyrinth():
    t = T(); n = 11; S = n * 4; depth = 30
    def wall(): return rnd.choices(['deepslate_bricks', 'cracked_deepslate_bricks', 'deepslate_tiles'], [70, 18, 12])[0]
    t.fill(0, 0, 0, S, 0, S, 'deepslate_tiles'); t.fill(0, 5, 0, S, 5, S, wall); t.fill(0, 1, 0, S, 4, S, wall)
    def room(i, j): t.fill(i * 4 + 1, 1, j * 4 + 1, i * 4 + 3, 4, j * 4 + 3, 'air')
    seen = {(0, 0)}; st = [(0, 0)]; links = {(0, 0): 0}
    while st:
        i, j = st[-1]
        nb = [(a, b) for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= a < n and 0 <= b < n and (a, b) not in seen]
        if not nb: st.pop(); continue
        a, b = rnd.choice(nb); seen.add((a, b)); st.append((a, b))
        links[(i, j)] += 1; links[(a, b)] = 1
        if a != i: x = max(i, a) * 4; t.fill(x, 1, j * 4 + 1, x, 4, j * 4 + 3, 'air')
        else: z = max(j, b) * 4; t.fill(i * 4 + 1, 1, z, i * 4 + 3, 4, z, 'air')
    for p in seen: room(*p)
    m = n // 2
    t.fill(m * 4 - 3, 1, m * 4 - 3, m * 4 + 7, 4, m * 4 + 7, 'air')
    for x in (m * 4 - 2, m * 4 + 6):
        for z in (m * 4 - 2, m * 4 + 6): t.fill(x, 1, z, x, 4, z, 'crying_obsidian'); t.set(x, 5, z, 'sea_lantern')
    t.chest(m * 4 + 2, 1, m * 4 + 2, 'labyrinth_center')
    t.spawner(m * 4, 1, m * 4, 'eternalsnow:quantum_skeleton'); t.spawner(m * 4 + 4, 1, m * 4 + 4, 'eternalsnow:quantum_zombie')
    ends = [p for p, k in links.items() if k == 1 and p != (0, 0) and abs(p[0] - m) + abs(p[1] - m) > 2]
    rnd.shuffle(ends)
    for k, (i, j) in enumerate(ends[:12]):
        if k % 3 == 2: t.spawner(i * 4 + 2, 1, j * 4 + 2, rnd.choice(['cave_spider', 'zombie', 'skeleton']))
        else: t.chest(i * 4 + 2, 1, j * 4 + 2, 'labyrinth')
    for i in range(0, n, 2):
        for j in range(0, n, 2): t.set(i * 4 + 2, 5, j * 4 + 2, 'shroomlight')
    # шахта с лестницей наверх и будка на поверхности
    t.walls(0, 5, 0, 4, depth + 4, 4, 'deepslate_bricks'); t.fill(1, 1, 1, 3, depth + 4, 3, 'air')
    t.fill(0, 1, 0, 0, 4, 4, 'deepslate_bricks')
    for y in range(1, depth + 1): t.set(1, y, 2, 'ladder[facing=east]')
    t.fill(1, depth, 1, 3, depth, 3, 'deepslate_tiles'); t.set(1, depth, 2, 'ladder[facing=east]')
    t.fill(4, depth + 1, 2, 4, depth + 2, 2, 'air')
    t.fill(0, depth + 5, 0, 4, depth + 5, 4, 'deepslate_tile_slab')
    t.set(3, depth + 3, 2, 'soul_lantern[hanging=true]'); t.set(3, depth + 4, 2, 'iron_chain' if False else 'chain')
    t.save('labyrinth')

# ---------- деревня снежных жителей ----------
def offer(a, ac, b, bc, uses=12):
    return {'buy': {'id': mc(a), 'count': ac}, 'sell': {'id': mc(b), 'count': bc}, 'maxUses': uses, 'xp': 5, 'rewardExp': True}

def village():
    t = T(); N = 40
    t.fill(0, 0, 0, N, 0, N, 'snow_block')
    t.fill(0, 1, 0, N, 9, N, 'air')
    t.fill(19, 0, 0, 21, 0, N, 'dirt_path'); t.fill(0, 0, 19, N, 0, 21, 'dirt_path')
    homes = [(5, 5), (27, 5), (5, 27), (27, 27), (5, 14), (27, 14)]
    for k, (x, z) in enumerate(homes[:4]):
        t.fill(x, 0, z, x + 8, 0, z + 8, 'spruce_planks')
        t.walls(x, 1, z, x + 8, 4, z + 8, 'snow_block')
        for cx in (x, x + 8):
            for cz in (z, z + 8): t.fill(cx, 1, cz, cx, 4, cz, 'stripped_spruce_log')
        for r in range(5):
            t.fill(x + r, 5 + r // 1, z + r, x + 8 - r, 5 + r, z + 8 - r, 'spruce_planks' if r % 2 == 0 else 'snow_block') if 5 + r <= 7 else None
        t.fill(x + 1, 5, z + 1, x + 7, 5, z + 7, 'air'); t.fill(x + 2, 6, z + 2, x + 6, 6, z + 6, 'air')
        front = z + 8 if z < 20 else z
        face = 'south' if z < 20 else 'north'
        for h, y in (('lower', 1), ('upper', 2)):
            t.set(x + 4, y, front, 'spruce_door[facing=%s,half=%s,hinge=left,open=false,powered=false]' % (face, h))
        for wx in (x + 2, x + 6): t.set(wx, 2, front, 'glass_pane[east=true,west=true,north=false,south=false,waterlogged=false]')
        bz = z + 2 if z < 20 else z + 6
        bf = 'north' if z < 20 else 'south'
        t.set(x + 2, 1, bz, 'white_bed[facing=%s,part=foot,occupied=false]' % bf)
        t.set(x + 2, 1, bz + (-1 if bf == 'north' else 1), 'white_bed[facing=%s,part=head,occupied=false]' % bf)
        t.chest(x + 6, 1, bz, 'village'); t.set(x + 4, 4, z + 4, 'lantern[hanging=true]')
        t.set(x + 4, 5, z + 4, 'chain')
    trades = [
        ('cleric', [offer('emerald', 24, 'eternalsnow:quantum_ingot', 1, 6), offer('emerald', 8, 'eternalsnow:teleport_scroll', 1),
                    offer('emerald', 6, 'ender_pearl', 1), offer('snowball', 16, 'emerald', 1, 32)]),
        ('farmer', [offer('emerald', 1, 'bread', 6), offer('emerald', 3, 'golden_carrot', 4), offer('emerald', 12, 'golden_apple', 1), offer('wheat', 20, 'emerald', 1)]),
        ('toolsmith', [offer('emerald', 16, 'diamond', 1), offer('iron_ingot', 4, 'emerald', 1), offer('emerald', 4, 'blue_ice', 4), offer('coal', 15, 'emerald', 1)]),
        ('librarian', [offer('emerald', 10, 'eternalsnow:quantum_atlas', 1, 3), offer('paper', 24, 'emerald', 1), offer('emerald', 20, 'crying_obsidian', 4), offer('emerald', 4, 'lantern', 4)])]
    spots = [(12, 18), (27, 18), (12, 23), (27, 23), (18, 12), (23, 28)]
    for k, (x, z) in enumerate(spots):
        prof, offers = trades[k % 4]
        t.entity(x, 1, z, {'id': 'minecraft:villager', 'PersistenceRequired': True, 'Xp': 250,
                           'VillagerData': {'type': 'minecraft:snow', 'profession': 'minecraft:' + prof, 'level': 5},
                           'Offers': {'Recipes': offers}})
    for x, z in ((16, 16), (24, 24)):
        t.entity(x, 1, z, {'id': 'minecraft:snow_golem', 'PersistenceRequired': True})
    # колодец с колоколом
    t.walls(17, 1, 17, 23, 1, 23, 'stone_bricks'); t.fill(18, 0, 18, 22, 0, 22, 'blue_ice')
    for x in (17, 23):
        for z in (17, 23): t.fill(x, 2, z, x, 3, z, 'spruce_fence'); t.set(x, 4, z, 'lantern[hanging=false]')
    t.set(20, 1, 20, 'packed_ice'); t.set(20, 2, 20, 'bell[attachment=floor,facing=north,powered=false]')
    for x, z in ((19, 6), (21, 12), (19, 30), (21, 36), (8, 19), (33, 21)):
        t.set(x, 1, z, 'spruce_fence'); t.set(x, 2, z, 'spruce_fence'); t.set(x, 3, z, 'lantern[hanging=false]')
    t.save('snow_village')

# ---------- затонувший храм ----------
def temple():
    t = T(); N = 24; water = 'water[level=0]'
    def pr(): return rnd.choices(['prismarine_bricks', 'prismarine', 'dark_prismarine'], [60, 25, 15])[0]
    t.fill(0, 0, 0, N, 0, N, pr)
    t.fill(3, 1, 3, N - 3, 9, N - 3, water)
    t.walls(3, 1, 3, N - 3, 8, N - 3, pr)
    for r in range(5): t.fill(3 + r * 2, 9 + r, 3 + r * 2, N - 3 - r * 2, 9 + r, N - 3 - r * 2, pr)
    for r in range(3): t.fill(6 + r * 2, 9 + r, 6 + r * 2, N - 6 - r * 2, 9 + r, N - 6 - r * 2, water)
    t.fill(10, 1, 3, 14, 5, 3, water)
    for i in range(1, N, 4):
        for x, z in ((i, 1), (i, N - 1), (1, i), (N - 1, i)):
            t.fill(x, 1, z, x, rnd.randint(2, 6), z, 'dark_prismarine')
    for x in (7, 17):
        for z in (7, 12, 17): t.fill(x, 1, z, x, 8, z, 'dark_prismarine'); t.set(x, 4, z, 'sea_lantern')
    t.fill(10, 1, 15, 14, 1, 19, 'dark_prismarine')
    for x in (10, 14):
        for z in (15, 19): t.fill(x, 2, z, x, 3, z, 'prismarine_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=true]'); t.set(x, 3, z, 'sea_lantern')
    t.set(12, 2, 17, 'gold_block')
    for x in (11, 12, 13): t.chest(x, 2, 19, 'temple', water=True)
    t.spawner(12, 1, 10, 'drowned'); t.spawner(6, 1, 18, 'drowned'); t.spawner(18, 1, 18, 'guardian')
    t.set(12, 13, 12, 'sea_lantern')
    t.save('sunken_temple')

fortress(); tower(); labyrinth(); village(); temple()
snowy = ['minecraft:snowy_plains', 'minecraft:snowy_taiga', 'minecraft:ice_spikes']
structure('abandoned_fortress', ['minecraft:plains', 'minecraft:forest', 'minecraft:taiga', 'minecraft:meadow', 'minecraft:birch_forest', 'minecraft:savanna'], 32, 12, 91201, adapt='beard_thin')
structure('ice_tower', snowy + ['minecraft:grove', 'minecraft:snowy_slopes', {'id': 'eternalsnow:eternal_winter', 'required': False}], 22, 8, 91202, adapt='beard_thin')
structure('labyrinth', ['#minecraft:is_forest', 'minecraft:plains', 'minecraft:snowy_plains', 'minecraft:desert', 'minecraft:savanna', '#minecraft:is_taiga'], 34, 12, 91203, height=-30)
structure('snow_village', snowy + [{'id': 'eternalsnow:eternal_winter', 'required': False}], 20, 8, 91204, adapt='beard_thin')
structure('sunken_temple', ['#minecraft:is_ocean'], 26, 10, 91205, heightmap='OCEAN_FLOOR_WG')
for n, ru, en in (('fortress', '', ''),): pass
print('ok')

# ---------- летающие острова ----------
def island(name, r, kind):
    t = T(); c = r + 1; base = r + 4
    for x in range(c - r, c + r + 1):
        for z in range(c - r, c + r + 1):
            d = ((x - c) ** 2 + (z - c) ** 2) ** .5 / r + rnd.uniform(-.07, .07)
            if d > 1: continue
            deep = max(1, int((1 - d) ** .8 * (r + 2)) + rnd.randint(0, 2))
            top = 'snow_block' if kind == 'snow' else 'grass_block[snowy=false]'
            t.set(x, base, z, top)
            for k in range(1, deep + 1):
                y = base - k
                if y < 0: break
                st = 'dirt' if k <= 2 else rnd.choices(['stone', 'andesite', 'eternalsnow:quantum_ore', 'iron_ore', 'gold_ore'], [70, 20, 2, 5, 3])[0]
                if kind == 'snow' and k > 2: st = rnd.choice(['packed_ice', 'stone', 'packed_ice'])
                t.set(x, y, z, st)
    log, leaf = ('spruce_log', 'spruce_leaves') if kind == 'snow' else ('oak_log', 'oak_leaves')
    tx, tz = c - r // 2, c - r // 3
    for dy, rr in ((3, 2), (4, 2), (5, 1), (6, 1)):
        for x in range(tx - rr, tx + rr + 1):
            for z in range(tz - rr, tz + rr + 1):
                if abs(x - tx) + abs(z - tz) <= rr + 1: t.set(x, base + dy, z, leaf + '[distance=1,persistent=true,waterlogged=false]')
    for y in range(1, 6): t.set(tx, base + y, tz, log + '[axis=y]')
    t.chest(c + 2, base + 1, c + 1, 'island')
    if kind == 'ruin':
        for x, z, h in ((c, c - 3, 4), (c + 4, c - 3, 2), (c + 4, c + 3, 3), (c, c + 3, 1)):
            t.fill(x, base + 1, z, x, base + h, z, 'mossy_stone_bricks')
        t.spawner(c + 2, base + 1, c - 1, 'phantom')
    if kind == 'grass':
        for _ in range(r * 3):
            x, z = c + rnd.randint(-r + 2, r - 2), c + rnd.randint(-r + 2, r - 2)
            if (x, base, z) in t.b and (x, base + 1, z) not in t.b: t.set(x, base + 1, z, rnd.choice(['poppy', 'dandelion', 'cornflower', 'azure_bluet']))
    t.save(name)

island('island_grass', 11, 'grass'); island('island_ruin', 9, 'ruin'); island('island_snow', 8, 'snow')
structure('sky_islands', ['#minecraft:is_forest', '#minecraft:is_taiga', '#minecraft:is_mountain', '#minecraft:is_ocean', 'minecraft:plains', 'minecraft:snowy_plains', 'minecraft:meadow'],
          24, 9, 91206, height=165, heightmap=None, step='surface_structures', variants=['island_grass', 'island_ruin', 'island_snow'])
for f in ('has_sky_islands',): pass
