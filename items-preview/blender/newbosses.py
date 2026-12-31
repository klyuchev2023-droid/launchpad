import math, random
from lib import *

TAU=math.tau
T={'stonew':((208,220,204),12),'stoned':((132,156,140),12),'jade':((38,132,98),18),'jaded':((20,78,66),12),'ab':((40,26,58),10),'abd':((22,14,34),8),'abl':((92,58,140),18),
   'neth':((98,32,28),18),'nethd':((52,18,18),10),'bone':((222,205,166),14),'iron':((66,58,62),10),
   'shell':((140,92,160),18),'shelld':((88,50,112),14),'pale':((226,224,170),14),'eob':((36,22,52),10),
   'robe':((48,92,150),14),'robed':((30,56,104),10),'fur':((236,244,250),16),'ice':((140,200,238),18),'iced':((86,150,206),16),'silver':((176,190,208),16),
   'bark':((92,62,38),18),'barkd':((58,38,24),12),'leaf':((62,128,52),28),'leaf2':((112,176,68),24),'moss':((78,124,60),24),'cap':((184,62,48),16),'stem':((228,214,184),10),
   'gold':((226,180,58),20),'goldd':((158,116,36),14),'lapis':((38,82,172),14),'linen':((226,214,180),12),'skin':((150,104,62),12),'sand':((216,190,128),22),'ruby':((170,40,50),14),
   'lbone':((206,208,194),16),'lboned':((140,146,136),14),'cloth':((44,62,62),14),'clothd':((26,38,42),10),
   'sh':((34,30,50),10),'shd':((14,13,24),6),'shl':((48,36,74),14),'steel':((76,66,100),18)}
G={'emer':(48,240,136),'emerl':(196,255,220),'mag':(255,44,190),'magl':(255,160,230),'lava':(255,132,20),'lavay':(255,214,60),'ender':(236,120,255),'enderl':(250,205,255),
   'frost':(150,232,255),'frostw':(235,253,255),'amber':(255,206,60),'fire':(196,255,110),'turq':(50,236,220),'sun':(255,236,120),
   'soul':(78,255,170),'soull':(206,255,230),'vio':(176,96,255),'viol':(226,196,255)}
def M(n):
    return noise_mat(n,G[n],14,True) if n in G else noise_mat(n,*T[n])
def B(p,x,y,z,w,h,d,m,rot=(0,0,0),at=None):
    if at is None: at=(x+w/2,y+h/2,z+d/2)
    e=empty('p',p,at,rot); box(e,x-at[0],y-at[1],z-at[2],w,h,d,M(m)); return e
def C(p,cx,cy,cz,w,h,d,m,rot=(0,0,0)):
    """бокс по центру"""
    return B(p,cx-w/2,cy-h/2,cz-d/2,w,h,d,m,rot)
def E(p,x=0,y=0,z=0): return empty('j',p,(x,y,z))
def sm(a,b,x):
    u=max(0,min(1,(x-a)/(b-a))); return u*u*(3-2*u)
def phase(t):
    w=TAU*t
    return (w, math.sin(w*2), sm(.4,.64,t)*(1-sm(.66,.74,t)), sm(.66,.74,t)*(1-sm(.86,1,t)), sm(.42,.62,t)*(1-sm(.84,.98,t)))
def size(o,k): o.scale=(max(k,.001),)*3

# ---------------- Хранитель бездны ----------------
def abyss(r):
    g=E(r); torso=E(g,0,4,0)
    B(torso,-3,-6,-2.5,6,10,5,'abd'); B(torso,-7,-17,-4,14,7,8,'ab'); B(torso,-5,-10,-3.5,10,5,7,'ab'); B(torso,-5,3,-3,10,4,6,'ab')
    for s in (-1,1):
        for k,y in enumerate((-15,-12.4,-9.8)): C(torso,s*4.2,y,-4.4,5,1.2,1.2,'abl',(0,0,s*(.28+.05*k)))
        C(torso,s*8.5,-18,0,6,5,7,'ab',(0,0,s*.35)); C(torso,s*10,-22.5,0,2,6,2,'abl',(0,0,s*.45)); C(torso,s*7,-22,1,1.6,4,1.6,'abl',(0,0,s*.25))
    hole=B(torso,-3,-15.5,-4.6,6,6,1,'shd'); core=C(torso,0,-12.5,-5.2,3.6,3.6,3.6,'mag',(.62,.78,0))
    for i,y in enumerate((-16,-11,-6,-1)): C(torso,0,y,4.6,2,2,4-i*.5,'abl',(-.5,0,0))
    head=E(torso,0,-18,-1)
    B(head,-4,-8,-4,8,8,8,'ab'); B(head,-4.6,-6.8,-4.8,9.2,2,1.6,'abd'); B(head,-2.6,-1.6,-4.6,5.2,2.4,1,'shd')
    for s in (-1,1):
        C(head,s*2,-4.2,-4.3,2.4,1,.8,'mag',(0,0,-s*.3)); C(head,s*1.4,-.8,-5,.7,1.8,.6,'magl')
        C(head,s*5,-8.5,0,2.6,5,2.6,'abd',(0,0,s*.75)); C(head,s*7.6,-12.5,0,2,6,2,'abl',(0,0,s*.25)); C(head,s*7.2,-17,0,1.2,4.5,1.2,'magl',(0,0,-s*.3))
    C(head,0,-6,-4.4,1.2,1.2,.6,'mag',(0,0,.785))
    arms=[]
    for s in (-1,1):
        a=E(torso,s*10,-15,0); f=E(a,s*1,13,0); arms.append((s,a,f))
        C(a,0,0,0,5,5,5,'ab'); C(a,s*.5,7,0,2.6,11,2.6,'abd'); C(a,s*.5,6,0,3.4,1.2,3.4,'mag')
        C(f,0,0,0,3.6,3.6,3.6,'abl'); C(f,0,7,0,3.8,11,3.8,'ab'); C(f,0,11,0,4.4,1.2,4.4,'mag'); C(f,0,13.5,0,5,3,4,'abd')
        for k,x in enumerate((-1.8,0,1.8)): C(f,x,17.5,-1,1,6,1,'abl',(-.18,0,-x*.1)); C(f,x*1.25,21,-1.8,.7,2.6,.7,'magl',(-.35,0,-x*.1))
    for s in (-1,1):
        C(g,s*3,12,0,3.4,9,3.4,'abd',(0,0,-s*.08)); C(g,s*3.6,17,-.6,4,3,4,'abl'); C(g,s*4,21,0,3,7,3,'ab'); C(g,s*4,24.5,-1.5,4.4,2,7,'abd')
    cloth=[B(torso,x,6,-3.4,2.6,h,.6,'abl' if i%2 else 'ab',at=(x+1.3,6,-3.1)) for i,(x,h) in enumerate(((-4.6,7),(-1.3,10),(2,8)))]
    shards=[E(g) for i in range(7)]
    for o in shards: C(o,0,0,0,1.6,5,1.6,'abl'); C(o,0,-3.2,0,1,1.6,1,'magl')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        torso.location.y=4+.6*br-1.5*up+2*hit; torso.rotation_euler=(-.15*up+.3*hit,0,0)
        head.rotation_euler=(-.2*up+.15*hit,.25*math.sin(w),.04*br)
        for s,a,f in arms:
            a.rotation_euler=(-1.0*up-1.35*hit,0,-s*(.18+.05*br+1.35*up-.75*hit)); f.rotation_euler=(-.25-.5*up-.2*hit,0,s*(.5*up+.3*hit))
        core.rotation_euler=(.62,.78+w*2,0); size(core,1+.15*math.sin(w*4)+.9*cast)
        for i,o in enumerate(cloth): o.rotation_euler=(.12*math.sin(w*2+i)-.25*hit,0,.06*math.sin(w*3+i))
        for i,o in enumerate(shards):
            q=w+i*TAU/7; rad=19-7*up+6*hit
            o.location=(math.cos(q)*rad,-4+math.sin(w*2+i*2)*4-4*up,math.sin(q)*rad*.7); o.rotation_euler=(0,w*2+i,.3*math.sin(w+i))
    return anim

