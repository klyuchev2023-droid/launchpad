"""Яйцо Бездны и седло: свои картинки 16x16, модели и переводы."""
import json, os, random
from PIL import Image

R = '/home/claude/work/mod/eternalsnow/src/main/resources'
A = R + '/assets/eternalsnow'


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


BASE = [(30, 20, 62), (46, 30, 92), (66, 44, 124), (92, 64, 160)]
GOLD = (255, 214, 110, 255)
FIRE = [(255, 150, 40, 255), (255, 220, 90, 255)]
CRACKS = [[(8, 1), (7, 2), (8, 3), (7, 4), (6, 5), (7, 6)],
          [(2, 8), (3, 9), (4, 9), (5, 10), (6, 10), (6, 11), (13, 5), (12, 6), (11, 6), (11, 7)],
          [(7, 7), (8, 8), (9, 8), (9, 9), (10, 10), (9, 11), (10, 12), (3, 3), (4, 4), (5, 4), (12, 13), (11, 12)]]
rnd = random.Random(7)
base = Image.new('RGBA', (16, 16))
for y in range(16):
    for x in range(16):
        i = min(3, max(0, rnd.choice([0, 1, 1, 2]) + (1 if x + y < 10 else 0)))
        base.putpixel((x, y), BASE[i] + (255,))
for p in [(3, 2), (11, 3), (5, 7), (12, 9), (2, 12), (8, 13), (14, 14), (9, 5)]:
    base.putpixel(p, GOLD)
for stage in range(4):
    t = base.copy()
    for s in range(stage):
        for k, p in enumerate(CRACKS[s]):
            t.putpixel(p, FIRE[k % 2])
    save(t, f'{A}/textures/block/star_dragon_egg_{stage}.png')
    boxes = [(4, 0, 4, 12, 1, 12), (3, 1, 3, 13, 7, 13), (4, 7, 4, 12, 11, 12), (5, 11, 5, 11, 13, 11), (6, 13, 6, 10, 14, 10)]
    els = [{'from': [a, b, c], 'to': [d, e, f], 'faces': {s: {'texture': '#t'} for s in ('up', 'down', 'north', 'south', 'east', 'west')}}
           for a, b, c, d, e, f in boxes]
    tex = f'eternalsnow:block/star_dragon_egg_{stage}'
    dump(f'{A}/models/block/star_dragon_egg_{stage}.json', {'parent': 'minecraft:block/block', 'textures': {'t': tex, 'particle': tex}, 'elements': els})
dump(f'{A}/blockstates/star_dragon_egg.json', {'variants': {f'stage={i}': {'model': f'eternalsnow:block/star_dragon_egg_{i}'} for i in range(4)}})

# значок в инвентаре
rows = [3, 5, 7, 7, 9, 9, 11, 11, 11, 11, 9, 7]
egg = Image.new('RGBA', (16, 16))
inside = {(x, y + 2) for y, w in enumerate(rows) for x in range(8 - (w + 1) // 2, 8 - (w + 1) // 2 + w)}
for x, y in inside:
    edge = any((x + dx, y + dy) not in inside for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    i = 3 if x + y < 14 else 2 if x + y < 18 else 1
    egg.putpixel((x, y), ((18, 10, 40) if edge else BASE[i]) + (255,))
for p in [(7, 5), (9, 8), (5, 9), (8, 11), (10, 10)]:
    egg.putpixel(p, GOLD)
egg.putpixel((6, 6), (205, 190, 255, 255))
save(egg, f'{A}/textures/item/star_dragon_egg.png')
dump(f'{A}/models/item/star_dragon_egg.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'eternalsnow:item/star_dragon_egg'}})

# седло 64x64: кожа с золотой строчкой
leather = [(104, 58, 30), (126, 72, 36), (146, 88, 46)]
sad = Image.new('RGBA', (64, 64))
for y in range(64):
    for x in range(64):
        c = rnd.choice(leather)
        if y % 8 == 0:
            c = (74, 40, 22)
        if y % 8 == 1 and x % 3 == 0:
            c = (232, 190, 92)
        sad.putpixel((x, y), c + (255,))
save(sad, f'{A}/textures/entity/dragon/saddle.png')

dump(R + '/data/eternalsnow/loot_table/blocks/star_dragon_egg.json',
     {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'eternalsnow:star_dragon_egg'}]}]})
for lang, names in (('ru_ru', ('Яйцо Бездны', 'Дракон Бездны (питомец)')), ('en_us', ('Star Dragon Egg', 'Star Dragon'))):
    p = f'{A}/lang/{lang}.json'
    d = json.load(open(p, encoding='utf-8'))
    d['block.eternalsnow.star_dragon_egg'] = names[0]
    d['item.eternalsnow.star_dragon_egg'] = names[0]
    d['entity.eternalsnow.star_dragon'] = names[1]
    dump(p, d)
