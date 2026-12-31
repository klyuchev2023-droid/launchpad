"""Животные бездны: обычная пиксельная шерсть, как в Майнкрафте (1 пиксель на единицу модели), без граней и треугольников."""
import math, random
from PIL import Image
import crisp, hd_mobs, hdpaint as hp
A = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/'
got = {}
_real = crisp.assemble
crisp.assemble = lambda W, H, faces, draw, name, suffix: got.__setitem__(name, (W, H, faces))
src = open('/home/claude/work/sc/world.py').read()
ns = {'crisp': crisp, 'hd_mobs': hd_mobs, 'hp': hp, 'math': math}
a = src.index('# ---------- животные: чёткие'); b = src.index('# ---------- ещё животные')
exec(src[a:b].replace("print('world ok')", ''), ns)
a = b; b = src.index("for n, ru, en in (('abyss_horse'", a)
exec(src[a:b], ns)
crisp.assemble = _real

def k(c, m): return tuple(max(0, min(255, int(v * m))) for v in c)

class Face:
    def __init__(s, w, h, seed):
        s.w, s.h = w, h; s.r = random.Random(seed); s.im = Image.new('RGBA', (w, h))
    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((x, y), c + (255,))
    def rect(s, x, y, w, h, c):
        for i in range(x, x + w):
            for j in range(y, y + h): s.px(i, j, c)
    def fur(s, c, x=0, y=0, w=None, h=None):
        w, h = s.w if w is None else w, s.h if h is None else h
        for i in range(x, x + w):
            for j in range(y, y + h): s.px(i, j, k(c, s.r.choice((.93, .96, 1, 1, 1, 1.05))))
    def patches(s, c, n):
        for _ in range(n):
            x, y = s.r.randrange(s.w), s.r.randrange(s.h)
            for _ in range(s.r.randint(4, 9)):
                s.px(x, y, k(c, s.r.choice((.95, 1, 1.04))))
                dx, dy = s.r.choice(((1, 0), (-1, 0), (0, 1), (0, -1))); x = max(0, min(s.w - 1, x + dx)); y = max(0, min(s.h - 1, y + dy))
    def shade_bottom(s):
        for i in range(s.w):
            p = s.im.getpixel((i, s.h - 1))
            if p[3]: s.px(i, s.h - 1, k(p[:3], .9))
    def eye(s, x, y, iris, left):
        s.px(x if left else x + 1, y, (244, 248, 250)); s.px(x + 1 if left else x, y, iris)
    def eyes(s, y, iris, inset=0):
        s.eye(inset, y, iris, True); s.eye(s.w - 2 - inset, y, iris, False)
    def hoof(s, side, c, n=2):
        if side in ('north', 'south', 'west', 'east'): s.fur(c, 0, s.h - n, s.w, n)
        if side == 'down': s.fur(c)

DARK = (24, 28, 44)
SIDE = ('north', 'south', 'west', 'east')

def cow(f, p, side):
    hide, patch = (72, 84, 140), (110, 224, 156)
    if p.startswith('horn'): f.fur((232, 228, 204)); return
    if p == 'udder': f.fur((226, 140, 194)); return
    f.fur(hide)
    if p == 'head':
        if side == 'north':
            f.rect(3, 0, 2, 3, (222, 234, 240)); f.eyes(3, DARK)
            f.fur((214, 168, 204), 1, 5, 6, 3); f.px(2, 6, (84, 46, 86)); f.px(5, 6, (84, 46, 86))
        else: f.patches(patch, 1)
    elif p == 'body': f.patches(patch, 5 if f.w * f.h > 100 else 3)
    else: f.patches(patch, 1); f.hoof(side, (44, 40, 66))

def pig(f, p, side):
    skin = (228, 132, 200)
    if p == 'snout':
        f.fur((244, 164, 220))
        if side == 'north': f.px(0, 1, (112, 48, 112)); f.px(f.w - 1, 1, (112, 48, 112))
        return
    f.fur(skin)
    if p == 'head':
        if side == 'north': f.eyes(3, DARK)
        if side == 'up': f.patches((112, 232, 214), 2)
    elif p == 'body':
        if side == 'north': f.patches((182, 96, 186), 3)
    else: f.hoof(side, (130, 68, 132), 1)