# ---------------- Владыка ада ----------------
def hell(r):
    g=E(r); torso=E(g,0,9,0)
    B(torso,-9,-15,-6,18,11,12,'neth'); B(torso,-6,-4,-4.5,12,6,9,'nethd'); B(torso,-6.5,1,-5,13,3,10,'iron')
    B(torso,-4,-12.5,-6.8,8,7,1,'shd'); core=B(torso,-3,-11.6,-7,6,5.2,.6,'lava')
    for x in (-2.6,-.4,1.8): B(torso,x,-12.8,-7.8,.9,7.8,.8,'iron')
    B(torso,-1.4,1,-5.8,2.8,3,.8,'lavay')
    for x,y,w,h,a in ((-7,-13,.8,5,.6),(6,-11,.8,6,-.5),(-7,-7,4,.8,.4),(4,-5.4,4,.8,-.3),(5.5,-13.6,3,.8,.5)): C(torso,x,y,-6.2,w,h,.4,'lava',(0,0,a))
    B(torso,-8,-19,-2,16,6,10,'nethd')
    for x,h in ((-6,6),(-1,8),(4,6)): C(torso,x+1,-19-h/2,4,2.4,h,2.4,'bone',(-.45,0,0))
    head=E(torso,0,-13,-6)
    B(head,-4.5,-7,-6,9,8,8,'neth'); B(head,-5.2,-6.4,-6.8,10.4,2.4,2,'nethd'); B(head,-3,-2,-8,6,4,3,'nethd'); B(head,-2.4,-.2,-8.2,4.8,1,.4,'lava')
    for s in (-1,1):
        C(head,s*2.3,-3.6,-6.4,2.2,1.2,.8,'lavay',(0,0,-s*.25))
        C(head,s*2.2,1.4,-8,.9,2.4,.9,'bone'); C(head,s*.9,-.8,-8.3,.7,.7,.5,'shd')
        C(head,s*6.5,-7.5,-2,5,3.6,3.6,'bone',(0,0,-s*.35)); C(head,s*10,-10.5,-2.5,3,6,3,'bone',(0,0,s*.35)); C(head,s*10.6,-15,-4,2.2,5,2.2,'bone',(.4,0,-s*.15)); C(head,s*10,-18,-5.5,1.2,3,1.2,'lava',(.5,0,-s*.3))
    flames=[B(head,x-.7,-11,1.5,1.4,4,1.4,'lavay' if i%2 else 'lava',at=(x,-7,2.2)) for i,x in enumerate((-3,-1.5,0,1.5,3))]
    arms=[]
    for s in (-1,1):
        a=E(torso,s*11.5,-12,0); arms.append((s,a))
        C(a,s*.5,-1,0,8,8,9,'neth'); C(a,s*1.5,-6.5,0,2.2,4,2.2,'bone',(0,0,s*.4)); C(a,s*1,6,0,4.6,8,4.6,'nethd'); C(a,s*1.5,13,0,7,8,7,'neth')
        C(a,s*1.5,10,0,7.8,2,7.8,'iron'); C(a,s*1.5,13.5,-3.7,.8,5,.4,'lava',(0,0,.4)); C(a,s*1.5,19,-.5,7.6,4.6,7.6,'nethd')
        for x in (-2.4,0,2.4): C(a,s*1.5+x,22,-3,1.4,3,1.4,'bone',(-.4,0,0))
    for s in (-1,1):
        C(g,s*4.5,13,0,5.5,8,6,'nethd',(.25,0,0)); C(g,s*5,18.5,1.5,4.5,7,4.5,'neth',(-.35,0,0)); C(g,s*5,23,-.5,6,4,7,'iron')
    tail=[]; p=torso
    for i in range(6):
        j=E(p,0,1 if i==0 else 1.2,5 if i==0 else 3.6); tail.append(j)
        C(j,0,0,1.8,3.4-i*.4,3.4-i*.4,4.4,'neth' if i%2 else 'nethd'); p=j
    C(p,0,0,5,5,1,3,'lava'); C(p,0,0,7,2,1,2,'lavay')
    ring=[E(g) for i in range(10)]
    for o in ring: C(o,0,-2,0,2.6,5,2.6,'lava'); C(o,0,-5.5,0,1.4,3,1.4,'lavay')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        torso.location.y=9+.6*br-1.5*up+3*hit; torso.location.z=2*up-6*hit; torso.rotation_euler=(-.22*up+.5*hit,0,0)
        head.rotation_euler=(-.3*up+.4*hit,.2*math.sin(w),0)
        for s,a in arms: a.rotation_euler=(.9*up-1.0*hit+.05*br*s,0,-s*(.1+.03*br+.5*up+.15*hit))
        for i,o in enumerate(flames): o.scale=(1,1+.45*abs(math.sin(w*4+i*1.3))+.8*up,1)
        size(core,1+.06*math.sin(w*4)+.12*cast)
        for i,o in enumerate(tail): o.rotation_euler=(.22 if i<3 else -.18,.28*math.sin(w*3-i*.8),0)
        k=sm(.68,.76,t)*(1-sm(.84,.97,t))
        for i,o in enumerate(ring):
            q=i*TAU/10; o.location=(math.cos(q)*24,26,math.sin(q)*18); o.scale=(1 if k>.01 else .001,max(k*(1+.3*(i%3)),.001),1 if k>.01 else .001)
    return anim

