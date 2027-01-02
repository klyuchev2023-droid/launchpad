"""Мобы Края сияния: одна схема из коробок даёт и модель (Java), и текстуру."""
import json, random
from PIL import Image
import px as tx
R = '/home/claude/work/mod/eternalsnow/src/main/resources/'
A, D = R + 'assets/eternalsnow/', R + 'data/eternalsnow/'
J = '/home/claude/work/mod/eternalsnow/src/main/java/com/eternalsnow/'

def P(name, pivot, *boxes): return (name, pivot, list(boxes))   # коробка: ox,oy,oz, w,h,d, цвет
def legs(x, z, y, w, h, c): return [P('legA1', (-x, y, -z), (-w/2, 0, -w/2, w, h, w, c)), P('legB1', (x, y, -z), (-w/2, 0, -w/2, w, h, w, c)),
                                    P('legB2', (-x, y, z), (-w/2, 0, -w/2, w, h, w, c)), P('legA2', (x, y, z), (-w/2, 0, -w/2, w, h, w, c))]
def biped(body, limb, head, leg=12, bw=8, bh=12, aw=4, al=12, hs=8, extra=()):
    y = 24 - leg - bh
    return [P('head', (0, y, 0), (-hs/2, -hs, -hs/2, hs, hs, hs, head), *extra), P('body', (0, y, 0), (-bw/2, 0, -3, bw, bh, 6, body)),
            P('armA', (-bw/2 - aw/2, y + 1, 0), (-aw/2, -1, -aw/2, aw, al, aw, limb)), P('armB', (bw/2 + aw/2, y + 1, 0), (-aw/2, -1, -aw/2, aw, al, aw, limb)),
            P('legA1', (-bw/4, 24 - leg, 0), (-2, 0, -2, 4, leg, 4, limb)), P('legB1', (bw/4, 24 - leg, 0), (-2, 0, -2, 4, leg, 4, limb))]

