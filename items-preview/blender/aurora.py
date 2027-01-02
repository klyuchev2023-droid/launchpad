"""Край сияния: 8 биомов, блоки, предметы, броня, постройки и рецепты — всё из одной таблицы."""
import json, os, random, gzip, io, struct
from PIL import Image, ImageChops
import numpy as np
import px as tx
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
A, D, MD = R + 'assets/eternalsnow/', R + 'data/eternalsnow/', R + 'data/minecraft/'
M = 'eternalsnow:'
exec(open('/home/claude/work/sc/structures.py').read().split('# ---------- заброшенная крепость')[0].split("M = 'eternalsnow:'")[0].replace("R = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/mod/eternalsnow/src/main/resources'", "R = R.rstrip('/')").replace("D = R + '/data/eternalsnow/'", ''))
src = open('/home/claude/work/sc/ores.py').read()
exec(src[src.index('def sprite('):src.index('# ---------- модели, добыча')].split('KINDS = ')[0])
TOOLDEF = src[src.index('gem = ['):src.index('for n, rows, pal in')]; exec(TOOLDEF)
IT = A + 'textures/item/'

# ключ, (прил. м, ж, ср, мн) ru, en, камень, земля, трава, кора, древесина, листва, кристалл, (самоцвет ru, en), (плод ru, en)
BIOMES = [
 ('rose',  ('Розовый','Розовая','Розовое','Розовые'), 'Rose',  '#9a7486', '#6e4652', '#e583b4', '#5a3446', '#e8b4c4', '#ee8fc6', '#ff5c9d', ('Розалит','Rosalite'), ('Сладкая ягода','Sweet Berry')),
 ('amber', ('Янтарный','Янтарная','Янтарное','Янтарные'), 'Amber', '#a4895f', '#7a5630', '#d6a93c', '#5e3d20', '#d99a48', '#e0a62c', '#ff9d14', ('Янтарит','Amberite'), ('Медовый плод','Honey Fruit')),
 ('azure', ('Лазурный','Лазурная','Лазурное','Лазурные'), 'Azure', '#7d97b0', '#4d6078', '#a8def0', '#31506e', '#9cc4dc', '#6ac0e8', '#35d4ff', ('Лазурит неба','Skylite'), ('Морозная слива','Frost Plum')),
 ('ash',   ('Пепельный','Пепельная','Пепельное','Пепельные'), 'Ashen', '#54505a', '#3a3036', '#7d6a6a', '#2a2024', '#8a5a50', '#b8432c', '#ff4a24', ('Угольный рубин','Cinder Ruby'), ('Печёный корень','Baked Root')),
 ('moss',  ('Моховой','Моховая','Моховое','Моховые'), 'Mossy', '#76806a', '#5a4830', '#6ea332', '#4a3a22', '#a8894e', '#4c8a26', '#5fe04a', ('Жизневик','Lifestone'), ('Лесной орех','Wild Nut')),
 ('lunar', ('Лунный','Лунная','Лунное','Лунные'), 'Lunar', '#b7b6c4', '#8b879c', '#d9d8ea', '#8c8a9e', '#e4e2ee', '#b6b2e0', '#b48cff', ('Лунный камень','Moonstone'), ('Лунный финик','Moon Date')),
 ('coral', ('Коралловый','Коралловая','Коралловое','Коралловые'), 'Coral', '#b07a6c', '#8a5848', '#ee8a64', '#7c3a40', '#f0a892', '#ef5a64', '#20d8b0', ('Лагунит','Lagoonite'), ('Солёный инжир','Salt Fig')),
 ('night', ('Звёздный','Звёздная','Звёздное','Звёздные'), 'Starry','#37395c', '#262545', '#4c58b8', '#1c1c36', '#55609c', '#35409a', '#ffe45c', ('Звездит','Starite'), ('Звёздный плод','Star Fruit')),
]
names = {}
def nm(key, ru, en): names[key] = (ru, en)
def cap(s): return s[0].upper() + s[1:]
blocks = []          # имя тип параметр
def reg(n, kind, arg='-'): blocks.append('%s %s %s' % (n, kind, arg))
def jw(p, o): w(p, o)

def model(n, parent, tex): jw(A + 'models/block/%s.json' % n, {'parent': 'minecraft:block/' + parent, 'textures': {k: M + 'block/' + v for k, v in tex.items()}})
def state(n, v): jw(A + 'blockstates/%s.json' % n, {'variants': v} if isinstance(v, dict) else {'multipart': v})
def item_of(n, parent=None, tex=None):
    o = {'parent': parent or M + 'block/' + n}
    if tex: o['textures'] = tex
    jw(A + 'models/item/%s.json' % n, o)
def drop(n, item=None, silk=False, count=None, extra=None, cond=True):
    e = {'type': 'minecraft:item', 'name': item or M + n}
    if count: e['functions'] = count
    pools = [{'rolls': 1, 'entries': [e]}]
    if silk:
        s = {'condition': 'minecraft:match_tool', 'predicate': {'predicates': {'minecraft:enchantments': [{'enchantments': 'minecraft:silk_touch', 'levels': {'min': 1}}]}}}
        pools = [{'rolls': 1, 'entries': [{'type': 'minecraft:alternatives', 'children': [{'type': 'minecraft:item', 'name': M + n, 'conditions': [s]}, e]}]}]
    if extra: pools.append(extra)
    jw(D + 'loot_table/blocks/%s.json' % n, {'type': 'minecraft:block', 'pools': pools})