# ---------------- Страж Края ----------------
def end_guard(r):
    g=E(r); body=E(g,0,10,0)
    B(body,-11,3,-9,22,6,18,'shelld'); B(body,-12,7,-10,24,3,20,'shell'); B(body,-8,9,-7,16,3,14,'eob')
    B(body,-6,-4,-5,12,8,10,'eob')
    for x in (-10,-3.5,3,9.5):
        C(body,x,6,-10.3,2.4,3,1,'pale');
    lid=E(body,0,0,9)
    B(lid,-12,-10,-19,24,4,20,'shell'); B(lid,-11,-14,-18,22,4,18,'shelld'); B(lid,-8,-17,-15,16,3,12,'shell'); B(lid,-5,-19,-12,10,2,7,'shelld')
    for s in (-1,1):
        B(lid,s*11-1.5,-7,-19.5,3,5,3,'shelld'); C(lid,s*7,-18,-9,2.4,5,2.4,'pale',(0,0,s*.3)); C(lid,s*11.5,-13,-9,2,6,2,'pale',(0,0,s*.7))
        for z in (-15,-7,1): C(lid,s*12.2,-8,z-2,.8,2,2,'ender')
    for z in (-14,-10,-6,-2): C(lid,0,-20,z+2,1.8,4,2.4,'pale',(.2,0,0))
    B(lid,-4,-12,-19.4,8,1.4,.6,'ender')
    head=E(body,0,0,-4)
    B(head,-5,-6,-5,10,9,9,'pale'); B(head,-5.6,-7,-5.6,11.2,2.4,3,'shelld'); eye=C(head,0,-1.6,-5.4,5,4,1,'ender'); pupil=C(head,0,-1.6,-6.1,1,3.4,.6,'eob')
    for s in (-1,1): C(head,s*5.6,-1,-1,1.6,5,3,'shell',(0,0,s*.2)); C(head,s*2,3.6,-4.6,1,2,1,'enderl')
    claws=[]
    for s in (-1,1):
        a=E(body,s*12,3,-3); arms=E(a,s*5,3,-5); claws.append((s,a,arms))
        C(a,s*2,1,-1,6,4,5,'eob',(0,0,s*.4)); C(a,s*4.5,2.5,-3.5,4,4,5,'shelld',(0,.3*s,0))
        C(arms,0,0,-1,7,8,7,'shell'); C(arms,0,-4.6,-1,5,1.6,5,'shelld'); C(arms,0,0,-4.8,3,3,.8,'ender',(0,0,.785))
        top=E(arms,0,-2,-4); low=E(arms,0,2,-4); claws[-1]=(s,a,arms,top,low)
        C(top,0,-.6,-4,5,3,8,'shelld'); C(top,0,1,-7,1,2,1,'pale'); C(low,0,.6,-3.5,4,2.4,7,'shell'); C(low,0,-1,-6,1,2,1,'pale')
    legs=[]
    for s in (-1,1):
        for z in (-6,7):
            l=E(g,s*9,17,z); legs.append((s,z,l))
            C(l,s*4,-1,0,9,3.4,3.4,'eob',(0,0,s*.25)); C(l,s*8.5,3,0,3.4,8,3.4,'shelld',(0,0,-s*.18)); C(l,s*9.3,8,0,4,3,4,'pale')
    cubes=[E(g) for i in range(5)]
    for o in cubes: C(o,0,0,0,3,3,3,'shelld'); C(o,0,0,0,3.6,1,1,'ender'); C(o,0,0,0,1,1,3.6,'ender')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        jump=-9*up+1.5*hit
        body.location.y=10+.6*br+jump; body.rotation_euler=(-.18*up+.12*hit,0,0)
        lid.rotation_euler=(.04+.04*br+.55*up-.05*hit,0,0)
        head.rotation_euler=(-.15*up,.3*math.sin(w),0); size(pupil,1+.5*cast)
        for s,a,h,top,low in claws:
            a.rotation_euler=(-1.0*up+.25*hit,0,-s*(.05*br+.3*up)); top.rotation_euler=(-.2-.1*br-.45*up,0,0); low.rotation_euler=(.2+.1*br+.45*up,0,0)
        for s,z,l in legs: l.location.y=17+jump*.7; l.rotation_euler=(0,0,s*(-.4*up+.2*hit+.03*br))
        for i,o in enumerate(cubes):
            q=w+i*TAU/5; rad=21+8*hit
            o.location=(math.cos(q)*rad,-14+math.sin(w*2+i)*3+28*hit,math.sin(q)*rad*.7); o.rotation_euler=(q,w*2,q)
    return anim

