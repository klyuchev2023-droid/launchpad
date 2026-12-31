"""HD-текстуры 64x64 для блоков бездны (заменяют пиксельные 16x16)."""
import numpy as np
from hdlib import *
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/block/'
S = 64
yy, xx = np.mgrid[0:S, 0:S]; U = (xx + .5) / S; V = (yy + .5) / S
rng = np.random.default_rng(4)
def jitter_points(n, seed):
    r = np.random.default_rng(seed)
    return [((i + .2 + .6 * r.random()) / n, (j + .2 + .6 * r.random()) / n) for i in range(n) for j in range(n)]
def warp(a, seed): return U + (fbm(U, V, 4, seed) - .5) * a, V + (fbm(U, V, 4, seed + 9) - .5) * a
tex = {}

def stone():
    u, v = warp(.14, 1); f1, f2, i = worley(u, v, jitter_points(3, 2))
    edge = np.clip((f2 - f1) / .09, 0, 1); tone = np.random.default_rng(3).random(9)[i]
    h = smooth(edge) * .5 + fbm(U, V, 6, 4) * .45 + tone * .12
    col = ramp(.18 + .45 * fbm(U, V, 4, 5) + .22 * tone + .18 * edge, ['3c3568', '554a88', '6c60a4', '8a7cc0', 'a795da'])
    return shade(col, h, 5.5, 1.3)
tex['abyss_stone'] = stone()

def soil():
    u, v = warp(.08, 11); f1, f2, i = worley(u, v, jitter_points(6, 12))
    pebble = np.clip(1 - f1 / .085, 0, 1) * (np.random.default_rng(13).random(36)[i] > .55)
    h = fbm(U, V, 8, 14) * .5 + np.sqrt(pebble) * .45
    col = ramp(.15 + .7 * fbm(U, V, 5, 15) + .35 * pebble, ['2a1a3a', '3f2a55', '573a6e', '744f8c', '9a70ac'])
    return shade(col, h, 5, 1.4, .02), h
tex['abyss_soil'] = soil()[0]

def turf():
    blades = 0
    for k in range(3):
        u, v = warp(.1, 30 + k)
        blades = np.maximum(blades, np.clip(noise(u + k * .31, v, 22, 8, 40 + k) * 1.5 - .45, 0, 1) * (.7 + .15 * k))
    clump = fbm(U, V, 4, 21)
    h = blades * .55 + clump * .4
    col = ramp(.1 + .55 * clump + .4 * blades, ['4a2496', '6a3cc4', '8a57e4', 'aa7cf6', 'd2aeff'])
    col = shade(col, h, 4.5, 1.1, .03)
    for x, y in jitter_points(3, 22)[::2]:  # мягкие светящиеся искры
        d = np.hypot(np.minimum(np.abs(U - x), 1 - np.abs(U - x)), np.minimum(np.abs(V - y), 1 - np.abs(V - y)))
        g = np.exp(-(d / .035) ** 2)[..., None]; col = col * (1 - g) + rgb('a8fff0') * g
    return col
tex['abyss_grass_top'] = turf()
edge = .2 + .16 * noise(U, V * 0, 7, 1, 25) + .09 * noise(U, V * 0, 19, 1, 26)
under = np.clip((edge + .09 - V) / .09, 0, 1)
side = tex['abyss_soil'] * (1 - .45 * under[..., None])
m = np.clip((edge - V) * S / 1.5 + .5, 0, 1)[..., None]
grad = (1.06 - .5 * np.clip(V / edge, 0, 1) ** 2)[..., None]
tex['abyss_grass_side'] = side * (1 - m) + tex['abyss_grass_top'] * grad * m

def blocks_of(rects, base, seed, cracks=False, bevel=.07, gap=.022):
    """Кладка: каждый камень со скруглённой фаской и своим оттенком."""
    h = np.zeros_like(U); tone = np.zeros_like(U); r = np.random.default_rng(seed)
    wu = U + (fbm(U, V, 8, seed + 1) - .5) * .02; wv = V + (fbm(U, V, 8, seed + 2) - .5) * .02
    for x0, y0, x1, y1 in rects:
        du = (wu - x0) % 1; dv = (wv - y0) % 1; w, hh = x1 - x0, y1 - y0
        inside = (du < w) & (dv < hh)
        d = np.minimum(np.minimum(du, w - du), np.minimum(dv, hh - dv))
        h = np.where(inside, smooth(np.clip((d - gap) / bevel, 0, 1)), h)
        tone = np.where(inside, r.random(), tone)
    h2 = h * .8 + fbm(U, V, 7, seed + 3) * .28
    col = ramp(.2 + .4 * fbm(U, V, 4, seed + 4) + .22 * tone + .12 * h, base)
    if cracks:
        u, v = warp(.16, seed + 6); f1, f2, i = worley(u, v, jitter_points(2, seed + 7))
        cr = np.clip(1 - (f2 - f1) / .03, 0, 1) * np.clip(fbm(U, V, 3, seed + 8) * 3 - 1.1, 0, 1) * (h > .5)
        h2 = h2 - cr * .45; col = col * (1 - .4 * cr[..., None])
    mortar = (h < .06)[..., None]
    col = np.where(mortar, col * .55, col)
    return shade(col, h2, 5, 1.2)
