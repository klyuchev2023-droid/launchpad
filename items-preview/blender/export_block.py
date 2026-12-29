# камень телепорта: та же модель, что в руке, но как блок высотой 2 (json Minecraft)
import sys, os, math, json, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mathutils
import items3d as I
from PIL import Image
RES=sys.argv[1]; A=RES+'/assets/eternalsnow'
reset(); s=empty('s'); I.P=s
_ring=I.ring   # в блоке повороты только по 22.5 градуса, поэтому кольца из 16 частей
I.ring=lambda x,y,z,R,t,c,n=16,g=False,flat=False: _ring(x,y,z,R,t,c,16,g,flat)
I.teleport_stone(); bpy.context.view_layer.update()
ms=[]; st=[s]
while st:
    o=st.pop(0); st+=list(o.children)
    if o.type=='MESH': ms.append(o)
inv=s.matrix_world.inverted()
boxes=[]
for o in ms:
    n=o.data.materials[0].name.split('.')[0]
    boxes.append(((int(n[:6],16),int(n[6])),[inv@o.matrix_world@v.co for v in o.data.vertices]))
ylo=min(p.y for _,V in boxes for p in V); yhi=max(p.y for _,V in boxes for p in V)
k=32/(yhi-ylo)
colors=sorted({c for c,_ in boxes}); assert len(colors)<=16
# палитра 64x64: клетка 16x16 на каждый цвет
img=Image.new('RGBA',(64,64),(0,0,0,255)); rnd=random.Random(3)
for i,(c,g) in enumerate(colors):
    for x in range(16):
        for y in range(16):
            d=rnd.choice((-9,-4,0,0,0,4,9))
            img.putpixel((i%4*16+x,i//4*16+y),tuple(max(0,min(255,((c>>sh)&255)+d)) for sh in (16,8,0))+(255,))
img.save(A+'/textures/block/teleport_stone_3d.png')
def fit(V):
    """бокс + один поворот на 0, ±22.5 или ±45 градусов, самый близкий к настоящему"""
    cen=(V[0]+V[6])/2; best=None
    for axis in 'xyz':
        for ang in (0,-22.5,22.5,-45,45):
            R=mathutils.Matrix.Rotation(math.radians(ang),3,axis.upper())
            L=[R.transposed()@(p-cen) for p in V]
            half=mathutils.Vector([max(abs(p[i]) for p in L) for i in range(3)])
            vol=half.x*half.y*half.z
            if best is None or vol<best[0]-1e-4: best=(vol,axis,ang,half,cen)
    return best
parts={'bottom':[],'top':[]}
for col,V in boxes:
    _,axis,ang,h,c=fit(V)
    cen=[8+c.x*k,(c.y-ylo)*k,8+c.z*k]
    part='top' if cen[1]>=16 else 'bottom'
    if part=='top': cen[1]-=16
    fr=[round(cen[i]-h[i]*k,3) for i in range(3)]; to=[round(cen[i]+h[i]*k,3) for i in range(3)]
    assert min(fr)>=-16 and max(to)<=32,(fr,to)
    i=colors.index(col); u,v=i%4*4+.25,i//4*4+.25
    el={'from':fr,'to':to,'faces':{f:{'uv':[u,v,u+3.5,v+3.5],'texture':'#c'} for f in ('north','south','east','west','up','down')}}
    if ang: el['rotation']={'origin':[round(v_,3) for v_ in cen],'axis':axis,'angle':ang}
    if col[1]: el['shade']=False
    parts[part].append(el)
for part,els in parts.items():
    json.dump({'ambientocclusion':False,'textures':{'c':'eternalsnow:block/teleport_stone_3d','particle':'eternalsnow:block/teleport_stone_'+part},'elements':els},
              open(A+'/models/block/teleport_stone_%s.json'%part,'w'),separators=(',',':'))
    print(part,len(els))
# проверочный рендер из того, что записано в json
reset(); r=root(); r.scale=(1,1,1); r.rotation_euler=(math.pi/2,0,0)
pal=bpy.data.images.load(A+'/textures/block/teleport_stone_3d.png'); mats={g:material(pal,g) for g in (False,True)}
for part,dy,dx in (('bottom',0,0),('top',16,0),('bottom',0,28),('top',16,28)):
    for el in json.load(open(A+'/models/block/teleport_stone_%s.json'%part))['elements']:
        f,t=el['from'],el['to']
        V=[mathutils.Vector(((f,t)[a][0],(f,t)[b][1],(f,t)[c][2])) for a,b,c in ((0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1))]
        if 'rotation' in el:
            o=mathutils.Vector(el['rotation']['origin']); R=mathutils.Matrix.Rotation(math.radians(el['rotation']['angle']),3,el['rotation']['axis'].upper())
            V=[o+R@(p-o) for p in V]
        if dx: V=[mathutils.Matrix.Rotation(math.radians(45),3,'Y')@(p-mathutils.Vector((8,0,8))) +mathutils.Vector((8+dx,0,8)) for p in V]
        V=[p+mathutils.Vector((0,dy,0)) for p in V]
        u=el['faces']['north']['uv']; q=[(u[0]/16,1-u[3]/16),(u[2]/16,1-u[3]/16),(u[2]/16,1-u[1]/16),(u[0]/16,1-u[1]/16)]
        F=[(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(4,5,1,0),(3,2,6,7)]
        mesh('e',V,[x[::-1] for x in F],[q]*6,mats[el.get('shade') is False],r)
camera((22,0,16),100,54,0,14,(900,640)); render('/home/claude/work/vf/block.png')
