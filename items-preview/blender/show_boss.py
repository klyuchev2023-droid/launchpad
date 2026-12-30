import pickle
import show_mobs as s
T = '/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/entity/boss3d/'
F = pickle.load(open('/tmp/claude-0/show/bossfaces.pkl', 'rb'))
names = {'guardian': 'Страж камней', 'abyss': 'Бездна', 'hell': 'Адский', 'end_guard': 'Страж Края', 'ice_king': 'Ледяной король',
         'forest_keeper': 'Хранитель леса', 'desert_pharaoh': 'Фараон', 'lich': 'Лич', 'shadow': 'Тень'}
items = [(names[v], s.render(f, T + v + '.png', W, H, size=(420, 460), az=28, el=10)) for v, (f, W, H, R, m) in F.items()]
s.sheet(items, '/tmp/claude-0/show/Боссы HD.png', 3)