# ключ, ru, en, вид (calm|brute|boss), здоровье, урон, скорость, ширина, высота, глаза, части
MOBS = [
 ('rose_deer', 'Розовый олень', 'Rose Deer', 'calm', 14, 0, .22, .9, 1.4, '#3a1830',
  [P('head', (0, 9, -7), (-3, -5, -6, 6, 6, 7, '#e790bc'), (-2, -2, -9, 4, 3, 3, '#f6d0e2'), (-6, -12, -2, 2, 8, 2, '#f4e4cc'), (4, -12, -2, 2, 8, 2, '#f4e4cc'), (-8, -10, -2, 2, 2, 2, '#f4e4cc'), (6, -10, -2, 2, 2, 2, '#f4e4cc')),
   P('body', (0, 11, 0), (-4, -3, -8, 8, 8, 16, '#d8709f'), (-1.5, -4, 8, 3, 3, 2, '#fbe8f0'))] + legs(2.5, 6, 16, 3, 8, '#b85683')),
 ('amber_beetle', 'Янтарный жук', 'Amber Beetle', 'brute', 20, 4, .27, 1.1, .8, '#fff2a0',
  [P('head', (0, 18, -8), (-4, -3, -5, 8, 6, 5, '#6a3c14'), (-4, -1, -9, 2, 2, 4, '#3c200c'), (2, -1, -9, 2, 2, 4, '#3c200c'), (-1, -6, -5, 2, 3, 2, '#f0b030')),
   P('body', (0, 17, 0), (-7, -6, -8, 14, 9, 16, '#e89c1c'), (-1, -7, -7, 2, 1, 14, '#6a3c14'))]
  + legs(7.5, 5, 19, 2, 5, '#4a280e') + [P('legA3', (-7.5, 19, 0), (-1, 0, -1, 2, 5, 2, '#4a280e')), P('legB3', (7.5, 19, 0), (-1, 0, -1, 2, 5, 2, '#4a280e'))]),
 ('azure_spirit', 'Ледяной дух', 'Frost Spirit', 'brute', 18, 4, .28, .7, 1.7, '#ffffff',
  [P('head', (0, 6, 0), (-4, -8, -4, 8, 8, 8, '#a8e4f6')), P('float1', (0, 7, 0), (-3, 0, -2, 6, 8, 4, '#58b8e4'), (-2, 8, -1.5, 4, 4, 3, '#3a8cc8'), (-1, 12, -1, 2, 3, 2, '#2a6aa8')),
   P('spin1', (0, 10, 0), (-9, -2, -1, 2, 7, 2, '#d4f6ff'), (7, -2, -1, 2, 7, 2, '#d4f6ff'), (-1, -2, -9, 2, 7, 2, '#d4f6ff'), (-1, -2, 7, 2, 7, 2, '#d4f6ff'))]),
 ('ash_golem', 'Угольный голем', 'Cinder Golem', 'brute', 40, 7, .2, 1.1, 2.1, '#ffb030',
  biped('#48404a', '#3a323c', '#554a56', leg=10, bw=14, bh=13, aw=5, al=17, hs=7, extra=((-1, -10, -1, 2, 3, 2, '#e8502e'),))),
 ('moss_boar', 'Моховой кабан', 'Moss Boar', 'calm', 18, 0, .2, 1.0, 1.0, '#101808',
  [P('head', (0, 15, -8), (-5, -4, -7, 10, 9, 8, '#7a6040'), (-3, 0, -9, 6, 4, 2, '#b89070'), (-5, 1, -10, 1, 3, 2, '#f0ead8'), (4, 1, -10, 1, 3, 2, '#f0ead8')),
   P('body', (0, 14, 0), (-6, -5, -8, 12, 10, 16, '#6a5234'), (-6.5, -7, -7, 13, 3, 14, '#4e8c2a'), (-2, -9, -2, 3, 2, 3, '#e8e060'))] + legs(3.5, 5, 19, 4, 5, '#4a3822')),
 ('lunar_hare', 'Лунный заяц', 'Moon Hare', 'calm', 8, 0, .32, .6, .8, '#7a40e0',
  [P('head', (0, 16, -4), (-3, -4, -5, 6, 6, 6, '#eceaf6'), (-3, -11, -2, 2, 7, 1, '#d8d4ec'), (1, -11, -2, 2, 7, 1, '#d8d4ec'), (-1, -1, -6, 2, 1, 1, '#c890d8')),
   P('body', (0, 18, 0), (-4, -3, -4, 8, 7, 10, '#dcd9ee'), (-2, -3, 6, 4, 4, 3, '#ffffff'))] + legs(2.5, 3, 21, 2, 3, '#b8b4d4')),
 ('coral_crab', 'Коралловый краб', 'Coral Crab', 'calm', 16, 0, .2, 1.0, .7, '#101010',
  [P('head', (0, 17, -5), (-4, -6, -1, 2, 4, 2, '#f2a088'), (2, -6, -1, 2, 4, 2, '#f2a088')),
   P('body', (0, 18, 0), (-7, -3, -5, 14, 7, 10, '#e4605c'), (-4, -5, -3, 3, 2, 3, '#20d8b0'), (2, -4, 0, 3, 1, 3, '#20d8b0')),
   P('armA', (-7, 18, -4), (-5, -2, -4, 5, 5, 4, '#f07c6c')), P('armB', (7, 18, -4), (0, -2, -4, 5, 5, 4, '#f07c6c'))]
  + legs(7, 3, 20, 2, 4, '#b84048')),
 ('night_walker', 'Звёздный странник', 'Star Walker', 'brute', 26, 6, .3, .7, 2.3, '#ffe860',
  biped('#262850', '#1c1c3c', '#303468', leg=16, bw=8, bh=12, aw=2, al=18, hs=8, extra=((-5, -10, -5, 10, 2, 10, '#4c58b8'), (-1, -13, -1, 2, 3, 2, '#ffe45c')))),
 ('aurora_keeper', 'Хранитель сияния', 'Aurora Keeper', 'boss', 400, 12, .27, 1.6, 3.4, '#ffffff',
  biped('#ece8f8', '#b6b0d8', '#f6f2ff', leg=12, bw=14, bh=14, aw=5, al=17, hs=9, extra=((-9, -12, -1, 3, 10, 2, '#e8c440'), (6, -12, -1, 3, 10, 2, '#e8c440'), (-1, -15, -1, 2, 6, 2, '#40e0c0')))
  + [P('spin1', (0, 4, 0), (-15, -3, -1.5, 3, 8, 3, '#ff5c9d'), (12, -3, -1.5, 3, 8, 3, '#35d4ff'), (-1.5, -3, -15, 3, 8, 3, '#5fe04a'), (-1.5, -3, 12, 3, 8, 3, '#ff9d14'))]),
]
GEM = {'rose_deer': 'rose', 'amber_beetle': 'amber', 'azure_spirit': 'azure', 'ash_golem': 'ash', 'moss_boar': 'moss', 'lunar_hare': 'lunar', 'coral_crab': 'coral', 'night_walker': 'night'}
KEYS = list(GEM.values())

