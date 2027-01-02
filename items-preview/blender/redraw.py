"""Всё немайнкрафтовское — в пиксель-арт 16x16: предметы, мечи, саженцы; шкуры мобов крупными пикселями."""
import glob, json, os, collections
from PIL import Image
import gear16, px as tx
A = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/'
IT, BL = A + 'textures/item/', A + 'textures/block/'

def mix(c, t, k): return tuple(round(a + (b - a) * k) for a, b in zip(c, t))
def pal(main, second='#ffe070'):
    p = {'S': (150, 111, 51), 'T': (104, 76, 30), 'w': (250, 250, 250), 'k': (30, 24, 40)}
    for keys, col in (('hlmd', main), ('1234', second)):
        r = tx.ramp(col, 1.25)
        for ch, v in zip(keys, (mix(r[4], (255, 255, 255), .45), r[3], r[2], r[0])): p[ch] = v
    return p

def draw(g, main, second='#ffe070'):
    p = pal(main, second); im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            c = g[y][x]
            if c != '.': im.putpixel((x, y), p[c] + (255,)); continue
            near = [g[b][a] for a, b in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)) if 0 <= a < 16 and 0 <= b < 16 and g[b][a] != '.']
            if near:
                n = next((n for n in near if n not in 'STwk'), near[0])
                base = p['d'] if n in 'hlmd' else p['4'] if n in '1234' else (80, 58, 24)
                im.putpixel((x, y), mix(base, (0, 0, 0), .55) + (255,))
    return im

def grid(text):
    rows = text.split(); rows += ['.'] * (16 - len(rows))
    return [list((r + '.' * 16)[:16]) for r in rows]
def recolor(g, table): return [[table.get(c, c) for c in r] for r in g]

