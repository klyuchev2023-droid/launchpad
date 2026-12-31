# рисует модель прямо из файлов мода, теми же формулами, что и Java
import sys, os, struct, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from PIL import Image
RES=sys.argv[1]; OUT=sys.argv[2]
def load(v):
    f=open(RES+'/boss3d/%s.bin'%v,'rb')
    R=lambda s:struct.unpack('>'+s,f.read(struct.calcsize('>'+s)))
    W,H,scale,off,p1,p2=R('iiffff'); nodes=[]
    for i in range(R('i')[0]):
        par,leg,head,mov=R('iBBB'); base=R('9f'); boxes=[R('6fii') for _ in range(R('i')[0])]
        full=None
        if mov:
            idle=[R('9f') for _ in range(40)]; full=([*idle],[R('9f') for _ in range(40)])
        nodes.append((par,leg,base,boxes,full))
    return W,H,scale,off,nodes
for v in sys.argv[3:]:
    reset(); r=root(); W,H,scale,off,nodes=load(v)
    tex=Image.open(RES+'/textures/entity/boss3d/%s.png'%v); glow=Image.open(RES+'/textures/entity/boss3d/%s_glow.png'%v)
    mats={}
    def mat(u,vv):
        if (u,vv) not in mats:
            c=tex.crop((u,vv,u+16,vv+16)).convert('RGBA'); g=glow.getpixel((u,vv))[3]>0
            img=bpy.data.images.new('m%d_%d'%(u,vv),16,16,alpha=True)
            img.pixels=[x/255 for p in c.getdata() for x in p]; img.pack(); mats[(u,vv)]=material(img,g)
        return mats[(u,vv)]
    for frame,label in ((None,'idle'),(31,'attack')):
        for o in list(r.children_recursive): bpy.data.objects.remove(o)
        made=[]
        for i,(par,leg,base,boxes,clips) in enumerate(nodes):
            t=base if clips is None else (clips[0][0] if frame is None else clips[1][frame])
            loc=list(t[:3])
            if i==0: loc[1]+=off
            e=empty('n%d'%i,r if par<0 else made[par],loc,t[3:6]); e.scale=t[6:9]; made.append(e)
            for x,y,z,w,h,d,u,vv in boxes: box(e,x,y,z,w,h,d,mat(u,vv))
        if not any(o.type=='CAMERA' for o in bpy.context.scene.objects):
            # земля (y=24 в модели) внизу кадра
            camera((0,0,-24/16+1.9),10,4.8,28,11,(480,480))
        render('%s/%s_%s.png'%(OUT,v,label))