# ---------------- Ледяной король ----------------
def ice_king(r):
    g=E(r); torso=E(g,0,5,0)
    B(torso,-7,-13,-5,14,12,10,'robe'); B(torso,-6,-1,-4.5,12,4,9,'robed'); B(torso,-6.6,0,-5.2,13.2,2,10.4,'silver'); C(torso,0,1,-5.6,3,3,.8,'frost',(0,0,.785))
    B(torso,-1.5,-11,-5.6,3,10,.8,'fur'); C(torso,0,-8,-6.2,3,3,.8,'frost',(0,0,.785))
    for x in (-6.6,-3.3,0,3.3): B(torso,x,-14.6,-5.8,3.4,3.4,11.6,'fur')
    for s in (-1,1):
        C(torso,s*9,-13.5,0,7,4,10,'fur',(0,0,s*.15))
        for k,(x,h) in enumerate(((9.5,5),(12,7))): C(torso,s*x,-15.5-h/2,0,2,h,2,'ice' if k!=1 else 'frost',(0,.785,s*(.15+.15*k)))
    cape=E(torso,0,-13,5.5)
    B(cape,-9,0,0,18,14,1,'robed'); low=E(cape,0,14,.5); B(low,-10,0,-.5,20,12,1,'robed'); B(low,-10.4,10,-.8,20.8,3,1.6,'fur')
    head=E(torso,0,-14,-1)
    B(head,-4.5,-8,-4.5,9,8,9,'ice'); B(head,-5,-6.4,-5.2,10,1.8,1.4,'fur')
    for s in (-1,1): C(head,s*2,-3.8,-4.7,3,2.2,.5,'robed'); C(head,s*2,-3.8,-5.1,1.8,1.1,.6,'frostw'); C(head,s*2.6,-1.4,-5.2,3.6,1.4,1.4,'fur',(0,0,s*.3))
    B(head,-1,-4,-5.6,2,3,1.4,'iced')
    for i,(x,h) in enumerate(((-3.6,5),(-1.8,8),(0,11),(1.8,8),(3.6,5))): C(head,x,-.4+h/2,-5,1.8,h,1.4,'fur' if i%2==0 else 'ice')
    B(head,-5.2,-10,-5.2,10.4,2.4,10.4,'silver'); C(head,0,-9,-5.6,2,2,.8,'frost',(0,0,.785))
    for x,z,h in ((-4.4,-4.4,5),(0,-4.6,7),(4.4,-4.4,5),(-4.6,0,5),(4.6,0,5),(-4.4,4.4,5),(0,4.6,6),(4.4,4.4,5)):
        C(head,x,-10-h/2,z,1.6,h,1.6,'ice'); C(head,x,-10.6-h,z,.9,1.6,.9,'frostw')
    arms=[]
    for s in (-1,1):
        a=E(torso,s*9.5,-10,0); arms.append((s,a))
        C(a,0,2,0,5,7,5.5,'robe'); C(a,s*.3,8,0,6,6,6.4,'robed'); C(a,s*.3,11.5,0,6.8,2,7.2,'fur'); C(a,s*.3,14.5,-.5,4,4,4,'ice')
    st=E(arms[0][1],-1,14.5,-3)
    C(st,0,-1,0,1.6,32,1.6,'silver'); C(st,0,15.5,0,2.6,2,2.6,'frost')
    for s in (-1,1): C(st,s*2.4,-18,0,1.4,6,1.4,'ice',(0,0,s*.5)); C(st,s*3,-22,0,1,4,1,'frostw',(0,0,-s*.3))
    gem=C(st,0,-21,0,3.6,3.6,3.6,'frost',(.62,.78,0))
    for s in (-1,1):
        C(g,s*4,13,0,6,10,6.5,'robed'); C(g,s*4.4,19,0,5.4,4,6,'iced'); C(g,s*4.4,23,-1,7,4,9,'ice'); C(g,s*4.4,21.2,0,7.4,1.4,7.4,'fur')
    for x in (-5,0,5): B(torso,x-2,3,-5.4,4,9 if x==0 else 7,.8,'robe'); B(torso,x-2,(12 if x==0 else 10),-5.6,4,1.4,1,'silver')
    flakes=[E(g) for i in range(8)]
    for o in flakes:
        for a in (0,1.05,-1.05): C(o,0,0,0,.6,4,.6,'frostw',(0,0,a))
    spikes=[E(g) for i in range(11)]
    for i,o in enumerate(spikes): C(o,0,-4,0,3,9,3,'ice',(0,.785,0)); C(o,0,-10,0,1.6,4,1.6,'frostw',(0,.785,0))
    def anim(t):
        w,br,up,hit,cast=phase(t)
        torso.location.y=5+.5*br-2*up+1.5*hit; torso.rotation_euler=(-.1*up+.15*hit,0,0)
        head.rotation_euler=(-.3*up+.2*hit,.22*math.sin(w),0)
        s0,a0=arms[0]; a0.rotation_euler=(-1.7*up-.5*hit,0,.14+.6*up); st.rotation_euler=(1.5*up+.55*hit,0,-.6*up-.14)
        s1,a1=arms[1]; a1.rotation_euler=(-.3*cast,0,-(.14+.04*br+1.7*cast))
        cape.rotation_euler=(.1+.04*br+.35*up,0,0); low.rotation_euler=(.05+.08*math.sin(w*2-1)+.25*up,0,0)
        size(gem,1+.1*math.sin(w*4)+.7*cast); gem.rotation_euler=(.62,.78+w*2,0)
        for i,o in enumerate(flakes):
            q=w+i*TAU/8; rad=20+3*math.sin(w*2+i)-6*up+6*hit
            o.location=(math.cos(q)*rad,-8+math.sin(w*2+i*1.7)*9,math.sin(q)*rad*.7); o.rotation_euler=(0,-q,q*2)
        k=sm(.66,.74,t)*(1-sm(.86,.98,t))
        for i,o in enumerate(spikes):
            q=i*TAU/11; o.location=(math.cos(q)*(22+2*(i%2)),26,math.sin(q)*17); o.rotation_euler=(-math.sin(q)*.25,0,math.cos(q)*.25)
            o.scale=(1 if k>.01 else .001,max(k*(.8+.35*(i%3)),.001),1 if k>.01 else .001)
    return anim

