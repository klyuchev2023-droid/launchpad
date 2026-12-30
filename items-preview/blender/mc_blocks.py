"""Блоки бездны 32x32 в духе Майнкрафта: ровная палитра из 8 оттенков на блок, узоры как у ванильных, мягкие швы."""
import numpy as np
from PIL import Image
from hdlib import rgb, noise, fbm, smooth
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/block/'
S = 32
yy, xx = np.mgrid[0:S, 0:S]; U = (xx + .5) / S; V = (yy + .5) / S

def pal(dark, mid, light, n=8):
    """n близких оттенков: тёмные не уходят в чёрный."""
    c = np.array([rgb(dark), rgb(mid), rgb(light)]); x = np.linspace(0, 1, n)
    return np.stack([np.interp(x, [0, .5, 1], c[:, i]) for i in range(3)], -1)

def put(v, p, dith=0.0, seed=0):
    g = np.random.default_rng(seed).random(v.shape) - .5
    return p[np.clip(((v + g * dith) * (len(p) - 1) + .5).astype(int), 0, len(p) - 1)]

def save(name, col, alpha=None):
    a = np.ones(col.shape[:2]) if alpha is None else alpha
    Image.fromarray((np.dstack([col, a]) * 255 + .5).astype(np.uint8), 'RGBA').save(T + name + '.png')

def n(fu, fv, seed, oct=2): return fbm(U, V, fu, seed, oct, fv=fv)
def stretch(a, k=1.0):
    a = a - a.mean(); return a / (np.abs(a).max() + 1e-6) * k

STONE = pal('5a5290', '7369ab', '968cca')
save('abyss_stone', put(.5 + stretch(n(4, 9, 1), .34) + stretch(n(7, 16, 2, 1), .16), STONE))

SOIL = pal('432c58', '5d3f74', '8a649e')
v = .46 + stretch(n(8, 8, 3), .26) + stretch(n(16, 16, 4, 1), .24)
save('abyss_soil', put(v, SOIL))
soil = put(v, SOIL)

TURF = pal('6a40bc', '8a5cdc', 'b894f6')
tv = .5 + stretch(n(6, 6, 5), .24) + stretch(n(16, 16, 6, 1), .3)
top = put(tv, TURF)
for x, y in ((5, 7), (22, 4), (14, 19), (27, 24), (8, 27)):  # редкие искорки
    top[y, x] = rgb('a6f4ea'); top[y, x + 1] = rgb('7ad6dc')
save('abyss_grass_top', top)
r = np.random.default_rng(7)
depth = np.repeat(r.choice([6, 7, 8, 8, 9, 11], 16), 2)
side = soil.copy()
for x in range(S):
    side[:depth[x], x] = top[:depth[x], x]
    side[depth[x]:depth[x] + 2, x] = soil[depth[x]:depth[x] + 2, x] * .86
save('abyss_grass_side', side)

def masonry(name, rects, p, seed, cracks=()):
    r = np.random.default_rng(seed)
    v = .5 + stretch(n(6, 6, seed), .14) + stretch(n(16, 16, seed + 1, 1), .1)
    out = v.copy()
    for x0, y0, x1, y1 in rects:
        tone = r.uniform(-.07, .07)
        for y in range(y0, y1):
            for x in range(x0, x1):
                k = v[y % S, x % S] + tone
                if y - y0 < 2 or x - x0 < 2: k += .2          # свет на верхней и левой кромке
                if y1 - 1 - y < 2 or x1 - 1 - x < 2: k -= .2  # тень снизу и справа
                if y == y1 - 1 or x == x1 - 1: k -= .14       # шов чуть темнее, не чёрный
                out[y % S, x % S] = k
    for x, y in cracks:
        out[y % S, x % S] -= .34; out[y % S, (x + 1) % S] += .16
    save(name, put(out, p))
BR = pal('514989', '7a6fb2', 'a99ede')
two = [(0, 0, 32, 16), (16, 16, 48, 32)]
masonry('abyss_bricks', two, BR, 10)
crack = [(6, 2), (7, 3), (8, 4), (8, 5), (9, 6), (10, 7), (10, 8), (11, 9), (22, 18), (21, 19), (21, 20), (20, 21), (19, 22), (19, 23), (23, 20), (24, 21), (3, 24), (4, 24), (5, 25), (6, 26)]
masonry('abyss_cracked_bricks', two, BR, 10, crack)
masonry('abyss_tiles', [(x, y, x + 16, y + 16) for x in (0, 16) for y in (0, 16)], pal('3a3272', '564c94', '7e72bc'), 20)

def gem(col, cx, cy):
    g = ['..aa..', '.awba.', 'awbbca', 'abbcca', '.acca.', '..aa..']
    c = {'a': rgb('2f9ea8'), 'w': rgb('f0ffff'), 'b': rgb('8ef2e8'), 'c': rgb('52cccc')}
    for j, row in enumerate(g):
        for i, ch in enumerate(row):
            if ch in c: col[cy - 3 + j, cx - 3 + i] = c[ch]
def pillar(name, p, seed):
    prof = np.array([0, .14, .22, .14, -.04, -.2] * 6)[:S]
    v = .52 + np.tile(prof, (S, 1)) + stretch(n(8, 5, seed), .1)
    for y, k in ((0, .3), (1, .24), (2, .16), (3, .02), (4, -.22), (27, -.16), (28, .28), (29, .18), (30, .06), (31, -.2)): v[y] = .52 + k + stretch(n(8, 8, seed + 1), .08)[y]
    col = put(v, p); gem(col, 16, 16); save(name, col)