def cube(n, img, top=None):
    tx.save(n, img); model(n, 'cube_all', {'all': n}); state(n, {'': {'model': M + 'block/' + n}}); item_of(n); drop(n)
def column(n, side, top, topname):
    tx.save(n, side); tx.save(topname, top); t = {'end': topname, 'side': n}
    model(n, 'cube_column', t); model(n + '_horizontal', 'cube_column_horizontal', t)
    state(n, {'axis=y': {'model': M+'block/'+n}, 'axis=x': {'model': M+'block/'+n+'_horizontal', 'x': 90, 'y': 90}, 'axis=z': {'model': M+'block/'+n+'_horizontal', 'x': 90}})
    item_of(n); drop(n)
def stairs(n, tex):
    t = {'bottom': tex, 'top': tex, 'side': tex}
    for suf, par in (('', 'stairs'), ('_inner', 'inner_stairs'), ('_outer', 'outer_stairs')): model(n + suf, par, t)
    v = {}
    base = {'east': 0, 'south': 90, 'west': 180, 'north': 270}
    for f, y0 in base.items():
        for half in ('bottom', 'top'):
            for shape in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
                suf = '' if shape == 'straight' else '_' + shape.split('_')[0]
                y = y0
                if shape.endswith('left') and half == 'bottom': y += 270
                if shape.endswith('right') and half == 'top': y += 90
                o = {'model': M + 'block/' + n + suf}
                if half == 'top': o['x'] = 180
                if y % 360: o['y'] = y % 360
                if len(o) > 1: o['uvlock'] = True
                v['facing=%s,half=%s,shape=%s' % (f, half, shape)] = o
    state(n, v); item_of(n); drop(n)
def slab(n, tex, full):
    t = {'bottom': tex, 'top': tex, 'side': tex}
    model(n, 'slab', t); model(n + '_top', 'slab_top', t)
    state(n, {'type=bottom': {'model': M+'block/'+n}, 'type=top': {'model': M+'block/'+n+'_top'}, 'type=double': {'model': M+'block/'+full}})
    item_of(n)
    drop(n, count=[{'function': 'minecraft:set_count', 'count': 2, 'conditions': [{'condition': 'minecraft:block_state_property', 'block': M + n, 'properties': {'type': 'double'}}]}])
def wall(n, tex):
    model(n + '_post', 'template_wall_post', {'wall': tex}); model(n + '_side', 'template_wall_side', {'wall': tex})
    model(n + '_side_tall', 'template_wall_side_tall', {'wall': tex}); model(n + '_inventory', 'wall_inventory', {'wall': tex})
    parts = [{'when': {'up': 'true'}, 'apply': {'model': M+'block/'+n+'_post'}}]
    for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
        for h, suf in (('low', '_side'), ('tall', '_side_tall')):
            ap = {'model': M + 'block/' + n + suf, 'uvlock': True}
            if y: ap['y'] = y
            parts.append({'when': {f: h}, 'apply': ap})
    state(n, parts); item_of(n, M + 'block/' + n + '_inventory'); drop(n)
def cross(n, img):
    tx.save(n, img); model(n, 'cross', {'cross': n}); state(n, {'': {'model': M+'block/'+n}})
    item_of(n, 'minecraft:item/generated', {'layer0': M + 'block/' + n}); drop(n)

tags = {}
def tg(kind, name, *v, ns='minecraft'): tags.setdefault((ns, kind, name), []).extend(v)
recipes = {}
def shaped(rid, out, count, pattern, key):
    jw(D + 'recipe/%s.json' % rid, {'type': 'minecraft:crafting_shaped', 'pattern': pattern, 'key': {k: {'item': v} for k, v in key.items()}, 'result': {'id': out, 'count': count}})
def cut(shape, n, src):
    p, c = {'stairs': (['X  ', 'XX ', 'XXX'], 4), 'slab': (['XXX'], 6), 'wall': (['XXX', 'XXX'], 6)}[shape]
    shaped(n, M + n, c, p, {'X': M + src})

def armor_layer(key, color):
    c = tx.ramp(color, 1.2)
    def rect(im, x0, y0, wd, ht, trim=True):
        for y in range(y0, y0 + ht):
            for x in range(x0, x0 + wd):
                col = c[3] if y == y0 else c[0] if y == y0 + ht - 1 else c[1] if x in (x0, x0 + wd - 1) else c[2]
                im.putpixel((x, y), col + (255,))
    one = Image.new('RGBA', (64, 32)); two = Image.new('RGBA', (64, 32))
    rect(one, 8, 0, 8, 8)
    for x0 in (0, 8, 16, 24): rect(one, x0, 8, 8, 8)
    for y in range(12, 16):          # лицо открыто
        for x in range(9, 15): one.putpixel((x, y), (0, 0, 0, 0))
    one.putpixel((11, 12), c[2] + (255,)); one.putpixel((12, 12), c[2] + (255,))
    for x0, wd in ((16, 4), (20, 8), (28, 4), (32, 8)): rect(one, x0, 20, wd, 12)
    rect(one, 20, 16, 8, 4)
    rect(one, 44, 16, 4, 4)
    for x0 in (40, 44, 48, 52): rect(one, x0, 20, 4, 6)
    for x0 in (0, 4, 8, 12): rect(one, x0, 26, 4, 6)
    for x in (23, 24):
        for y in (23, 24): one.putpixel((x, y), c[4] + (255,))
    for x0, wd in ((16, 4), (20, 8), (28, 4), (32, 8)): rect(two, x0, 27, wd, 5)
    rect(two, 4, 16, 4, 4)
    for x0 in (0, 4, 8, 12): rect(two, x0, 20, 4, 9)
    os.makedirs(A + 'textures/models/armor', exist_ok=True)
    one.save(A + 'textures/models/armor/%s_layer_1.png' % key); two.save(A + 'textures/models/armor/%s_layer_2.png' % key)

