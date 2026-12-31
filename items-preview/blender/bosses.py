import sys, re, math, os
sys.path.insert(0,os.path.dirname(__file__)); from lib import *
SRC=sys.argv[1]; OUT=sys.argv[2]; frames=[int(a) for a in sys.argv[3:]] or range(40)
N=40
java=open(SRC+'/java/com/eternalsnow/BossModels.java').read()
num=lambda s:[float(v.strip().rstrip('f')) for v in s.split(',')]
def build(v):
    body=java.split('private static void build_%s('%v)[1].split('private static void')[0]
    reset(); r=root(); parts={}; vars_={'root':r}
    tex=bpy.data.images.load(SRC+'/resources/assets/eternalsnow/textures/entity/%s.png'%{'guardian':'stone_guardian','abyss':'abyss_keeper','hell':'hell_lord'}.get(v,v))
    mat=material(tex)
    for m in re.finditer(r'ModelPartData (\w+) = (\w+)\.addChild\("(\w+)", ModelPartBuilder\.create\(\)(.*?), ModelTransform\.of\(([^)]*)\)\);',body):
        var,par,name,b,t=m.groups(); t=num(t)
        e=empty(name,vars_[par],t[:3],t[3:]); vars_[var]=e; parts[name]=(e,tuple(t[:3]),tuple(t[3:]))
        c=re.search(r'uv\((\d+), (\d+)\).*?cuboid\(([^)]*?)(?:, new Dilation\(([\d.]+)f\))?\)',b)
        if c: box(e,*num(c[3]),mat,uv=(int(c[1]),int(c[2])),dil=float(c[4] or 0),name=name)
    return parts
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def animate(v,P,t):
    """t от 0 до 1: первая половина — покой, вторая — коронный удар босса. Повороты и сдвиги в тех же единицах, что в игре."""
    w=math.tau*t
    def rot(n,p=0,y=0,r=0):
        if n in P:
            e,_,b=P[n]; e.rotation_euler=(b[0]+p,b[1]+y,b[2]+r)
    def mov(n,x=0,y=0,z=0):
        if n in P:
            e,b,_=P[n]; e.location=(b[0]+x,b[1]+y,b[2]+z)
    br=math.sin(w*2)
    up=smooth(.45,.66,t)*(1-smooth(.68,.76,t))      # замах
    hit=smooth(.68,.76,t)*(1-smooth(.86,1,t))        # удар
    cast=smooth(.45,.62,t)*(1-smooth(.85,1,t))       # заклинание
    fx={'bob':0}
    base=dict(rp=0.05*br,lp=-0.05*br,rr=0.08+0.04*br,lr=-0.08-0.04*br,bp=0.03*br,hp=0,hy=0.25*math.sin(w),by=0)
    if v in('guardian','forest_keeper'):   # удар по земле двумя руками
        base.update(rp=base['rp']-2.9*up-0.7*hit,lp=base['lp']-2.9*up-0.7*hit,bp=-0.2*up+0.55*hit,hp=-0.25*up+0.3*hit)
    elif v=='hell':                         # таран рогами
        base.update(bp=-0.15*up+0.65*hit,hp=-0.3*up+0.5*hit,rp=0.9*up-1.6*hit,lp=0.9*up-1.6*hit,rr=0.2+0.5*up,lr=-0.2-0.5*up)
    elif v=='abyss':                        # длинные руки: крест-накрест
        base.update(rp=-1.5*up-1.3*hit,lp=-1.5*up-1.3*hit,rr=0.08+1.4*up-0.7*hit,lr=-0.08-1.4*up+0.7*hit,bp=0.3*hit)
    elif v=='end_guard':                    # прыжок и удар панцирем
        fx['bob']=-9*up+1.5*hit; base.update(rp=-1.8*up+0.3*hit,lp=-1.8*up+0.3*hit,bp=-0.35*up+0.2*hit,hp=-0.3*up+0.3*hit)
    elif v=='ice_king':                     # призыв льда
        base.update(rp=-0.3*cast,lp=-0.3*cast,rr=0.08+2.3*cast,lr=-0.08-2.3*cast,hp=-0.4*cast)
        fx['bob']=br*0.8-3*cast
    elif v=='desert_pharaoh':               # взмах посохом
        base.update(rp=-2.4*up-1.1*hit,by=0.5*up-0.45*hit,lr=-0.08-1.1*cast,lp=-0.4*cast)
    elif v=='lich':                         # парит и крутит сферы
        fx['bob']=br*1.5-5*cast
        base.update(rp=-1.6*cast+0.35*math.sin(w*3)*cast,lp=-1.6*cast-0.35*math.sin(w*3)*cast,rr=0.25+1.1*cast,lr=-0.25-1.1*cast,hp=-0.3*cast)
    elif v=='shadow':                       # рывок с когтями
        fx['bob']=br*1.5; base.update(bp=0.1-0.2*up+0.6*hit,rp=0.8*up-2.0*hit,lp=0.8*up-2.0*hit,rr=0.2+0.6*up,lr=-0.2-0.6*up,hp=0.3*hit)
    b=fx['bob']
    rot('right_arm',base['rp'],base['by'],base['rr']); rot('left_arm',base['lp'],base['by'],base['lr'])
    rot('body',base['bp'],base['by']); rot('head',base['hp'],base['hy'])
    for n in ('head','body','right_arm','left_arm','right_leg','left_leg'): mov(n,0,b,0)
    # мелкие детали живут своей жизнью
    for i in range(1,5): mov('shard%d'%i,0,1.6*math.sin(w*2+i*1.7)-3*cast*math.sin(i),0); rot('shard%d'%i,0,w*2+i,0)
    for i,n in enumerate(('tail1','tail2')): rot(n,0.08*math.sin(w*3-i),0.25*math.sin(w*3-i*0.9),0)
    for i in range(5): mov('flame%d'%i,0,-1.3*abs(math.sin(w*4+i*1.3))-2*up,0)
    for i,n in enumerate(('wisp1','wisp2','wisp3')): rot(n,0.2*math.sin(w*2-i)+0.5*hit,0,0.18*math.sin(w*3-i))
    for i,n in enumerate(('blade_l','blade_m','blade_r')): mov(n,0,math.sin(w*3+i*2),2*cast)
    rot('blade_l',0,0,0.5*-up); rot('blade_r',0,0,0.5*up)
    rot('leaf_r',0,0,0.18*br+0.3*up); rot('leaf_l',0,0,-0.18*br-0.3*up)
    rot('antler_l',0.06*br); rot('antler_r',0.06*br)
    rot('orb_r',0,0,0); mov('orb_r',math.sin(w*4)*1.2,math.cos(w*4)*1.2,0); mov('orb_l',-math.sin(w*4)*1.2,math.cos(w*4)*1.2,0)
    rot('flap_l',0,0,-0.12*br-0.25*hit); rot('flap_r',0,0,0.12*br+0.25*hit)
    rot('boulder_r',0,0.12*br,0.15*up); rot('boulder_l',0,-0.12*br,-0.15*up)
    rot('jaw',0); mov('jaw',0,1.4*cast*abs(math.sin(w*6)),0)
    mov('peg1',0,-2*up,0); mov('peg2',0,-2*up,0); mov('shell',0,-1.5*up,0)
    mov('beard1',0,.4*br,0); mov('beard2',0,-.4*br,0)
for v in ['guardian','abyss','hell','end_guard','ice_king','forest_keeper','desert_pharaoh','lich','shadow']:
    P=build(v)
    camera((0,0,-0.17),10,3.5)
    for f in frames:
        animate(v,P,f/N); render('%s/%s_%02d.png'%(OUT,v,f))