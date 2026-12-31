"""Гладкие HD-текстуры: бесшовный шум, рельеф со светом и тенями, плавные градиенты."""
import numpy as np
from PIL import Image

def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255

def ramp(v, stops):
    """v 0..1 -> цвет по плавной шкале из нескольких оттенков."""
    cols = np.array([rgb(s) for s in stops]); x = np.linspace(0, 1, len(cols))
    v = np.clip(v, 0, 1)
    return np.stack([np.interp(v, x, cols[:, i]) for i in range(3)], -1)

def smooth(t): return t * t * (3 - 2 * t)

def noise(u, v, fu, fv, seed):
    """Периодический по 0..1 плавный шум."""
    g = np.random.default_rng(seed).random((fv, fu))
    x, y = (u % 1) * fu, (v % 1) * fv
    xi, yi = x.astype(int), y.astype(int); tx, ty = smooth(x - xi), smooth(y - yi)
    xi %= fu; yi %= fv
    a = g[yi, xi] * (1 - tx) + g[yi, (xi + 1) % fu] * tx
    b = g[(yi + 1) % fv, xi] * (1 - tx) + g[(yi + 1) % fv, (xi + 1) % fu] * tx
    return a * (1 - ty) + b * ty

def fbm(u, v, f, seed, octaves=4, fv=None):
    out = 0; amp = 1; tot = 0
    for o in range(octaves):
        out = out + amp * noise(u, v, f << o, (fv or f) << o, seed + o * 17); tot += amp; amp *= .55
    return out / tot

def worley(u, v, pts):
    """Расстояния до двух ближайших точек и номер ячейки (бесшовно)."""
    d = []
    for px, py in pts:
        dx = np.abs(u - px); dx = np.minimum(dx, 1 - dx)
        dy = np.abs(v - py); dy = np.minimum(dy, 1 - dy)
        d.append(np.hypot(dx, dy))
    d = np.stack(d); order = np.argsort(d, 0)
    s = np.take_along_axis(d, order[:2], 0)
    return s[0], s[1], order[0]

def blur(a, r):
    out = a
    for axis in (0, 1):
        out = sum(np.roll(out, k, axis) * (r + 1 - abs(k)) for k in range(-r, r + 1)) / (r + 1) ** 2
    return out

def light(height, strength=6.0, ao=1.6):
    """Свет сверху-слева по карте высот плюс мягкая тень в углублениях."""
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.stack([-gx, -gy, np.ones_like(height)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.array([-.45, -.65, .62]); l /= np.linalg.norm(l)
    diff = (n @ l) - l[2]
    occ = np.clip((blur(height, 5) - height) * ao, 0, 1)
    spec = np.clip(n @ np.array([-.3, -.45, .84]), 0, 1) ** 18
    return diff, occ, spec

def shade(col, height, strength=6.0, ao=1.6, gloss=.06):
    diff, occ, spec = light(height, strength, ao)
    # тени уходят в фиолетово-синий, свет — в тёплый розоватый: так цвет не выглядит грязным
    col = col * (1 - occ[..., None] * np.array([.55, .66, .38]))
    col = col + np.clip(diff, 0, None)[..., None] * np.array([.55, .45, .55])
    col = col * (1 + np.clip(diff, None, 0)[..., None] * np.array([.85, .95, .6]))
    col = col + (spec[..., None] - .05) * gloss
    return np.clip(col, 0, 1)

def image(col, alpha=None):
    a = np.ones(col.shape[:2]) if alpha is None else alpha
    return Image.fromarray((np.dstack([np.clip(col, 0, 1), np.clip(a, 0, 1)]) * 255 + .5).astype(np.uint8), 'RGBA')
