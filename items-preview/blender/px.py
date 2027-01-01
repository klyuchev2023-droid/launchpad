"""Все блоки мода в честных 16x16: чёткие формы, 5 оттенков на материал, без шума и сглаживания."""
import colorsys, os, random
from PIL import Image
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/block/'

def hx(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def ramp(base, spread=1.0):
    """5 оттенков: тени уходят в холодные, блики в тёплые — как у ванильных блоков."""
    r, g, b = [c/255 for c in hx(base)]; h, l, s = colorsys.rgb_to_hls(r, g, b)
    out = []
    for dl, dh in ((-.17, .03), (-.08, .015), (0, 0), (.075, -.012), (.16, -.025)):
        c = colorsys.hls_to_rgb((h + dh*spread) % 1, max(0, min(1, l + dl*spread)), s)
        out.append(tuple(round(v*255) for v in c))
    return out

def new(fill=(0, 0, 0, 0)): return Image.new('RGBA', (16, 16), fill)
def P(im, x, y, c): im.putpixel((x % 16, y % 16), c + (255,) if len(c) == 3 else c)
def paint(rows, pal):
    im = new()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': P(im, x, y, pal[int(ch)])
    return im

STONE = """2222212222223222
2111222223332222
2222222222222112
2332222111222222
2222222222222222
2222333222222333
1122222222112222
2222222222222222
2222211122222222
2332222222233222
2222222222222221
2222222332222222
1112222222222112
2222222222222222
2223322211122222
2222222222222332""".split()
SOIL = """2213222232221222
2222122222222232
1222222132222222
2232222222221222
2222231222322213
2122222222222222
2222222231222222
3222122222222122
2222222222132222
2213222222222232
2222223212222222
2222222222222222
1232222222231222
2222221222222221
2222222223222222
3212222222222132""".split()
GRASS = """3232423323234232
2323323242332323
3342232323323243
2323324233232332
4232323323423232
3323232423232323
2324332332334232
3232323232323323
2343232424232342
3232332323323233
2324232332423323
4232423233232324
3323232324332332
2332324232323423
3232333323242232
2423232332333323""".split()
SIDE_EDGE = [4, 5, 3, 3, 4, 6, 4, 3, 5, 4, 3, 3, 5, 6, 4, 3]
LOG = """1221032122103221
1221032132103221
1231032132104221
1231022132104231
1231022132103231
1221032132103231
1221032122103221
1321032122103221
1321032122103221
1221042123102221
1221042123103221
1221032123103221
1231032122103221
1231032132103221
1221032132104221
1221032122104221""".split()
PLANKS = """3333333233333333
2222322222223222
2232222223222222
0000000100000000
3333333333323333
2232222222222322
2222223222222222
0000100000000000
3333233333333333
2222222322222232
3222222222232222
0000000000001000
3333333333233333
2222322222222222
2222222232222322
0010000000000000""".split()
LEAVES = """1323.2132.231213
2134312.31242.31
31.2123143.21342
.231.132.1312.13
13421.31.4231231
2.13231323.13.24
31.4.2.13412.132
1231312.231.4312
.13.13423.13231.
4312.31.13421.13
23.4123231.2312.
1312.1.342.13.31
.2313421.1321342
32.13.231242.123
1423.13.31.13.31
213121.423123.42""".split()
# камни-вкрапления руды: разные формы, как в ванильных рудах
ORE_SHAPES = [(2, 1, ["0340", "3221", "0110"]), (9, 2, ["034", "321", "210"]), (12, 6, ["34", "21", "10"]),
              (5, 6, ["00340", "03221", "02110"]), (1, 10, ["340", "221", "010"]), (9, 11, ["0430", "3221", "2110"])]

def stone(base): return paint(STONE, ramp(base, .8))
def soil(base): return paint(SOIL, ramp(base, .9))
def grass_top(base): return paint(GRASS, ramp(base, .85))
def grass_side(grass, dirt):
    im = soil(dirt); g = ramp(grass, .85)
    for x in range(16):
        for y in range(SIDE_EDGE[x]): P(im, x, y, g[int(GRASS[y][x])])
        P(im, x, SIDE_EDGE[x], ramp(dirt)[0])
    return im

def ore(base_stone, gem):
    im = stone(base_stone); g = ramp(gem, 1.6); g[4] = tuple(min(255, c + 45) for c in g[4]); s = ramp(base_stone, .8)
    for ox, oy, rows in ORE_SHAPES:
        cells = {(ox+x, oy+y): int(ch) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '0'}
        for (x, y) in cells:   # тень под камнем
            for dx, dy in ((1, 0), (0, 1), (1, 1)):
                if (x+dx, y+dy) not in cells: P(im, x+dx, y+dy, s[0])
            for dx, dy in ((-1, 0), (0, -1)):
                if (x+dx, y+dy) not in cells: P(im, x+dx, y+dy, s[3])
        for (x, y), v in cells.items(): P(im, x, y, g[v])
    return im

def metal_block(base):
    c = ramp(base, 1.1); im = new(c[2] + (255,))
    for i in range(16):
        P(im, i, 0, c[4]); P(im, 0, i, c[4]); P(im, i, 15, c[0]); P(im, 15, i, c[0])
    for i in range(1, 15):
        P(im, i, 1, c[3]); P(im, 1, i, c[3]); P(im, i, 14, c[1]); P(im, 14, i, c[1])
    for y in (4, 8, 11):
        for x in range(3, 13): P(im, x, y, c[1]); P(im, x, y+1, c[3])
    return im

def bricks(base, cracked=False):
    c = ramp(base); im = new()
    for y in range(16):
        row = y // 4; off = 0 if row % 2 == 0 else 4
        for x in range(16):
            u, v = (x + off) % 8, y % 4
            col = c[0] if v == 3 or u == 7 else c[3] if v == 0 or u == 0 else c[2]
            if v == 2 and 1 <= u <= 6 and (x*3 + row*5) % 7 < 2: col = c[1]
            P(im, x, y, col)
    if cracked:
        for x, y in ((3,0),(3,1),(4,2),(5,3),(5,4),(4,5),(12,5),(11,6),(11,7),(10,8),(11,9),(11,10),(2,11),(3,12),(3,13),(4,14),(13,13),(14,14)):
            P(im, x, y, c[0]); P(im, x+1, y, c[3])
    return im

def bevel(im, c, x0, y0, x1, y1, inner=2):
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            P(im, x, y, c[3] if y == y0 or x == x0 else c[1] if y == y1 or x == x1 else c[inner])

def tiles(base):
    c = ramp(base); im = new(c[0] + (255,))
    for ox in (0, 8):
        for oy in (0, 8):
            bevel(im, c, ox, oy, ox+6, oy+6)
            P(im, ox+2, oy+2, c[3]); P(im, ox+4, oy+4, c[1])
    return im

def chiseled(base, gem):
    c = ramp(base); g = ramp(gem, 1.4); im = new()
    bevel(im, c, 0, 0, 15, 15); bevel(im, c[::-1], 2, 2, 13, 13); bevel(im, c, 3, 3, 12, 12)
    for x, y in ((7,5),(8,5),(6,6),(9,6),(5,7),(10,7),(5,8),(10,8),(6,9),(9,9),(7,10),(8,10)): P(im, x, y, c[0])
    for x, y, v in ((7,6,4),(8,6,3),(6,7,4),(7,7,4),(8,7,2),(9,7,2),(6,8,3),(7,8,2),(8,8,2),(9,8,1),(7,9,1),(8,9,1)): P(im, x, y, g[v])
    return im

def polished(base):
    c = ramp(base); im = new(); bevel(im, c, 0, 0, 15, 15)
    for x, y in ((3,3),(4,3),(3,4),(10,5),(11,5),(6,10),(7,10),(8,10),(12,12)): P(im, x, y, c[3])
    for x, y in ((5,4),(4,5),(12,6),(9,11),(13,12)): P(im, x, y, c[1])
    return im

def pillar_side(base):
    c = ramp(base); im = new()
    cols = [1, 3, 2, 0, 3, 2, 2, 1, 0, 3, 2, 2, 0, 3, 2, 1]
    for x in range(16):
        for y in range(16):
            P(im, x, y, c[0] if y in (2, 13) else c[3] if y in (0, 14) else c[1] if y in (1, 15) else c[cols[x]])
    return im

def rings(wood, bark):
    c, b = ramp(wood), ramp(bark); im = new()
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            P(im, x, y, b[1] if d > 7 else b[2] if d > 6 else c[{5.5: 3, 4.5: 1, 3.5: 3, 2.5: 3, 1.5: 1, .5: 0}[d]])
    P(im, 1, 1, b[3]); P(im, 14, 14, b[0])
    return im

def log(base): return paint(LOG, ramp(base, .9))
def planks(base): return paint(PLANKS, ramp(base, .85))
def leaves(base, berry=None):
    c = ramp(base, 1.0); im = paint(LEAVES, c)
    if berry:
        g = ramp(berry)
        for x, y in ((3, 2), (11, 5), (6, 10), (13, 12)): P(im, x, y, g[3]); P(im, x+1, y, g[2]); P(im, x, y+1, g[1])
    return im

def cobble(base, seed=3):
    c = ramp(base); rnd = random.Random(seed)
    pts = [(x + rnd.randint(-1, 1), y + rnd.randint(-1, 1)) for x, y in ((2,2),(8,1),(13,3),(4,7),(11,8),(1,12),(7,12),(14,13))]
    def near(x, y): return min(range(len(pts)), key=lambda i: min((x-pts[i][0]-a)**2 + (y-pts[i][1]-b)**2 for a in (-16,0,16) for b in (-16,0,16)))
    m = [[near(x, y) for x in range(16)] for y in range(16)]; im = new()
    for y in range(16):
        for x in range(16):
            i = m[y][x]
            if m[y][(x+1) % 16] != i or m[(y+1) % 16][x] != i: col = c[0]
            elif m[y][x-1] != i or m[y-1][x] != i: col = c[4 if i % 3 == 0 else 3]
            elif m[y][(x+2) % 16] != i or m[(y+2) % 16][x] != i: col = c[1]
            else: col = c[2]
            P(im, x, y, col)
    return im

def lamp(base, frame):
    c = ramp(base, 1.3); f = ramp(frame); im = new(); bevel(im, f, 0, 0, 15, 15)
    for y in range(2, 14):
        for x in range(2, 14):
            d = abs(x - 7.5) + abs(y - 7.5)
            P(im, x, y, c[4] if d < 3.5 else c[3] if d < 6 else c[2] if d < 9 else c[1])
    for i in range(1, 15): P(im, i, 1, f[0]); P(im, 1, i, f[0]); P(im, i, 14, f[3]); P(im, 14, i, f[3])
    for i in range(2, 14): P(im, 7, i, c[2]); P(im, 8, i, c[2]); P(im, i, 7, c[2]); P(im, i, 8, c[2])
    for x, y in ((7,7),(8,7),(7,8),(8,8)): P(im, x, y, c[4])
    return im

def crystal_block(base):
    c = ramp(base, 1.3); im = new()
    for y in range(16):
        for x in range(16):
            a, b = (x + y) % 8, (x - y) % 16
            P(im, x, y, c[4] if a == 0 and b < 9 else c[0] if a == 7 else c[1] if b == 0 else c[3] if b < 8 and a < 4 else c[2])
    return im

def plant(rows, pal): return paint(rows, pal)
FLOWER = """................
................
.....33.........
....3443...33...
....3223..3443..
.....33...3223..
.....1.....33...
.....1.....1....
..33.1.....1....
.3443.1...1.....
.3223..1..1.00..
..33...1.1.00...
...1..11.100....
....1..1.1......
.....1.111......
......111.......""".split()
TUFT = """................
................
................
................
................
.......3........
..3....3....3...
..3...32....3...
..23..32...32...
...2..32...2..3.
.3.22.21..22.32.
.32.2.21..2..2..
..2.2221.22.22..
..12.121.212.21.
...1111111111...
....11111111....""".split()
def flower(head, green):
    h, g = ramp(head, 1.3), ramp(green)
    im = paint(FLOWER, [g[1], g[2], (0,0,0,0), (0,0,0,0), (0,0,0,0)])
    for y, r in enumerate(FLOWER):
        for x, ch in enumerate(r):
            if ch in '234': P(im, x, y, h[{'2': 1, '3': 3, '4': 4}[ch]] if ch != '2' else h[2])
    return im
def tuft(green): return paint(TUFT, ramp(green, 1.1))

def save(name, im): im.save(T + name + '.png')

def old_blocks():
    ST, SOILC = '#5b5580', '#4a3354'
    save('abyss_stone', stone(ST)); save('abyss_soil', soil(SOILC)); save('abyss_grass_top', grass_top('#7c4fc4'))
    save('abyss_grass_side', grass_side('#7c4fc4', SOILC))
    save('abyss_bricks', bricks('#67608f')); save('abyss_cracked_bricks', bricks('#67608f', True)); save('abyss_tiles', tiles('#4d4578'))
    save('abyss_pillar', pillar_side('#a597c9')); save('abyss_pillar_top', chiseled('#a597c9', '#2fd0c0'))
    save('abyss_lamp', lamp('#e07ad8', '#5b5580')); save('abyss_crystal_block', crystal_block('#46c4d6'))
    save('abyss_log', log('#374573')); save('abyss_log_top', rings('#5c74ad', '#374573'))
    save('abyss_leaves', leaves('#7a34a8'))
    for n, bark, wood, leaf, berry in (('verdant', '#5c4a2c', '#86b352', '#2f9440', '#c8f070'), ('thicket', '#2d5745', '#79b59a', '#1f7d60', None),
                                       ('crystal', '#9db0da', '#dbe8fb', '#63cfe4', None)):
        save(n + '_log', log(bark)); save(n + '_log_top', rings(wood, bark)); save(n + '_leaves', leaves(leaf, berry))
    save('verdant_planks', planks('#85ad55'))
    save('glowshroom_stem', log('#d4c6a6')); save('glowshroom_stem_top', rings('#e8dcc0', '#c4b48e'))
    cap = ramp('#c9399a'); im = paint(STONE, cap)
    for x, y, w in ((2, 2, 3), (10, 4, 2), (5, 10, 2), (11, 11, 3)):
        for i in range(w):
            for j in range(w): P(im, x+i, y+j, (255, 236, 250) if i + j < w else (240, 190, 225))
    save('glowshroom_cap', im)
    save('abyssite_ore', ore(ST, '#17c4b4')); save('starsteel_ore', ore(ST, '#f0a820'))
    save('abyssite_block', metal_block('#22bfb0')); save('starsteel_block', metal_block('#e8ac34'))
    save('quantum_ore', ore('#7f7f7f', '#2f7df0'))
    if os.path.exists(T + 'quantum_ore.png.mcmeta'): os.remove(T + 'quantum_ore.png.mcmeta')

if __name__ == '__main__': old_blocks()
