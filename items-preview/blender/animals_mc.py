"""Животные бездны: подробные гладкие текстуры (пряди меха, шерсть кольцами, перья) без треугольников и граней."""
import math, random
from PIL import Image
import crisp, hd_mobs, hdpaint as hp
mul, F = crisp.mul, crisp.F

def ell(f, x, y, w, h, c):
    for im, col in ((f.d, c + (255,)), (f.g, (0, 0, 0, 0))):
        im.ellipse([x * crisp.K, y * crisp.K, (x + w) * crisp.K, (y + h) * crisp.K], fill=col)

def fur(f, c, sz=2.0, var=.3):
    """Мех: мягкие пятна тона и сверху короткие округлые пряди."""
    r = f.r
    if c == (232, 224, 248): return wool(f, c)
    f.rect(0, 0, f.w, f.h, c)
    for _ in range(int(f.w * f.h / 3) + 2):
        a = r.uniform(1.2, 2.6); ell(f, r.uniform(-1, f.w), r.uniform(-1, f.h), a, a * r.uniform(.7, 1.3), mul(c, r.uniform(.94, 1.06)))
    y = -.4
    while y < f.h:
        x = r.uniform(0, .5)
        while x < f.w:
            a, b = x + r.uniform(-.2, .2), y + r.uniform(-.25, .25); n = r.uniform(.55, .95)
            f.line([(a, b), (a + r.uniform(-.12, .12), b + n)], mul(c, r.choice((.84, .88, 1.12, 1.18))), .17)
            x += .62
        y += .72

def wool(f, c):
    """Овечья шерсть: круглые завитки со светлым верхом."""
    r = f.r; f.rect(0, 0, f.w, f.h, mul(c, .84))
    y, row = -.6, 0
    while y < f.h + .4:
        x = -.8 + .8 * (row % 2)
        while x < f.w + .4:
            a = r.uniform(1.6, 2.0); px, py = x + r.uniform(-.2, .2), y + r.uniform(-.2, .2)
            ell(f, px, py, a, a, mul(c, .9)); ell(f, px + .05, py, a * .9, a * .84, mul(c, r.uniform(.98, 1.04))); ell(f, px + a * .2, py + a * .1, a * .46, a * .34, mul(c, 1.1))
            x += 1.35
        y += 1.1; row += 1

def feathers(f, c, sz=1.3):
    """Перья: ряды круглых чешуек, нижние накрывают верхние."""
    r = f.r; f.rect(0, 0, f.w, f.h, mul(c, .9))
    y, row = f.h, 0
    while y > -sz:
        x = -sz * .5 * (row % 2)
        while x < f.w:
            ell(f, x - .06, y - .7, sz * 1.08, sz * 1.45, mul(c, .8)); ell(f, x, y - .75, sz * .96, sz * 1.36, mul(c, r.uniform(.96, 1.05)))
            f.line([(x + sz * .48, y - .55), (x + sz * .48, y + .35)], mul(c, 1.12), .12)
            x += sz
        y -= sz * .72; row += 1

def spots(f, c, n):
    """Округлые пятна из нескольких кругов."""
    r = f.r
    for _ in range(n):
        x, y = r.uniform(.2, max(.3, f.w - 2.2)), r.uniform(.2, max(.3, f.h - 2.2)); a = r.uniform(1.2, 2.0)
        parts = [(x, y, a), (x + a * .5, y + r.uniform(-.2, .5), a * .75), (x + r.uniform(0, .5), y + a * .55, a * .65)]
        for px, py, s in parts: ell(f, px - .14, py - .14, s + .28, s + .28, mul(c, .74))
        for px, py, s in parts: ell(f, px, py, s, s, c)
        ell(f, x + a * .25, y + a * .18, a * .5, a * .3, mul(c, 1.14))

def bump(f, x, y, w, h, c, glow=False):
    ell(f, x - w / 2 - .1, y - h - .1, w + .2, h + .2, mul(c, .65)); ell(f, x - w / 2, y - h, w, h, c); ell(f, x - w * .3, y - h * .85, w * .4, h * .35, mul(c, 1.25))

src = open('/home/claude/work/sc/world.py').read()
ns = {'crisp': crisp, 'hd_mobs': hd_mobs, 'hp': hp, 'math': math, 'spots': spots, 'ell': ell}
first = src[src.index('# ---------- животные: чёткие'):src.index('# ---------- ещё животные')].replace("print('world ok')", '')
first = first.replace('def spots(f, c, n):', 'def _old_spots(f, c, n):')
first = first.replace("f.poly([(2.4, 4.3), (3.6, 4.3), (3, 5.1)], (236, 150, 200))", "ell(f, 2.4, 4.3, 1.2, .8, (236, 150, 200))")
a = src.index('# ---------- ещё животные')
second = src[a:src.index("for n, ru, en in (('abyss_horse'", a)]
second = second.replace("f.poly([(0, f.h), (0, 3.4), (3, f.h - 1.4)], white); f.poly([(f.w, f.h), (f.w, 3.4), (f.w - 3, f.h - 1.4)], white)",
                        "ell(f, -1.2, f.h - 2.4, 4, 3.4, white); ell(f, f.w - 2.8, f.h - 2.4, 4, 3.4, white)")
# у лисы белое только на брюхе (грань north повёрнутого тела); спина рыжая, как весь мех
old = F.facets, F.tufts, F.spike
F.facets, F.tufts, F.spike = fur, feathers, bump
try:
    exec(first, ns); exec(second, ns)
finally:
    F.facets, F.tufts, F.spike = old
print('animals hq ok')