def size(b): return [max(1, int(round(v))) for v in b[3:6]]
def build(key, parts, eye):
    rnd = random.Random(key); W = 128
    tex = Image.new('RGBA', (W, W)); glow = Image.new('RGBA', (W, W))
    x = y = row = 0; java = []
    for name, pivot, boxes in parts:
        code = 'ModelPartBuilder.create()'
        for n, b in enumerate(boxes):
            w, h, d = size(b); bw, bh = 2 * (w + d), d + h
            if x + bw > W: x, y, row = 0, y + row, 0
            assert y + bh <= W, key
            c = tx.ramp(b[6], 1.0)
            def face(fx, fy, fw, fh, lvl):
                for j in range(fh):
                    for i in range(fw):
                        k = lvl
                        if fw > 2 and fh > 2:
                            if j == 0: k = min(4, lvl + 1)
                            elif j == fh - 1 or i == fw - 1: k = max(0, lvl - 1)
                            elif (i * 7 + j * 5 + n) % 11 == 0: k = max(0, lvl - 1)
                            elif (i * 3 + j * 11 + n) % 17 == 0: k = min(4, lvl + 1)
                        tex.putpixel((x + fx + i, y + fy + j), c[k] + (255,))
            face(d, 0, w, d, 3); face(d + w, 0, w, d, 1)
            face(0, d, d, h, 1); face(d, d, w, h, 2); face(d + w, d, d, h, 1); face(2 * d + w, d, w, h, 2)
            if name == 'head' and n == 0 and w >= 6:      # глаза на морде
                ey = y + d + max(1, h // 3); e = tx.hx(eye) + (255,)
                for ex in (x + d + 1, x + d + w - 3):
                    for i in (0, 1):
                        tex.putpixel((ex + i, ey), e); glow.putpixel((ex + i, ey), e)
            if key == 'coral_crab' and name == 'head':
                for i in (0, 1): tex.putpixel((x + d + i, y + d), tx.hx(eye) + (255,))
            if b[6] in ('#e8502e', '#40e0c0', '#ffe45c', '#d4f6ff') or name == 'spin1':
                reg = (x, y, x + bw, y + bh); part = tex.crop(reg); glow.paste(part, reg, part)
            code += '.uv(%d, %d).cuboid(%sf, %sf, %sf, %sf, %sf, %sf)' % (x, y, b[0], b[1], b[2], w, h, d)
            x += bw; row = max(row, bh)
        java.append('        root.addChild("%s", %s, ModelTransform.pivot(%sf, %sf, %sf));' % ((name, code) + tuple(pivot)))
    tex.save(A + 'textures/entity/%s.png' % key); glow.save(A + 'textures/entity/%s_glow.png' % key)
    return ('    public static TexturedModelData %s() {\n        ModelData data = new ModelData();\n        ModelPartData root = data.getRoot();\n%s\n        return TexturedModelData.of(data, 128, 128);\n    }\n'
            % (key, '\n'.join(java)))

def w(p, o): json.dump(o, open(p, 'w'), ensure_ascii=False, indent=2)

def run():
    methods = []; lang = {}
    for key, ru, en, kind, hp, dmg, spd, wd, ht, eye, parts in MOBS:
        methods.append(build(key, parts, eye))
        lang['entity.eternalsnow.' + key] = (ru, en)
        lang['item.eternalsnow.%s_spawn_egg' % key] = ('Яйцо призыва: ' + ru, en + ' Spawn Egg')
        w(A + 'models/item/%s_spawn_egg.json' % key, {'parent': 'minecraft:item/template_spawn_egg'})
        def e(item, a, b): return {'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'eternalsnow:' + item, 'functions': [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': a, 'max': b}}]}]}
        pools = [e(k + '_gem', 4, 8) for k in KEYS] if kind == 'boss' else [e(GEM[key] + '_gem', 0, 2), e(GEM[key] + '_fruit', 0, 1)]
        w(D + 'loot_table/entities/%s.json' % key, {'type': 'minecraft:entity', 'pools': pools})
    for key, ru, en, kind, *_ in MOBS:
        if kind == 'boss': continue
        p = D + 'worldgen/biome/aurora_%s.json' % GEM[key]; d = json.load(open(p))
        group = 'creature' if kind == 'calm' else 'monster'
        d['spawners'][group] = [s for s in d['spawners'][group] if s['type'] != 'eternalsnow:' + key]
        d['spawners'][group].append({'type': 'eternalsnow:' + key, 'weight': 60, 'minCount': 2 if kind == 'calm' else 1, 'maxCount': 3 if kind == 'calm' else 2})
        d['creature_spawn_probability'] = 0.2
        w(p, d)
    # сердце сияния — призыв босса
    lang['item.eternalsnow.aurora_heart'] = ('Сердце сияния', 'Aurora Heart')
    im = tx.paint("""................
................
...000....000...
..04430..02230..
.0443330022221..
.0433333222221..
.0333333222221..
..03333222221...
...033222221....
....0222221.....
.....02221......
......021.......
.......0........
................
................
................""".split(), [(40, 20, 60), (40, 20, 60), (90, 200, 235), (235, 110, 200), (255, 225, 245)])
    im.save(A + 'textures/item/aurora_heart.png')
    w(A + 'models/item/aurora_heart.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'eternalsnow:item/aurora_heart'}})
    w(D + 'recipe/aurora_heart.json', {'type': 'minecraft:crafting_shapeless', 'ingredients': [{'item': 'eternalsnow:%s_gem' % k} for k in KEYS], 'result': {'id': 'eternalsnow:aurora_heart', 'count': 1}})
    for lg, i in (('ru_ru', 0), ('en_us', 1)):
        p = A + 'lang/%s.json' % lg; d = json.load(open(p)); d.update({k: v[i] for k, v in lang.items()}); w(p, d)
    open(J + 'AuroraModels.java', 'w').write('''package com.eternalsnow;

import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;

/** Создано скриптом aurora_mobs.py — руками не править. */
public final class AuroraModels {
    private AuroraModels() {
    }

''' + '\n'.join(methods) + '}\n')
    names = lambda parts: ', '.join('"%s"' % p[0] for p in parts)
    c = ['        add(AuroraMobs.%s, "%s", AuroraModels::%s, %sf, %sf, new String[]{%s});' % (k.upper(), k, k, round(wd / 2, 2), 1.4 if kind == 'boss' else 1.0, names(parts))
         for k, _, _, kind, _, _, _, wd, _, _, parts in MOBS]
    s = open(J + 'AuroraMobsClient.java').read()
    a, b = s.index('// <mobs>') + len('// <mobs>\n'), s.index('        // </mobs>')
    open(J + 'AuroraMobsClient.java', 'w').write(s[:a] + '\n'.join(c) + '\n' + s[b:])
    s = open(J + 'AuroraMobs.java').read()
    decl = []
    for k, _, _, kind, hp, dmg, spd, wd, ht, eye, parts in MOBS:
        cls = {'calm': 'Calm', 'brute': 'AbyssMobs.Brute', 'boss': 'Keeper'}[kind]
        group = 'CREATURE' if kind == 'calm' else 'MONSTER'
        col = int(parts[0][2][0][6][1:], 16)
        decl.append('    public static final EntityType<%s> %s = mob("%s", %s::new, SpawnGroup.%s,\n            %sf, %sf, %d, %d, %s, 0x%06x, 0x%06x);' % (cls, k.upper(), k, cls, group, wd, ht, hp, dmg, spd, col, int(eye[1:], 16)))
    a, b = s.index('// <types>') + len('// <types>\n'), s.index('    // </types>')
    open(J + 'AuroraMobs.java', 'w').write(s[:a] + '\n'.join(decl) + '\n' + s[b:])
    print('mobs', len(MOBS))
if __name__ == '__main__': run()
