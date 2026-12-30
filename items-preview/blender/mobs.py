"""Мобы бездны: из одного описания получаются Java-модель с анимацией, текстуры и GIF для показа."""
import math, random, re
from PIL import Image, ImageDraw, ImageFont
J = '/home/claude/work/mod/eternalsnow/src/main/java/com/eternalsnow/'
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/'
rnd = random.Random(21)

MAT = {'stone': (104, 92, 158), 'stone_d': (70, 60, 116), 'turf': (150, 104, 226), 'crystal': (96, 220, 232), 'gold': (240, 186, 70),
       'eye': (190, 255, 250), 'core': (255, 150, 245), 'pupil': (30, 8, 48), 'flesh': (126, 62, 150), 'flesh_d': (84, 38, 108),
       'white': (228, 218, 244), 'fur': (66, 52, 112), 'fur_d': (44, 34, 80), 'tooth': (236, 232, 250)}
GLOW = {'eye', 'core', 'crystal'}

def part(name, pivot, cubes, rot=(0, 0, 0), anim=None):
    return {'name': name, 'pivot': pivot, 'cubes': cubes, 'rot': rot, 'anim': anim or {}}

def golem():
    swing = 'cos(limb*0.55)*0.9*dist'
    p = [part('torso', (0, -2, 0), [(-9, -8, -5, 18, 12, 10, 'stone'), (-6, 4, -4, 12, 6, 8, 'stone_d'), (-10, -10, -4, 7, 3, 8, 'turf'), (3, -10, -4, 7, 3, 8, 'turf')],
              anim={'yaw': 'cos(limb*0.55)*0.12*dist'}),
         part('core', (0, -4, -5), [(-3, -3, -2, 6, 6, 2, 'core'), (-4, -4, -1, 8, 1, 1, 'gold'), (-4, 3, -1, 8, 1, 1, 'gold')]),
         part('head', (0, -10, -3), [(-5, -8, -5, 10, 9, 9, 'stone'), (-3.5, -5, -5.5, 2, 2, 1, 'eye'), (1.5, -5, -5.5, 2, 2, 1, 'eye'), (-6, -9, -3, 2, 6, 3, 'crystal'), (4, -9, -3, 2, 6, 3, 'crystal')],
              anim={'yaw': 'headYaw', 'pitch': 'headPitch'}),
         part('arm_r', (-11, -7, 0), [(-6, -2, -3, 6, 16, 6, 'stone'), (-7, 12, -4, 8, 10, 8, 'stone_d'), (-7.5, 14, -1.5, 1, 4, 3, 'crystal')],
              anim={'pitch': '-(' + swing + ')-sin(swing*3.14159)*2.2', 'roll': '0.06+sin(age*0.06)*0.04'}),
         part('arm_l', (11, -7, 0), [(0, -2, -3, 6, 16, 6, 'stone'), (-1, 12, -4, 8, 10, 8, 'stone_d'), (6.5, 14, -1.5, 1, 4, 3, 'crystal')],
              anim={'pitch': swing + '-sin(swing*3.14159)*2.2', 'roll': '-0.06-sin(age*0.06)*0.04'}),
         part('leg_r', (-4.5, 8, 0), [(-3.5, 0, -3.5, 7, 16, 7, 'stone_d')], anim={'pitch': swing}),
         part('leg_l', (4.5, 8, 0), [(-3.5, 0, -3.5, 7, 16, 7, 'stone_d')], anim={'pitch': '-(' + swing + ')'})]
    for i in range(3):
        a = i * 2.0944
        p.append(part('shard%d' % i, (0, -16, 0), [(-1.5, -3, 11, 3, 7, 3, 'crystal')], rot=(0, a, 0),
                      anim={'yaw': '%.4f+age*0.05' % a, 'py': '-10+sin(age*0.09+%.3f)*2.5' % a}))
    return p

