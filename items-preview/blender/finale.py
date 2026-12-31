"""Финал: окраска Повелителя вечной зимы, значки и модели вещей вечности, рецепты, достижения, переводы."""
import json, shutil, numpy as np
from PIL import Image, ImageDraw
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
A = R + 'assets/eternalsnow/'; D = R + 'data/eternalsnow/'
def ramp(path_in, path_out, stops, keep_sat=False):
    a = np.array(Image.open(path_in).convert('RGBA'), float)
    lum = a[..., :3] @ [.3, .59, .11] / 255
    xs = [s[0] for s in stops]
    out = a.copy()
    for k in range(3): out[..., k] = np.interp(lum, xs, [s[1][k] for s in stops])
    Image.fromarray(out.astype(np.uint8), 'RGBA').save(path_out)
# босс: чёрный -> багровый -> золото -> белое золото (на основе Ледяного короля)
shutil.copy(A + 'boss3d/ice_king.bin', A + 'boss3d/eternal.bin')
T = A + 'textures/entity/boss3d/'
ramp(T + 'ice_king.png', T + 'eternal.png', [(0, (10, 4, 14)), (.3, (58, 12, 40)), (.5, (128, 22, 46)), (.68, (214, 128, 36)), (.85, (255, 208, 90)), (1, (255, 246, 205))])
ramp(T + 'ice_king_glow.png', T + 'eternal_glow.png', [(0, (0, 0, 0)), (.3, (150, 60, 10)), (.7, (255, 170, 40)), (1, (255, 244, 190))])
# клинок вечности: модель меча творца в золоте и багрянце
ramp(A + 'textures/item/creator_sword_3d.png', A + 'textures/item/eternity_blade_3d.png',
     [(0, (30, 6, 20)), (.3, (110, 16, 44)), (.55, (220, 110, 30)), (.78, (255, 205, 80)), (1, (255, 250, 225))])
m = json.load(open(A + 'models/item/creator_sword.json'))
m['textures'] = {'k': 'eternalsnow:item/eternity_blade_3d', 'particle': 'eternalsnow:item/eternity_blade_3d'}
json.dump(m, open(A + 'models/item/eternity_blade.json', 'w'))

# значки 32x32
def icon(name, draw):
    S = 8; im = Image.new('RGBA', (32 * S, 32 * S)); g = ImageDraw.Draw(im); draw(g, S)
    im = im.resize((32, 32), Image.BOX)
    a = np.array(im); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    solid = a[..., 3] > 0; p = np.pad(solid, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[near & ~solid] = (40, 10, 30, 255)
    Image.fromarray(a).save(A + 'textures/item/%s.png' % name)
    json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'eternalsnow:item/' + name}},
              open(A + 'models/item/%s.json' % name, 'w'))
def P(g, S, pts, c): g.polygon([(x * S, y * S) for x, y in pts], fill=c)
def E(g, S, x, y, r, c): g.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=c)
def shard(g, S):
    P(g, S, [(19, 2), (25, 12), (17, 30), (9, 20), (11, 10)], (214, 128, 36))
    P(g, S, [(19, 2), (16, 16), (11, 10)], (255, 240, 180)); P(g, S, [(19, 2), (25, 12), (16, 16)], (255, 200, 80))
    P(g, S, [(16, 16), (25, 12), (17, 30)], (150, 40, 50)); P(g, S, [(16, 16), (17, 30), (9, 20)], (190, 70, 45))
def seal(g, S):
    E(g, S, 16, 16, 13, (170, 100, 24)); E(g, S, 16, 16, 11, (246, 190, 60)); E(g, S, 16, 16, 8, (90, 14, 44))
    for dx, dy in ((0, -7), (0, 7), (-7, 0), (7, 0)): P(g, S, [(16 + dx, 16 + dy), (16 + dy * .25, 16 + dx * .25), (16 - dy * .25, 16 - dx * .25)], (255, 244, 200))
    P(g, S, [(16, 11), (21, 16), (16, 21), (11, 16)], (255, 90, 110)); P(g, S, [(16, 12), (16, 16), (12, 16)], (255, 210, 220))
def heart(g, S):
    E(g, S, 11, 12, 7, (200, 30, 60)); E(g, S, 21, 12, 7, (200, 30, 60)); P(g, S, [(4.4, 15), (27.6, 15), (16, 28)], (200, 30, 60))
    E(g, S, 10, 10, 3, (255, 130, 150)); P(g, S, [(16, 13), (20, 18), (16, 23), (12, 18)], (255, 205, 80)); E(g, S, 9, 9, 1.4, (255, 240, 240))
def amulet(g, S):
    for i in range(9): E(g, S, 6 + i * 1.3, 2 + i * 1.5, 1.3, (246, 190, 60)); E(g, S, 26 - i * 1.3, 2 + i * 1.5, 1.3, (246, 190, 60))
    P(g, S, [(16, 13), (25, 21), (16, 31), (7, 21)], (170, 100, 24)); P(g, S, [(16, 16), (22, 21), (16, 28), (10, 21)], (120, 230, 240))
    P(g, S, [(16, 16), (16, 22), (10, 21)], (225, 255, 255))
for n, f in (('eternity_shard', shard), ('eternity_seal', seal), ('eternity_heart', heart), ('eternity_amulet', amulet)): icon(n, f)

names = {'item.eternalsnow.eternity_shard': ('Осколок вечности', 'Eternity Shard'),
         'item.eternalsnow.eternity_seal': ('Печать вечности', 'Seal of Eternity'),
         'item.eternalsnow.eternity_heart': ('Сердце вечности', 'Heart of Eternity'),
         'item.eternalsnow.eternity_amulet': ('Амулет вечности', 'Eternity Amulet'),
         'item.eternalsnow.eternity_blade': ('Клинок вечности', 'Eternity Blade'),
         'entity.eternalsnow.eternal_lord': ('Повелитель вечной зимы', 'Lord of Eternal Winter')}
for i, lang in enumerate(('ru_ru', 'en_us')):
    p = A + 'lang/%s.json' % lang; d = json.load(open(p, encoding='utf-8'))
    d.update({k: v[i] for k, v in names.items()})
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def item(i): return {'item': i if ':' in i else 'eternalsnow:' + i}
def shapeless(name, ing):
    json.dump({'type': 'minecraft:crafting_shapeless', 'ingredients': [item(i) for i in ing],
               'result': {'id': 'eternalsnow:' + name, 'count': 1}}, open(D + 'recipe/%s.json' % name, 'w'), indent=1)
shapeless('eternity_seal', ['quantum_ingot'] * 8 + ['minecraft:ender_eye'])
shapeless('eternity_blade', ['eternity_shard'] * 3 + ['minecraft:diamond_sword'])
shapeless('eternity_heart', ['eternity_shard'] * 2 + ['minecraft:golden_apple'])
shapeless('eternity_amulet', ['eternity_shard'] * 4 + ['quantum_ingot'])
def adv(name, icon_, title, text, parent):
    json.dump({'parent': 'eternalsnow:' + parent,
               'display': {'icon': {'id': 'eternalsnow:' + icon_}, 'title': {'text': title}, 'description': {'text': text},
                           'frame': 'challenge', 'announce_to_chat': True, 'show_toast': True, 'hidden': False},
               'criteria': {'c': {'trigger': 'minecraft:impossible'}}},
              open(D + 'advancement/%s.json' % name, 'w'), ensure_ascii=False)
adv('finish', 'eternity_shard', 'Мод пройден', 'Победи Повелителя вечной зимы', 'root')
adv('eternity', 'eternity_amulet', 'Властелин вечности', 'Пройди мод 10 раз', 'finish')
