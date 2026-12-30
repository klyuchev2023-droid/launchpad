import sys, os, math, struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mathutils
import items3d as I
import fx as F
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
def parse(m):
    n=m.name.split('.')[0]
    if n.startswith('a') and '_' in n: return int(n[1:7],16),int(int(n.split('_')[1])*2.55),1
    return int(n[:6],16),255,int(n[6])
def utf(s): b=s.encode(); return struct.pack('>H',len(b))+b
def meshes(s):
    out=[]; st=[s]
    while st:
        o=st.pop(0); st+=sorted(o.children,key=lambda c:c.name)
        if o.type=='MESH': out.append(o)
    return out
def corners(s,o):
    m=s.matrix_world.inverted()@o.matrix_world
    return [m@v.co for v in o.data.vertices]
def rgba(o):
    c,a,g=parse(o.data.materials[0]); return struct.pack('>BBBBB',c>>16,(c>>8)&255,c&255,a,g)

# ---- предметы ----
NAMES=[n for _,l in I.LIST for n,_ in l]+['hook','grapple_rod_cast','arena_stone']
data=struct.pack('>i',len(NAMES)); total=0
for n in NAMES:
    reset(); s=empty('s'); I.P=s
    I.hook(0,2,0) if n=='hook' else getattr(I,n.replace('_cast',''))()
    bpy.context.view_layer.update()
    ms=meshes(s)
    if n=='grapple_rod_cast':
        # без висящей лески и крюка: они летят отдельно
        def tail(o):
            v=corners(s,o); c=(v[0]+v[6])/2; return c.x>2.5 and c.y<9
        ms=[o for o in ms if not tail(o)]
    total+=len(ms)
    data+=utf(n)+struct.pack('>i',len(ms))
    for o in ms:
        data+=rgba(o)+b''.join(struct.pack('>3h',*(round(c*100) for c in v)) for v in corners(s,o))
open(OUT+'/items.bin','wb').write(data); print('items',len(NAMES),'boxes',total,len(data))

# ---- эффекты ударов ----
# центр эффекта (в единицах сцены): цель, место удара или игрок
ORIGIN={n:(15,-4,0) for n in F.FX}
ORIGIN.update(grapple_anchor=(15,-15,0),grapple_rod=(19.5,9,3),quantum_shield=(-13,-4,0))
FIRST,LAST=11,39
F.arc=lambda *a,**k:(lambda t:None)   # взмах уже виден по самому оружию
data=struct.pack('>i',len(F.FX))
for n in F.FX:
    reset(); I.P=None; s=empty('s'); hidden=empty('hidden')
    d=F.dummy(hidden)
    if n=='grapple_rod':
        # в игре остаются только вспышка, кольца и искры в точке зацепа
        keep=empty('keep',s)
        a=F.ringfx(keep,(19.5,9,3),0x60e8ff,22,1,False,0xffd050); b_=F.ringfx(keep,(19.5,9,3),0xffffff,18,.7,False)
        bu=F.burst(keep,(19.5,9,3),(0x60e8ff,0xffd050,0xffffff),34,16,1.5,11,10)
        def run(t):
            u=F.sm(.36,.55,t); a(2+u*9,(1-u) if .36<t<.55 else 0); u=F.sm(.42,.66,t); b_(1+u*13,(1-u) if .42<t<.66 else 0); bu(t,.36,.34)
    else:
        run=getattr(F,n)(s,d)
    ms=meshes(s)
    if n=='quantum_shield':   # стрела из превью не нужна: в игре летят настоящие снаряды
        ms=[o for o in ms if parse(o.data.materials[0])[0] not in (0x8a6030,0xd0d4e0,0xe8e8f0)]
    frames=[]
    for f in range(FIRST,LAST+1):
        run(f/F.N); bpy.context.view_layer.update()
        row=[]
        for o in ms:
            v=corners(s,o)
            e=(v[1]-v[0],v[3]-v[0],v[4]-v[0])
            if sorted(x.length for x in e)[1]<.12: row.append(None); continue
            c=(v[0]+v[6])/2-mathutils.Vector(ORIGIN[n])
            row.append([c,e[0]/2,e[1]/2,e[2]/2])
        frames.append(row)
    used=[i for i in range(len(ms)) if any(r[i] for r in frames)]
    data+=utf(n)+struct.pack('>ii',len(frames),len(used))
    for i in used: data+=rgba(ms[i])
    for row in frames:
        for i in used:
            if row[i] is None: data+=b'\0'
            else: data+=b'\1'+struct.pack('>12h',*(max(-32767,min(32767,round(c*100))) for v in row[i] for c in v))
    print(n,len(used),len(data))
open(OUT+'/effects.bin','wb').write(data)
