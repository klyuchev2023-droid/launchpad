import sys, os, math, struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mathutils
D=sys.argv[1]; OUT=sys.argv[2]
def rd(f):
    b=open(D+'/'+f,'rb').read(); p=[0]
    def u(fmt):
        v=struct.unpack_from(fmt,b,p[0]); p[0]+=struct.calcsize(fmt); return v
    def s():
        n=u('>H')[0]; r=b[p[0]:p[0]+n].decode(); p[0]+=n; return r
    return u,s
F=[(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(4,5,1,0),(3,2,6,7)]
def mat(c):
    n='v%02x%02x%02x_%d'%c[:4]
    return noise_mat(n,c[:3],8,bool(c[4]))
def cube(par,V,c):
    mesh('b',V,[f[::-1] for f in F],[[(0,0),(1,0),(1,1),(0,1)]]*6,mat(c),par)
u,s=rd('items.bin'); items={}
for i in range(u('>i')[0]):
    n=s(); L=[]
    for k in range(u('>i')[0]):
        c=u('>5B'); v=u('>24h'); L.append((c,[mathutils.Vector(v[j:j+3])/100 for j in range(0,24,3)]))
    items[n]=L
G={'teleport_scythe':(-45,0,-12),'flight_sword':(-45,0,-12),'storm_blade':(-45,0,-12),'frost_blade':(-45,0,-12),'shadow_dagger':(-45,0,-9),'forest_staff':(-45,0,-9),'quantum_pickaxe':(-45,0,-12),'grapple_anchor':(-45,0,-9),'obsidian_stick':(-17,-6,-11),'grapple_rod':(-21,-6,-10)}
def setup(scale,target,res):
    reset(); r=root(); r.scale=(1,1,1); r.rotation_euler=(math.pi/2,0,0)
    camera(target,10,scale,0,0,res); return r
# эффекты: по нескольку кадров
u,s=rd('effects.bin')
sign=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
E={}
for i in range(u('>i')[0]):
    n=s(); nf,nb=u('>ii'); cs=[u('>5B') for _ in range(nb)]
    fr=[]
    for f in range(nf):
        row=[]
        for k in range(nb):
            if u('>B')[0]==0: row.append(None); continue
            v=u('>12h'); row.append([mathutils.Vector(v[j:j+3])/100 for j in range(0,12,3)])
        fr.append(row)
    E[n]=(cs,fr)
pick=(3,7,11,17,24)
r=setup(max(len(pick)*52,len(E)*48),(len(pick)*52/2-26,0,-(len(E)*48)/2+24),(1300,int(1300*len(E)*48/(len(pick)*52))))
for row,(n,(cs,fr)) in enumerate(E.items()):
    for col,f in enumerate(pick):
        cell=empty('c',r,(col*52,-row*48,0))
        box(cell,-.5,-.5,-30,1,1,1,noise_mat('mid',(255,255,255),0,True))
        for c,v in zip(cs,fr[f]):
            if v is None: continue
            cen,a,b_,d=v
            cube(cell,[cen+a*x+b_*y+d*z for x,y,z in sign],c)
render(OUT+'/fx.png')
