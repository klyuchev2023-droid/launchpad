"""Помощники из mc_blocks.py (без рисования самих блоков)."""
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

