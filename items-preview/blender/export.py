import sys, os, re, struct, math, inspect, json, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from PIL import Image
import newbosses as nb, models, boss_anim
SRC=sys.argv[1]; RES=SRC+'/main/resources/assets/eternalsnow'
REAL=nb.sm
ENV={'sm':REAL}
def patched(fn,mod):
    s=inspect.getsource(fn)
    s=re.sub(r"    def sm\(a,b,x\):\n.*\n","",s)
    s=re.sub(r"(\n\s+head=(?:E|empty)\([^\n]*)",r"\1\n    head.name='HEAD'",s)
    ns=dict(mod.__dict__); ns['sm']=lambda a,b,x:ENV['sm'](a,b,x); ns['phase']=lambda t:phase(t)
    exec(s,ns); return ns[fn.__name__]
def phase(t):
    sm=ENV['sm']; w=math.tau*t
    return (w, math.sin(w*2), sm(.4,.64,t)*(1-sm(.66,.74,t)), sm(.66,.74,t)*(1-sm(.86,1,t)), sm(.42,.62,t)*(1-sm(.84,.98,t)))
FN={'guardian':patched(models.guardian,models)}
for k,f in nb.NEW.items(): FN[k]=patched(f,nb)
# цвета материалов
src=inspect.getsource(models.M)
ns={}; exec("T="+re.search(r"T=(\{.*?\})\n\s+G=",src,re.S)[1]+"\nG="+re.search(r"G=(\{.*?\})\n",src)[1],ns)
def colour(boss,name):
    if boss=='guardian':
        return (ns['G'][name],14,True) if name in ns['G'] else (*ns['T'][name],False)
    return (nb.G[name],14,True) if name in nb.G else (*nb.T[name],False)

def old_height(v):
    """высота старой модели (от макушки до ступней), в единицах модели"""
    java=open(SRC+'/main/java/com/eternalsnow/BossModels.java').read()
    if 'private static void build_%s('%v not in java: return 46.0   # новые боссы без старой модели
    body=java.split('private static void build_%s('%v)[1].split('private static void')[0]
    num=lambda s:[float(a.strip().rstrip('f')) for a in s.split(',')]
    ys=[]
    for m in re.finditer(r'addChild\("\w+", ModelPartBuilder\.create\(\)(.*?), ModelTransform\.of\(([^)]*)\)\);',body):
        b,t=m.groups(); c=re.search(r'cuboid\(([^)]*?)(?:, new Dilation\(([\d.]+)f\))?\)',b)
        if not c: continue
        par_y=num(t)[1]; x,y,z,w,h,d=num(c[1]); dil=float(c[2] or 0)
        ys.append(par_y+y-dil)
    return 24-min(ys)