HEART = grid(""". . ..hhh....lll... .hllll..llllm.. .hllllllllmmm.. .llllm11mmmmm.. .llmm1221mmmd.. ..mmm1221mmdd.. ...mmm11mmdd... ....mmmmmdd.... .....mmmdd..... ......mdd....... .......d........""")
GEM = grid(""". . ......hhhh...... ....hhlllllm.... ...hllllllmmm... ...hlwllmmmmd... ...hllllmmmmd... ...hlllmmmmdd... ...llmmmmmddd... ....mmmmmddd.... ......mddd......""")
SHARD = grid(""". . .........hh..... ........hlm..... .......hllm..... ......hllmm..... .....hllmmd..... ....hllmmmd..... ....llmmmd...... ...llmmmd....... ...lmmdd........ ...mdd..........""")
DROP = grid(""". . .......h........ ......hl........ ......llm....... .....hllm....... ....hlllmm...... ...hwllmmmm..... ...hllmmmmd..... ...llmmmmdd..... ....mmmmdd...... .....dddd.......""")
INGOT = grid(""". . . . . .........hhhh... ......hhhllllm.. ...hhhllllllmm.. .hhllllllmmmmd.. .lllllmmmmmdd... .mmmmmmmmdd..... .dddddddd.......""")
DUST = grid(""". . . . .......h........ .....h..lm...h.. ....hlm.m...hl.. ......hlllm..... ....hlllmmmm.... ...hllmmmmmmd... ..hlmmlmmmmmmd.. .mmmmmmmmmmmddd. ..dddddddddddd..""")
AMULET = grid(""". .....44444...... ....4.....4..... ...4.......4.... ...3.......3.... ....3.....3..... .....2...2...... ......212....... .....hlllm...... ....hlwlmmd..... ....hllmmmd..... .....lmmmd...... ......mdd.......""")
COIN = grid(""". . ......2222...... ....22111122.... ...2113333112... ...213hhll312... ..213hllllm312.. ..213llwlmm313.. ..213llmmmd313.. ...213mmmd313... ...2113333113... ....33111133.... ......3333......""")
RING = grid(""". .......hh....... ......hwlm...... ......llmm...... .......md....... .....221122..... ....21....32.... ...21......32... ...21......33... ...22......33... ....22....33.... .....223333..... """)
BOOK = grid(""". ...dmmmmmmmmm... ...dmllllllllm.. ...dmlllllllll.. ...dmlll11llll.. ...dmll1221lll.. ...dmll1221lll.. ...dmlll11llll.. ...dmllllllllm.. ...dmmmmmmmmmm.. ...dwwwwwwwwww.. ...ddddddddddd..""")
SCROLL = grid(""". ..122222222221.. ..133333333331.. ...hhhhhhhhhh... ...hllllllllm... ...hlkklkkklm... ...hllllllllm... ...hlkkklkllm... ...hllllllllm... ...hlkklkklmm... ...hmmmmmmmmm... ..122222222221.. ..133333333331..""")
SHIELD = grid(""". ..222222222222.. ..2hllllllllm3.. ..2hlll11llmm3.. ..2hll1221lmm3.. ..2hll1221mmm3.. ..2hlll11mmmm3.. ..2llllmmmmmd3.. ...3llmmmmmd3... ....3mmmmmd3.... .....3mmdd3..... ......3333......""")
WINGS = grid(""". . .h............h. .lh..........hl. .llh........hll. .mllh......hllm. .mmllh....hllmm. .dmmllhhhhllmmd. ..dmmmll11lmmmd.. ...dmmm22mmmd... ...d.dm..md.d... .....d....d.....""")
HORN = grid(""". . ............22.. ...........2113. ..........hlm3.. .........hllm... ........hllmm... ......22lmmd.... ....hhlllmmd.... ..hhllllmmd..... .hlmmmmmdd...... .22mmddd........ ..33............""")
WHISTLE = grid(""". . . .....22......... ....2..2........ .....22......... ......3......... ..hhhhhhhhhhhm.. ..lllllllllllm.. ..mmmm...mmmmd.. ..ddd.....ddd...""")
ANCHOR = grid(""". .......hh....... ......h..m...... .......lm....... ....hhhllmmm.... .......lm....... .......lm....... .h.....lm.....m. .lm....lm....md. .llm...lm...mmd. ..llmm.lm.mmmd.. ...llmmmmmmmd... .....ddmddd..... .......d........""")
ROD = grid(""". ............22.. ...........2113. ..........2.13.. .........lm..... ........lm...... .......lm....... ......lm........ .....lm......... ....SS.......... ...SST.......... ..SST........... .SST............ .TT.............""")
STAFF = grid(""". .........hhhm... ........hl11lm.. ........h1221d.. ........l1221d.. ........ml11md.. .........Smdd... ........ST...... .......ST....... ......ST........ .....ST......... ....ST.......... ...ST........... ..ST............""")
STICK = grid(""". . ............hm.. ...........hlm.. ..........hlm... .........llm.... ........llm..... .......llm...... ......llm....... .....llm........ ....llm......... ...llm.......... ..lmd........... ..md............""")
SCYTHE = grid(""". ....hhhhhhh..... ..hhlllllllllm.. .hllmmmmmmmllm.. .lm.......ST.lm. .d.......ST..md. ........ST...d.. .......ST....... ......ST........ .....ST......... ....ST.......... ...ST........... ..ST............ .ST.............""")
DAGGER = grid(""". . . ...........hh... ..........hlm... .........hlm.... ........hlm..... .....2.hlm...... .....21lm....... ......12........ .....ST22....... ....ST.......... ...21........... ...33...........""")
KEY = grid(""". . .........hhhm... ........hl..lm.. ........h.11.m.. ........l.11.d.. ........ml..md.. .......lmmmdd... ......lm........ .....lm......... ....lm.......... ...lmlm......... ..lm.lm......... .lm............. .d..............""")
COMPASS = recolor(COIN, {'w': '1'})
BED = grid(""". . . . .ww............. .wwwlllllllllll. .hhhlllllllllll. .mmmmmmmmmmmmmm. .dddddddddddddd. .SSSSSSSSSSSSSS. .TT..........TT. .TT..........TT.""")
BLADE = gear16.sword()