def sheep(f, p, side):
    wool, face = (232, 228, 246), (150, 130, 188)
    f.fur(wool)
    if p == 'head':
        if side == 'north':
            f.fur(face, 1, 1, f.w - 2, f.h - 1); f.eyes(2, DARK); f.rect(2, 4, 2, 1, (232, 150, 198))
        elif side in ('west', 'east'): f.fur(face, 0 if side == 'east' else f.w - 2, 1, 2, 3)
    elif p.startswith('leg'): f.fur(face, 0, f.h // 2, f.w, f.h - f.h // 2); f.hoof(side, (70, 58, 100))

def chicken(f, p, side):
    feather, leg = (220, 248, 234), (242, 188, 66)
    if p == 'beak': f.fur(leg); return
    if p == 'wattle': f.fur((220, 76, 148)); return
    if p.startswith('leg'):
        if side in ('up', 'down'): f.fur(leg)
        else: f.rect(1, 0, 1, f.h, leg); f.rect(0, f.h - 1, f.w, 1, leg)
        return
    f.fur(feather)
    if p == 'head':
        if side == 'north': f.px(0, 1, DARK); f.px(f.w - 1, 1, DARK)
        if side in ('west', 'east'): f.px(1, 1, DARK)
        if side == 'up': f.fur((116, 226, 180), 1, 0, 2, f.h)
    elif p.startswith('wing') and side in ('west', 'east'): f.fur((150, 222, 190), 0, f.h - 1, f.w, 1)

def horse(f, p, side):
    hide, mane, leather = (96, 190, 164), (230, 250, 242), (130, 84, 52)
    if p.startswith('saddle'):
        f.fur(leather)
        if side in SIDE and f.h > 3: f.rect(0, f.h - 2, f.w, 1, (222, 176, 66))
        return
    if p in ('mane', 'tail'): f.fur(mane); return
    f.fur(hide)
    if p == 'head' and side in ('west', 'east'):
        x = f.w - 4 if side == 'west' else 2
        f.eye(x, 1, DARK, side == 'west')
    elif p == 'mouth':
        if side == 'north': f.px(0, 2, (34, 70, 70)); f.px(f.w - 1, 2, (34, 70, 70))
        f.fur((184, 226, 212), 0, f.h - 2, f.w, 2) if side in SIDE else None
    elif p == 'body' and f.w * f.h > 90: f.patches((196, 240, 224), 5)
    elif p.startswith('leg'): f.fur(mane, 0, f.h - 4, f.w, 2) if side in SIDE else None; f.hoof(side, (48, 62, 80))

def wolf(f, p, side):
    fur, grey = (224, 234, 240), (172, 196, 204)
    f.fur(fur)
    if p == 'head' and side == 'north': f.eyes(2, (30, 150, 130))
    elif p == 'nose':
        if side == 'north': f.rect(0, 0, 3, 1, DARK)
        if side == 'up': f.rect(1, f.h - 1, 1, 1, DARK)
    elif p.startswith('ear') and side == 'north': f.rect(0, f.h - 1, f.w, 1, (86, 176, 160))
    elif p in ('mane', 'body'): f.patches(grey, 2)
    elif p == 'tail': f.fur(grey, 0, 0, f.w, f.h // 3)
    elif p.startswith('leg'): f.hoof(side, grey, 1)

def rabbit(f, p, side):
    fur, white, pink = (176, 226, 152), (240, 250, 232), (232, 130, 190)
    f.fur(fur)
    if p == 'head' and side == 'north': f.px(0, 1, DARK); f.px(f.w - 1, 1, DARK); f.px(2, 2, pink)
    elif p == 'head' and side in ('west', 'east'): f.px(f.w - 2 if side == 'west' else 1, 1, DARK)
    elif p == 'nose': f.rect(0, 0, f.w, f.h, pink)
    elif p.startswith('ear') and side == 'north': f.rect(0 if p == 'ear0' else 1, 1, 1, f.h - 1, pink)
    elif p == 'tail': f.fur(white)

def fox(f, p, side):
    fur, white = (54, 190, 180), (234, 250, 244)
    f.fur(fur)
    if p == 'head' and side == 'north':
        f.fur(white, 0, f.h - 2, f.w, 2); f.eyes(f.h - 3, DARK)
    elif p == 'nose':
        f.fur(white)
        if side in ('north', 'up'): f.rect(1, 0 if side == 'north' else f.h - 1, 2, 1, DARK)
    elif p.startswith('ear'): f.fur((30, 76, 92), 0, 0, f.w, 1) if side == 'north' else None
    elif p == 'body' and side == 'south': f.fur(white, 1, 0, f.w - 2, f.h)
    elif p == 'tail' and side in SIDE: f.fur(white, 0, f.h - 3, f.w, 3)
    elif p == 'tail' and side == 'down': f.fur(white)
    elif p.startswith('leg'): f.hoof(side, (34, 66, 86), 3)

PAINT = dict(cow=cow, pig=pig, sheep=sheep, chicken=chicken, horse=horse, wolf=wolf, rabbit=rabbit, fox=fox)
for name, (W, H, faces) in got.items():
    img = Image.new('RGBA', (W, H)); seen = set()
    for n, (f, (part, side)) in enumerate(faces):
        u, v, w, h = (int(q) for q in f[0])
        if (u, v, w, h) in seen or w < 1 or h < 1: continue
        seen.add((u, v, w, h))
        c = Face(w, h, u * 131 + v * 7 + 3); PAINT[name[6:]](c, part, side)
        if side in SIDE and h > 2: c.shade_bottom()
        img.paste(c.im, (u, v), c.im)
    img.save(A + name + '.png'); Image.new('RGBA', (W, H)).save(A + name + '_glow.png')
print('animals mc ok', sorted(got))