ICONS = {
 'helmet': ['', '', '', '....hhllll......', '...hlllllmm.....', '..hllmmmmmmd....', '..hlmmmmmmmd....', '..lmmd...mmd....', '..lmd.....md....', '..ddd.....dd....'],
 'chestplate': ['', '..hh......mm....', '.hllh....mllm...', '.hllllhhlllmm...', '.hlmllllllmmd...', '.dd.lmmmmmm.dd..', '....lmmmmmd.....', '....lmmmmmd.....', '....lmmmmdd.....', '....lmmmmdd.....', '....ddddddd.....'],
 'leggings': ['', '...hhhlllll.....', '...llmmmmmd.....', '...lmmmmmmd.....', '...lmmd.mmd.....', '...lmd...md.....', '...lmd...md.....', '...lmd...md.....', '...lmd...md.....', '...ddd...dd.....'],
 'boots': ['', '', '', '', '', '..hll....hll....', '..lmm....lmm....', '..lmm....lmm....', '.hlmm...hlmm....', 'hllmmd.hllmmd...', 'dddddd.dddddd...'],
}
def icon(name, rows, pal):
    rows = [(r + '.' * 16)[:16] for r in rows] + ['.' * 16] * (16 - len(rows))
    sprite(name, rows, pal)

def fruit(name, color, variant):
    shapes = [['......s.....', '.....s.gg...', '..hll.smm...', '.hlllmhllm..', '.llmmmllmmd.', '.lmmmdlmmdd.', '..mmd..mdd..'],
              ['......s.....', '.....sgg....', '...hhlsll...', '..hllllllm..', '.hlllmmmmmd.', '.llmmmmmmdd.', '..lmmmmmdd..', '...mmmmdd...', '....dddd....'],
              ['.....s......', '....sg......', '...hll......', '...llm......', '..hllmm.....', '.hllmmmmm...', '.llmmmmmmd..', '.lmmmmmmdd..', '..mmmmddd...', '...dddd.....']]
    rows = ['', '', ''] + ['..' + r for r in shapes[variant % 3]]
    r = tx.ramp(color, 1.2)
    hexs = lambda t: '#%02x%02x%02x' % t
    icon(name, rows, {'h': hexs(r[4]), 'l': hexs(r[3]), 'm': hexs(r[2]), 'd': hexs(r[0]), 's': '#5a3a20', 'g': '#4fae3a'})

def hexs(t): return '#%02x%02x%02x' % t
def roll(img, i): return ImageChops.offset(img, (i * 5) % 16, (i * 3) % 16)