def cap(name, p, seed):
    ring = np.maximum(np.abs(xx - 15.5), np.abs(yy - 15.5)).astype(int)
    v = .5 + stretch(n(8, 8, seed), .12)
    for k, d in ((15, -.2), (14, .26), (13, .16), (10, -.24), (9, .2), (6, -.2), (5, .16)): v = np.where(ring == k, v + d, v)
    col = put(v, p); gem(col, 16, 16); save(name, col)
PI = pal('8874bc', 'b09ede', 'dfd4fc')
pillar('abyss_pillar', PI, 30); cap('abyss_pillar_top', PI, 31)
LOG = pal('2a345c', '3e4c82', '6276b0')
prof = np.repeat(np.array([0, .2, .1, -.2, -.02, .18, .28, -.24, -.06, .08, .22, -.16, .02, .2, -.26, .04]), 2)
v = .5 + np.tile(prof, (S, 1)) * .9 + stretch(n(16, 5, 32), .22)
col = put(v, LOG)
for x, y0, ln in ((4, 6, 8), (15, 20, 9), (23, 1, 7)):
    for y in range(y0, y0 + ln): col[y % S, x] = rgb('7adcec') if 0 < y - y0 < ln - 1 else rgb('4a92b4')
save('abyss_log', col)
ring = np.hypot(xx - 15.5, yy - 15.5) * .5 + np.maximum(np.abs(xx - 15.5), np.abs(yy - 15.5)) * .5
ring = ring + stretch(n(5, 5, 33), 1.0)
v = .5 + .2 * np.sign(np.sin(ring * 1.35)) * np.abs(np.sin(ring * 1.35)) ** .4 + stretch(n(16, 16, 34, 1), .1)
col = put(v, pal('34406c', '54649c', '8494c8'))
m = np.maximum(np.abs(xx - 15.5), np.abs(yy - 15.5))
col[m > 13] = put(.4 + stretch(n(16, 16, 35, 1), .3), LOG)[m > 13]
gem(col, 16, 16); save('abyss_log_top', col)

LV = pal('5c2488', '9240bc', 'd880ee')
r = np.random.default_rng(40)
col = np.zeros((S, S, 3)); col[:] = LV[1]; al = (n(8, 8, 41) > .36).astype(float)
for _ in range(80):  # листики из нескольких пикселей
    x, y = r.integers(S), r.integers(S); k = r.integers(2, 6)
    for dx, dy, d in ((0, 0, 1), (1, 0, 1), (0, 1, 0), (1, 1, 0), (2, 1, -1), (1, 2, -1), (-1, 0, 0)):
        col[(y + dy) % S, (x + dx) % S] = LV[min(7, max(0, k + d))]; al[(y + dy) % S, (x + dx) % S] = 1
save('abyss_leaves', col, al)

d = np.maximum(np.abs(U - .5), np.abs(V - .5))
v = 1.02 - d * 1.35 + stretch(n(5, 5, 50), .3)
col = put(v, pal('b25ad0', 'ee9cf0', 'fff6e4'))
col[d > .42] = put(.45 + stretch(n(8, 8, 51), .2), pal('6a4ca0', '8a6cc0', 'b498e0'))[d > .42]
col[(d > .36) & (d <= .42)] = rgb('a850c8')
save('abyss_lamp', col)

# кристалл: крупные грани, как у аметиста
r = np.random.default_rng(60)
pts = [(5, 6), (17, 3), (27, 9), (10, 16), (22, 19), (3, 26), (15, 28), (29, 27)]
tone = [.3, .62, .42, .56, .34, .66, .46, .58]
dist = []
for px, py in pts:
    dx = np.abs(xx - px); dx = np.minimum(dx, S - dx); dy = np.abs(yy - py); dy = np.minimum(dy, S - dy)
    dist.append(np.maximum(dx * .9 + dy * .35, dy))
own = np.argmin(np.stack(dist), 0)
v = np.array(tone)[own] + stretch(n(8, 8, 61), .1)
v = np.where(own != np.roll(own, 1, 1), v + .28, v); v = np.where(own != np.roll(own, 1, 0), v + .28, v)
v = np.where((own != np.roll(own, -1, 0)) | (own != np.roll(own, -1, 1)), v - .2, v)
col = put(v, pal('2c86ae', '54c4d6', 'd4fcf8'))
for x, y in ((7, 5), (24, 18), (13, 26)): col[y, x] = col[y - 1, x] = col[y, x + 1] = rgb('ffffff')
save('abyss_crystal_block', col)

CR = pal('2c86ae', '58c8d8', 'e8ffff')
col = np.zeros((S, S, 3)); al = np.zeros((S, S))
for cx, h, hw, lean in ((16, 27, 4, 0), (8, 18, 3, -1), (24, 20, 3, 1), (4, 9, 2, -1), (28, 11, 2, 1), (13, 12, 2, 0), (20, 10, 2, 0)):
    for k in range(h):
        x0 = cx + lean * k // 6; w = hw if k < h - hw * 2 else max(1, (h - k + 1) // 2)
        for x in range(x0 - w, x0 + w):
            if 0 <= x < S:
                lvl = 7 if x == x0 - w or k == h - 1 else 5 if x < x0 else 3 if x < x0 + w - 1 else 1
                col[S - 1 - k, x] = CR[lvl]; al[S - 1 - k, x] = 1
save('abyss_cluster', col, al)
print('ok')
