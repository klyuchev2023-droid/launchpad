"""Общий рисовальщик HD-текстур моделей: цвет с плавными переходами по положению на модели + тени (AO), запечённые в Blender.
Грань: (rect(u,v,w,h) в единицах развёртки, углы [ЛВ,ПВ,ПН,ЛН] в пространстве модели, Y вниз, материал, скрыта)."""
import numpy as np, bpy, bmesh, math
from PIL import Image

def hash3(ix, iy, iz, seed):
    h = (ix * 374761393 + iy * 668265263 + iz * 1274126177 + seed * 1442695041) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffff) / 0xffffff

def noise3(p, seed):
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * hash3(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz, seed)
    return out

def fbm3(p, seed, oct=3):
    out = 0; a = 1; t = 0
    for o in range(oct):
        out = out + a * noise3(p * (2 ** o), seed + o * 31); t += a; a *= .5
    return out / t

def bake_ao(faces, W, H, R):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48
    sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = 5.0
    me = bpy.data.meshes.new('m'); verts = []; polys = []; uvs = []
    for (u, v, w, h), c, _, hidden in faces:
        if hidden: continue
        n = len(verts)
        verts += [(p[0], p[2], -p[1]) for p in c]
        # порядок ЛВ, ПВ, ПН, ЛН; обход такой, чтобы нормаль смотрела наружу
        polys.append((n + 3, n + 2, n + 1, n)); 
        uv = [(u / W, 1 - v / H), ((u + w) / W, 1 - v / H), ((u + w) / W, 1 - (v + h) / H), (u / W, 1 - (v + h) / H)]
        uvs.append([uv[3], uv[2], uv[1], uv[0]])
    me.from_pydata(verts, [], polys); me.update()
    layer = me.uv_layers.new(); i = 0
    for f in uvs:
        for q in f: layer.data[i].uv = q; i += 1
    ob = bpy.data.objects.new('m', me); sc.collection.objects.link(ob)
    img = bpy.data.images.new('ao', W * R, H * R, alpha=False, float_buffer=True)
    m = bpy.data.materials.new('b'); m.use_nodes = True; node = m.node_tree.nodes.new('ShaderNodeTexImage'); node.image = img
    m.node_tree.nodes.active = node; me.materials.append(m)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.bake(type='AO', margin=2)
    a = np.array(img.pixels[:], np.float32).reshape(H * R, W * R, 4)[::-1, :, 0]
    return a

def blur(a, r):
    for axis in (0, 1):
        pad = [(r, r) if k == axis else (0, 0) for k in range(a.ndim)]
        b = np.pad(a, pad, mode='edge')
        a = sum(np.take(b, range(r + k, r + k + a.shape[axis]), axis) for k in range(-r, r + 1)) / (2 * r + 1)
    return a