def make(i, b):
    k, adj, en, st, soilc, grassc, bark, wood, leaf, gemc, gem_n, fruit_n = b
    m, f, n_, pl = adj
    def B(s): return M + k + '_' + s
    def name(s, ru, e): nm('block.eternalsnow.%s_%s' % (k, s), ru, en + ' ' + e)
    def iname(s, ru, e): nm('item.eternalsnow.%s_%s' % (k, s), ru, e)
    # камень
    for s, img, ru, e in (('stone', roll(tx.stone(st), i), m + ' камень', 'Stone'), ('cobble', tx.cobble(st, 3 + i), m + ' булыжник', 'Cobblestone'),
                          ('bricks', tx.bricks(st), pl + ' кирпичи', 'Bricks'), ('cracked_bricks', tx.bricks(st, True), pl + ' треснутые кирпичи', 'Cracked Bricks'),
                          ('tiles', tx.tiles(st), f + ' плитка', 'Tiles'), ('chiseled', tx.chiseled(st, gemc), m + ' резной камень', 'Chiseled Stone'),
                          ('polished', tx.polished(st), m + ' гладкий камень', 'Polished Stone')):
        cube(k + '_' + s, img); reg(k + '_' + s, 'stone'); name(s, ru, e); tg('block', 'mineable/pickaxe', B(s))
    drop(k + '_stone', B('cobble'), silk=True)
    column(k + '_pillar', tx.pillar_side(st), tx.chiseled(st, gemc), k + '_pillar_top'); reg(k + '_pillar', 'pillar'); name('pillar', f + ' колонна', 'Pillar'); tg('block', 'mineable/pickaxe', B('pillar'))
    for src_, base, ru in (('cobble', 'cobble', 'булыжника'), ('bricks', 'brick', 'кирпича'), ('tiles', 'tile', 'плитки'), ('polished', 'polished', 'гладкого камня')):
        a = {'cobble': ('ого', 'булыжника'), 'brick': ('ого', 'кирпича'), 'tile': ('ой', 'плитки'), 'polished': ('ого', 'гладкого камня')}[base]
        of = (m[:-2] + a[0]).lower() + ' ' + a[1]
        tex = k + '_' + src_
        for shape, fn, ru_s, e_s in (('stairs', stairs, 'Ступени из ', 'Stairs'), ('slab', None, 'Плита из ', 'Slab'), ('wall', wall, 'Ограда из ', 'Wall')):
            bn = k + '_' + base + '_' + shape
            if shape == 'slab': slab(bn, tex, tex)
            else: fn(bn, tex)
            reg(bn, shape, k + '_' + src_); name(base + '_' + shape, ru_s + of, base.title() + ' ' + e_s); cut(shape, bn, k + '_' + src_)
            tg('block', 'mineable/pickaxe', M + bn)
            tg('block', {'stairs': 'stairs', 'slab': 'slabs', 'wall': 'walls'}[shape], M + bn)
    shaped(k + '_bricks', B('bricks'), 4, ['XX', 'XX'], {'X': B('stone')}); shaped(k + '_polished', B('polished'), 4, ['XX', 'XX'], {'X': B('cobble')})
    shaped(k + '_tiles', B('tiles'), 4, ['XX', 'XX'], {'X': B('bricks')}); shaped(k + '_pillar', B('pillar'), 2, ['X', 'X'], {'X': B('polished')})
    shaped(k + '_chiseled', B('chiseled'), 1, ['X', 'X'], {'X': M + k + '_brick_slab'})
    jw(D + 'recipe/%s_stone.json' % k, {'type': 'minecraft:smelting', 'ingredient': {'item': B('cobble')}, 'result': {'id': B('stone')}, 'experience': 0.1, 'cookingtime': 200})
    # земля и трава
    cube(k + '_soil', roll(tx.soil(soilc), i)); reg(k + '_soil', 'soil'); name('soil', f + ' земля', 'Soil')
    gn = k + '_grass'
    tx.save(gn + '_top', roll(tx.grass_top(grassc), i)); tx.save(gn + '_side', tx.grass_side(grassc, soilc))
    model(gn, 'cube_bottom_top', {'top': gn + '_top', 'side': gn + '_side', 'bottom': k + '_soil'})
    state(gn, {'': [{'model': M+'block/'+gn}, {'model': M+'block/'+gn, 'y': 90}, {'model': M+'block/'+gn, 'y': 180}, {'model': M+'block/'+gn, 'y': 270}]})
    item_of(gn); drop(gn, B('soil'), silk=True); reg(gn, 'grass'); name('grass', f + ' трава', 'Grass Block')
    tg('block', 'mineable/shovel', B('soil'), M + gn); tg('block', 'dirt', B('soil'), M + gn)
    # дерево
    column(k + '_log', tx.log(bark), tx.rings(wood, bark), k + '_log_top'); reg(k + '_log', 'log'); name('log', m + ' ствол', 'Log')
    cube(k + '_planks', roll(tx.planks(wood), i * 0)); reg(k + '_planks', 'wood'); name('planks', pl + ' доски', 'Planks')
    stairs(k + '_plank_stairs', k + '_planks'); reg(k + '_plank_stairs', 'stairs', k + '_planks'); name('plank_stairs', pl + ' деревянные ступени', 'Wooden Stairs'); cut('stairs', k + '_plank_stairs', k + '_planks')
    slab(k + '_plank_slab', k + '_planks', k + '_planks'); reg(k + '_plank_slab', 'slab', k + '_planks'); name('plank_slab', f + ' деревянная плита', 'Wooden Slab'); cut('slab', k + '_plank_slab', k + '_planks')
    jw(D + 'recipe/%s_planks.json' % k, {'type': 'minecraft:crafting_shapeless', 'ingredients': [{'item': B('log')}], 'result': {'id': B('planks'), 'count': 4}})
    for kind in ('block', 'item'):
        tg(kind, 'logs', B('log')); tg(kind, 'logs_that_burn', B('log')); tg(kind, 'planks', B('planks')); tg(kind, 'leaves', B('leaves'))
        tg(kind, 'wooden_stairs', M + k + '_plank_stairs'); tg(kind, 'wooden_slabs', M + k + '_plank_slab')
    tg('block', 'mineable/axe', B('log'), B('planks'), M + k + '_plank_stairs', M + k + '_plank_slab'); tg('block', 'mineable/hoe', B('leaves'))
    cube(k + '_leaves', roll(tx.leaves(leaf, gemc if i % 2 == 0 else None), i)); reg(k + '_leaves', 'leaves'); name('leaves', pl + ' листья', 'Leaves')
    drop(k + '_leaves', None, silk=False, extra=None)
    jw(D + 'loot_table/blocks/%s_leaves.json' % k, {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.06}], 'entries': [{'type': 'minecraft:item', 'name': B('fruit')}]}]})
    cube(k + '_lamp', tx.lamp(gemc, st)); reg(k + '_lamp', 'lamp'); name('lamp', m + ' фонарь', 'Lamp'); tg('block', 'mineable/pickaxe', B('lamp'))
    shaped(k + '_lamp', B('lamp'), 4, [' S ', 'SGS', ' S '], {'S': B('stone'), 'G': B('gem')})
    cross(k + '_flower', tx.flower(leaf if i != 4 else gemc, '#4f9a44')); reg(k + '_flower', 'plant'); name('flower', m + ' цветок', 'Flower'); tg('block', 'small_flowers', B('flower'))
    cross(k + '_tuft', tx.tuft(grassc)); reg(k + '_tuft', 'plant'); name('tuft', f + ' травка', 'Tuft')
    cross(k + '_shard', roll_none(px_cluster(gemc))); reg(k + '_shard', 'crystal'); name('shard', m + ' кристалл', 'Crystal')
    # руда и самоцвет
    cube(k + '_ore', roll_ore(tx.ore(st, gemc), i)); reg(k + '_ore', 'ore'); name('ore', f + ' руда', 'Ore'); tg('block', 'mineable/pickaxe', B('ore'), B('gem_block'))
    tg('block', 'needs_iron_tool', B('ore'), B('gem_block'))
    drop(k + '_ore', B('gem'), silk=True, count=[{'function': 'minecraft:apply_bonus', 'enchantment': 'minecraft:fortune', 'formula': 'minecraft:ore_drops'}])
    cube(k + '_gem_block', tx.metal_block(gemc)); reg(k + '_gem_block', 'gemblock'); name('gem_block', m + ' самоцветный блок', 'Gem Block')
    shaped(k + '_gem_block', B('gem_block'), 1, ['XXX', 'XXX', 'XXX'], {'X': B('gem')})
    jw(D + 'recipe/%s_gem_from_block.json' % k, {'type': 'minecraft:crafting_shapeless', 'ingredients': [{'item': B('gem_block')}], 'result': {'id': B('gem'), 'count': 9}})
    # предметы
    r = tx.ramp(gemc, 1.5); pal = {'d': hexs(r[0]), 'm': hexs(r[2]), 'l': hexs(r[3]), 'h': hexs(tuple(min(255, c + 50) for c in r[4]))}
    shape = [gem, raw, ingot][i % 3]
    sprite(k + '_gem', shape, pal); iname('gem', gem_n[0], gem_n[1]); item_of(k + '_gem', 'minecraft:item/generated', {'layer0': B('gem').replace(M, M + 'item/')})
    fruit(k + '_fruit', gemc if i != 5 else leaf, i); iname('fruit', fruit_n[0], fruit_n[1]); item_of(k + '_fruit', 'minecraft:item/generated', {'layer0': M + 'item/%s_fruit' % k})
    genitive = gem_n[0]
    PAT = {'sword': ['X', 'X', 'S'], 'pickaxe': ['XXX', ' S ', ' S '], 'axe': ['XX', 'XS', ' S'], 'shovel': ['X', 'S', 'S'], 'hoe': ['XX', ' S', ' S']}
    for kind, ru in (('sword', 'меч'), ('pickaxe', 'кирка'), ('axe', 'топор'), ('shovel', 'лопата'), ('hoe', 'мотыга')):
        tn = k + '_' + kind
        sprite(tn, tool(kind), dict(pal, s='#6a4a2c', t='#3f2a1a'))
        item_of(tn, 'minecraft:item/handheld', {'layer0': M + 'item/' + tn}); iname(kind, '%s %s' % (f if kind in ('pickaxe', 'shovel', 'hoe') else m, ru), en + ' ' + kind.title())
        shaped(tn, M + tn, 1, PAT[kind], {'X': B('gem'), 'S': 'minecraft:stick'}); tg('item', kind + 's', M + tn)
    APAT = {'helmet': ['XXX', 'X X'], 'chestplate': ['X X', 'XXX', 'XXX'], 'leggings': ['XXX', 'X X', 'X X'], 'boots': ['X X', 'X X']}
    for piece, ru, a in (('helmet', 'шлем', m), ('chestplate', 'нагрудник', m), ('leggings', 'поножи', pl), ('boots', 'ботинки', pl)):
        an = k + '_' + piece
        icon(an, ICONS[piece], pal); item_of(an, 'minecraft:item/generated', {'layer0': M + 'item/' + an}); iname(piece, a + ' ' + ru, en + ' ' + piece.title())
        shaped(an, M + an, 1, APAT[piece], {'X': B('gem')})
        tg('item', {'helmet': 'head_armor', 'chestplate': 'chest_armor', 'leggings': 'leg_armor', 'boots': 'foot_armor'}[piece], M + an)
    armor_layer(k, gemc)
    world(i, k, st, soilc, grassc, gemc, leaf)
    places(i, k, adj, en)