def hound():
    run = 'cos(limb*0.8%s)*1.2*dist'
    p = [part('body', (0, 12, 0), [(-5, -4, -6, 10, 9, 9, 'fur'), (-4, -3, 3, 8, 7, 8, 'fur_d')], anim={'py': '12+sin(age*0.1)*0.4'}),
         part('spikes', (0, 8, 0), [(-1, -4, -5, 2, 4, 2, 'crystal'), (-1, -6, -1, 2, 6, 2, 'crystal'), (-1, -4, 3, 2, 4, 2, 'crystal'), (-1, -2, 7, 2, 2, 2, 'crystal')], anim={'py': '8+sin(age*0.1)*0.4'}),
         part('head', (0, 9, -6), [(-5, -5, -7, 10, 8, 7, 'fur'), (-3, -1, -11, 6, 3, 4, 'fur_d'), (-3.5, -3, -7.5, 2, 2, 1, 'eye'), (1.5, -3, -7.5, 2, 2, 1, 'eye'),
                                   (-5, -9, -4, 2, 4, 2, 'turf'), (3, -9, -4, 2, 4, 2, 'turf'), (-2.5, 2, -10.5, 1, 2, 1, 'tooth'), (1.5, 2, -10.5, 1, 2, 1, 'tooth')],
              anim={'yaw': 'headYaw', 'pitch': 'headPitch'}),
         part('jaw', (0, 12, -11), [(-3, 0, -6, 6, 2, 7, 'flesh_d'), (-2.5, -1, -6, 1, 1, 1, 'tooth'), (1.5, -1, -6, 1, 1, 1, 'tooth')],
              anim={'pitch': '0.15+sin(age*0.12)*0.08+sin(swing*3.14159)*0.9', 'yaw': 'headYaw'}),
         part('tail', (0, 10, 11), [(-1.5, -1.5, 0, 3, 3, 10, 'fur_d'), (-2.5, -2.5, 9, 5, 5, 5, 'crystal')], rot=(0.5, 0, 0),
              anim={'yaw': 'sin(age*0.15)*0.45', 'pitch': '0.5+sin(age*0.1)*0.1'})]
    for n, x, z, ph in (('leg_fr', -4, -4, ''), ('leg_fl', 4, -4, '+3.14159'), ('leg_br', -4, 8, '+3.14159'), ('leg_bl', 4, 8, '')):
        p.append(part(n, (x, 15, z), [(-2, 0, -2, 4, 9, 4, 'fur_d'), (-2, 7, -3, 4, 2, 1, 'tooth')], anim={'pitch': run % ph}))
    return p

def eye():
    bob = '12+sin(age*0.1)*1.5'
    look = {'yaw': 'headYaw', 'pitch': 'headPitch', 'py': bob}
    p = [part('ball', (0, 12, 0), [(-7, -7, -7, 14, 14, 14, 'white')], anim=look),
         part('iris', (0, 12, 0), [(-4, -4, -8, 8, 8, 1, 'core'), (-1, -3.5, -8.6, 2, 7, 1, 'pupil'), (-3, -3, -8.3, 2, 2, 1, 'eye')], anim=look),
         part('lids', (0, 12, 0), [(-8, -9, -8, 16, 3, 8, 'flesh'), (-8, 6, -8, 16, 3, 8, 'flesh'), (-9, -7, -6, 2, 14, 12, 'flesh_d'), (7, -7, -6, 2, 14, 12, 'flesh_d'), (-6, -9, 0, 12, 2, 8, 'flesh_d')], anim=look)]
    for i, (x, z) in enumerate(((-4, 2), (4, 2), (-2, 6), (3, 6))):
        p.append(part('tent%d' % i, (x, 19, z), [(-1.5, 0, -1.5, 3, 7, 3, 'flesh'), (-1, 7, -1, 2, 6, 2, 'flesh_d'), (-1.5, 13, -1.5, 3, 3, 3, 'crystal')],
                      anim={'pitch': '0.35+sin(age*0.12+%d*1.7)*0.35' % i, 'roll': 'cos(age*0.09+%d*2.1)*0.25' % i, 'py': '19+sin(age*0.1)*1.5'}))
    for i in range(4):
        a = i * 1.5708
        p.append(part('orbit%d' % i, (0, 12, 0), [(-1, -2.5, 12, 2, 5, 2, 'crystal')], rot=(0, a, 0),
                      anim={'yaw': '%.4f-age*0.08' % a, 'py': '12+sin(age*0.13+%.3f)*4' % a}))
    return p

MOBS = {'abyss_golem': ('AbyssGolemModel', golem()), 'abyss_hound': ('AbyssHoundModel', hound()), 'abyss_eye': ('AbyssEyeModel', eye())}

# ---------- развёртка и текстуры ----------
def pack(parts):
    boxes = [c for p in parts for c in p['cubes']]
    order = sorted(range(len(boxes)), key=lambda i: -(math.ceil(boxes[i][5]) + math.ceil(boxes[i][4])))
    for W in (64, 128, 256):
        uv, x, y, row = {}, 0, 0, 0; ok = True
        for i in order:
            w, h, d = (math.ceil(v) for v in boxes[i][3:6]); bw, bh = 2 * (w + d), h + d
            if bw > W: ok = False; break
            if x + bw > W: x, y, row = 0, y + row, 0
            uv[i] = (x, y); x += bw; row = max(row, bh)
        if ok and y + row <= W: return uv, W
    raise ValueError('not fit')

