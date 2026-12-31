"""Картинка животных бездны: берёт те же грани, что и текстуры, и рисует их в 3D."""
import math, sys, numpy as np, bpy, mathutils
from PIL import Image, ImageDraw, ImageFont
import crisp
got = {}
crisp.assemble = lambda W, H, faces, draw, name, suffix: got.__setitem__(name, (W, H, faces))
src = open('world.py').read()
import hd_mobs, hdpaint as hp
ns = {'crisp': crisp, 'hd_mobs': hd_mobs, 'hp': hp, 'math': math}
a = src.index('# ---------- животные: чёткие'); b = src.index("print('world ok')") if "print('world ok')" in src else src.index('# ---------- ещё животные')
exec(src[a:b], ns)
a = src.index('# ---------- ещё животные'); b = src.index('for n, ru, en in ((\'abyss_horse\'', a)
exec(src[a:b], ns)
A = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/'