def paint(faces, W, H, R, mats, detail=None):
    """mats: имя -> (цвет 0..255, стиль, светится). detail: уже нарисованная картинка (H*R, W*R, 3) вместо базового цвета."""
    ao = bake_ao(faces, W, H, R)
    col = np.zeros((H * R, W * R, 3)); alpha = np.zeros((H * R, W * R)); glow = np.zeros((H * R, W * R))
    pts = np.array([p for f in faces if not f[3] for p in f[1]]); ymin, ymax = pts[:, 1].min(), pts[:, 1].max()
    for (u, v, w, h), c, mat, hidden in faces:
        x0, y0, x1, y1 = int(round(u * R)), int(round(v * R)), int(round((u + w) * R)), int(round((v + h) * R))
        if x1 <= x0 or y1 <= y0: continue
        base, style, emit = mats[mat]; base = np.array(base, float) / 255
        s = (np.arange(x1 - x0) + .5) / (x1 - x0); t = (np.arange(y1 - y0) + .5) / (y1 - y0)
        S, T = np.meshgrid(s, t); c = np.array(c, float)
        P = (c[0] + (c[1] - c[0]) * S[..., None]) * (1 - T[..., None]) + (c[3] + (c[2] - c[3]) * S[..., None]) * T[..., None]
        n = np.cross(c[1] - c[0], c[3] - c[0]); ln = np.linalg.norm(n); n = n / ln if ln > 1e-6 else np.array([0, -1.0, 0])
        du = S * w; dv = T * h
        edge_top = np.exp(-(dv / .55) ** 2); edge_side = np.exp(-(np.minimum(du, w - du) / .5) ** 2); edge_bot = np.exp(-((h - dv) / .7) ** 2)
        seed = sum(ord(ch) * (i + 3) for i, ch in enumerate(mat)) % 997
        big = fbm3(P / 5.5, seed) - .5; small = fbm3(P / 1.6, seed + 5, 2) - .5
        if detail is not None:
            rgbv = detail[y0:y1, x0:x1].copy(); val = 1 + big * .28 + small * .14
            face_grad = 1.12 - .24 * np.clip(dv / max(h, 1), 0, 1) + edge_top * .12 - edge_bot * .14 + edge_side * .04
            rgbv *= (val * face_grad)[..., None]
        else:
            val = big * .55 + small * .22
            if style == 'stone':
                q = P / 3.2 + (fbm3(P / 2.5, seed + 9) - .5)[..., None] * 1.4
                crack = np.clip(1 - np.abs(noise3(q, seed + 11) - .5) / .035, 0, 1) * np.clip(noise3(P / 6, seed + 12) * 3 - 1.2, 0, 1)
                val = val + small * .2 - crack * .42
            elif style == 'fur':
                st = fbm3(P * np.array([1.9, .42, 1.9]), seed + 2) - .5; val = val * .6 + st * .85
            elif style == 'wood':
                st = fbm3(P * np.array([1.2, .16, 1.2]), seed + 3) - .5; val = val * .5 + np.sin(st * 22) * .1 + st * .55
            elif style == 'cloth':
                fold = np.sin(du * 1.5 + noise3(P / 3, seed) * 3) * np.clip(dv / max(h, 1), 0, 1); val = val * .45 + fold * .13
            elif style == 'metal':
                val = val * .35 + .26 * np.sin((dv + du * .5) * 1.05 + seed) + .3 * np.exp(-(((S + T) - .7) / .09) ** 2)
            elif style == 'crystal':
                d = (P[..., 0] * .7 + P[..., 1] + P[..., 2] * .5) / 3.4
                val = (d % 1 - .5) * .42 + big * .3 + .42 * np.exp(-(((S * .8 + T) - .55) / .07) ** 2) + .3 * edge_side
            elif style == 'glow':
                r = np.hypot((S - .5) * 2, (T - .5) * 2); val = .32 - .3 * r ** 2 + small * .12
            elif style == 'soft':
                vein = np.clip(1 - np.abs(noise3(P / 2.2, seed + 4) - .5) / .04, 0, 1); val = val * .8 - vein * .13
            val = val + edge_top * .2 + edge_side * .06 - edge_bot * .16
            light = np.clip(val, -1, 1)[..., None]
            warm = base + (np.array([1.0, .94, 1.0]) - base) * .62; cool = base * np.array([.36, .3, .55])
            rgbv = np.where(light > 0, base + (warm - base) * np.clip(light * 1.5, 0, 1), base + (cool - base) * np.clip(-light * 1.5, 0, 1))
        if not emit:
            height = ((P[..., 1] - ymin) / max(ymax - ymin, 1))           # 0 сверху, 1 снизу
            rgbv = rgbv * (1.14 - .34 * height)[..., None]
            occ = np.ones_like(S) if hidden else np.clip(ao[y0:y1, x0:x1], 0, 1)
            if min(occ.shape) > 3: occ = blur(occ, 2)
            sh = (1 - occ) * .85
            rgbv = rgbv * (1 - sh[..., None] * np.array([.8, .9, .55]))
            rgbv = rgbv * (1 + .06 * -n[1])
        col[y0:y1, x0:x1] = np.clip(rgbv, 0, 1); alpha[y0:y1, x0:x1] = 1
        if emit: glow[y0:y1, x0:x1] = 1
    img = Image.fromarray((np.dstack([col, alpha]) * 255 + .5).astype(np.uint8), 'RGBA')
    gl = Image.fromarray((np.dstack([col * glow[..., None], glow]) * 255 + .5).astype(np.uint8), 'RGBA')
    return img, gl

def boxfaces(corners8, uv, size, mat, hidden=False):
    """corners8 в порядке lib.box; uv - левый верхний угол развёртки; size (w,h,d) в единицах развёртки."""
    F = {'north': (0, 1, 2, 3), 'south': (5, 4, 7, 6), 'west': (4, 0, 3, 7), 'east': (1, 5, 6, 2), 'top': (4, 5, 1, 0), 'bottom': (3, 2, 6, 7)}
    u, v = uv; w, h, d = size
    R = {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'west': (u, v + d, d, h), 'north': (u + d, v + d, w, h),
         'east': (u + d + w, v + d, d, h), 'south': (u + 2 * d + w, v + d, w, h)}
    return [(R[k], [corners8[i] for i in f], mat, hidden) for k, f in F.items()]

def corners(x, y, z, w, h, d):
    X, Y, Z = x + w, y + h, z + d
    return [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z), (x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)]
