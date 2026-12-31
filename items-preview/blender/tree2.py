import math
src = open('export.py').read().split('def export(v):')[0]
import sys; sys.argv = ['x', '/home/claude/work/mod/eternalsnow/src']
g = {'__file__': '/home/claude/work/sc/export.py'}; exec(src, g)
import bpy
for v in ['guardian'] + list(g['nb'].NEW):
    g['reset'](); r = g['root'](); g['ENV']['sm'] = g['REAL']; g['FN'][v](r)
    boss = r.children[0]
    bpy.context.view_layer.update()
    inv = r.matrix_world.inverted()
    def all_(o): return [o] + [q for c in o.children if c.type == 'EMPTY' for q in all_(c)]
    tor = max((c for c in boss.children if c.type == 'EMPTY'), key=lambda c: len(all_(c)))
    out = []
    for c in sorted(tor.children, key=lambda c: c.name):
        if c.type != 'EMPTY': continue
        pts = [inv @ (m.matrix_world @ vv.co) for e in all_(c) for m in e.children if m.type == 'MESH' for vv in m.data.vertices]
        if len(all_(c)) < 2 and 'HEAD' not in c.name: continue
        cx = sum(p.x for p in pts)/len(pts); cy = sum(p.y for p in pts)/len(pts)
        out.append('%s[at %d,%d c %d,%d n%d k%d]' % (c.name.replace('empty','e'), round(c.location.x), round(c.location.y), cx, cy, len(all_(c)), len([k for k in c.children if k.type=='EMPTY'])))
    print(v, tor.name, ' '.join(out))