def sw(main, second=None):
    g = recolor(BLADE, {'S': '2', 'T': '3'}) if second else BLADE
    return draw(g, main, second or '#ffe070')

ITEMS = {
 'abyss_bed': (BED, '#2fae6a'), 'abyss_call': (COIN, '#30d880', '#e0a828'), 'abyss_heart': (HEART, '#28c890', '#a8ffe0'),
 'eternity_heart': (HEART, '#e03050', '#ffd040'), 'stone_heart': (HEART, '#d02848', '#ff9090'), 'blizzard_heart': (HEART, '#48b0f0', '#f0ffff'),
 'eternity_amulet': (AMULET, '#48d8f0', '#e8b830'), 'stone_amulet': (AMULET, '#3888e8', '#e8b830'),
 'eternity_seal': (COIN, '#e03860', '#e0a828'), 'eternity_shard': (SHARD, '#ffa830'), 'star_shard': (SHARD, '#78c8ff'),
 'shadow_shard': (SHARD, '#6848a8'), 'echo_crystal': (GEM, '#20b8c0'), 'ember_drop': (DROP, '#f06820'), 'frost_charm': (DROP, '#88c8f8'),
 'shadow_ingot': (INGOT, '#7038c0'), 'void_dust': (DUST, '#6838a8'), 'home_compass': (COMPASS, '#382870', '#e0a828'),
 'end_pearl': (GEM, '#b838d0'), 'forest_seed': (DROP, '#3ca848'), 'ice_heart': (HEART, '#70c8ff', '#ffffff'),
 'lich_phylactery': (GEM, '#30b878'), 'pharaoh_scarab': (GEM, '#e8a820'), 'aurora_heart': (HEART, '#e060b0', '#50d8f0'),
 'dimension_ring': (RING, '#30e0e0', '#e8b830'), 'void_ring': (RING, '#c060f0', '#7030c0'),
 'hero_book': (BOOK, '#6a2a80', '#ffd040'), 'quantum_atlas': (BOOK, '#5028a8', '#30e0e0'), 'traveler_journal': (BOOK, '#3878c8', '#ffffff'),
 'teleport_scroll': (SCROLL, '#e8d8a8', '#9a6a30'), 'quantum_shield': (SHIELD, '#6830d0', '#e8c048'), 'quantum_wings': (WINGS, '#4830a0', '#30e0f0'),
 'dragon_horn': (HORN, '#e8dcc0', '#30d8d8'), 'summon_whistle': (WHISTLE, '#b8c0cc', '#e8b830'), 'grapple_anchor': (ANCHOR, '#8a94a4'),
 'grapple_rod': (ROD, '#8a94a4', '#e8c040'), 'forest_staff': (STAFF, '#3c9840', '#a0f060'), 'obsidian_stick': (STICK, '#4a2880'),
 'teleport_scythe': (SCYTHE, '#40d8f0'), 'shadow_dagger': (DAGGER, '#8848d0', '#503080'), 'abyss_key': (KEY, '#30c8b0', '#e060d0'),
 'arena_stone': (GEM, '#c02838'), 'infinite_ingot': (INGOT, '#e850b0'), 'quantum_ingot': (INGOT, '#2898e8'), 'teleport_ingot': (INGOT, '#28c8a0'),
}
SWORDS = {'creator_sword': ('#ff60c0', '#40d8e0'), 'eternity_blade': ('#f8b820', '#b02838'), 'flight_sword': ('#20a898', '#6040b0'),
          'storm_blade': ('#58a8ff', '#e8c040'), 'frost_blade': ('#a0d8ff', None)}
GEAR = {'abyssite': '#22bfb0', 'starsteel': '#e8a420', 'quantum': '#3a7cf0'}

def save(name, im):
    im.save(IT + name + '.png')
    if os.path.exists(IT + name + '.png.mcmeta'): os.remove(IT + name + '.png.mcmeta')