# ---------------- Хранитель леса ----------------
def forest_keeper(r):
    g=E(r); torso=E(g,0,7,0)
    B(torso,-7,-15,-5,14,13,10,'bark'); B(torso,-4.5,-3,-3.5,9,7,7,'barkd')
    for x in (-6,-2.6,4.6): B(torso,x,-14,-5.6,1.4,11,.8,'barkd')
    B(torso,-3,-12,-5.8,6,7,1,'shd'); heart=C(torso,0,-8.5,-6,3.4,4,1.4,'amber',(0,0,.785))
    for s in (-1,1): C(torso,s*3.2,-8.5,-6.2,1,7.6,1,'bark',(0,0,s*.22))
    for x,y,w,h in ((-7,-15.6,6,2),(2,-4,5,2),(-7.6,-7,1.4,6)): B(torso,x,y,-5.9,w,h,1,'moss')
    B(torso,-6,-14,4.5,12,11,2,'moss')
    for x,y,z,s,m in ((-8,-18,2,7,'leaf'),(1,-19,3,8,'leaf'),(-4,-22,4,7,'leaf2'),(5,-16,4,5,'leaf2'),(-10,-13,3,5,'leaf2')): B(torso,x,y,z,s,s*.8,s*.8,m)
    head=E(torso,0,-15,-3)
    B(head,-4,-8,-4,8,9,8,'bark'); B(head,-4.6,-6.6,-4.8,9.2,1.8,1.4,'barkd'); B(head,-4.4,-9.4,-4.4,8.8,2,8.8,'moss')
    for s in (-1,1):
        C(head,s*1.9,-3.8,-4.3,1.8,1.6,.8,'amber'); C(head,s*2.6,2,-3.6,1.6,5,1.4,'moss',(0,0,s*.2))
        C(head,s*5,-10,0,2,6,2,'barkd',(0,0,s*.75)); C(head,s*8,-14,0,1.8,6,1.8,'barkd',(0,0,s*.3)); C(head,s*8.6,-19,0,1.4,5,1.4,'bark',(0,0,-s*.15)); C(head,s*11,-15,0,1.4,6,1.4,'bark',(0,0,s*1.1)); C(head,s*6,-15,0,1.2,5,1.2,'bark',(0,0,-s*.55))
        for x,y in ((13.5,-17),(8.2,-22),(4.6,-17.5)): C(head,s*x,y,0,3,2.4,3,'leaf2',(0,0,s*.4))
    B(head,-1.4,0,-4.6,2.8,5,1.4,'moss')
    arms=[]
    for s in (-1,1):
        a=E(torso,s*9,-12,0); f=E(a,s*1.5,10,0); arms.append((s,a,f))
        C(a,0,0,0,6,6,7,'barkd'); C(a,0,-3.6,0,7,2.4,8,'leaf'); C(a,s*2,-5.4,1,4,2.4,4,'leaf2'); C(a,s*.8,6,0,3.6,9,3.6,'bark',(0,0,-s*.12))
        C(f,0,5.5,0,5,11,5,'bark'); C(f,0,2,0,5.6,2,5.6,'moss'); C(f,0,11,0,6,4,6,'barkd')
        for x in (-2,0,2): C(f,x,15,-1.2,1.3,6,1.3,'bark',(-.2,0,-x*.12))
        C(f,s*3.6,7,0,1,5,1,'barkd',(0,0,-s*.8)); C(f,s*6,5,0,2.6,1.2,2.6,'leaf2')
    for x,y,s in ((-9.5,-17,1),(-12,-15.6,.7)):
        C(torso,x,y,-1,1.2*s,3*s,1.2*s,'stem'); C(torso,x,y-2*s,-1,4*s,1.8*s,4*s,'cap')
    for s in (-1,1):
        C(g,s*4,13,0,5,11,5.5,'bark',(0,0,-s*.12)); C(g,s*5,20,0,6,7,6.5,'barkd')
        C(g,s*7.5,24,-1,7,3,4,'bark',(0,s*.4,0)); C(g,s*4,24.5,-4.5,3,2.4,6,'barkd'); C(g,s*5.5,24.5,4,2.6,2.4,6,'barkd',(0,s*.5,0))
    flies=[E(g) for i in range(7)]
    for o in flies: C(o,0,0,0,1.1,1.1,1.1,'fire')
    roots=[E(g) for i in range(10)]
    for i,o in enumerate(roots):
        C(o,0,-3.5,0,2.6,8,2.6,'barkd',(0,0,.2)); C(o,1.2,-9,0,1.6,5,1.6,'bark',(0,0,.5)); C(o,-1,-6,0,3,1.4,3,'leaf2')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        torso.location.y=7+.5*br-1.5*up+3*hit; torso.rotation_euler=(-.2*up+.45*hit,0,.025*math.sin(w))
        head.rotation_euler=(-.2*up+.15*hit,.22*math.sin(w),.04*br)
        for s,a,f in arms:
            a.rotation_euler=(-2.4*up-.75*hit+.05*br*s,0,-s*(.14+.03*br+.3*up)); f.rotation_euler=(-.2-.35*up-.15*hit,0,0)
        size(heart,1+.12*math.sin(w*4)+.45*cast)
        for i,o in enumerate(flies):
            q=w+i*TAU/7; o.location=(math.cos(q)*(17+3*(i%3)),-8+math.sin(w*3+i*2)*7,math.sin(q)*13)
        k=sm(.69,.77,t)*(1-sm(.86,.98,t))
        for i,o in enumerate(roots):
            q=i*TAU/10+.3; o.location=(math.cos(q)*27,26,math.sin(q)*19); o.rotation_euler=(0,-q,0)
            o.scale=(1 if k>.01 else .001,max(k*(.8+.3*(i%3)),.001),1 if k>.01 else .001)
    return anim