def roll_none(x): return x
def roll_ore(x, i): return x if i % 2 == 0 else x.transpose(Image.FLIP_LEFT_RIGHT)
CL = """................
................
.......4........
......432.......
......432.......
......432...4...
..4...432..432..
.432..432..432..
.432..432..421..
.432.44321.421..
..432432214321..
..432432214321..
...4324321321...
...4324321321...
....32432121....
....11111111....""".split()
def px_cluster(c): 
    r = tx.ramp(c, 1.4); return tx.paint(CL, r)

# ---------- мир ----------
def ssp(n, props=None):
    s = {'Name': n}
    if props: s['Properties'] = props
    return {'type': 'minecraft:simple_state_provider', 'state': s}
def plus(dy): return {'type': 'minecraft:matching_blocks', 'offset': [0, dy, 0], 'blocks': None}
def patch(n, k, tries, rare):
    jw(D + 'worldgen/configured_feature/%s.json' % n, {'type': 'minecraft:random_patch', 'config': {'tries': tries, 'xz_spread': 6, 'y_spread': 3, 'feature': {
        'feature': {'type': 'minecraft:simple_block', 'config': {'to_place': ssp(M + n)}},
        'placement': [{'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:all_of', 'predicates': [
            {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}, {'type': 'minecraft:matching_blocks', 'offset': [0, -1, 0], 'blocks': M + k + '_grass'}]}}]}}})
    jw(D + 'worldgen/placed_feature/%s.json' % n, {'feature': M + n, 'placement': rare + [{'type': 'minecraft:in_square'}, {'type': 'minecraft:heightmap', 'heightmap': 'WORLD_SURFACE_WG'}, {'type': 'minecraft:biome'}]})

