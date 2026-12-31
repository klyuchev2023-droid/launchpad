"""Картинка: постройки бездны в изометрии (только для показа)."""
import io, contextlib
from PIL import Image, ImageDraw, ImageFont
g = {}
src = open('/home/claude/work/sc/abyss_content.py').read().split('def floating')[0]
src = src.replace("t.save('", "KEEP.append(t) #('").replace('t.save(name)', 'KEEP.append(t)')
g['KEEP'] = []
exec(src, g)
def color(n):
    n = n.split('[')[0].split(':')[-1]
    for k, c in (('abyss_cracked', (126, 108, 176)), ('abyss_bricks', (134, 116, 186)), ('abyss_tiles', (92, 80, 146)), ('abyss_pillar', (180, 160, 228)),
                 ('abyss_stone', (108, 100, 150)), ('abyss_soil', (96, 70, 122)), ('abyss_grass', (150, 104, 226)), ('abyss_lamp', (255, 205, 245)), ('abyss_leaves', (190, 92, 232)),
                 ('abyss_crystal', (92, 214, 232)), ('abyss_cluster', (214, 255, 255)), ('quantum', (150, 80, 230)), ('gilded', (190, 150, 60)), ('crying', (110, 40, 190)), ('obsidian', (35, 22, 55)), ('blackstone', (52, 46, 58)),
                 ('deepslate', (72, 72, 80)), ('purpur', (170, 122, 170)), ('light_blue', (120, 180, 240)), ('glass', (150, 80, 210)), ('sea_lantern', (200, 240, 235)),
                 ('shroomlight', (250, 170, 90)), ('soul_lantern', (90, 220, 230)), ('end_rod', (245, 240, 230)), ('amethyst', (160, 110, 220)), ('soul_soil', (82, 62, 52)),
                 ('sculk', (14, 50, 60)), ('chest', (200, 140, 40)), ('spawner', (220, 60, 60)), ('ladder', (140, 100, 60))):
        if k in n: return c
    return (120, 120, 130)
def render(t, s=8):
    cells = {p: st for p, (st, _) in t.b.items() if st != 'air'}
    pr = lambda x, y, z: ((x - z) * s, (x + z) * s * .5 - y * s)
    pts = [pr(*p) for p in cells]
    x0 = min(p[0] for p in pts) - s * 2; y0 = min(p[1] for p in pts) - s * 2
    im = Image.new('RGB', (int(max(p[0] for p in pts) - x0 + s * 3), int(max(p[1] for p in pts) - y0 + s * 4)), (70, 48, 130))
    d = ImageDraw.Draw(im)
    for (x, y, z) in sorted(cells, key=lambda p: (p[0] + p[2], p[1])):
        c = color(cells[(x, y, z)])
        def P(a, b, cc): q = pr(x + a, y + b, z + cc); return (q[0] - x0, q[1] - y0)
        for nb, quad, k in (((x, y + 1, z), [P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1)], 1.15),
                            ((x, y, z + 1), [P(0, 1, 1), P(1, 1, 1), P(1, 0, 1), P(0, 0, 1)], .85),
                            ((x + 1, y, z), [P(1, 1, 1), P(1, 1, 0), P(1, 0, 0), P(1, 0, 1)], .65)):
            if nb not in cells: d.polygon(quad, fill=tuple(min(255, int(v * k)) for v in c))
    return im
cit, tow, ru, _, cr, _ = g['KEEP']
out = Image.new('RGB', (1500, 1250), (70, 48, 130)); d = ImageDraw.Draw(out)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
def put(im, box, label):
    x, y, w, h = box; im = im.copy(); im.thumbnail((w, h - 45), Image.LANCZOS)
    out.paste(im, (x + (w - im.width) // 2, y + 45)); d.text((x + 20, y + 8), label, font=F, fill=(255, 255, 255))
put(render(cit, 12), (0, 0, 1500, 750), 'Крепость бездны: внутри босс и сокровищницы')
put(render(tow, 12), (0, 750, 500, 500), 'Башня с врагами')
put(render(ru, 12), (500, 750, 500, 500), 'Руины с сундуком')
put(render(cr, 12), (1000, 750, 500, 500), 'Великий кристалл')
out.save('/tmp/claude-0/show/Новая бездна.png')
