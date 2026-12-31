import math
src = open('export.py').read().split('def export(v):')[0]
import sys; sys.argv = ['x', '/home/claude/work/mod/eternalsnow/src']
g = {'__file__': '/home/claude/work/sc/export.py'}; exec(src, g)
import bpy
for v in ['guardian'] + list(g['nb'].NEW):
    g['reset'](); r = g['root'](); g['ENV']['sm'] = g['REAL']; g['FN'][v](r)
    boss = r.children[0]
    out = []
    for c in sorted(boss.children, key=lambda c: c.name):
        if c.type != 'EMPTY': continue
        kids = [k for k in c.children if k.type == 'EMPTY']
        nb = len([m for m in c.children if m.type == 'MESH'])
        out.append('%s(%d,%d,%d b%d k%d)' % (c.name.replace('empty', 'e'), *[round(q) for q in c.location], nb, len(kids)))
    print(v, len(boss.children), '::', ' '.join(out))