TREES = [('straight', 5, 2, 'blob', 2, 3), ('fancy', 4, 4, 'fancy', 2, 4), ('straight', 7, 3, 'spruce', 2, 3), ('forking', 4, 2, 'acacia', 2, 0),
         ('dark_oak', 6, 2, 'dark_oak', 0, 0), ('straight', 8, 3, 'pine', 2, 3), ('forking', 5, 2, 'blob', 3, 2), ('fancy', 6, 5, 'blob', 2, 4)]
def world(i, k, st, soilc, grassc, gemc, leaf):
    tp, h, ha, fp, rad, fh = TREES[i]
    trunk = {'type': 'minecraft:%s_trunk_placer' % tp, 'base_height': h, 'height_rand_a': ha, 'height_rand_b': 1}
    fol = {'type': 'minecraft:%s_foliage_placer' % fp, 'radius': rad, 'offset': 0}
    if fp in ('blob', 'fancy'): fol['height'] = fh
    if fp == 'spruce': fol.update(radius=2, offset=1, trunk_height=2)
    if fp == 'pine': fol.update(radius=1, offset=1, height=4)
    size = {'type': 'minecraft:two_layers_feature_size', 'limit': 1, 'lower_size': 0, 'upper_size': 1}
    if tp == 'dark_oak': size = {'type': 'minecraft:three_layers_feature_size', 'limit': 1, 'upper_limit': 1, 'lower_size': 0, 'middle_size': 1, 'upper_size': 2}
    jw(D + 'worldgen/configured_feature/%s_tree.json' % k, {'type': 'minecraft:tree', 'config': {'trunk_provider': ssp(M + k + '_log', {'axis': 'y'}),
        'dirt_provider': ssp(M + k + '_soil'), 'force_dirt': False, 'ignore_vines': True, 'foliage_provider': ssp(M + k + '_leaves'),
        'trunk_placer': trunk, 'foliage_placer': fol, 'minimum_size': size, 'decorators': []}})
    jw(D + 'worldgen/placed_feature/%s_tree.json' % k, {'feature': M + k + '_tree', 'placement': [
        {'type': 'minecraft:count', 'count': [4, 2, 3, 1, 5, 1, 2, 2][i]}, {'type': 'minecraft:in_square'}, {'type': 'minecraft:heightmap', 'heightmap': 'OCEAN_FLOOR_WG'},
        {'type': 'minecraft:block_predicate_filter', 'predicate': {'type': 'minecraft:all_of', 'predicates': [
            {'type': 'minecraft:matching_blocks', 'offset': [0, -1, 0], 'blocks': M + k + '_grass'}, {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:air'}]}}, {'type': 'minecraft:biome'}]})
    patch(k + '_flower', k, 40, [{'type': 'minecraft:count', 'count': 2}])
    patch(k + '_tuft', k, 64, [{'type': 'minecraft:count', 'count': 5}])
    patch(k + '_shard', k, 12, [{'type': 'minecraft:rarity_filter', 'chance': 6}])
    jw(D + 'worldgen/configured_feature/%s_ore.json' % k, {'type': 'minecraft:ore', 'config': {'size': 7, 'discard_chance_on_air_exposure': 0.0,
        'targets': [{'state': {'Name': M + k + '_ore'}, 'target': {'predicate_type': 'minecraft:block_match', 'block': M + k + '_stone'}}]}})
    jw(D + 'worldgen/placed_feature/%s_ore.json' % k, {'feature': M + k + '_ore', 'placement': [{'type': 'minecraft:count', 'count': 14}, {'type': 'minecraft:in_square'},
        {'type': 'minecraft:height_range', 'height': {'type': 'minecraft:uniform', 'min_inclusive': {'absolute': 2}, 'max_inclusive': {'absolute': 100}}}, {'type': 'minecraft:biome'}]})
    base = json.load(open(D + 'worldgen/biome/abyss.json'))
    sp = base['spawners']
    sp['creature'] = [c for j, c in enumerate(sp['creature']) if (j + i) % 3 != 0]
    sp['monster'] = [{'type': t, 'weight': wt, 'minCount': 1, 'maxCount': 2} for t, wt in (('minecraft:zombie', 40), ('minecraft:skeleton', 30), ('minecraft:spider', 30), ('minecraft:enderman', 5), ('eternalsnow:abyss_hound', 6))]
    jw(D + 'worldgen/biome/aurora_%s.json' % k, {'has_precipitation': False, 'temperature': 0.7, 'downfall': 0.4, 'carvers': {},
        'features': [[], [], [], [], [], [], [M + k + '_ore'], [], [], [M + k + '_' + s for s in ('tree', 'flower', 'tuft', 'shard')], []],
        'spawners': sp, 'spawn_costs': {}, 'creature_spawn_probability': 0.15,
        # маленькие числа в sky_color и fog_color — метка: клиент подставляет переливающийся цвет
        'effects': {'sky_color': 1 + i, 'fog_color': 17 + i, 'water_color': [0x5a9ee0, 0x4fa8b0, 0x3f86e8, 0x556078, 0x3f9a8a, 0x8a90e0, 0x30b8c0, 0x3a4aa8][i], 'water_fog_color': 0x101830,
                    'grass_color': int(grassc[1:], 16), 'foliage_color': int(leaf[1:], 16),
                    'particle': {'options': {'type': ['minecraft:cherry_leaves', 'minecraft:wax_on', 'minecraft:snowflake', 'minecraft:white_ash', 'minecraft:happy_villager', 'minecraft:end_rod', 'minecraft:glow', 'minecraft:end_rod'][i]}, 'probability': 0.002 if i not in (5, 7) else 0.0006}}})

def dimension():
    pts = [(-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5), (0, -.75), (0, .75), (-.8, 0), (.8, 0)]
    jw(D + 'dimension/aurora.json', {'type': M + 'aurora', 'generator': {'type': 'minecraft:noise', 'settings': M + 'aurora', 'biome_source': {'type': 'minecraft:multi_noise', 'biomes': [
        {'biome': M + 'aurora_' + b[0], 'parameters': {'temperature': t, 'humidity': h, 'continentalness': 0, 'erosion': 0, 'weirdness': 0, 'depth': 0, 'offset': 0}} for b, (t, h) in zip(BIOMES, pts)]}}})
    t = json.load(open(D + 'dimension_type/abyss.json')); t.update(ambient_light=0.05, natural=True, bed_works=True)
    jw(D + 'dimension_type/aurora.json', t)
    jw(D + 'worldgen/noise/aurora_hills.json', {'firstOctave': -7, 'amplitudes': [1, 1, 0.5, 0.25]})
    jw(D + 'worldgen/noise/aurora_rough.json', {'firstOctave': -5, 'amplitudes': [1, 0.5]})
    ns = json.load(open(D + 'worldgen/noise_settings/abyss.json'))
    def noise(n, xz, y): return {'type': 'minecraft:noise', 'noise': n, 'xz_scale': xz, 'y_scale': y}
    def mul(a, b): return {'type': 'minecraft:mul', 'argument1': a, 'argument2': b}
    def add(a, b): return {'type': 'minecraft:add', 'argument1': a, 'argument2': b}
    ns['default_block'] = {'Name': M + 'rose_stone'}; ns['default_fluid'] = {'Name': 'minecraft:water', 'Properties': {'level': '0'}}; ns['sea_level'] = 63
    ns['noise_router']['final_density'] = {'type': 'minecraft:interpolated', 'argument': add(
        {'type': 'minecraft:y_clamped_gradient', 'from_y': 24, 'to_y': 120, 'from_value': 1.0, 'to_value': -1.0},
        add(mul(0.55, noise(M + 'aurora_hills', 1.0, 0.0)), mul(0.12, noise(M + 'aurora_rough', 1.0, 1.0))))}
    for key, nz in (('temperature', 'minecraft:temperature'), ('vegetation', 'minecraft:vegetation')):
        ns['noise_router'][key] = {'type': 'minecraft:shifted_noise', 'noise': nz, 'shift_x': 'minecraft:shift_x', 'shift_y': 0.0, 'shift_z': 'minecraft:shift_z', 'xz_scale': 0.6, 'y_scale': 0.0}
    def block(n): return {'type': 'minecraft:block', 'result_state': {'Name': n}}
    def floor(depth): return {'type': 'minecraft:stone_depth', 'offset': 0, 'add_surface_depth': depth, 'secondary_depth_range': 0, 'surface_type': 'floor'}
    def cond(c, r): return {'type': 'minecraft:condition', 'if_true': c, 'then_run': r}
    def seq(*r): return {'type': 'minecraft:sequence', 'sequence': list(r)}
    ns['surface_rule'] = seq(*[cond({'type': 'minecraft:biome', 'biome_is': [M + 'aurora_' + b[0]]}, seq(
        cond(floor(False), block(M + b[0] + '_grass')), cond(floor(True), block(M + b[0] + '_soil')), block(M + b[0] + '_stone'))) for b in BIOMES])
    jw(D + 'worldgen/noise_settings/aurora.json', ns)

# ---------- постройки ----------
def places(i, k, adj, en):
    rnd = random.Random(100 + i)
    B = lambda s: M + k + '_' + s
    br = lambda: rnd.choices([B('bricks'), B('cracked_bricks'), B('cobble')], [70, 18, 12])[0]
    biome = [M + 'aurora_' + k]
    loot('aurora_' + k, (4, 7), [(B('gem'), 12, 1, 3), (B('fruit'), 15, 2, 5), ('glowstone', 8, 2, 8), ('bread', 10, 1, 4), ('iron_ingot', 10, 1, 5),
        (B('lamp'), 6, 1, 3), (M + 'quantum_ingot', 3, 1, 2), ('diamond', 4, 1, 2), (B('flower'), 6, 1, 4)])
    L = 'aurora_' + k
    # руины
    t = T(); t.fill(0, 1, 0, 12, 6, 12, 'air'); t.fill(0, 0, 0, 12, 0, 12, lambda: rnd.choice([B('cobble'), B('tiles'), B('polished')]))
    for x, z in ((1, 1), (1, 11), (11, 1), (11, 11), (6, 1), (6, 11), (1, 6), (11, 6)):
        hh = rnd.randint(2, 5); t.fill(x, 1, z, x, hh, z, B('pillar') + '[axis=y]'); t.set(x, hh + 1, z, B('chiseled') if hh > 3 else B('brick_slab') + '[type=bottom]')
    for x in range(2, 11):
        if rnd.random() < .6: t.set(x, 1, 1, br())
        if rnd.random() < .6: t.set(x, 1, 11, B('brick_wall'))
    t.fill(5, 1, 5, 7, 1, 7, B('polished')); t.chest(6, 2, 6, L); t.save('aurora_%s_ruins' % k)
    # башня
    t = T(); H = 14
    t.fill(0, 0, 0, 8, 0, 8, B('cobble')); t.fill(1, 1, 1, 7, H + 3, 7, 'air')
    t.walls(1, 1, 1, 7, H, 7, br)
    for x, z in ((1, 1), (1, 7), (7, 1), (7, 7)): t.fill(x, 1, z, x, H + 1, z, B('pillar') + '[axis=y]'); t.set(x, H + 2, z, B('lamp'))
    for y in (7, H): t.fill(2, y, 2, 6, y, 6, B('planks'))
    for y in range(1, H + 1): t.set(2, y, 4, 'ladder[facing=east]')
    for y in (4, 11):
        for x, z in ((4, 1), (4, 7), (7, 4)): t.fill(x, y, z, x, y + 1, z, 'glass')
    for j in range(2, 7, 2):
        for x, z in ((j, 1), (j, 7), (1, j), (7, j)): t.set(x, H + 1, z, br())
    t.fill(4, 1, 1, 4, 2, 1, 'air'); t.spawner(4, 8, 4, rnd.choice(['zombie', 'skeleton', 'spider'])); t.chest(5, 8, 5, L); t.chest(4, H + 1, 4, L)
    t.save('aurora_%s_tower' % k)
    # домик
    t = T(); t.fill(0, 1, 0, 10, 8, 8, 'air'); t.fill(1, 0, 1, 9, 0, 7, B('cobble'))
    t.walls(1, 1, 1, 9, 4, 7, B('planks'))
    for x, z in ((1, 1), (1, 7), (9, 1), (9, 7)): t.fill(x, 1, z, x, 4, z, B('log') + '[axis=y]')
    for s in range(5):
        y = 5 + s
        if s < 4:
            t.fill(0, y, s, 10, y, s, B('plank_stairs') + '[facing=south,half=bottom,shape=straight]')
            t.fill(0, y, 8 - s, 10, y, 8 - s, B('plank_stairs') + '[facing=north,half=bottom,shape=straight]')
            for x in (1, 9): t.fill(x, y, s + 1, x, y, 7 - s, B('planks'))
        else: t.fill(0, y - 1, 4, 10, y - 1, 4, B('planks'))
    t.fill(5, 1, 1, 5, 2, 1, 'air')
    for x, z in ((3, 1), (7, 1), (3, 7), (7, 7), (1, 4), (9, 4)): t.set(x, 2, z, 'glass')
    t.set(2, 1, 6, 'crafting_table'); t.set(3, 1, 6, 'furnace[facing=north]'); t.chest(8, 1, 6, L); t.set(5, 3, 6, 'lantern')
    t.fill(4, 1, 3, 6, 1, 5, 'air'); t.save('aurora_%s_house' % k)
    # святилище
    t = T(); t.fill(0, 1, 0, 14, 10, 14, 'air')
    t.fill(0, 0, 0, 14, 0, 14, B('tiles')); t.fill(2, 1, 2, 12, 1, 12, B('bricks')); t.fill(4, 2, 4, 10, 2, 10, B('polished'))
    for x, z in ((3, 3), (3, 11), (11, 3), (11, 11)): t.fill(x, 2, z, x, 7, z, B('pillar') + '[axis=y]'); t.set(x, 8, z, B('lamp'))
    for j in range(4, 11): 
        for x, z in ((j, 3), (j, 11), (3, j), (11, j)): t.set(x, 7, z, B('tile_slab') + '[type=top]')
    t.set(7, 3, 7, B('gem_block')); t.set(7, 4, 7, B('shard'))
    for x, z in ((6, 7), (8, 7), (7, 6), (7, 8)): t.set(x, 3, z, B('chiseled'))
    t.chest(5, 3, 5, L); t.chest(9, 3, 9, L, 'south'); t.save('aurora_%s_shrine' % k)
    for j, (s, ru, e) in enumerate((('ruins', 'руины', 'Ruins'), ('tower', 'башня', 'Tower'), ('house', 'дом', 'House'), ('shrine', 'святилище', 'Shrine'))):
        structure('aurora_%s_%s' % (k, s), biome, [18, 24, 22, 30][j], 8, 88000 + i * 10 + j, height=-1 if s != 'shrine' else -2, adapt='beard_thin')

for i, b in enumerate(BIOMES): make(i, b)
dimension()
nm('itemGroup.eternalsnow.aurora', 'Край сияния', 'Aurora Land')
for lang, j in (('ru_ru', 0), ('en_us', 1)):
    p = A + 'lang/%s.json' % lang; d = json.load(open(p)); d.update({kk: v[j] for kk, v in names.items()}); w(p, d)
for (ns, kind, name), v in tags.items():
    p = R + '/data/%s/tags/%s/%s.json' % (ns, kind, name)
    old = json.load(open(p))['values'] if os.path.exists(p) else []
    w(p, {'replace': False, 'values': old + [x for x in dict.fromkeys(v) if x not in old]})
open(R + '/aurora_blocks.txt', 'w').write('\n'.join(blocks) + '\n')
print('blocks', len(blocks), 'keys', len(names))

import gear16
gear16.run()
import aurora_mobs
aurora_mobs.run()
import redraw
redraw.items(); redraw.blocks()
