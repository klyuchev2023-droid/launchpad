"""Новые текстуры квантовых мобов под ванильные модели (развёртка ванильная)."""
import random, math
from PIL import Image, ImageDraw, ImageFont
import mobs
from mobs import faces_uv, frame
T = mobs.T; rnd = random.Random(33)
def c(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
def fill(img, box, face, tones, cluster=2):
    x0, y0, w, h = box; k = {'up': 1.12, 'down': .7, 'north': 1.0, 'south': .88, 'west': .84, 'east': .84}[face]
    for x in range(w):
        y = 0
        while y < h:
            t = rnd.choices(tones, (2, 5, 2)[:len(tones)])[0]
            for _ in range(rnd.randint(1, cluster)):
                if y < h: img.putpixel((x0 + x, y0 + y), tuple(min(255, int(v * k)) for v in t[:3]) + (255,)); y += 1
def put(img, box, pts, col):
    for x, y in pts:
        if 0 <= x < box[2] and 0 <= y < box[3]: img.putpixel((box[0] + x, box[1] + y), col)
CRY = c('7ff6ee'); CRY2 = c('35c2cf'); CRY3 = c('1c7f9c'); GLOWC = c('d8fffb'); VIO = c('b97bff'); VIO2 = c('7a3fd0'); DARK = c('0d0a1c')
def crystals(img, box, n):
    for _ in range(n):
        x, y = rnd.randrange(box[2]), rnd.randrange(box[3]); col = rnd.choice(((CRY, CRY2, CRY3), (CRY, CRY2, CRY3), (VIO, VIO2, c('4b2487'))))
        put(img, box, [(x, y)], col[0]); put(img, box, [(x + 1, y), (x, y + 1)], col[1]); put(img, box, [(x + 1, y + 1), (x, y + 2)], col[2])
def each(u, v, w, h, d): return faces_uv(u, v, w, h, d).items()

def zombie():
    im = Image.new('RGBA', (64, 64)); gl = Image.new('RGBA', (64, 64))
    skin = [c('2f6f74'), c('3d8a8c'), c('52a5a2')]; shirt = [c('2a1f55'), c('3a2c74'), c('4a3a8c')]; pants = [c('161b33'), c('202747'), c('2c355c')]
    for face, b in each(0, 0, 8, 8, 8):
        fill(im, b, face, skin)
        if face == 'north':
            for ex in (1, 5):
                put(im, b, [(ex, 4), (ex + 1, 4)], GLOWC); put(gl, b, [(ex, 4), (ex + 1, 4)], GLOWC)
                put(im, b, [(ex, 3), (ex + 1, 3)], c('163b40')); put(im, b, [(ex, 5)], c('1f5258'))
            put(im, b, [(2, 6), (3, 6), (4, 6), (5, 6)], DARK); put(im, b, [(3, 5), (4, 5)], c('2a6064')); put(im, b, [(2, 6), (4, 6)], c('cfe9ea'))
            put(im, b, [(6, 0), (6, 1), (5, 1), (6, 2)], CRY2); put(im, b, [(6, 0)], CRY)
        if face in ('up', 'east'): crystals(im, b, 3)
    for face, b in each(16, 16, 8, 12, 4):
        fill(im, b, face, shirt)
        if face == 'north':
            put(im, b, [(x, 0) for x in range(2, 6)] + [(3, 1), (4, 1)], skin[1])
            core = [(3, 3), (4, 3), (2, 4), (3, 4), (4, 4), (5, 4), (3, 5), (4, 5)]; put(im, b, core, CRY); put(gl, b, core, CRY)
            put(im, b, [(3, 4)], GLOWC)
            put(im, b, [(x, 10) for x in range(8)], c('b98a3a')); put(im, b, [(3, 10), (4, 10)], c('ffd877'))
        if face == 'south': crystals(im, b, 5)
    for u, v in ((40, 16),):
        for face, b in each(u, v, 4, 12, 4):
            fill(im, b, face, skin)
            x0, y0, w, h = b
            if face not in ('up', 'down'):
                fill(im, (x0, y0, w, 4), face, shirt); put(im, b, [(x, 4 + x % 2) for x in range(w)], shirt[0]); crystals(im, (x0, y0 + 6, w, 5), 1)
    for face, b in each(0, 16, 4, 12, 4):
        fill(im, b, face, pants)
        if face not in ('up', 'down'):
            x0, y0, w, h = b; fill(im, (x0, y0 + 9, w, 3), face, [DARK, c('1a1530'), c('2a2148')]); put(im, b, [(rnd.randrange(4), 5)], skin[1])
    return im, gl

def skeleton():
    im = Image.new('RGBA', (64, 32)); gl = Image.new('RGBA', (64, 32))
    bone = [c('b9b2da'), c('d6d0f0'), c('ece8ff')]
    for face, b in each(0, 0, 8, 8, 8):
        fill(im, b, face, bone)
        if face == 'north':
            for ex in (1, 5):
                put(im, b, [(ex, 3), (ex + 1, 3), (ex, 4), (ex + 1, 4)], DARK)
                put(im, b, [(ex + (0 if ex == 1 else 1), 4)], CRY); put(gl, b, [(ex + (0 if ex == 1 else 1), 4)], CRY)
            put(im, b, [(3, 5), (4, 5)], c('4a3f72')); put(im, b, [(x, 6) for x in range(1, 7)], DARK); put(im, b, [(x, 6) for x in (2, 4, 6)], bone[2])
            put(im, b, [(3, 0), (4, 1), (4, 0)], VIO)
        if face == 'up': crystals(im, b, 4)
    for face, b in each(16, 16, 8, 12, 4):
        x0, y0, w, h = b
        if face in ('up', 'down'): fill(im, b, face, bone); continue
        fill(im, b, face, [c('1a1436'), c('231b48'), c('2d235a')])
        put(im, b, [(x, y) for y in (1, 3, 5, 7) for x in range(w)], bone[1]); put(im, b, [(w // 2 - 1, y) for y in range(12)] + [(w // 2, y) for y in range(12)], bone[0])
        put(im, b, [(x, y) for y in (10, 11) for x in range(w)], bone[0])
        if face == 'north': put(im, b, [(3, 3), (4, 3), (3, 4), (4, 4)], CRY); put(gl, b, [(3, 3), (4, 3), (3, 4), (4, 4)], CRY)
    for u, v in ((40, 16), (0, 16)):
        for face, b in each(u, v, 2, 12, 2):
            fill(im, b, face, bone)
            if face not in ('up', 'down'): put(im, b, [(x, 5) for x in range(2)], VIO2); put(im, b, [(x, 6) for x in range(2)], VIO)
    return im, gl

def creeper():
    im = Image.new('RGBA', (64, 32)); gl = Image.new('RGBA', (64, 32))
    skin = [c('1f5f72'), c('2c8290'), c('44a8a8')]
    def camo(b, face):
        fill(im, b, face, skin, 1)
        for _ in range(max(1, b[2] * b[3] // 9)):
            x, y = rnd.randrange(b[2]), rnd.randrange(b[3]); put(im, b, [(x, y), (x + 1, y), (x, y + 1)], rnd.choice((c('5a2f9e'), c('16314a'), c('74d6c8'))))
    for u, v, w, h, d in ((0, 0, 8, 8, 8), (16, 16, 8, 12, 4), (0, 16, 4, 6, 4)):
        for face, b in each(u, v, w, h, d):
            camo(b, face)
            if (w, h) == (8, 8) and face == 'north':
                f = [(1, 2), (2, 2), (1, 3), (2, 3), (5, 2), (6, 2), (5, 3), (6, 3), (3, 4), (4, 4), (2, 5), (3, 5), (4, 5), (5, 5), (2, 6), (3, 6), (4, 6), (5, 6), (2, 7), (5, 7)]
                put(im, b, f, DARK); put(im, b, [(1, 2), (6, 2)], GLOWC); put(gl, b, [(1, 2), (6, 2)], GLOWC)
            if (w, h) == (8, 12) and face in ('north', 'south'):
                core = [(3, 4), (4, 4), (2, 5), (3, 5), (4, 5), (5, 5), (3, 6), (4, 6)]; put(im, b, core, VIO); put(gl, b, core, VIO); put(im, b, [(3, 5)], GLOWC)
            if (w, h) == (4, 6) and face not in ('up', 'down'): put(im, b, [(x, 5) for x in range(4)], DARK); put(im, b, [(1, 4), (2, 4)], CRY2)
            if face == 'up' and w == 8: crystals(im, b, 4)
    return im, gl

SEG = (((0, 0), (3, 2, 2)), ((0, 4), (4, 3, 2)), ((0, 9), (6, 4, 3)), ((0, 16), (3, 3, 3)), ((0, 22), (2, 2, 3)), ((11, 0), (2, 1, 2)), ((13, 4), (1, 1, 2)))
def silverfish():
    im = Image.new('RGBA', (64, 32)); gl = Image.new('RGBA', (64, 32))
    plate = [c('2b4a78'), c('3f6a9c'), c('5a92bc')]
    for i, ((u, v), (w, h, d)) in enumerate(SEG):
        for face, b in each(u, v, w, h, d):
            fill(im, b, face, plate, 1)
            if face in ('up', 'east', 'west'):
                put(im, b, [(x, b[3] - 1 if face != 'up' else 0) for x in range(b[2])], c('142344'))
                if face == 'up': put(im, b, [(b[2] // 2, y) for y in range(b[3])], CRY2); put(gl, b, [(b[2] // 2, b[3] // 2)], CRY)
            if i == 0 and face == 'north': put(im, b, [(0, 0), (2, 0)], GLOWC); put(gl, b, [(0, 0), (2, 0)], GLOWC)
    for u, v, w, h, d in ((20, 0, 10, 8, 3), (20, 11, 6, 4, 3), (20, 18, 6, 5, 2)):  # гребни
        for face, b in each(u, v, w, h, d):
            for x in range(b[2]):
                top = rnd.choice((0, 1, 2, 3))
                for y in range(min(top, b[3] - 1), b[3]):
                    if (x // 2) % 2 == 0: put(im, b, [(x, y)], (GLOWC, CRY, CRY2, VIO, VIO2)[min(4, (y - top))] if y >= top else CRY)
    return im, gl

def boxes(lst):
    return [{'name': 'b%d' % i, 'pivot': piv, 'rot': ro, 'anim': {}, 'cubes': [cu + ('stone',)], 'uv': [uv]} for i, (piv, ro, cu, uv) in enumerate(lst)]
Z = lambda a: [((0, 0, 0), (0, 0, 0), (-4, -8, -4, 8, 8, 8), (0, 0)), ((0, 0, 0), (0, 0, 0), (-4, 0, -2, 8, 12, 4), (16, 16))]
zm = boxes(Z(0) + [((-5, 2, 0), (-1.5, 0, 0), (-3, -2, -2, 4, 12, 4), (40, 16)), ((5, 2, 0), (-1.5, 0, 0), (-1, -2, -2, 4, 12, 4), (40, 16)),
                   ((-2, 12, 0), (0, 0, 0), (-2, 0, -2, 4, 12, 4), (0, 16)), ((2, 12, 0), (0, 0, 0), (-2, 0, -2, 4, 12, 4), (0, 16))])
sk = boxes(Z(0) + [((-5, 2, 0), (0, 0, 0), (-1, -2, -1, 2, 12, 2), (40, 16)), ((5, 2, 0), (0, 0, 0), (-1, -2, -1, 2, 12, 2), (40, 16)),
                   ((-2, 12, 0), (0, 0, 0), (-1, 0, -1, 2, 12, 2), (0, 16)), ((2, 12, 0), (0, 0, 0), (-1, 0, -1, 2, 12, 2), (0, 16))])
cr = boxes([((0, 6, 0), (0, 0, 0), (-4, -8, -4, 8, 8, 8), (0, 0)), ((0, 6, 0), (0, 0, 0), (-4, 0, -2, 8, 12, 4), (16, 16))] +
           [((x, 18, z), (0, 0, 0), (-2, 0, -2, 4, 6, 4), (0, 16)) for x in (-2, 2) for z in (-4, 4)])
sf = []
z = -7
for (uv, (w, h, d)) in SEG:
    sf.append(((0, 24 - h, z), (0, 0, 0), (-w / 2, 0, 0, w, h, d), uv)); z += d
sf = boxes(sf)

if __name__ == '__main__':
    out = Image.new('RGB', (1280, 400), (58, 40, 108)); d = ImageDraw.Draw(out)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    for i, (name, fn, parts, label, sc) in enumerate((('quantum_zombie', zombie, zm, 'Квантовый зомби', 8.4), ('quantum_skeleton', skeleton, sk, 'Квантовый скелет', 8.4),
                                                      ('quantum_creeper', creeper, cr, 'Квантовый крипер', 9), ('quantum_silverfish', silverfish, sf, 'Квантовая чешуйница', 17))):
        im, gl = fn(); im.save(T + name + '.png'); gl.save(T + name + '_eyes.png')
        out.paste(frame(parts, im, 0, 0, 320, sc), (i * 320, 20)); d.text((i * 320 + 160, 375), label, font=F, fill=(255, 255, 255), anchor='mm')
    out.save('/tmp/claude-0/show/Новые текстуры мобов.png')
