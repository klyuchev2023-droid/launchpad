"""Значок Ключа бездны 32x32: кольцо с глазом бездны, стержень по диагонали, бородка."""
from PIL import Image
import math
N = 32
m = {}  # (x,y) -> материал
def put(x, y, k):
    if 0 <= x < N and 0 <= y < N: m[(x, y)] = k
def seg(x0, y0, x1, y1, r, k):
    for x in range(N):
        for y in range(N):
            px, py = x + .5, y + .5; dx, dy = x1 - x0, y1 - y0
            t = max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy)))
            if math.hypot(px - x0 - t * dx, py - y0 - t * dy) <= r: put(x, y, k)
C = 10.5
seg(15, 15, 27.5, 27.5, 1.9, 'metal')
seg(23, 23, 27.5, 18.5, 1.3, 'metal'); seg(26.5, 26.5, 30, 23, 1.3, 'metal')
seg(3, 3, 4.5, 4.5, 1.2, 'gold')
for x in range(N):
    for y in range(N):
        d = math.hypot(x + .5 - C, y + .5 - C)
        if d <= 8.6: put(x, y, 'metal')
        if d <= 6.2: put(x, y, 'gold')
        if d <= 5.0: put(x, y, 'gem')
for x, y in ((17, 17), (18, 18)):  # золотой ободок на стержне
    for i in range(-2, 3): 
        if (x + i, y - i) in m: put(x + i, y - i, 'gold')
pal = {'metal': [(58, 24, 104), (104, 48, 178), (150, 84, 232), (204, 156, 255)],
       'gold': [(140, 82, 20), (205, 138, 34), (250, 196, 68), (255, 238, 156)]}
im = Image.new('RGBA', (N, N))
for (x, y), k in m.items():
    if k == 'gem':
        d = math.hypot(x + .5 - C, y + .5 - C) / 5.0
        c = (210, 255, 250) if d < .35 else (70, 235, 220) if d < .62 else (24, 160, 176) if d < .85 else (14, 92, 120)
        if abs(x + .5 - C) < 1 and abs(y + .5 - C) < 3.4: c = (16, 6, 36)   # зрачок
        if (x, y) in ((8, 8), (8, 7), (7, 8)): c = (255, 255, 255)
    else:
        lit = (x - 1, y - 1) not in m or (x, y - 1) not in m and (x - 1, y) in m
        dark = (x + 1, y + 1) not in m or (x + 1, y) not in m
        i = 3 if lit and not dark else 0 if dark and not lit else 2 if (x + y * 1) % 2 == 0 or x < y + 1 else 1
        if i == 2 and x > y: i = 1
        c = pal[k][i]
    im.putpixel((x, y), c + (255,))
for x in range(N):  # тёмный контур
    for y in range(N):
        if (x, y) not in m and any((x + a, y + b) in m for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            im.putpixel((x, y), (18, 6, 34, 255))
def spark(x, y, c):
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        im.putpixel((x + a, y + b), (255, 255, 255, 255) if (a, b) == (0, 0) else c)
spark(25, 6, (90, 240, 225, 255)); spark(6, 26, (190, 130, 255, 255))
im.save('/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/item/abyss_key.png')
im.resize((512, 512), Image.NEAREST).save('/tmp/claude-0/show/Новый ключ бездны.png')