CW,CH,COLS=128,64,4
def export(v):
    reset(); r=root(); ENV['sm']=REAL; anim=FN[v](r)
    g=r.children[0] if len(r.children)==1 else None
    assert g is not None
    order=[]
    def walk(o,par):
        if o.type!='EMPTY': return
        i=len(order); order.append((o,par))
        for c in sorted(o.children,key=lambda c:c.name): walk(c,i)
    walk(g,-1)
    def sample(full):
        ENV['sm']=REAL if full else (lambda a,b,x:0.0)
        out=[]
        for f in range(40):
            anim(f/40)
            out.append([[*o.location,*o.rotation_euler,*o.scale] for o,_ in order])
        return out
    idle=sample(False); full=sample(True)
    ENV['sm']=lambda a,b,x:0.0; anim(0); bpy.context.view_layer.update()
    base=idle[0]
    for f in range(1): anim(0)
    bpy.context.view_layer.update()
    clips=boss_anim.make(v,g,r,[o for o,_ in order],idle)
    anim(0); bpy.context.view_layer.update()
    moving=[any(abs(S[f][i][k]-base[i][k])>1e-4 for S in clips for f in range(40) for k in range(9)) for i in range(len(order))]
    # коробки
    boxes=[[] for _ in order]; mats=[]
    for i,(o,_) in enumerate(order):
        for c in o.children:
            if c.type!='MESH': continue
            a=c.data.vertices[0].co; b=c.data.vertices[6].co; m=c.data.materials[0].name
            if m not in mats: mats.append(m)
            boxes[i].append((a.x,a.y,a.z,b.x-a.x,b.y-a.y,b.z-a.z,mats.index(m)))
    # низ и верх по стоящей позе (в координатах модели); летающие мелочи не считаются
    inv=r.matrix_world.inverted()
    def extent(o):
        pts=[inv@(c.matrix_world@vert.co) for c in o.children if c.type=='MESH' for vert in c.data.vertices]
        return pts
    ys=[p.y for i,(o,_) in enumerate(order) if min(o.matrix_world.to_scale())*16>.01 for p in extent(o)]
    bottom=max(ys)
    body=ys
    top=min(body)
    # ноги: неподвижные коробки прямо под корнем
    legs=[0]*len(order)
    for i,(o,par) in enumerate(order):
        still=not any(abs(S[f][i][k]-base[i][k])>1e-4 for S in (idle,full) for f in range(40) for k in range(9))
        if par==0 and still and boxes[i] and abs(o.location.x)>2: legs[i]=1 if o.location.x<0 else 2
    pivot={s:min(p.y for i,(o,_) in enumerate(order) if legs[i]==s for p in extent(o)) for s in (1,2) if s in legs}
    if v=='end_guard':
        for i,(o,par) in enumerate(order):
            if par==0 and abs(abs(o.location.x)-9)<.01 and abs(o.location.y-17)<6: legs[i]=3 if (o.location.x<0)==(o.location.z<0) else 4
    scale=min(1.0,old_height(v)/(bottom-top))
    # текстуры
    rows=(len(mats)+COLS-1)//COLS
    H=64
    while H<rows*CH: H*=2
    tex=Image.new('RGBA',(CW*COLS,H),(0,0,0,0)); glow=tex.copy()
    for k,m in enumerate(mats):
        base_c,var,is_glow=colour(v,m); rnd=random.Random(m)
        cell=Image.new('RGBA',(CW,CH))
        cell.putdata([tuple(max(0,min(255,c+d)) for c in base_c)+(255,) for d in (rnd.choice((-var,-var//2,0,0,var//2,var)) for _ in range(CW*CH))])
        p=((k%COLS)*CW,(k//COLS)*CH); tex.paste(cell,p)
        if is_glow: glow.paste(cell,p)
    tex.save(RES+'/textures/entity/boss3d/%s.png'%v); glow.save(RES+'/textures/entity/boss3d/%s_glow.png'%v)
    # двоичный файл модели
    out=bytearray()
    out+=struct.pack('>iiffff',CW*COLS,H,scale,24-bottom,pivot.get(1,0),pivot.get(2,0))
    out+=struct.pack('>i',len(order))
    for i,(o,par) in enumerate(order):
        head=o.name.startswith('HEAD')
        out+=struct.pack('>iBBB',par,legs[i],head,moving[i])
        out+=struct.pack('>9f',*base[i])
        out+=struct.pack('>i',len(boxes[i]))
        for x,y,z,w,h,d,m in boxes[i]:
            assert 2*(w+d)<=CW and d+h<=CH,(v,w,h,d)
            out+=struct.pack('>6fii',x,y,z,w,h,d,(m%COLS)*CW,(m//COLS)*CH)
        if moving[i]:
            for S in clips:
                for f in range(40): out+=struct.pack('>9f',*S[f][i])
    open(RES+'/boss3d/%s.bin'%v,'wb').write(out)
    print(v,'nodes',len(order),'moving',sum(moving),'scale %.2f'%scale,'bottom %.1f top %.1f'%(bottom,top),'legs',sum(1 for l in legs if l),'head',sum(o.name.startswith('HEAD') for o,_ in order),'kb',len(out)//1024)
os.makedirs(RES+'/textures/entity/boss3d',exist_ok=True); os.makedirs(RES+'/boss3d',exist_ok=True)
for v in ['guardian']+list(nb.NEW): export(v)