def faces_uv(u, v, w, h, d):
    return {'up': (u + d, v, w, d), 'down': (u + d + w, v, w, d), 'west': (u, v + d, d, h), 'north': (u + d, v + d, w, h),
            'east': (u + d + w, v + d, d, h), 'south': (u + d + w + d, v + d, w, h)}

def paint(img, rect, mat, face):
    """Как в ванили: пятна из нескольких оттенков, светлый верх, тёмный низ."""
    x0, y0, w, h = rect; base = MAT[mat]
    k = {'up': 1.14, 'down': .72, 'north': 1.0, 'south': .9, 'west': .86, 'east': .86}[face]
    for x in range(w):
        for y in range(h):
            n = rnd.choice((-14, -7, 0, 0, 0, 7, 13))
            if mat in ('stone', 'stone_d') and (y % 5 == 4 and rnd.random() < .7 or (x + (y // 5) * 3) % 7 == 0 and rnd.random() < .5): n = -26
            if mat in ('fur', 'fur_d'): n = (-16, -6, 5, 14)[(x * 3 + (y + x % 3) // 3) % 4] + rnd.randint(-4, 4)
            if mat in ('flesh', 'flesh_d') and rnd.random() < .08: n = 34
            if mat == 'crystal': n = 40 if (x + y) % 5 == 0 else -22 if (x - y) % 4 == 0 else 0
            if mat in ('eye', 'pupil'): n = 0
            if mat == 'core': n = 50 - int(18 * max(abs(x - w / 2 + .5), abs(y - h / 2 + .5)))
            if mat == 'white' and face == 'north' and rnd.random() < .05: img.putpixel((x0 + x, y0 + y), (214, 92, 150, 255)); continue
            if mat not in GLOW and h > 2 and y == h - 1: n -= 12
            c = tuple(max(0, min(255, int(v * (1 if mat in GLOW else k)) + n)) for v in base)
            img.putpixel((x0 + x, y0 + y), c + (255,))

def build(name):
    cls, parts = MOBS[name]; uv, W = pack(parts)
    tex = Image.new('RGBA', (W, W)); glow = Image.new('RGBA', (W, W))
    i = 0
    for p in parts:
        p['uv'] = []
        for c in p['cubes']:
            u, v = uv[i]; i += 1; p['uv'].append((u, v))
            w, h, d = (math.ceil(q) for q in c[3:6])
            for face, rect in faces_uv(u, v, w, h, d).items():
                paint(tex, rect, c[6], face)
                if c[6] in GLOW:
                    r = (rect[0], rect[1], rect[0] + rect[2], rect[1] + rect[3]); glow.paste(tex.crop(r), r)
    tex.save(T + name + '.png'); glow.save(T + name + '_glow.png')
    return cls, parts, W, tex

# ---------- Java ----------
def jexpr(e):
    e = re.sub(r'\b(cos|sin)\(', r'Math.\1(', e)
    return '(float) (%s)' % e

def java(cls, parts, W):
    f = lambda v: '%sf' % (round(v, 4))
    o = ['package com.eternalsnow;', '', 'import net.minecraft.client.model.*;', 'import net.minecraft.client.render.VertexConsumer;',
         'import net.minecraft.client.render.entity.model.SinglePartEntityModel;', 'import net.minecraft.entity.LivingEntity;', '',
         '/** Сгенерировано mobs.py. */', 'public class %s<T extends LivingEntity> extends SinglePartEntityModel<T> {' % cls, '    private final ModelPart root;']
    o += ['    private final ModelPart %s;' % p['name'] for p in parts]
    o += ['', '    public %s(ModelPart root) {' % cls, '        this.root = root;'] + ['        this.%s = root.getChild("%s");' % (p['name'], p['name']) for p in parts] + ['    }', '',
          '    public static TexturedModelData create() {', '        ModelData data = new ModelData();', '        ModelPartData r = data.getRoot();']
    for p in parts:
        b = ''.join('.uv(%d, %d).cuboid(%s, %s, %s, %s, %s, %s)' % (u, v, *(f(q) for q in c[:6])) for c, (u, v) in zip(p['cubes'], p['uv']))
        o.append('        r.addChild("%s", ModelPartBuilder.create()%s,\n                ModelTransform.of(%s, %s));' % (p['name'], b, ', '.join(f(q) for q in p['pivot']), ', '.join(f(q) for q in p['rot'])))
    o += ['        return TexturedModelData.of(data, %d, %d);' % (W, W), '    }', '', '    @Override', '    public ModelPart getPart() {', '        return root;', '    }', '',
          '    @Override', '    public void setAngles(T entity, float limb, float dist, float age, float yawDeg, float pitchDeg) {',
          '        float headYaw = yawDeg * 0.017453292f;', '        float headPitch = pitchDeg * 0.017453292f;', '        float swing = this.handSwingProgress;']
    for p in parts:
        for k, e in p['anim'].items():
            o.append('        %s.%s = %s;' % (p['name'], {'py': 'pivotY'}.get(k, k), jexpr(e)))
    o += ['    }', '}', '']
    open(J + cls + '.java', 'w').write('\n'.join(o))

# ---------- GIF ----------
def rot(p, a):
    x, y, z = p; rx, ry, rz = a
    c, s = math.cos(rx), math.sin(rx); y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(ry), math.sin(ry); x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(rz), math.sin(rz); x, y = x * c - y * s, x * s + y * c
    return x, y, z

def frame(parts, tex, t, attack, size, scale):
    env = dict(cos=math.cos, sin=math.sin, limb=t * 1.6, dist=.6, age=t, headYaw=math.sin(t * .08) * .25, headPitch=0, swing=attack)
    quads = []
    view = lambda q: rot(rot(q, (0, math.radians(32), 0)), (math.radians(-16), 0, 0))
    for p in parts:
        ang = list(p['rot']); piv = list(p['pivot'])
        for k, e in p['anim'].items():
            v = eval(e, {}, env)
            if k == 'py': piv[1] = v
            else: ang[{'pitch': 0, 'yaw': 1, 'roll': 2}[k]] = v
        for c, (u, v) in zip(p['cubes'], p['uv']):
            x, y, z, w, h, d = c[:6]; w2, h2, d2 = (math.ceil(q) for q in c[3:6])
            X, Y, Z = x + w, y + h, z + d
            corners = {'north': ((x, y, z), (X, y, z), (X, Y, z), (x, Y, z)), 'south': ((X, y, Z), (x, y, Z), (x, Y, Z), (X, Y, Z)),
                       'west': ((x, y, Z), (x, y, z), (x, Y, z), (x, Y, Z)), 'east': ((X, y, z), (X, y, Z), (X, Y, Z), (X, Y, z)),
                       'up': ((x, y, Z), (X, y, Z), (X, y, z), (x, y, z)), 'down': ((x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z))}
            for face, rect in faces_uv(u, v, w2, h2, d2).items():
                P = []
                for q in corners[face]:
                    a, b, cc = rot(q, ang); a += piv[0]; b += piv[1]; cc += piv[2]
                    # модель: Y вниз, перёд -Z; на картинке: Y вверх, перёд к зрителю
                    P.append(view((-a, 24 - b, -cc)))
                quads.append((P, rect, face, c[6]))
    im = Image.new('RGBA', (size, size), (58, 40, 108, 255)); dr = ImageDraw.Draw(im)
    cells = []
    for P, (u0, v0, w, h), face, mat in quads:
        def at(i, j):
            a = tuple(P[0][k] + (P[1][k] - P[0][k]) * i / w for k in range(3)); b = tuple(P[3][k] + (P[2][k] - P[3][k]) * i / w for k in range(3))
            return tuple(a[k] + (b[k] - a[k]) * j / h for k in range(3))
        for i in range(w):
            for j in range(h):
                pts = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
                c = tex.getpixel((u0 + i, v0 + j))
                cells.append((sum(q[2] for q in pts), [(size / 2 + q[0] * scale, size * .88 - q[1] * scale) for q in pts], c[:3]))
    for _, pts, c in sorted(cells, key=lambda s: s[0]): dr.polygon(pts, fill=c)
    return im

if __name__ == '__main__':
    built = {}
    for n in MOBS:
        cls, parts, W, tex = build(n); java(cls, parts, W); built[n] = (parts, tex)
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    frames = []
    for k in range(36):
        t = k * 1.75; att = max(0, (k - 24) / 10) if 24 <= k <= 34 else 0
        out = Image.new('RGB', (1140, 420), (58, 40, 108)); d = ImageDraw.Draw(out)
        for i, (n, label, sc) in enumerate((('abyss_golem', 'Голем бездны', 7.2), ('abyss_hound', 'Зверь бездны', 9.5), ('abyss_eye', 'Око бездны', 8.5))):
            out.paste(frame(*built[n], t, att, 380, sc), (i * 380, 0))
            d.text((i * 380 + 190, 390), label, font=F, fill=(255, 255, 255), anchor='mm')
        frames.append(out)
    frames[0].save('/tmp/claude-0/show/Новые мобы бездны.gif', save_all=True, append_images=frames[1:], duration=90, loop=0)
    frames[6].save('/tmp/claude-0/show/mobs_still.png')
    print('ok')