def flat(name, hand=False):
    p = A + 'models/item/%s.json' % name
    json.dump({'parent': 'minecraft:item/' + ('handheld' if hand else 'generated'), 'textures': {'layer0': 'eternalsnow:item/' + name}}, open(p, 'w'))

def items():
    for n, v in ITEMS.items():
        if os.path.exists(A + 'models/item/%s.json' % n): save(n, draw(*v))
    for n, (a, b) in SWORDS.items(): save(n, sw(a, b)); flat(n, True)
    for n in ('abyss_key',): flat(n, True)
    for k, col in GEAR.items():
        for kind in gear16.KINDS:
            n = '%s_%s' % (k, kind)
            if os.path.exists(IT + n + '.png'): save(n, gear16.render(kind, col))
    save('quantum_pickaxe', gear16.render('pickaxe', GEAR['quantum']))
    for n in ('teleport_scythe', 'shadow_dagger', 'forest_staff', 'grapple_anchor', 'obsidian_stick', 'grapple_rod', 'quantum_pickaxe',
              'flight_sword', 'storm_blade', 'frost_blade'):
        p = A + 'models/item/%s.json' % n
        if os.path.exists(p):
            d = json.load(open(p))
            if d.get('parent', '').endswith('generated'): d['parent'] = 'minecraft:item/handheld'; json.dump(d, open(p, 'w'))

SAP = grid(""". . ......hh........ ....hhllm.hh.... ...hlllmmhllm... ...llmmmllmmd... ..hhmmdSmmmdd... .hllm..ST.hhm... .lmmd..ST.llmd.. ..dd...ST..dd... .......ST....... ......SSTT......""")
CLUSTER = grid(""". . . .......h........ ......hl........ ......hlm....... ..h...llm...h... .hlm..llm..hlm.. .hlm..llm..llm.. ..lm..llm..lm... ..llm.llm.llm... ..llmhllmhllm... ...mmllmmllmm... ...dddddddddd... """)
def blocks():
    for n, col in (('crystal_sapling', '#63cfe4'), ('glowshroom_sapling', '#d440a0'), ('thicket_sapling', '#28906c'), ('verdant_sapling', '#48a848')):
        if os.path.exists(BL + n + '.png'): draw(SAP, col).save(BL + n + '.png')
    draw(CLUSTER, '#50c8e0').save(BL + 'abyss_cluster.png')
    tx.paint(tx.PLANKS, tx.ramp('#2a9a68', .7)).save(BL + 'abyss_bed_blanket.png')
    tx.paint(tx.STONE, tx.ramp('#d8dce8', .5)).save(BL + 'abyss_bed_pillow.png')

def pixelate(path, f):
    # крупный пиксель: берём самый частый оттенок клетки, цвета деталей не смешиваются
    im = Image.open(path).convert('RGBA'); w, h = im.size
    out = Image.new('RGBA', (w // f, h // f))
    for y in range(h // f):
        for x in range(w // f):
            cell = im.crop((x*f, y*f, x*f+f, y*f+f))
            solid = [c for n, c in cell.getcolors(f * f) for _ in range(n) if c[3] > 40]
            if len(solid) * 2 < f * f: continue
            top = collections.Counter(tuple(v >> 4 for v in c[:3]) for c in solid).most_common(1)[0][0]
            same = [c for c in solid if tuple(v >> 4 for v in c[:3]) == top]
            out.putpixel((x, y), tuple(round(sum(c[i] for c in same) / len(same)) for i in range(4)))
    out.save(path)

def entities():
    for p in glob.glob(A + 'textures/entity/**/*.png', recursive=True):
        w, h = Image.open(p).size
        if w >= 2048: pixelate(p, 8)
        elif w >= 384: pixelate(p, 4)
    g = A + 'textures/gui/teleport_bg.png'
    if Image.open(g).size[0] > 640: pixelate(g, 6)

if __name__ == '__main__': items(); blocks(); entities()
