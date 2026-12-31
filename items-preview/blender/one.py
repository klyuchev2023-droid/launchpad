import sys, boss_gif as g
from PIL import Image
v = sys.argv[1]; d = g.setup(v, 420)
s = Image.new('RGBA', (420 * 5, 420), (58, 40, 108, 255))
for i, (c, f) in enumerate(((0, 0), (1, 5), (2, 39), (3, 27), (4, 27))):
    s.alpha_composite(d(c, f), (i * 420, 0))
s.convert('RGB').save('/tmp/claude-0/show/one.png')