# ---------------- Фараон пустыни ----------------
def desert_pharaoh(r):
    g=E(r); torso=E(g,0,3,0)
    B(torso,-6,-12,-3.5,12,8,7,'skin'); B(torso,-4.5,-4,-3,9,6,6,'skin'); B(torso,-5.4,1,-4,10.8,2.6,8,'gold'); C(torso,0,2.3,-4.6,3,3,.8,'turq',(0,0,.785))
    B(torso,-8,-13.5,-4.6,16,3,9.2,'gold'); B(torso,-6.6,-10.5,-4.4,13.2,1.6,8.8,'lapis'); B(torso,-5,-8.9,-4.2,10,1.4,8.4,'goldd')
    for x in (-6,-3,0,3,6): C(torso,x,-11.6,-5,1.2,1.2,.6,'turq')
    C(torso,0,-7,-4.6,3.4,2.6,1,'lapis');
    for s in (-1,1): C(torso,s*3.2,-7,-4.6,3.4,1.2,.6,'gold',(0,0,-s*.4))
    B(torso,-6,3.6,-4,12,8,8,'linen')
    B(torso,-2.4,3.6,-4.8,4.8,11,.8,'gold')
    for y in (5.5,8.5,11.5): B(torso,-2.4,y,-5,4.8,1.2,.4,'lapis')
    for x in (-5.6,4): B(torso,x,3.6,-4.4,1.6,7,.6,'goldd')
    cape=E(torso,0,-12,4)
    B(cape,-7,0,0,14,22,.8,'linen');
    for x in (-5.5,-1,3.5): B(cape,x,0,.3,2,22,.8,'ruby')
    head=E(torso,0,-13.5,-.5)
    B(head,-3.5,-7.5,-3.5,7,7.5,7,'skin')
    for s in (-1,1):
        C(head,s*1.7,-4.4,-3.7,2,1,.6,'turq'); C(head,s*2,-5.5,-3.7,2.8,.6,.6,'shd'); C(head,s*3.4,-4.4,-3.7,1.4,.5,.5,'lapis')
    B(head,-.9,.0,-3.8,1.8,5,1.6,'gold'); B(head,-1.1,1.4,-4,2.2,.8,2,'lapis'); B(head,-1.1,3.4,-4,2.2,.8,2,'lapis')
    B(head,-4.6,-10.5,-4,9.2,3,8.6,'gold'); B(head,-3.8,-12.5,-3,7.6,2,7,'gold')
    for x in (-3,0,3): B(head,x-.6,-12.8,-4.2,1.2,5.6,1,'lapis')
    for s in (-1,1):
        for k in range(6):
            C(head,s*(4.8+k*.55),-7.5+k*2,0,2.2,2.1,7-k*.3,'lapis' if k%2 else 'gold')
        C(head,s*5,5,-3.2,3.2,3,1.4,'gold')
    C(head,0,-10,-4.8,1.4,4,1.4,'gold'); C(head,0,-12.4,-5.4,3,2.2,1.2,'gold'); C(head,0,-12.4,-6.2,1,1,.5,'ruby')
    arms=[]
    for s in (-1,1):
        a=E(torso,s*8.6,-10.5,0); arms.append((s,a))
        C(a,0,0,0,5,4,6,'gold'); C(a,0,-2.4,0,4,1.4,5,'lapis'); C(a,0,5,0,3.4,7,3.6,'skin'); C(a,0,4,0,4,1.6,4.2,'gold'); C(a,0,11,0,3.2,6,3.4,'skin'); C(a,0,11,0,4,4,4.2,'goldd'); C(a,0,15.2,0,3.4,3,3.4,'skin')
    st=E(arms[0][1],0,15,-2.5)
    C(st,0,-2,0,1.4,34,1.4,'gold')
    for y in (-10,-4,4,10): C(st,0,y,0,2,1.4,2,'lapis')
    C(st,0,-21,0,5,2,2,'goldd'); disk=E(st,0,-25,0); C(disk,0,0,0,5,5,1.6,'sun'); C(disk,0,0,0,5,5,1.4,'sun',(0,0,.785)); C(disk,0,0,0,2.2,2.2,2.2,'ruby')
    for s in (-1,1): C(st,s*4,-24,0,1.4,7,1.6,'gold',(0,0,s*.45))
    for s in (-1,1):
        C(g,s*3,15,0,4,11,4.4,'skin'); C(g,s*3,21,0,4.6,5,5,'gold'); C(g,s*3,21,-2.7,1.2,4,.6,'lapis'); C(g,s*3,24.7,-1.2,5,2.6,7.4,'goldd')
    scarabs=[E(g) for i in range(5)]
    wings=[]
    for o in scarabs:
        C(o,0,0,0,2.4,1.6,3.4,'lapis'); C(o,0,0,-2.3,1.6,1.2,1.4,'gold'); C(o,0,-1,0,.6,.4,3,'turq')
        for s in (-1,1):
            j=E(o,s*1,-.6,0); C(j,s*1.6,0,0,3,.4,2,'gold'); wings.append((s,j))
    sand=[E(g) for i in range(36)]
    for i,o in enumerate(sand): C(o,0,0,0,1.5+(i%3)*.5,1.5,1.5,'sand')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        sweep=.6*up-.7*hit
        torso.location.y=3+.4*br-1*up+1.5*hit; torso.rotation_euler=(-.08*up+.18*hit,sweep,0)
        head.rotation_euler=(-.12*up,.2*math.sin(w)-sweep*.6,0)
        s0,a0=arms[0]; a0.rotation_euler=(-2.1*up-1.1*hit,0,.12+.25*up); st.rotation_euler=(1.9*up+1.45*hit,0,-.12-.25*up)
        s1,a1=arms[1]; a1.rotation_euler=(-.9*cast,0,-(.12+.04*br+1.1*cast))
        cape.rotation_euler=(.12+.05*br+.2*hit,0,0); disk.rotation_euler=(0,w*2,0); size(disk,1+.45*cast)
        for i,o in enumerate(scarabs):
            q=w+i*TAU/5; o.location=(math.cos(q)*18,-14+math.sin(w*2+i*2)*5,math.sin(q)*13); o.rotation_euler=(0,-q,0)
        for i,(s,j) in enumerate(wings): j.rotation_euler=(0,0,s*.6*math.sin(w*10+i//2))
        k=sm(.62,.74,t)*(1-sm(.86,1,t))
        for i,o in enumerate(sand):
            q=i*2.4+w*3; h=(i/36); rad=14+h*14+6*hit
            o.location=(math.cos(q)*rad,24-h*30*k,math.sin(q)*rad*.7); o.rotation_euler=(q,q,0); size(o,k)
    return anim

# ---------------- Лич ----------------
def lich(r):
    g=E(r); torso=E(g,0,3,0)
    for i,y in enumerate((-12,-9.4,-6.8,-4.2)):
        wdt=13-i*1.4
        B(torso,-wdt/2,y,-4,wdt,1.2,1.2,'lbone')
        for s in (-1,1): B(torso,s*wdt/2-.6,y,-4,1.2,1.2,7,'lboned')
    for y in range(-13,4,3): B(torso,-1.2,y,2,2.4,2.2,2.4,'lbone')
    flame=C(torso,0,-8,-1,4,5,4,'soul',(0,.785,0))
    B(torso,-5,1,-3,10,3,6,'lboned'); B(torso,-6,3.4,-4,12,2,8,'clothd'); C(torso,0,4.4,-4.4,2.6,2.6,1,'soul',(0,0,.785))
    B(torso,-8,-14.5,-3,16,2.4,7,'cloth')
    for s in (-1,1):
        C(torso,s*9,-15,0,7,4,9,'cloth',(0,0,s*.2)); C(torso,s*9,-18,-1,4,4,4,'lbone'); C(torso,s*8.2,-18,-3.2,1,1,.5,'soul'); C(torso,s*9.8,-18,-3.2,1,1,.5,'soul')
        C(torso,s*6.4,-18,3,2,13,3,'clothd',(-.25,0,s*.45))
    head=E(torso,0,-15,-1.5)
    B(head,-4.5,-9,-4,9,7,8,'lbone'); B(head,-3,-2,-4.2,6,1.6,5,'lboned')
    for s in (-1,1): C(head,s*2.1,-5.4,-4.2,2.8,2.6,.6,'clothd'); C(head,s*2.1,-5.4,-4.6,1.3,1.3,.6,'soul')
    C(head,0,-3.2,-4.3,1.2,1.6,.5,'clothd')
    jaw=E(head,0,-1.6,1); B(jaw,-3.4,.6,-5.4,6.8,2,5.4,'lbone')
    for x in (-2.4,-.8,.8,2.4): C(jaw,x,0,-5,.8,1.4,.8,'lbone'); C(head,x,-1.2,-4.6,.8,1.4,.8,'lbone')
    B(head,-5,-11,-4.6,10,2.2,9.4,'iron'); C(head,0,-10,-5,1.8,1.8,.6,'soul',(0,0,.785))
    for x,h in ((-4.2,6),(-2.1,3.5),(0,7.5),(2.1,3.5),(4.2,6)): C(head,x,-11-h/2,-4,1.2,h,1.2,'iron'); C(head,x,-11.4-h,-4,.8,1.2,.8,'soull')
    for s in (-1,1): C(head,s*5.4,-5,1,1.8,12,7,'cloth',(0,0,-s*.12))
    B(head,-5,-11.4,3.4,10,13,2,'clothd')
    arms=[]
    for s in (-1,1):
        a=E(torso,s*9,-12.5,0); f=E(a,s*1,9,0); arms.append((s,a,f))
        C(a,s*.5,4.5,0,2,9,2,'lbone'); C(a,s*.3,2,0,5,6,5,'cloth'); C(f,0,0,0,2.6,2.6,2.6,'lboned')
        for x in (-.9,.9): C(f,x,5,0,1,9,1,'lbone')
        C(f,0,3,1,5,5,4,'clothd'); C(f,0,10.5,0,3.6,2.4,2,'lbone')
        for x in (-1.4,0,1.4): C(f,x,13.5,-.6,.8,4.4,.8,'lbone',(-.25,0,-x*.18))
        C(f,0,13,-4,2.4,2.4,2.4,'soul',(.62,.78,0))
    robe=[]
    for i in range(14):
        q=i*TAU/14; j=E(torso,math.cos(q)*5.4,4.5,math.sin(q)*4); h=16+(i*7)%6
        C(j,0,h/2,0,3.4,h,1,'cloth' if i%2 else 'clothd',(0,-q+math.pi/2,0)); robe.append((q,j))
    skulls=[E(g) for i in range(4)]
    for o in skulls:
        C(o,0,0,0,4.4,3.8,4,'lbone'); C(o,0,2.4,-.6,3,1.4,3,'lboned')
        for s in (-1,1): C(o,s*1,-.2,-2.1,1.3,1.3,.5,'soul')
        for k in range(3): C(o,0,0,3+k*2,3-k*.8,3-k*.8,1.6,'soul')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        torso.location.y=3+1.5*br-5*cast; torso.rotation_euler=(-.1*up+.2*hit,0,.03*math.sin(w))
        head.rotation_euler=(-.3*up+.2*hit,.25*math.sin(w),.05*br); jaw.rotation_euler=(.08+.55*cast+.08*math.sin(w*6)*cast,0,0)
        for s,a,f in arms:
            a.rotation_euler=(-.25-.9*cast-.5*hit+.2*math.sin(w*3)*cast*s,0,-s*(.3+.05*br+.95*cast-.3*hit)); f.rotation_euler=(-.7-.3*cast,0,-s*.35*cast)
        size(flame,1+.15*math.sin(w*6)+.5*cast); flame.rotation_euler=(0,.785+w*2,0)
        for i,(q,j) in enumerate(robe):
            flare=.14+.05*math.sin(w*3+i*2)+.28*cast
            j.rotation_euler=(math.sin(q)*flare,0,-math.cos(q)*flare)
        for i,o in enumerate(skulls):
            q=w+i*TAU/4+TAU/8; rad=20+9*hit
            o.location=(math.cos(q)*rad,-7+math.sin(w*2+i*2)*3-5*up+6*hit,math.sin(q)*rad*.75)
            o.rotation_euler=(0,.35*math.sin(q),.12*math.sin(w*2+i))
            size(o,1+.4*cast)
    return anim

# ---------------- Тень ----------------
def shadow(r):
    g=E(r); torso=E(g,0,3,0)
    B(torso,-6,-13,-3.5,12,7,7,'sh'); B(torso,-4,-6,-2.5,8,6,5,'shd'); B(torso,-3,0,-2,6,4,4,'sh')
    core=C(torso,0,-9.5,-4,2.8,2.8,1,'vio',(0,0,.785))
    for s in (-1,1):
        C(torso,s*3.4,-9.5,-3.8,4.4,.7,.5,'vio',(0,0,s*.5)); C(torso,s*2.2,-4,-2.9,.6,5,.4,'vio',(0,0,-s*.25))
        C(torso,s*8,-13,0,6,4,7,'shl',(0,0,s*.3))
        for k,(x,h) in enumerate(((8,6),(10.6,8))): C(torso,s*x,-16-h/2+k*1.5,0,1.6,h,1.6,'steel',(0,0,s*(.35+.25*k)))
    head=E(torso,0,-13,-1)
    B(head,-3.5,-8,-3,7,8,6,'shd')
    B(head,-5,-10.5,-3.8,10,2.6,8,'sh'); B(head,-5.4,-8,-3.4,1.8,9,7.4,'sh'); B(head,3.6,-8,-3.4,1.8,9,7.4,'sh'); B(head,-4,-9,3,8,10,2,'sh')
    C(head,0,-12,2,6,3,6,'shl',(-.3,0,0)); C(head,0,-13.6,5.5,3.4,2.4,5,'shl',(-.55,0,0)); C(head,0,-14.6,9,1.6,1.4,4,'steel',(-.75,0,0))
    for s in (-1,1): C(head,s*1.8,-4.6,-3.2,2.4,1,.7,'vio',(0,0,-s*.35)); C(head,s*3,-5.3,-3.2,1,.6,.6,'viol')
    arms=[]
    for s in (-1,1):
        a=E(torso,s*8.5,-11,0); f=E(a,s*2,11,0); arms.append((s,a,f))
        C(a,s*1,5.5,0,2.8,12,2.8,'sh',(0,0,-s*.18)); C(f,0,0,0,3,3,3,'shl'); C(f,0,6,0,3.4,11,3.4,'shd'); C(f,0,8,0,4.4,4,4.4,'sh'); C(f,0,6,0,3.8,.8,3.8,'vio'); C(f,0,12.5,0,4.6,2.4,3.4,'shl')
        for x in (-1.8,-.6,.6,1.8): C(f,x,17,-1,.7,8,1,'steel',(-.15,0,-x*.14)); C(f,x*1.6,21.6,-2,.5,3,.8,'viol',(-.4,0,-x*.14))
    blades=[]
    for s in (-1,1):
        for k,ang in enumerate((.55,1.15,1.75)):
            j=E(torso,s*2.5,-9,4.5); C(j,0,-10-k*-1,0,1.8,13-k*1.5,.8,'steel'); C(j,0,-17.5+k*1.8,0,1,3,.6,'vio'); C(j,0,-4,0,3.4,.8,1.2,'shl'); blades.append((s,k,ang,j))
    wisps=[]; p=torso
    for i in range(5):
        j=E(p,0,4 if i==0 else 4.4,0 if i==0 else .8); wisps.append(j); s=6.4-i*1.15
        C(j,0,2.2,0,s,4.8,s*.7,'shd' if i%2 else 'sh'); C(j,(-1)**i*s*.7,3,0,1.2,3,1.2,'shl'); p=j
    C(p,0,6,0,1,3,1,'vio')
    smoke=[E(g) for i in range(14)]
    for i,o in enumerate(smoke): C(o,0,0,0,1.6+(i%3)*.7,1.6+(i%3)*.7,1.6,'vio' if i%5==0 else 'shl')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        torso.location.y=3+1.6*br-1.5*up+4*hit; torso.location.z=6*up-12*hit; torso.rotation_euler=(.06-.2*up+.55*hit,0,.03*math.sin(w))
        head.rotation_euler=(-.1*up-.35*hit,.25*math.sin(w),0); size(core,1+.15*math.sin(w*4)+.5*cast)
        for s,a,f in arms:
            a.rotation_euler=(.9*up-1.9*hit+.06*br*s,0,-s*(.25+.04*br+.8*up-.15*hit)); f.rotation_euler=(-.35-.4*up+.1*hit,0,s*.15)
        for s,k,ang,j in blades:
            j.rotation_euler=(-.15-.2*hit,0,s*(ang+.06*math.sin(w*3+k*2)+.25*up-.3*hit))
        for i,o in enumerate(wisps): o.rotation_euler=(.14+.12*math.sin(w*3-i)+.18*up*1,0,.16*math.sin(w*2-i*.9))
        for i,o in enumerate(smoke):
            u=(t*2+i/14)%1; q=i*2.4
            o.location=(math.cos(q+w)*(7+9*u),25-u*22,math.sin(q+w)*(5+7*u)); o.rotation_euler=(q,w,q); size(o,math.sin(math.pi*u))
    return anim

# ---------------- Изумрудный владыка бездны ----------------
def emerald(r):
    g=E(r); torso=E(g,0,4,0)
    B(torso,-7,-16,-4,14,8,8,'stonew'); B(torso,-4.5,-8,-3,9,7,6,'jaded'); B(torso,-5.5,-1,-3.5,11,4,7,'stonew')
    B(torso,-6,-1.4,-4,12,1.2,8,'gold'); B(torso,-7.4,-16.6,-4.4,14.8,1.4,8.8,'gold')
    core=C(torso,0,-12,-4.8,4,4,1.6,'emer',(0,0,.785))
    for s in (-1,1):
        C(torso,s*3.6,-12,-4.5,1,7,.8,'gold',(0,0,s*.5)); C(torso,s*3,-5,-3.4,1,5.5,.6,'emer',(0,0,-s*.3))
        C(torso,s*9,-16,0,7,5,8,'stonew',(0,0,s*.3)); C(torso,s*9,-18.6,0,7.4,1.2,8.4,'gold',(0,0,s*.3))
        C(torso,s*10,-22,0,2.6,8,2.6,'emer',(0,0,s*.45)); C(torso,s*12.4,-19.6,1.6,1.6,5,1.6,'jade',(0,0,s*.8)); C(torso,s*7.6,-21,-1.6,1.6,4.4,1.6,'emerl',(0,0,s*.15))
    head=E(torso,0,-17,-1)
    B(head,-3.5,-8,-3.5,7,8,7,'stonew'); B(head,-4,-9,-4,8,2,8,'gold'); B(head,-2.6,-5.6,-3.9,5.2,3.4,.6,'jaded')
    C(head,0,-9.6,-4,2,2.6,1,'emer',(0,0,.785))
    for s in (-1,1):
        C(head,s*1.6,-4.2,-4.3,1.8,1,.6,'emer',(0,0,-s*.25)); C(head,s*1.6,0.6,-3.4,1.4,4,1.2,'jade',(0,0,s*.25))
        C(head,s*4.6,-11,0,2,7,2,'gold',(0,0,s*.6)); C(head,s*8,-15.4,0,1.8,7,1.8,'gold',(0,0,s*.95)); C(head,s*11.4,-19,0,1.6,7,1.6,'stonew',(0,0,s*.35))
        C(head,s*7.6,-19,0,1.4,7,1.4,'gold',(0,0,-s*.15)); C(head,s*13.6,-16.6,0,1.3,5.4,1.3,'stonew',(0,0,s*1.2)); C(head,s*4.6,-16.6,0,1.2,5,1.2,'gold',(0,0,-s*.35))
        for x,y in ((12.4,-23.4),(6.8,-23.4),(16.6,-15.4),(3.6,-19.6)): C(head,s*x,y,0,1.6,3,1.6,'emer',(0,0,s*.5))
    arms=[]
    for s in (-1,1):
        a=E(torso,s*9.5,-13,0); f=E(a,s*1.2,11,0); arms.append((s,a,f))
        C(a,0,0,0,5,5,5.4,'jade'); C(a,s*.4,6,0,3,9,3,'jaded'); C(a,s*.4,5,0,3.8,1.2,3.8,'emer')
        C(f,0,0,0,3.6,3.6,3.6,'gold'); C(f,0,6,0,4.6,9,4.6,'stonew'); C(f,0,9.4,0,5.4,1.6,5.4,'gold'); C(f,0,12.6,0,4,4,4,'jade')
        C(f,s*3,6,0,1,12,2.4,'emer',(0,0,s*.14)); C(f,s*3.2,13.6,0,.8,4,1.6,'emerl',(0,0,s*.14))
        for x in (-1.4,1.4): C(f,x,16,-.6,1.1,3.6,1.1,'stoned',(-.2,0,-x*.1))
    for s in (-1,1):
        C(g,s*3.6,11,0,4,9,4.4,'jaded',(0,0,-s*.07)); C(g,s*4,16,-.6,5,3,5,'gold'); C(g,s*4.2,20,0,4.6,7,5,'stonew'); C(g,s*4.2,19,-2.6,1.6,4,.6,'emer'); C(g,s*4.4,24.4,-1,6,2.4,7,'stoned')
    cape=[B(torso,x,-14,4.2,3.4,h,.7,'jade' if i%2 else 'jaded',at=(x+1.7,-14,4.5)) for i,(x,h) in enumerate(((-7,27),(-3.5,31),(0,29),(3.6,25)))]
    ring=[E(g) for i in range(10)]
    for i,o in enumerate(ring): C(o,0,0,0,1.8,6 if i%2 else 8,1.4,'emer' if i%2 else 'jade'); C(o,0,-4.6 if i%2 else -5.6,0,1,1.8,1,'emerl')
    leaves=[E(g) for i in range(8)]
    for i,o in enumerate(leaves): C(o,0,0,0,2.2,.7,1.4,'leaf2' if i%2 else 'emer')
    def anim(t):
        w,br,up,hit,cast=phase(t)
        torso.location.y=4+.6*br-1.5*up+2*hit; torso.rotation_euler=(-.15*up+.3*hit,0,.02*math.sin(w))
        head.rotation_euler=(-.15*up+.2*hit,.2*math.sin(w),0); size(core,1+.12*math.sin(w*4)+.5*cast)
        for s,a,f in arms:
            a.rotation_euler=(-2.2*up-.8*hit+.06*br*s,0,-s*(.16+.04*br+.3*up)); f.rotation_euler=(-.25-.3*up,0,0)
        for i,c in enumerate(cape): c.rotation_euler=(.12+.07*math.sin(w*2+i),0,0)
        for i,o in enumerate(ring):
            q=i*TAU/10+w/5; R=17+4*cast
            o.location=(math.cos(q)*R,-12+math.sin(q)*R+br,8); o.rotation_euler=(0,0,q+math.pi/2)
        for i,o in enumerate(leaves):
            q=-w+i*TAU/8; o.location=(math.cos(q)*(15+2*(i%3)),8+math.sin(w*2+i)*6,math.sin(q)*12); o.rotation_euler=(q,w*2+i,0)
    return anim

NEW={'emerald':emerald,'abyss':abyss,'hell':hell,'end_guard':end_guard,'ice_king':ice_king,'forest_keeper':forest_keeper,'desert_pharaoh':desert_pharaoh,'lich':lich,'shadow':shadow}
