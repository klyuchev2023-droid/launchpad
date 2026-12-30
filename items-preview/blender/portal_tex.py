"""Фиолетовый вихрь портала: текстура и GIF-превью (геометрия та же, что в AbyssPortalRenderer)."""
import math, random
from PIL import Image, ImageDraw
rnd = random.Random(9); N = 64
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))
STOPS = [(0, (30, 6, 56)), (.35, (86, 20, 150)), (.6, (150, 50, 220)), (.8, (204, 120, 255)), (1, (246, 222, 255))]
def ramp(v):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if v <= b: return lerp(ca, cb, (v - a) / (b - a))
    return STOPS[-1][1]
noise = [[rnd.random() for _ in range(9)] for _ in range(9)]
def nz(x, y):
    xi, yi = int(x) % 8, int(y) % 8; fx, fy = x - int(x), y - int(y)
    a = noise[xi][yi] * (1 - fx) + noise[(xi + 1) % 8][yi] * fx; b = noise[xi][(yi + 1) % 8] * (1 - fx) + noise[(xi + 1) % 8][(yi + 1) % 8] * fx
    return a * (1 - fy) + b * fy
im = Image.new('RGBA', (N, N))
for x in range(N):
    for y in range(N):
        dx, dy = (x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
        arm = .5 + .5 * math.sin(3 * a + r * 11)
        v = .18 + .5 * arm ** 2 + .42 * (nz(dx * 5 + 4, dy * 5 + 4) - .4) + .25 * r
        if r < .2: v = 1 - r * 1.5
        v = max(0, min(1, v))
        v = round(v * 7) / 7          # крупные пиксельные пятна, как в игре
        im.putpixel((x, y), ramp(v) + (245,))
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/'
im.save(T + 'abyss_portal.png')
# превью
def frame(t):
    S = 420; out = Image.new('RGBA', (S, S), (40, 30, 70, 255)); g = ImageDraw.Draw(out)
    SEG, RINGS = 32, 5
    def vert(i, j, side):
        a = i / SEG * math.tau; r = j / RINGS
        wob = 1 + (j == RINGS) * (.06 * math.sin(a * 7 + t * .35) + .04 * math.sin(a * 4 - t * .22))
        X = math.cos(a) * r * wob * .95; Y = math.sin(a) * r * wob * 1.4; Z = side * (1 - r * r) * .22
        ua = a + t * .09 * (1.7 - r)
        yaw = .5; X, Z = X * math.cos(yaw) + Z * math.sin(yaw), -X * math.sin(yaw) + Z * math.cos(yaw)
        return (S / 2 + X * 140, S / 2 - Y * 140, Z), (.5 + .49 * math.cos(ua) * r, .5 + .49 * math.sin(ua) * r)
    polys = []
    for j in range(RINGS):
        for i in range(SEG):
            q = [vert(i, j, 1), vert(i + 1, j, 1), vert(i + 1, j + 1, 1), vert(i, j + 1, 1)]
            u = sum(p[1][0] for p in q) / 4; v = sum(p[1][1] for p in q) / 4
            c = im.getpixel((min(N - 1, int(u * N)), min(N - 1, int(v * N))))
            if j == RINGS - 1: c = lerp(c[:3], (232, 180, 255), .6)
            polys.append(([p[0][:2] for p in q], c[:3]))
    for pts, c in polys: g.polygon(pts, fill=c)
    for k in range(10):
        a = k * .628 + t * .07 * (1 if k % 2 else -1); rr = 1.12 + .12 * math.sin(t * .2 + k)
        x, y = S / 2 + math.cos(a) * rr * .95 * 140 * math.cos(.5), S / 2 - math.sin(a) * rr * 1.4 * 140; s = 4 + k % 3 * 2
        g.rectangle((x - s, y - s, x + s, y + s), fill=(216, 140, 255))
    return out.convert('RGB')
fr = [frame(t * 2) for t in range(36)]
fr[0].save('/tmp/claude-0/show/Портал бездны.gif', save_all=True, append_images=fr[1:], duration=80, loop=0)
fr[0].save('/tmp/claude-0/show/portal_still.png')