BR = ['453b74', '5d5094', '7567ac', '9283c6', 'b4a3e2']
two = [(0, 0, 1, .5), (.5, .5, 1.5, 1)]
tex['abyss_bricks'] = blocks_of(two, BR, 50)
tex['abyss_cracked_bricks'] = blocks_of(two, BR, 50, True)
tex['abyss_tiles'] = blocks_of([(x, y, x + .5, y + .5) for x in (0, .5) for y in (0, .5)], ['261e4a', '362c64', '483c7e', '5d5096', '796ab2'], 60, bevel=.05)

def gem(col, cx, cy, r, color):
    d = np.hypot(U - cx, V - cy)
    halo = np.exp(-(d / (r * 1.9)) ** 2)[..., None] * .5
    col = col * (1 - halo) + rgb(color) * halo
    m = np.clip((r - d) * S + .5, 0, 1)[..., None]
    z = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))[..., None]
    g = rgb(color) * (.65 + .5 * z) + np.exp(-(((U - cx + r * .35) ** 2 + (V - cy + r * .35) ** 2) / (r * .3) ** 2))[..., None]
    return col * (1 - m) + np.clip(g, 0, 1) * m
def pillar(stops, accent, seed, flutes):
    band = .15
    flute = np.abs(np.sin(U * np.pi * flutes)) ** .6
    cap = np.clip((band - np.minimum(V, 1 - V)) * S / 2 + .5, 0, 1)
    ring = np.sin(np.clip(np.minimum(V, 1 - V) / band, 0, 1) * np.pi)
    h = (flute * .5) * (1 - cap) + (ring * .55 + .2) * cap + fbm(U, V, 6, seed) * .12
    col = ramp(.25 + .35 * fbm(U, V, 3, seed + 1) + .3 * (flute * (1 - cap) + ring * cap), stops)
    col = shade(col, h, 6, .9, .1)
    return gem(col, .5, .5, .09, accent)
def cap(stops, accent, seed):
    r = np.maximum(np.abs(U - .5), np.abs(V - .5)) * .65 + np.hypot(U - .5, V - .5) * .35
    rings = .5 + .5 * np.cos(r * 34 + (fbm(U, V, 4, seed) - .5) * 4)
    h = smooth(rings) * .35 + fbm(U, V, 6, seed + 1) * .12 + np.clip((r - .4) * 8, 0, 1) * .4
    col = ramp(.2 + .35 * fbm(U, V, 4, seed + 2) + .4 * rings, stops)
    return gem(shade(col, h, 5, 1, .08), .5, .5, .09, accent)
PI = ['6b56a6', '8f7ac4', 'ae9ada', 'ccbcee', 'ede4ff']
tex['abyss_pillar'] = pillar(PI, '7af4e6', 70, 5); tex['abyss_pillar_top'] = cap(PI, '7af4e6', 72)

def bark():
    u = U + (fbm(U, V, 4, 80, fv=2) - .5) * .12
    ridge = fbm(u, V, 7, 81, 3, fv=2)
    ridge = smooth(np.clip(ridge * 2 - .5, 0, 1))
    h = ridge * .6 + fbm(U, V, 10, 82, 3, fv=4) * .2
    col = shade(ramp(.1 + .7 * ridge + .2 * fbm(U, V, 4, 83), ['1a2048', '273062', '37447e', '4c5c9c', '7084c0']), h, 5.5, 1.4, .04)
    vein = np.clip(1 - np.abs(noise(u, V, 5, 2, 84) - .5) / .035, 0, 1) * np.clip(noise(U, V, 3, 3, 85) * 3 - 1.5, 0, 1)
    vein = np.clip(vein + blur(vein, 3), 0, 1)[..., None]
    return col * (1 - vein) + rgb('8ff0ff') * vein
tex['abyss_log'] = bark(); tex['abyss_log_top'] = cap(['1a2048', '273062', '3a4884', '5868a8', '8598d0'], '9ae8ff', 86)

