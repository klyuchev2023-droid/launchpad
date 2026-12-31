"""Показ: блоки бездны изометрией и кусочек стены, как в игре."""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/block/'
def load(n): return Image.open(T + n + '.png').convert('RGBA')
S = 128
def face(canvas, tex, o, u, v, k):
    t = tex.resize((S, S), Image.NEAREST); al = t.getchannel('A')
    t = ImageEnhance.Brightness(t).enhance(k); t.putalpha(al)
    a, b = u; c, d = v; det = a * d - c * b
    m = (d / det * S, -c / det * S, (c * o[1] - d * o[0]) / det * S, -b / det * S, a / det * S, (b * o[0] - a * o[1]) / det * S)
    canvas.alpha_composite(t.transform(canvas.size, Image.AFFINE, m, Image.NEAREST))
def cube(top, side):
    c = Image.new('RGBA', (240, 250))
    face(c, top, (20, 70), (100, -50), (100, 50), 1.08)
    face(c, side, (20, 70), (100, 50), (0, 115), .86)
    face(c, side, (120, 120), (100, -50), (0, 115), .68)
    return c
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
items = [('Дёрн', 'abyss_grass_top', 'abyss_grass_side'), ('Почва', 'abyss_soil', 'abyss_soil'), ('Камень', 'abyss_stone', 'abyss_stone'),
         ('Кирпичи', 'abyss_bricks', 'abyss_bricks'), ('Треснувшие', 'abyss_cracked_bricks', 'abyss_cracked_bricks'), ('Плитка', 'abyss_tiles', 'abyss_tiles'),
         ('Колонна', 'abyss_pillar_top', 'abyss_pillar'), ('Ствол', 'abyss_log_top', 'abyss_log'), ('Крона', 'abyss_leaves', 'abyss_leaves'),
         ('Фонарь', 'abyss_lamp', 'abyss_lamp'), ('Кристалл', 'abyss_crystal_block', 'abyss_crystal_block'), ('Росток', None, 'abyss_cluster')]
out = Image.new('RGBA', (1080, 900), (74, 56, 128, 255)); d = ImageDraw.Draw(out)
for i, (name, top, side) in enumerate(items):
    x, y = i % 4 * 270 + 15, i // 4 * 300 + 10
    if top: out.alpha_composite(cube(load(top), load(side)), (x, y))
    else: out.alpha_composite(load(side).resize((192, 192), Image.NEAREST), (x + 20, y + 30))
    d.text((x + 120, y + 250), name, font=F, fill=(255, 255, 255), anchor='mt')
out.convert('RGB').save('/tmp/claude-0/show/Блоки бездны 2.png')
