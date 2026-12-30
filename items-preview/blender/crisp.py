"""Чёткие HD-текстуры мобов: детали рисуются с резкими гранями (без размытия), свет и тени - из hdpaint."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import hdpaint as hp, mobs, quantum_tex as q, hd_mobs
T = mobs.T
R, SS = 8, 3          # пикселей на единицу и сглаживание краёв
K = R * SS

def mul(c, k):
    if k >= 1: return tuple(int(v + (255 - v) * min(1, k - 1)) for v in c)
    return (int(c[0] * k), int(c[1] * k * .94), int(c[2] * min(1, k * 1.14)))   # тени уходят в синеву

class F:
    def __init__(s, w, h, bg=None, seed=0):
        s.w, s.h = w, h; s.r = random.Random(seed)
        s.im = Image.new('RGBA', (w * K, h * K), bg + (255,) if bg else (0, 0, 0, 0)); s.gl = Image.new('RGBA', s.im.size)
        s.d = ImageDraw.Draw(s.im); s.g = ImageDraw.Draw(s.gl)
    def P(s, pts): return [(x * K, y * K) for x, y in pts]
    def poly(s, pts, c, glow=False):
        s.d.polygon(s.P(pts), fill=c + (255,))
        (s.g.polygon(s.P(pts), fill=c + (255,)) if glow else s.g.polygon(s.P(pts), fill=(0, 0, 0, 0)))
    def rect(s, x, y, w, h, c, glow=False): s.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, glow)
    def line(s, pts, c, wd=.14, glow=False):
        s.d.line(s.P(pts), fill=c + (255,), width=max(1, int(wd * K)), joint='curve')
        if glow: s.g.line(s.P(pts), fill=c + (255,), width=max(1, int(wd * K)), joint='curve')
    def plate(s, x, y, w, h, c, b=.28, cut=.3):
        """Пластина со скошенными углами: тёмный шов, светлый верх и левый край, тёмный низ."""
        def oct_(i, k): 
            X, Y, W, H = x + i, y + i, w - 2 * i, h - 2 * i; k = min(k, W / 3, H / 3)
            return [(X + k, Y), (X + W - k, Y), (X + W, Y + k), (X + W, Y + H - k), (X + W - k, Y + H), (X + k, Y + H), (X, Y + H - k), (X, Y + k)]
        s.poly(oct_(0, cut), mul(c, .48))
        o = oct_(.1, cut)
        s.poly(o, mul(c, .76)); s.poly([o[7], o[0], o[1], o[2], (o[2][0] - b, o[2][1] + b * .4), (o[7][0] + b, o[7][1] + b * .4)], mul(c, 1.32))
        s.poly(oct_(.1 + b, cut * .6), c)
    def crack(s, x, y, ang, n, c):
        pts = [(x, y)]
        for _ in range(n):
            ang += s.r.uniform(-.8, .8); x += math.cos(ang) * .75; y += math.sin(ang) * .75; pts.append((x, y))
        s.line([(px + .1, py + .1) for px, py in pts], mul(c, 1.3), .1); s.line(pts, mul(c, .42), .13)
    def gem(s, x, y, rx, ry, c, glow=True):
        t, rt, bt, l, m = (x, y - ry), (x + rx, y), (x, y + ry), (x - rx, y), (x, y)
        for tri, k in (((t, rt, m), 1.05), ((rt, bt, m), .72), ((bt, l, m), .9), ((l, t, m), 1.45)): s.poly(list(tri), mul(c, k), glow)
    def spike(s, x, y, w, h, c, glow=False):
        s.poly([(x - w / 2, y), (x, y - h), (x, y)], mul(c, 1.3), glow); s.poly([(x, y - h), (x + w / 2, y), (x, y)], mul(c, .68), glow)
    def tufts(s, c, sz=1.3):
        """Пряди меха: ряды острых клиньев, нижние накрывают верхние."""
        s.rect(0, 0, s.w, s.h, mul(c, .6))
        y = -sz * .6; row = 0
        while y < s.h:
            x = -sz * (.3 + .5 * (row % 2))
            while x < s.w + sz:
                k = s.r.uniform(.86, 1.16); tip = y + sz * s.r.uniform(1.25, 1.75); tx = x + sz * s.r.uniform(.3, .7)
                s.poly([(x, y), (x + sz * .55, y), (tx, tip)], mul(c, k * 1.18)); s.poly([(x + sz * .55, y), (x + sz * 1.05, y), (tx, tip)], mul(c, k * .82))
                x += sz * .9
            y += sz * .85; row += 1
    def facets(s, c, sz=2.0, var=.3):
        """Крупные гранёные осколки с резкими краями."""
        nx, ny = max(1, round(s.w / sz)), max(1, round(s.h / sz)); r = s.r
        P = [[(i * s.w / nx + (r.uniform(-.3, .3) * sz if 0 < i < nx else 0), j * s.h / ny + (r.uniform(-.3, .3) * sz if 0 < j < ny else 0)) for i in range(nx + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for i in range(nx):
                a, b, cc, d = P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]
                for tri in (((a, b, d), (b, cc, d)) if (i + j) % 2 else ((a, b, cc), (a, cc, d))):
                    s.poly(list(tri), mul(c, 1 + r.uniform(-var, var)))
                    s.line(list(tri) + [tri[0]], mul(c, .66), .09)
                s.line([a, b], mul(c, 1.3), .09)
    def done(s):
        sz = (s.w * R, s.h * R)
        a = s.im.convert('RGBa').resize(sz, Image.LANCZOS).convert('RGBA'); g = s.gl.convert('RGBa').resize(sz, Image.BOX).convert('RGBA')
        return a, g

def assemble(W, H, faces, draw, name, suffix):
    """faces: список (грань, ключ); draw(F, ключ) рисует одну грань."""
    det = Image.new('RGBA', (W * R, H * R)); glow = det.copy(); uniq = {}
    for f, key in faces: uniq.setdefault(f[0], (f, key))
    for (u, v, w, h), (f, key) in uniq.items():
        c = F(int(w), int(h), seed=u * 131 + v * 7 + 3); draw(c, key)
        a, g = c.done(); det.paste(a, (u * R, v * R)); glow.paste(g, (u * R, v * R))
    d = np.array(det, float) / 255
    img, _ = hp.paint([f for f, _ in uniq.values()], W, H, R, {'b': ((128, 128, 128), 'soft', False)}, d[..., :3])
    img = np.array(img); ga = np.array(glow, float) / 255
    a = ga[..., 3:]; img[..., :3] = (img[..., :3] * (1 - a) + ga[..., :3] * 255 * a + .5).astype(np.uint8)   # светящееся не темнеет
    img[..., 3] = np.where(d[..., 3] > .5, 255, 0)
    Image.fromarray(img, 'RGBA').save(T + name + '.png'); glow.save(T + name + suffix + '.png')

SIDES = ('north', 'south', 'west', 'east', 'up', 'down')

# ---------------- квантовые мобы ----------------
CYAN, VIO, WHITE, DARK = (80, 240, 232), (178, 106, 255), (225, 255, 252), (18, 12, 40)

def zombie(f, key):
    part, side = key; w, h = f.w, f.h
    skin, cloth, pants, gold = (66, 158, 154), (86, 66, 164), (50, 62, 108), (220, 168, 70)
    if part == 'head':
        f.rect(0, 0, w, h, skin)
        if side == 'north':
            f.plate(.2, .2, 7.6, 2.6, skin); f.poly([(.3, 2.6), (3.6, 3.1), (4.4, 3.1), (7.7, 2.6), (7.7, 3.2), (4.4, 3.7), (3.6, 3.7), (.3, 3.2)], mul(skin, .55))
            for x in (.8, 4.9):
                f.rect(x, 3.3, 2.3, 1.7, DARK); f.gem(x + 1.15, 4.15, 1.0, .65, CYAN); f.rect(x + .95, 3.9, .4, .4, WHITE, True)
            f.poly([(3.6, 3.9), (4.4, 3.9), (4.7, 5.5), (3.3, 5.5)], mul(skin, .9)); f.line([(3.3, 5.55), (4.7, 5.55)], mul(skin, .5), .18)
            f.poly([(1.6, 6.2), (6.4, 6.0), (6.0, 7.4), (2.1, 7.5)], DARK)
            for i, x in enumerate((1.9, 3.0, 4.1, 5.2)): f.poly([(x, 6.15), (x + .8, 6.12), (x + .4, 6.9 if i % 2 else 6.7)], (226, 238, 236))
            for x in (2.5, 3.9, 5.0): f.poly([(x, 7.45), (x + .6, 7.45), (x + .3, 6.9)], (206, 220, 222))
            f.line([(6.7, .2), (6.0, 1.5), (6.6, 2.2), (5.9, 3.2)], CYAN, .22, True)
        else:
            f.plate(.2, .2, 7.6, 4.4 if side != 'up' else 7.6, skin)
            if side != 'up' and side != 'down': f.plate(.3, 4.7, 3.6, 3.1, mul(skin, .9)); f.plate(4.1, 4.7, 3.6, 3.1, mul(skin, .9))
            f.crack(1.5, 1, 1.0, 5, skin)
            if side in ('up', 'east'):
                for x, y, s_, c in ((5.3, 4.2, 2.6, CYAN), (6.5, 4.8, 1.9, CYAN), (4.3, 4.9, 1.5, VIO)): f.spike(x, y, s_ * .5, s_, c, True)
            if side in ('east', 'west'): f.plate(3.0, 3.4, 2, 2.4, mul(skin, 1.08)); f.rect(3.6, 4.1, .8, 1.1, mul(skin, .5))
    elif part == 'body':
        f.rect(0, 0, w, h, cloth)
        if side in ('up', 'down'): f.plate(.1, .1, w - .2, h - .2, cloth); return
        half = w / 2
        f.plate(.1, .2, half - .2, 4.6, cloth); f.plate(half + .1, .2, half - .2, 4.6, cloth)
        f.plate(.4, 5.0, w - .8, 2.3, mul(cloth, .86)); f.plate(.6, 7.4, w - 1.2, 2.2, mul(cloth, .78))
        f.rect(0, 9.7, w, 1.4, mul(gold, .62)); f.plate(0, 9.8, w, 1.2, gold, .2, .1)
        f.plate(0, 11.1, w, .9, pants, .15, .1)
        if side == 'north':
            f.poly([(2.2, 0), (5.8, 0), (4, 2.2)], mul(skin, .7)); f.poly([(2.6, 0), (5.4, 0), (4, 1.7)], skin)
            f.line([(2.0, 0), (4, 2.45), (6.0, 0)], gold, .3)
            f.gem(4, 4.4, 2.0, 2.2, mul(gold, .9), False); f.gem(4, 4.4, 1.35, 1.55, CYAN); f.rect(3.55, 3.7, .45, .45, WHITE, True)
            f.line([(.9, 6.2), (2.3, 5.6), (2.6, 4.4)], CYAN, .18, True); f.line([(7.1, 6.2), (5.7, 5.6), (5.4, 4.4)], CYAN, .18, True)
            f.plate(3.3, 9.6, 1.4, 1.6, mul(gold, 1.2), .2)
        if side == 'south':
            for x, y, s_, c in ((4, 5.5, 4.2, CYAN), (2.4, 6.0, 2.8, VIO), (5.6, 6.2, 3.0, CYAN)): f.spike(x, y, 1.3, s_, c, True)
    elif part == 'arm':
        if side == 'up': f.plate(0, 0, w, h, cloth); return
        if side == 'down': f.plate(0, 0, w, h, mul(skin, .85)); return
        f.rect(0, 0, w, h, skin)
        f.plate(.05, 4.2, 3.9, 4.2, skin); f.plate(.05, 8.5, 3.9, 1.7, mul(skin, .84))
        f.rect(0, 10.2, 4, 1.8, mul(skin, .5))
        for x in (.1, 1.4, 2.7): f.plate(x, 10.2, 1.2, 1.8, skin, .18, .25)
        f.poly([(0, 0), (4, 0), (4, 4.2), (3.2, 5.2), (2.4, 4.1), (1.6, 5.0), (.8, 4.0), (0, 4.9)], cloth)
        f.line([(0, 4.9), (.8, 4.0), (1.6, 5.0), (2.4, 4.1), (3.2, 5.2), (4, 4.2)], mul(cloth, .5), .2)
        f.plate(.1, .1, 3.8, 2.8, mul(cloth, 1.12)); f.line([(.3, 3.3), (3.7, 3.3)], gold, .3)
        f.line([(1.3, 5.5), (2.4, 6.6), (1.8, 7.6), (2.7, 9.4)], CYAN, .18, True)
    else:
        if side == 'up': f.plate(0, 0, w, h, pants); return
        if side == 'down': f.plate(0, 0, w, h, (34, 28, 62)); return
        f.rect(0, 0, w, h, pants)
        f.plate(.05, .1, 3.9, 4.6, pants); f.plate(.4, 4.7, 3.2, 2.2, (104, 90, 176), .25, .7); f.plate(.05, 6.9, 3.9, 2.0, mul(pants, .9))
        f.plate(0, 8.8, 4, 3.2, (56, 42, 90), .3); f.line([(0, 9.7), (4, 9.7)], gold, .25); f.rect(0, 11.3, 4, .7, (26, 18, 46))
        if side == 'north': f.gem(2, 5.8, .6, .75, CYAN)

def skeleton(f, key):
    part, side = key; w, h = f.w, f.h
    bone = (208, 202, 236)
    if part == 'head':
        f.rect(0, 0, w, h, bone)
        if side == 'north':
            f.plate(.15, .15, 7.7, 3.0, bone)
            for x, sx in ((.7, 1), (4.5, -1)):
                f.poly([(x, 3.0), (x + 2.8, 3.0), (x + 3.0, 4.0), (x + 2.3, 5.2), (x + .5, 5.2), (x - .2, 4.0)], mul(bone, .5))
                f.poly([(x + .25, 3.2), (x + 2.55, 3.2), (x + 2.7, 4.0), (x + 2.15, 4.95), (x + .65, 4.95), (x + .1, 4.0)], DARK)
                f.gem(x + 1.4, 4.15, .7, .75, CYAN); f.rect(x + 1.2, 3.9, .35, .35, WHITE, True)
            f.poly([(4, 4.6), (4.6, 5.7), (3.4, 5.7)], DARK)
            f.rect(1.2, 6.0, 5.6, 1.7, DARK)
            for i in range(6):
                f.plate(1.3 + i * .9, 6.0, .85, .95, mul(bone, 1.06), .14, .2); f.plate(1.3 + i * .9, 7.0, .85, .75, mul(bone, .9), .14, .2)
            f.crack(4.2, .3, 1.7, 3, bone); f.gem(4, 1.6, .55, .8, VIO)
        else:
            f.plate(.15, .15, 7.7, 5.6 if side != 'up' else 7.7, bone)
            if side not in ('up', 'down'): f.plate(.6, 5.9, 3.0, 1.9, mul(bone, .9)); f.plate(4.4, 5.9, 3.0, 1.9, mul(bone, .9))
            f.crack(5.5, .6, 2.2, 5, bone); f.crack(1.0, 3.5, .2, 3, bone)
            if side == 'up':
                for x, y, s_, c in ((2.6, 5.4, 2.8, CYAN), (4.1, 6.0, 2.0, VIO), (1.6, 6.2, 1.6, CYAN)): f.spike(x, y, s_ * .5, s_, c, True)
    elif part == 'body':
        if side in ('up', 'down'): f.plate(0, 0, w, h, bone); return
        f.rect(0, 0, w, h, (30, 20, 62))
        f.plate(0, 0, w, 1.2, bone, .2)
        for i, y in enumerate((1.7, 3.5, 5.3, 7.1)):
            s_ = i * .22
            f.plate(.15 + s_, y, w / 2 - .5 - s_, 1.15, bone, .22, .5); f.plate(w / 2 + .35, y, w / 2 - .5 - s_, 1.15, bone, .22, .5)
        for i in range(6): f.plate(w / 2 - .75, 1.0 + i * 1.45, 1.5, 1.35, mul(bone, .94), .2, .35)
        f.plate(.3, 9.6, w - .6, 2.4, bone, .3, .9); f.rect(1.3, 10.5, 1.4, 1.0, (30, 20, 62)); f.rect(w - 2.7, 10.5, 1.4, 1.0, (30, 20, 62))
        if side == 'north': f.gem(w / 2, 4.2, 1.35, 1.7, CYAN); f.rect(w / 2 - .45, 3.4, .4, .4, WHITE, True)
    else:
        if side in ('up', 'down'): f.plate(0, 0, w, h, bone); return
        f.rect(0, 0, w, h, mul(bone, .55))
        f.plate(0, 0, 2, 1.6, mul(bone, 1.08), .2, .5); f.plate(.25, 1.5, 1.5, 3.6, bone, .2); f.plate(0, 4.9, 2, 1.0, mul(bone, 1.08), .18, .4)
        f.rect(.2, 5.9, 1.6, .5, VIO, True); f.plate(0, 6.4, 2, 1.0, mul(bone, 1.08), .18, .4); f.plate(.25, 7.3, 1.5, 3.2, bone, .2)
        f.plate(0, 10.4, 2, 1.6, mul(bone, 1.04), .2, .4); f.line([(1, 11.0), (1, 12)], mul(bone, .45), .14)

def creeper(f, key):
    part, side = key; w, h = f.w, f.h
    skin = (52, 150, 158)
    f.facets(skin if side != 'down' else mul(skin, .75), 2.0, .24)
    for _ in range(max(1, w * h // 22)):
        x, y = f.r.uniform(.3, w - 1.5), f.r.uniform(.3, h - 1.5); a = f.r.uniform(1.0, 1.9); c = f.r.choice(((106, 70, 176), (38, 84, 118), (112, 214, 196)))
        f.poly([(x, y + a * .3), (x + a * .6, y), (x + a, y + a * .6), (x + a * .35, y + a)], c)
        f.line([(x, y + a * .3), (x + a * .6, y), (x + a, y + a * .6)], mul(c, 1.35), .1)
    if part == 'head' and side == 'north':
        face = [[(.9, 2.0), (3.1, 2.3), (2.9, 4.0), (1.1, 3.8)], [(7.1, 2.0), (4.9, 2.3), (5.1, 4.0), (6.9, 3.8)],
                [(3.1, 3.9), (4.9, 3.9), (5.0, 4.8), (6.2, 5.2), (6.1, 7.8), (4.9, 7.5), (4.9, 6.9), (3.1, 6.9), (3.1, 7.5), (1.9, 7.8), (1.8, 5.2), (3.0, 4.8)]]
        for p in face:
            f.line(p + [p[0]], mul(skin, 1.4), .45); f.line(p + [p[0]], mul(skin, .45), .24); f.poly(p, DARK)
        for x in (2.1, 5.9): f.gem(x, 3.1, .75, .6, CYAN); f.rect(x - .2, 2.85, .3, .3, WHITE, True)
    if part == 'head' and side == 'up':
        for x, y, s_, c in ((4, 5.0, 3.6, CYAN), (2.6, 5.8, 2.4, VIO), (5.6, 5.6, 2.6, CYAN), (4.6, 6.8, 1.8, VIO)): f.spike(x, y, s_ * .45, s_, c, True)
    if part == 'body' and side in ('north', 'south'):
        f.gem(4, 5.2, 2.3, 2.8, (38, 30, 82), False); f.gem(4, 5.2, 1.6, 2.1, VIO); f.rect(3.45, 4.2, .5, .5, WHITE, True)
        for p in ([(4, 2.4), (4, .2)], [(2.4, 6.4), (.3, 9), (1.2, 11.8)], [(5.6, 6.4), (7.7, 9), (6.8, 11.8)]): f.line(p, VIO, .2, True)
    if part == 'foot' and side not in ('up', 'down'):
        f.plate(0, 3.6, 4, 2.4, (48, 40, 92), .3); f.line([(0, 3.4), (4, 3.4)], CYAN, .2, True)
        for x in (.6, 2.0, 3.4): f.poly([(x - .5, 6), (x, 4.6), (x + .5, 6)], (222, 240, 238))

def silverfish(f, key):
    part, side = key; w, h = f.w, f.h
    plate = (104, 168, 214)
    if part.startswith('fin'):
        if side in ('up', 'down'): return
        n = max(1, int(w // 2))
        for i in range(n):
            x = (i + .5) * w / n; top = f.r.uniform(.56, .72) * h
            f.spike(x, h, min(w / n * .9, 1.5), top, CYAN if i % 2 == 0 else VIO, True)
        return
    i = int(part[3:])
    if side in ('north', 'south'):
        f.rect(0, 0, w, h, mul(plate, .7)); f.plate(0, 0, w, h, mul(plate, .9), .2, .5)
        if i == 0 and side == 'north':
            f.rect(.15, .25, .9, .8, DARK); f.rect(w - 1.05, .25, .9, .8, DARK)
            f.rect(.3, .35, .6, .55, WHITE, True); f.rect(w - .9, .35, .6, .55, WHITE, True)
            f.spike(w * .32, h, .5, .8, (228, 240, 244)); f.spike(w * .68, h, .5, .8, (228, 240, 244))
        return
    if side == 'down': f.facets(mul(plate, .65), 1.0, .15); return
    f.rect(0, 0, w, h, mul(plate, .5))
    if side == 'up':
        f.plate(0, 0, w, h, plate, .22, .5)
        f.line([(w / 2, 0), (w / 2, h)], mul(plate, .45), .7); f.gem(w / 2, h / 2, .42, min(.9, h / 2), CYAN)
    else:
        f.plate(0, 0, w, h * .62, mul(plate, 1.08), .2, .4); f.plate(0, h * .58, w, h * .42, mul(plate, .76), .16, .3)
        for x in np.arange(.5, w, 1.0): f.poly([(x - .3, h), (x, h - .55), (x + .3, h)], (30, 44, 90))

def quantum(name, parts, names, draw, H):
    faces = []
    for p, part in zip(parts, names):
        x, y, z, w, h, d = p['cubes'][0][:6]
        cs = [hd_mobs.posed(parts, p, v) for v in hp.corners(x, y, z, w, h, d)]
        faces += [(f, (part, s)) for f, s in zip(hp.boxfaces(cs, p['uv'][0], (w, h, d), 'b', part.startswith('fin')), SIDES)]
    assemble(64, H, faces, draw, name, '_eyes')
    return faces

FINS = (((20, 0), (10, 8, 3), 2, -3), ((20, 11), (6, 4, 3), 4, 0), ((20, 18), (6, 5, 2), 1, -2))

def fins():
    out = []
    z0 = [-7]
    for _, (w, h, d) in q.SEG: z0.append(z0[-1] + d)
    for k, (uv, (w, h, d), seg, dx) in enumerate(FINS):
        ph = q.SEG[seg][1][1]
        out.append({'name': 'fin%d' % k, 'pivot': (0, 24 - h, z0[seg]), 'rot': (0, 0, 0), 'anim': {}, 'cubes': [(-w / 2, 0, 0, w, h, d, 'stone')], 'uv': [uv]})
    return out

# ---------------- зверь и око бездны ----------------
def abyss_draw(f, key):
    mat, side, box = key; w, h = f.w, f.h; base = mobs.MAT[mat]
    big = min(w, h) >= 4
    if mat in ('fur', 'fur_d'):
        c = mul(base, 1.08); f.tufts(c, 1.45 if big else 1.1)
        if side == 'up' and big:
            for i in range(int(h // 2.2)): f.plate(w * .3, .2 + i * 2.2, w * .4, 1.9, (124, 104, 190), .22, .6)
        if side in ('east', 'west') and w >= 8 and h >= 7:
            for i, x in enumerate((w * .25, w * .48, w * .71)): f.line([(x, h * .2), (x - .7, h * .45), (x + .1, h * .7)], (96, 226, 236), .28, True)
    elif mat == 'crystal':
        f.rect(0, 0, w, h, base)
        f.poly([(0, 0), (w * .55, 0), (0, h * .8)], mul(base, 1.4), True); f.poly([(w, h * .2), (w, h), (w * .25, h)], mul(base, .66), True)
        f.poly([(w * .55, 0), (w, 0), (w, h * .2), (w * .25, h), (0, h), (0, h * .8)], base, True)
        f.line([(w * .55, 0), (0, h * .8)], WHITE, .16, True); f.line([(w, h * .2), (w * .25, h)], mul(base, 1.45), .12, True)
        f.line([(0, 0), (w, 0), (w, h), (0, h), (0, 0)], mul(base, 1.25), .18, True)
    elif mat == 'turf':
        f.rect(0, 0, w, h, base)
        y = 0
        while y < h:
            f.plate(0, y, w, min(1.15, h - y), base, .2, .25); y += 1.1
    elif mat == 'tooth':
        f.rect(0, 0, w, h, base)
        f.poly([(w * .5, 0), (w, 0), (w, h), (w * .5, h)], mul(base, .78)); f.line([(w * .25, 0), (w * .25, h)], WHITE, .18)
    elif mat == 'eye':
        f.rect(0, 0, w, h, base, True); f.rect(w * .12, h * .12, w * .34, h * .34, (255, 255, 255), True)
        f.line([(0, h), (w, h), (w, 0)], mul(base, .68), .3, True)
    elif mat == 'pupil':
        f.rect(0, 0, w, h, base); f.rect(w * .15, h * .1, w * .3, h * .12, (240, 220, 255), True)
    elif mat == 'core':
        f.rect(0, 0, w, h, mul(base, .5), True)
        if side == 'north' and big:
            cx, cy, r = w / 2, h / 2, min(w, h) / 2
            ring = lambda rr, c: f.poly([(cx + math.cos(a) * rr, cy + math.sin(a) * rr) for a in np.linspace(0, 2 * math.pi, 48)], c, True)
            ring(r * 1.02, mul(base, .55)); ring(r * .9, mul(base, .95)); 
            for i in range(20):
                a = i * math.pi / 10
                f.line([(cx + math.cos(a) * r * .3, cy + math.sin(a) * r * .3), (cx + math.cos(a) * r * .86, cy + math.sin(a) * r * .86)], mul(base, 1.45 if i % 2 else .66), .2, True)
            ring(r * .42, mul(base, .5)); ring(r * .3, (255, 224, 250))
    elif mat == 'white':
        f.rect(0, 0, w, h, base)
        f.facets(base, 3.4, .07)
        for x0, y0, a in ((0, h * .25, .1), (0, h * .7, -.2), (w, h * .3, 3.0), (w, h * .72, 3.4), (w * .3, 0, 1.6), (w * .7, h, -1.6)):
            x, y = x0, y0; pts = [(x, y)]
            for _ in range(5):
                a += f.r.uniform(-.7, .7); x += math.cos(a) * .95; y += math.sin(a) * .95; pts.append((x, y))
            f.line(pts, (196, 62, 140), .22); f.line([pts[2], (pts[2][0] + math.cos(a + 1) * 1.3, pts[2][1] + math.sin(a + 1) * 1.3)], (196, 62, 140), .13)
    else:   # flesh, flesh_d: сегменты кожи
        f.rect(0, 0, w, h, mul(base, .55))
        if h >= w * 1.3:
            y = 0
            while y < h - .2:
                f.plate(0, y, w, min(1.6, h - y), base, .28, .5); y += 1.55
        elif w > h:
            n = max(1, round(w / 3))
            for i in range(n): f.plate(i * w / n, 0, w / n, h, base, .3, .6)
        else: f.plate(0, 0, w, h, base, .3, .6)
        if side == 'north' and w >= 12: f.line([(.4, h - .5), (w - .4, h - .5)], (236, 110, 190), .25, True)

def abyss(name):
    cls, parts = mobs.MOBS[name]; uv, W = mobs.pack(parts); faces = []; i = 0
    for p in parts:
        for c in p['cubes']:
            cs = [hd_mobs.posed(parts, p, v) for v in hp.corners(*c[:6])]
            faces += [(f, (c[6], s, i)) for f, s in zip(hp.boxfaces(cs, uv[i], tuple(math.ceil(v) for v in c[3:6]), 'b'), SIDES)]; i += 1
    assemble(W, W, faces, abyss_draw, name, '_glow')

if __name__ == '__main__':
    abyss('abyss_hound'); abyss('abyss_eye')
    quantum('quantum_zombie', q.zm, ('head', 'body', 'arm', 'arm', 'leg', 'leg'), zombie, 64)
    quantum('quantum_skeleton', q.sk, ('head', 'body', 'arm', 'arm', 'leg', 'leg'), skeleton, 32)
    quantum('quantum_creeper', q.cr, ('head', 'body', 'foot', 'foot', 'foot', 'foot'), creeper, 32)
    quantum('quantum_silverfish', q.sf + fins(), ['seg%d' % i for i in range(7)] + ['fin0', 'fin1', 'fin2'], silverfish, 32)
    print('ok')