def leaves():
    col = np.zeros((S, S, 3)); alpha = np.zeros_like(U); r = np.random.default_rng(90)
    pts = jitter_points(7, 91); r.shuffle(pts)
    for k, (x, y) in enumerate(pts + jitter_points(5, 92)):
        ang = r.random() * np.pi * 2; c, s = np.cos(ang), np.sin(ang)
        dx = (U - x + .5) % 1 - .5; dy = (V - y + .5) % 1 - .5
        a = (dx * c + dy * s) / .115; b = (-dx * s + dy * c) / .06
        d = a * a + b * b
        m = np.clip((1 - d) * 4, 0, 1)
        t = r.random() * .5 + .25 + .3 * (k / 74)
        leaf = ramp(t + .25 * a - .12 * np.abs(b) + .1 * np.exp(-(b * 5) ** 2), ['3a1260', '6a2498', '9a3cc8', 'c664e8', 'f4aaff'])
        shadow = np.clip((1.7 - d) / .7, 0, 1) * (1 - m)
        col = col * (1 - .35 * shadow[..., None]) * (1 - m[..., None]) + leaf * m[..., None]
        alpha = np.maximum(alpha, m)
    col = np.where(alpha[..., None] > .05, col, rgb('3a1260'))
    return col, (alpha > .4).astype(float)
lc, la = leaves()

def lamp():
    u, v = warp(.1, 100); f1, f2, i = worley(u, v, jitter_points(3, 101))
    veins = np.clip(1 - (f2 - f1) / .06, 0, 1)
    d = np.hypot(U - .5, V - .5)
    col = ramp(1.05 - d * 1.25 + .25 * (fbm(U, V, 5, 102) - .5) - .22 * veins, ['8a36b4', 'c860e0', 'f092f0', 'ffc8f4', 'fffbe6'])
    e = np.minimum(np.minimum(U, 1 - U), np.minimum(V, 1 - V))
    frame = np.clip((.09 - e) * S / 1.5 + .5, 0, 1)
    h = np.sin(np.clip(e / .09, 0, 1) * np.pi) * .5
    fc = shade(ramp(.5 + .4 * fbm(U, V, 5, 103), ['44306e', '6a4ea0', '9a7cc8']), h, 7, .5, .1)
    return col * (1 - frame[..., None]) + fc * frame[..., None]
tex['abyss_lamp'] = lamp()

def crystal():
    pts = jitter_points(3, 110); u, v = U, V
    f1, f2, i = worley(u, v, pts); r = np.random.default_rng(111)
    ang = r.random(9) * np.pi * 2; tone = r.random(9)
    px = np.array([p[0] for p in pts]); py = np.array([p[1] for p in pts])
    dx = (U - px[i] + .5) % 1 - .5; dy = (V - py[i] + .5) % 1 - .5
    facet = dx * np.cos(ang)[i] + dy * np.sin(ang)[i]
    edge = np.clip(1 - (f2 - f1) / .028, 0, 1)
    col = ramp(.42 + facet * 1.9 + .3 * (tone[i] - .5) + .2 * (fbm(U, V, 4, 112) - .5), ['155a86', '2a8cb4', '48c2d8', '84e8ec', 'dcfffc'])
    col = col * (1 - edge[..., None] * .7) + rgb('e8ffff') * edge[..., None] * .7
    glint = np.exp(-((np.abs((U + V) % 1 - .3)) / .05) ** 2) * .22
    return np.clip(col + glint[..., None], 0, 1)
tex['abyss_crystal_block'] = crystal()

def cluster():
    col = np.zeros((S, S, 3)); alpha = np.zeros_like(U)
    for bx, tx, ty, w in ((.3, .08, .55, .085), (.7, .93, .48, .09), (.4, .24, .28, .1), (.62, .76, .24, .1), (.5, .5, .04, .15), (.48, .38, .62, .08), (.56, .66, .68, .08)):
        vx, vy = tx - bx, ty - 1.0; ln = np.hypot(vx, vy); vx, vy = vx / ln, vy / ln
        t = ((U - bx) * vx + (V - 1.0) * vy) / ln; s = -(U - bx) * vy + (V - 1.0) * vx
        half = w * np.where(t < .72, 1.0, np.clip((1 - t) / .28, 0, 1))
        m = np.clip((half - np.abs(s)) * S + .3, 0, 1) * (t >= -.05) * (t <= 1)
        face = np.where(s < -w * .25, .82, np.where(s < w * .35, .58, .3))
        c = ramp(face + .3 * (t - .5) + .4 * np.exp(-((s + w * .25) / .012) ** 2), ['155a86', '2a8cb4', '48c2d8', '84e8ec', 'eaffff'])
        col = col * (1 - m[..., None]) + c * m[..., None]; alpha = np.maximum(alpha, m)
    col = np.where(alpha[..., None] > .05, col, rgb('2a8cb4'))
    return col, (alpha > .45).astype(float)
cc, ca = cluster()

for n, c in tex.items(): image(c).save(T + n + '.png')
image(lc, la).save(T + 'abyss_leaves.png'); image(cc, ca).save(T + 'abyss_cluster.png')
print(len(tex) + 2)
