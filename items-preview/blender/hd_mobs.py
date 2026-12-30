"""HD-текстуры для мобов бездны и квантовых мобов."""
import math, numpy as np
from PIL import Image, ImageFilter
import hdpaint as hp, mobs
from mobs import rot
T = mobs.T
STYLE = {'stone': 'stone', 'stone_d': 'stone', 'turf': 'fur', 'crystal': 'crystal', 'gold': 'metal', 'eye': 'glow', 'core': 'glow', 'pupil': 'soft',
         'flesh': 'soft', 'flesh_d': 'soft', 'white': 'soft', 'fur': 'fur', 'fur_d': 'fur', 'tooth': 'metal'}
MATS = {k: (mobs.MAT[k], STYLE[k], k in mobs.GLOW) for k in mobs.MAT}

def posed(parts, p, q):
    a = rot(q, p['rot']); return (a[0] + p['pivot'][0], a[1] + p['pivot'][1], a[2] + p['pivot'][2])

def abyss(name, R):
    cls, parts = mobs.MOBS[name]; uv, W = mobs.pack(parts); faces = []; i = 0
    for p in parts:
        for c in p['cubes']:
            x, y, z, w, h, d = c[:6]
            cs = [posed(parts, p, q) for q in hp.corners(x, y, z, w, h, d)]
            faces += hp.boxfaces(cs, uv[i], tuple(math.ceil(v) for v in c[3:6]), c[6]); i += 1
    img, gl = hp.paint(faces, W, W, R, MATS)
    img.save(T + name + '.png'); gl.save(T + name + '_glow.png')
    return img

def scale2x(a):
    """EPX: увеличивает вдвое, скругляя углы и не размывая края."""
    u = np.roll(a, 1, 0); u[0] = a[0]; d = np.roll(a, -1, 0); d[-1] = a[-1]
    l = np.roll(a, 1, 1); l[:, 0] = a[:, 0]; r = np.roll(a, -1, 1); r[:, -1] = a[:, -1]
    eq = lambda x, y: (x == y).all(-1)
    out = np.repeat(np.repeat(a, 2, 0), 2, 1)
    for (oy, ox, s1, s2, n1, n2) in ((0, 0, l, u, d, r), (0, 1, u, r, l, d), (1, 0, d, l, r, u), (1, 1, r, d, u, l)):
        m = eq(s1, s2) & ~eq(s1, n1) & ~eq(s2, n2)
        out[oy::2, ox::2][m] = s1[m]
    return out

def smooth_design(img, faces, R):
    """Рисунок увеличивается по граням: края чёткие и скруглённые, переходы мягкие."""
    out = img.resize((img.width * R, img.height * R), Image.NEAREST).convert('RGB')
    for (u, v, w, h), *_ in faces:
        a = np.array(img.crop((u, v, u + w, v + h)).convert('RGB'))
        for _ in range(3): a = scale2x(a)
        part = Image.fromarray(a).filter(ImageFilter.GaussianBlur(R * .11))
        out.paste(part, (u * R, v * R))
    return np.array(out, float) / 255

def quantum(name, fn, parts, R=8):
    import quantum_tex as q
    # без случайной ряби: переходы цвета дают общий шум и тени
    q.fill = lambda img, box, face, tones, cluster=2: img.paste(tones[len(tones) // 2], (box[0], box[1], box[0] + box[2], box[1] + box[3]))
    im, gl = fn()
    faces = []
    for p in parts:
        x, y, z, w, h, d = p['cubes'][0][:6]
        cs = [posed(parts, p, q) for q in hp.corners(x, y, z, w, h, d)]
        faces += hp.boxfaces(cs, p['uv'][0], (w, h, d), 'base')
    # левая и правая рука делят развёртку: берём грани один раз на каждый участок
    seen = {}
    for f in faces: seen.setdefault(f[0], f)
    detail = smooth_design(im, seen.values(), R)
    img, _ = hp.paint(list(seen.values()), im.width, im.height, R, {'base': ((128, 128, 128), 'soft', False)}, detail)
    full = Image.fromarray((detail * 255).astype(np.uint8)).convert('RGBA'); full.putalpha(im.getchannel('A').resize(img.size, Image.NEAREST))
    full.alpha_composite(img)
    mask = im.getchannel('A').resize(img.size, Image.NEAREST); full.putalpha(mask)
    eyes = gl.resize(img.size, Image.BICUBIC)
    full.save(T + name + '.png'); eyes.save(T + name + '_eyes.png')
    return full

if __name__ == '__main__':
    import quantum_tex as q
    built = {n: abyss(n, 8) for n in mobs.MOBS}
    qs = {n: quantum(n, f, p) for n, f, p in (('quantum_zombie', q.zombie, q.zm), ('quantum_skeleton', q.skeleton, q.sk),
                                              ('quantum_creeper', q.creeper, q.cr), ('quantum_silverfish', q.silverfish, q.sf))}
    np.save('/tmp/claude-0/show/done.npy', 1)
    print('ok')
