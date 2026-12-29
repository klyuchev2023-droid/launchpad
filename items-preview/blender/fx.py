import sys, os, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import mathutils
import items3d as I
T=math.tau; N=40; HIT=.36
def sm(a,b,t):
    u=max(0,min(1,(t-a)/(b-a))); return u*u*(3-2*u)
def grp(par,pos=(0,0,0)): return empty('g',par,pos)
def size(o,x,y=None,z=None): o.scale=(max(x,.001),max(x if y is None else y,.001),max(x if z is None else z,.001))
def block(par,pos,w,h,d,c,g=False,rot=(0,0,0)):
    """часть со своим центром, чтобы её можно было двигать и растить"""
    e=empty('b',par,pos,rot); box(e,-w/2,-h/2,-d/2,w,h,d,I.M(c,g)); return e
def alpha(c,a):
    name='a%06x_%d'%(c,int(a*100))
    if name in bpy.data.materials: return bpy.data.materials[name]
    img=bpy.data.images.new(name,2,2,alpha=True); img.pixels=[((c>>16)&255)/255,((c>>8)&255)/255,(c&255)/255,a]*4; img.pack()
    m=material(img,True); m.name=name; return m
def glass(par,pos,w,h,d,c,a):
    e=empty('gl',par,pos); box(e,-w/2,-h/2,-d/2,w,h,d,alpha(c,a)); return e
def dummy(s):
    d=grp(s,(15,-16,0))
    for x in (-1.8,1.8): block(d,(x,4,0),3,8,3,0x4a4250)
    block(d,(0,12,0),7.4,8,4,0x8a4a48); block(d,(0,19.6,0),6.4,6.4,6,0xc89878)
    for x in (-5,5): block(d,(x,12,0),2.4,8,3,0x8a4a48)
    for x in (-1.5,1.5): block(d,(x,20,3.1),1.2,1,.4,0x201820)
    return d
def held(s,name,k=1.0,x=-15):
    """оружие в руке: вращается вокруг рукояти"""
    piv=grp(s,(x,-5,2)); size(piv,k); off=grp(piv,(0,0 if name=='quantum_shield' else 11,0)); old=I.P; I.P=off; getattr(I,name)(); I.P=old; return piv
def swing(piv,t):
    up=sm(.08,.28,t)*(1-sm(.3,HIT,t)); down=sm(.3,HIT,t)*(1-sm(.72,.95,t))
    piv.rotation_euler=(0,0,.75*up-1.45*down+.06*math.sin(T*t*2)*(1-down))
def arc(s,c,c2,R=19,x=-15,y=-5):
    parts=[]
    for i in range(22):
        a=2.15-i*.11
        parts.append((i,block(s,(x+math.cos(a)*R,y+math.sin(a)*R,2),2.4 ,1,.8,c2 if i%3==0 else c,True,(0,0,a+T/4))))
        parts.append((i,block(s,(x+math.cos(a)*(R-2.2),y+math.sin(a)*(R-2.2),2),2,.6,.6,c,True,(0,0,a+T/4))))
    def run(t):
        for i,o in parts:
            born=.29+i*.0042; k=sm(born,born+.02,t)*(1-sm(born+.07,born+.17,t)); size(o,1 if k>0 else 0,k*1.8,k)
    return run
def ringfx(s,pos,c,n=24,th=1.2,flat=True,c2=None):
    g=grp(s,pos); ps=[]
    for i in range(n):
        a=i*T/n; ps.append((a,block(g,(0,0,0),th,th,th,c if i%2 or c2 is None else c2,True)))
    def run(R,k=1,spin=0,L=None):
        for a,o in ps:
            q=a+spin; o.location=(math.cos(q)*R,0,math.sin(q)*R) if flat else (math.cos(q)*R,math.sin(q)*R,0)
            o.rotation_euler=(0,-q,0) if flat else (0,0,q)
            l=T*R/n*.8 if L is None else L
            size(o,k if flat else k, k, l/th*k if flat else k) if flat else size(o,k,l/th*k,k)
    return run
def burst(s,pos,cols,n,speed,sz,seed,grav=14,glow=True):
    r=random.Random(seed); ps=[]
    for i in range(n):
        a=r.uniform(0,T); e=r.uniform(-.2,1.4); v=r.uniform(.5,1)*speed; w=r.uniform(.6,1.4)*sz
        ps.append((block(s,pos,w,w,w,r.choice(cols),glow),math.cos(a)*math.cos(e)*v,math.sin(e)*v,math.sin(a)*math.cos(e)*v,r.uniform(2,9)))
    def run(t,t0=HIT,dur=.42):
        u=(t-t0)/dur
        for o,vx,vy,vz,sp in ps:
            if not 0<u<1: size(o,0); continue
            o.location=(pos[0]+vx*u,pos[1]+vy*u-grav*u*u,pos[2]+vz*u); o.rotation_euler=(u*sp,u*sp*1.3,0); size(o,1-u*u)
    return run
def shake(d,t,t0=HIT,power=1.4):
    k=sm(t0,t0+.02,t)*(1-sm(t0+.06,t0+.28,t))
    d.location.x=15+math.sin(t*90)*power*k; d.rotation_euler=(0,0,-.18*k)

# ---------- эффекты ----------
def teleport_scythe(s,d):
    a=arc(s,0x60f0ff,0xff80e0)
    rings=[ringfx(s,(15,-2,0),c,28,th,False,c2) for c,th,c2 in ((0xb040ff,2,0xff80e0),(0x40e8ff,1.4,None),(0xffffff,.8,None))]
    hole=grp(s,(15,-2,-4)); 
    for q in (0,T/8): glass(hole,(0,0,0),15,15,.4,0x180030,.85).rotation_euler=(0,0,q)
    spiral=[block(s,(0,0,0),1.2,1.2,1.2,(0xff80e0,0x60f0ff,0xc080ff)[i%3],True) for i in range(36)]
    b=burst(s,(15,-2,2),(0xff80e0,0x60f0ff),30,22,1.6,1,6)
    def run(t):
        a(t); k=sm(HIT,.46,t)*(1-sm(.74,.86,t))
        for i,r in enumerate(rings): r(13-i*2.6,k,T*t*(3-i*2))
        size(hole,k)
        for i,o in enumerate(spiral):
            u=(i/36+t*2.2)%1; q=u*T*2.5+i%3*T/3; R=18*(1-u)
            o.location=(15+math.cos(q)*R,-2+math.sin(q)*R,1); size(o,k*(.4+u))
        gone=sm(.46,.58,t)*(1-sm(.74,.82,t)); size(d,1-gone); d.rotation_euler=(0,gone*9,0); d.location=(15,-16+14*gone,0)
        b(t,.76,.22)
    return run
def flight_sword(s,d):
    a=arc(s,0x70ffd0,0xe8fff8,22)
    tor=[block(s,(0,0,0),3.4,.7,.7,(0x58ffc0,0xd8fff4,0x2ac0a0)[i%3],True) for i in range(60)]
    wings=[]
    for side in (-1,1):
        for k in range(8):
            j=grp(s,(15,0,-5)); block(j,(side*(7+k*.5),0,0),14-k*.9,1.5,.5,(0x58ffc0,0xa8ffe0,0xe8fff8)[k%3],True); wings.append((side,k,j))
    g1=ringfx(s,(15,-15.4,0),0x70ffd0,30,1.2)
    b=burst(s,(15,-4,0),(0xd8fff4,0x58ffc0),34,20,1.5,2,4)
    def run(t):
        a(t); k=sm(HIT,.46,t)*(1-sm(.76,.92,t)); lift=sm(.42,.62,t)*(1-sm(.74,.86,t))
        d.location=(15,-16+13*lift,0); d.rotation_euler=(0,lift*T*2,0)
        for i,o in enumerate(tor):
            h=(i/60+t*1.5)%1; q=i*.9+t*T*4; R=4+h*11
            o.location=(15+math.cos(q)*R,-15+h*30*sm(HIT,.55,t),math.sin(q)*R*.8); o.rotation_euler=(0,-q+T/4,.3); size(o,k)
        for side,i,j in wings:
            op=sm(.44,.62,t)*(1-sm(.76,.9,t)); flap=math.sin(T*t*5)*.15
            j.location=(15,-2+13*lift,-5); j.rotation_euler=(0,0,side*(-.55+i*.23+flap)*op); size(j,op)
        g1(3+20*sm(HIT,.7,t),1-sm(.55,.75,t) if t>HIT else 0)
        b(t,.74,.24)
    return run
def storm_blade(s,d):
    a=arc(s,0xfff070,0xffffff)
    def bolt(x0,y0,x1,y1,seed,n,w,c,z=2):
        r=random.Random(seed); pts=[(x0,y0)]
        for i in range(1,n): u=i/n; pts.append((x0+(x1-x0)*u+r.uniform(-3.5,3.5),y0+(y1-y0)*u+r.uniform(-1,1)))
        pts.append((x1,y1)); g=grp(s)
        for (ax,ay),(bx,by) in zip(pts,pts[1:]):
            L=math.hypot(bx-ax,by-ay); q=math.atan2(by-ay,bx-ax)
            block(g,((ax+bx)/2,(ay+by)/2,z),L+w*.6,w,w,c,True,(0,0,q)); block(g,((ax+bx)/2,(ay+by)/2,z+w*.55),L,w*.35,w*.35,0xffffff,True,(0,0,q))
        return g
    main=[bolt(18,25,15,-4,k,8,1.8,0xfff070) for k in (1,7,9)]
    br=[bolt(15,6,15+dx,y,20+i,4,.8,0x80d0ff) for i,(dx,y) in enumerate(((-12,-8),(11,-10),(-8,14),(10,12)))]
    crawl=[bolt(15,-15,15+dx,-15+abs(dx)*.1,40+i,5,.7,0xfff070,(-6,6,-3,5)[i]) for i,dx in enumerate((-17,14,-11,19))]
    cloud=grp(s,(16,26,0))
    for x,y,z,w in ((-6,0,0,10),(2,2,1,13),(10,0,-1,9),(0,-1,3,9)): block(cloud,(x,y,z),w,5,7,0x3a4870)
    g1=ringfx(s,(15,-15.4,0),0xfff070,30,1.2,True,0x80d0ff)
    b=burst(s,(15,-4,2),(0xfff070,0xffffff,0x80d0ff),38,24,1.2,3,18)
    def run(t):
        a(t); shake(d,t,HIT,2)
        size(cloud,sm(.2,.32,t)*(1-sm(.75,.9,t)))
        flick=HIT<t<.66
        for i,g in enumerate(main): size(g,1 if flick and int(t*N)%3==i else 0)
        for i,g in enumerate(br+crawl): size(g,1 if .38<t<.7 and (int(t*N)+i)%2==0 else 0)
        g1(3+22*sm(HIT,.62,t),1-sm(.5,.68,t) if t>HIT else 0); b(t)
    return run
def frost_blade(s,d):
    a=arc(s,0xbfe6ff,0xffffff)
    def spike(x,z,h,lean,c):
        g=grp(s,(x,-16,z)); g.rotation_euler=(0,0,lean); block(g,(0,h*.3,0),3.2,h*.6,3.2,c,True,(0,T/8,0)); block(g,(0,h*.72,0),2,h*.3,2,0xd8f4ff,True,(0,T/8,0)); block(g,(0,h*.93,0),1,h*.16,1,0xffffff,True,(0,T/8,0)); return g
    path=[(i,spike(-7+i*4,1+2*(i%2),5+i*2.2,.12*(-1)**i,0x8ad0ff)) for i in range(5)]
    crown=[(i,spike(15+math.cos(i*T/8)*9,math.sin(i*T/8)*7,10+4*(i%2),-math.cos(i*T/8)*.4,0x70c0f8)) for i in range(8)]
    ice=grp(s,(15,-4,0)); glass(ice,(0,0,0),13,25,9,0x9adcff,.45); 
    for x in (-6.5,6.5):
        for z in (-4.5,4.5): block(ice,(x,0,z),.7,25,.7,0xffffff,True)
    for y in (-12.5,12.5): block(ice,(0,y,4.5),13,.7,.7,0xffffff,True)
    flakes=[]
    for i in range(14):
        g=grp(s)
        for q in (0,1.05,-1.05): block(g,(0,0,0),.4,2.6,.4,0xffffff,True,(0,0,q))
        flakes.append((i,g))
    b=burst(s,(15,-4,3),(0xd8f4ff,0x8ad0ff,0xffffff),46,24,2.4,4,20)
    def run(t):
        a(t); shake(d,t,HIT,.8)
        for i,g in path: size(g,sm(.34+i*.025,.38+i*.025,t)*(1-sm(.72,.8,t)))
        for i,g in crown: size(g,sm(.46+i*.006,.54+i*.006,t)*(1-sm(.74,.82,t)))
        k=sm(.5,.6,t)*(1-sm(.73,.75,t)); size(ice,k)
        for i,g in flakes:
            u=(i/14+t)%1; g.location=(15+math.cos(i*2.4+t*6)*16,24-u*38,math.sin(i*2.4+t*6)*9); g.rotation_euler=(0,u*9,u*6); size(g,sm(HIT,.5,t)*(1-sm(.8,.95,t)))
        b(t,.74,.26)
    return run
def shadow_dagger(s,d):
    a=arc(s,0xb060f0,0xe0a0ff,15)
    cuts=[]
    for i,q in enumerate((.8,-.8,.1,1.5,-1.35,.45)):
        g=grp(s,(15+(i%3-1)*2,-4+(i%2)*5-2,5)); g.rotation_euler=(0,0,q)
        for k,(L,w,c) in enumerate(((30,.5,0xe8c8ff),(20,1.3,0xa040f0),(12,2,0x6820b0))): block(g,(0,0,-k*.3),L,w,.4,c,True)
        cuts.append((i,g))
    ghosts=[]
    for i,(x,y,q) in enumerate(((2,6,-1.9),(29,4,1.9),(10,18,-2.9))):
        g=grp(s,(x,y,0)); g.rotation_euler=(0,0,q); old=I.P; I.P=grp(g); size(I.P,.55); I.shadow_dagger(); I.P=old; ghosts.append((i,g,x,y,q))
    smoke=[block(s,(0,0,0),3,3,3,(0x1c1030,0x38186a,0x6a2ab0)[i%3],i%3==2) for i in range(36)]
    b=burst(s,(15,-4,4),(0xb060f0,0xe0a0ff),28,18,1.3,5,8)
    def run(t):
        a(t); shake(d,t,HIT,1)
        for i,g in cuts:
            t0=HIT+i*.055; k=sm(t0,t0+.025,t)*(1-sm(t0+.07,t0+.17,t)); size(g,sm(t0,t0+.03,t) if k>0 else 0,k,k)
        for i,g,x,y,q in ghosts:
            t0=HIT+i*.09; u=sm(t0,t0+.12,t); k=sm(t0-.06,t0,t)*(1-sm(t0+.1,t0+.16,t)); g.location=(x+(15-x)*u,y+(-4-y)*u,3); size(g,k)
        for i,o in enumerate(smoke):
            u=(i/36+t*1.6)%1; q=i*2.4
            o.location=(15+math.cos(q+t*5)*(5+u*7),-15+u*16,math.sin(q+t*5)*(4+u*5)); o.rotation_euler=(q,u*5,q); size(o,math.sin(math.pi*u)*sm(HIT,.46,t)*(1-sm(.78,.95,t)))
        b(t,.68,.28)
    return run
def forest_staff(s,d):
    roots=[]
    for v in range(3):
        ps=[]
        for i in range(34):
            u=i/34; q=u*T*2.2+v*T/3; R=8-u*2.4
            ps.append((u,block(s,(15+math.cos(q)*R,-16+u*24,math.sin(q)*R*.8),2.2-u,2.2-u,3,(0x5a3a20,0x3e8a30)[i%5==0],False,(0,-q,.5))))
            if i%5==2: ps.append((u,block(s,(15+math.cos(q)*(R+2),-16+u*24+1,math.sin(q)*(R+2)*.8),3.2,.6,2,(0x6cc040,0x90f070)[v%2],True,(0,-q,.6))))
        roots.append(ps)
    flowers=[]
    for i,(x,y,z) in enumerate(((8,-8,6),(21,0,5),(10,7,4),(20,-12,6),(15,10,3),(3,-15,5),(27,-15,2))):
        g=grp(s,(x,y,z))
        for k in range(6): q=k*T/6; block(g,(math.cos(q)*2,math.sin(q)*2,0),2,1.4,.6,(0xff90c0,0xffe070,0xc0a0ff)[i%3],True,(0,0,q))
        block(g,(0,0,.5),1.6,1.6,1,0xffffe0,True); flowers.append((i,g))
    orb=grp(s); old=I.P; I.P=orb; I.crystal(0,0,0,2.4,6,0x70ffa0,0xd8ffc8); I.P=old
    trail=[block(s,(0,0,0),1.4,1.4,1.4,0x90ff90,True) for i in range(10)]
    pet=burst(s,(15,2,2),(0x6cc040,0x90f070,0xff90c0),40,20,1.6,6,16,False)
    def run(t):
        u=sm(.28,.44,t)
        def pos(u): return (-12+27*u,12-14*u+10*math.sin(math.pi*u),3)
        orb.location=pos(u); size(orb,1 if .28<t<.45 else 0); orb.rotation_euler=(0,0,t*20)
        for i,o in enumerate(trail):
            v=u-(i+1)*.06; o.location=pos(max(v,0)); size(o,(1-i/10) if .28<t<.47 and v>0 else 0)
        fall=sm(.8,.92,t)
        for ps in roots:
            for v,o in ps: size(o,sm(.42+v*.16,.47+v*.16,t)*(1-fall))
        for i,g in flowers: k=sm(.58+i*.015,.66+i*.015,t)*(1-fall); size(g,k); g.rotation_euler=(0,0,k*2)
        pet(t,.76,.24); d.rotation_euler=(0,0,.05*math.sin(t*60)*sm(.5,.6,t)*(1-fall))
    return run
def quantum_pickaxe(s,d):
    a=arc(s,0x80f8ff,0xff80e0)
    cubes=[]
    for i in range(3):
        g=grp(s,(15,-4,0)); R=7+i*3.2
        for x in (-1,1):
            for y in (-1,1):
                block(g,(0,x*R,y*R),2*R,.6,.6,(0x50e8ff,0xff70e0,0xc0ffff)[i],True); block(g,(x*R,0,y*R),.6,2*R,.6,(0x50e8ff,0xff70e0,0xc0ffff)[i],True); block(g,(x*R,y*R,0),.6,.6,2*R,(0x50e8ff,0xff70e0,0xc0ffff)[i],True)
        cubes.append((i,g))
    shards=[]
    for i in range(9):
        g=grp(s); old=I.P; I.P=g; I.crystal(0,0,0,1.4,6,(0x80f8ff,0xff90e8)[i%2]); I.P=old; shards.append((i,g))
    g1=ringfx(s,(15,-15.4,0),0x50e8ff,30,1.6,True,0xff70e0)
    b=burst(s,(15,-4,2),(0x80f8ff,0xff70e0,0xffffff),44,24,2,7,14)
    def run(t):
        a(t); shake(d,t,HIT,1.6)
        for i,g in cubes:
            t0=HIT+i*.06; u=sm(t0,t0+.2,t); size(g,.15+u*.95 if t0<t<t0+.3 else 0); g.rotation_euler=(u*1.6+i,u*2.2,u)
        for i,g in shards:
            u=sm(.4,.56,t); back=sm(.64,.76,t); q=i*T/9+t*5; R=17*u*(1-back)
            g.location=(15+math.cos(q)*R,-4+math.sin(q)*R*.9,3); g.rotation_euler=(0,0,q-T/4); size(g,sm(.4,.46,t)*(1-sm(.74,.78,t)))
        g1(3+20*sm(HIT,.6,t),1-sm(.5,.68,t) if t>HIT else 0); b(t,.76,.24)
    return run
def quantum_shield(s,d):
    dome=grp(s,(-13,-4,0)); hexes=[]
    r=random.Random(8)
    for ring_i,(el,n) in enumerate(((0,1),(.38,6),(.76,11),(1.14,14))):
        for k in range(n):
            q=k*T/n+ring_i*.3; R=17
            nx,ny,nz=math.cos(el),math.sin(el)*math.sin(q),math.sin(el)*math.cos(q)
            g=grp(dome,(nx*R,ny*R,nz*R)); g.rotation_euler=mathutils.Vector((nx,ny,nz)).to_track_quat('X','Z').to_euler()
            for j in range(6):
                a_=j*T/6; block(g,(0,math.cos(a_)*2.9,math.sin(a_)*2.9),.5,.5,3.2,0x80f0ff if ring_i%2==0 else 0xc090ff,True,(a_+T/4,0,0))
            if ring_i<2: glass(g,(0,0,0),.2,4.2,4.2,0x60d0ff,.3)
            hexes.append((ring_i,g))
    waves=[ringfx(s,(-2,-4,0),c,24,1.2,False) for c in (0x80f0ff,0xc090ff,0xffffff)]
    b=burst(s,(5,-4,3),(0xffe070,0x80f0ff,0xffffff),36,18,1.5,9,8)
    arrow=grp(s); block(arrow,(0,0,0),7,.7,.7,0x8a6030); block(arrow,(-3.6,0,0),1.8,1.4,1.4,0xd0d4e0); block(arrow,(3.6,0,0),1.6,2.4,.4,0xe8e8f0)
    def run(t):
        for i,g in hexes: k=sm(.14+i*.04,.22+i*.04,t)*(1-sm(.72+i*.03,.82+i*.03,t)); size(g,k)
        if t<HIT: arrow.location=(32-(32-5)*sm(.14,HIT,t),-4,2); arrow.rotation_euler=(0,0,0); size(arrow,1)
        else:
            u=sm(HIT,.56,t); arrow.location=(5+10*u,-4+18*u-24*u*u,2); arrow.rotation_euler=(0,0,u*9); size(arrow,1-sm(.54,.6,t))
        for i,w in enumerate(waves):
            t0=.44+i*.05; u=sm(t0,t0+.22,t); w(4+u*12,(1-u) if t0<t<t0+.22 else 0)
            waves[i]
        k=sm(.52,.58,t)*(1-sm(.76,.92,t)); d.location=(15+5*k,-16+6*math.sin(math.pi*sm(.52,.76,t)),0); d.rotation_euler=(0,0,-.6*k)
        b(t)
    return run
def grapple_anchor(s,d):
    a=arc(s,0x70e8ff,0xffffff)
    big=grp(s); inner=grp(big); size(inner,1.15); old=I.P; I.P=inner; I.grapple_anchor(); I.P=old
    links=[ringfx(s,(0,0,0),0x90e8ff,8,.8,False) for i in range(1)]
    chain=[block(s,(0,0,0),1,2.4,1 if i%2 else 2,0x80d8f0,True) for i in range(12)]
    waves=[ringfx(s,(15,-15,0),c,30,th) for c,th in ((0x40b0ff,2.6),(0x90e8ff,1.8),(0xffffff,1))]
    b=burst(s,(15,-13,2),(0x40b0ff,0x90e8ff,0xffffff),48,26,2,10,30)
    def run(t):
        a(t); fall=sm(.26,HIT+.04,t); gone=sm(.72,.86,t)
        y=40-40*fall*fall+gone*40; big.location=(15,y+2,6); size(big,sm(.2,.28,t)*(1-sm(.84,.88,t)))
        for i,o in enumerate(chain): o.location=(15,y+22+i*2.3,6); o.rotation_euler=(0,i%2*T/4,0); size(o,1 if .28<t<.86 else 0)
        sq=sm(.38,.42,t)*(1-sm(.72,.84,t)); d.scale=(1+.25*sq,max(1-.5*sq,.01),1+.25*sq)
        for i,w in enumerate(waves):
            t0=.4+i*.06; u=sm(t0,t0+.24,t); w(3+u*22,(1-u) if t0<t<t0+.24 else 0)
        b(t,.4,.34)
    return run
def grapple_rod(s,d):
    size(d,0)
    wall=grp(s,(25,0,-2))
    for i in range(3):
        for j in range(3): block(wall,((j-1)*5,8+(i-1)*5,0),5,5,5,(0x6a707c,0x787e8a,0x5a606c)[(i*2+j)%3])
    for j in range(3): block(wall,((j-1)*5,16.2,0),5,1.4,5,0x4a9038)
    for x,y,w in ((-26,-19,16),(27,-19,12)): block(s,(x,y,0),w,5,8,0x6a707c); block(s,(x,y+3,0),w,1.2,8,0x4a9038)
    man=grp(s)
    for x in (-1.2,1.2): block(man,(x,2.6,0),2,5.2,2.2,0x3a4a8a)
    block(man,(0,8,0),5,5.6,3,0x2a9a9a); block(man,(0,13.4,0),4.6,4.8,4.4,0xc89878); block(man,(0,16,0),5,1.4,4.8,0x5a3a20)
    arm=grp(man,(2,10,2)); block(arm,(2.2,0,0),5,1.8,1.8,0x2a9a9a)
    rod=grp(man,(6.4,10,2.6))
    for k in range(5): block(rod,(k*1.7,k*2.1,0),1.5-k*.18,2.9,1.5-k*.18,(0x8a6024,0x6e4a1c)[k%2],False,(0,0,-.68))
    block(rod,(1,-.2,1),2.4,2.4,1.2,0x50555f); block(rod,(1,-.2,1.8),1.2,1.2,.6,0xd8a828)
    head=grp(s); inner=grp(head); size(inner,.62); old=I.P; I.P=inner; I.hook(0,2,0); I.P=old
    line=[block(s,(0,0,0),1,.38,.38,0xd8f8ff,True) for i in range(26)]
    sparks=[block(s,(0,0,0),.9,.9,.9,(0x60e8ff,0xffffff,0xffd050)[i%3],True) for i in range(18)]
    ringa=ringfx(s,(19,9,3),0x60e8ff,22,1,False,0xffd050); ringb=ringfx(s,(19,9,3),0xffffff,18,.7,False)
    b=burst(s,(19,9,3),(0x60e8ff,0xffd050,0xffffff),30,14,1.4,11,10)
    speed=[block(s,(0,0,0),7,.4,.4,(0xd8f8ff,0x60e8ff)[i%2],True) for i in range(9)]
    anchor=(19.5,9,3)
    def run(t):
        pull=sm(.56,.8,t)
        mx=-25+40*pull; my=-15.4+17*pull+9*math.sin(math.pi*pull)
        back=sm(.92,1,t)
        man.location=(mx*(1-back)-25*back,my*(1-back)-15.4*back,0); man.rotation_euler=(0,0,-.55*math.sin(math.pi*pull))
        wind=sm(.06,.2,t)*(1-sm(.2,.28,t)); throw=sm(.2,.28,t)*(1-sm(.5,.6,t))
        rod.rotation_euler=(0,0,.9*wind-.5*throw+.35*pull*(1-back)); arm.rotation_euler=(0,0,.6*wind-.1*throw)
        bpy.context.view_layer.update()
        root_inv=s.matrix_world.inverted()
        tip=root_inv@(rod.matrix_world@mathutils.Vector((7.6,9.4,0)))
        fly=sm(.22,.46,t)
        if t<.22: hp=mathutils.Vector((tip.x+.5,tip.y-6,tip.z)); sag=0
        else:
            A=mathutils.Vector(anchor); start=mathutils.Vector((tip.x,tip.y,tip.z))
            hp=start.lerp(A,fly)+mathutils.Vector((0,11*math.sin(math.pi*fly),0)); sag=7*sm(.42,.5,t)*(1-sm(.5,.56,t))+3*(1-fly)
            if t>=.46: hp=A
        if t>.93: hp=mathutils.Vector((tip.x+.5,tip.y-6,tip.z)); sag=0
        head.location=hp
        head.rotation_euler=(0,fly*T*2,(1.57*sm(.24,.46,t))*(1-sm(.93,.95,t)))
        pts=[]
        for i in range(27):
            u=i/26; p=tip.lerp(hp,u)
            p.y-=sag*math.sin(math.pi*u); p.y+=math.sin(u*14-t*60)*1.4*math.sin(math.pi*u)*sm(.22,.3,t)*(1-sm(.5,.56,t))
            pts.append(p)
        for i,o in enumerate(line):
            a_,b_=pts[i],pts[i+1]; v=b_-a_; o.location=(a_+b_)/2; o.rotation_euler=v.to_track_quat('X','Z').to_euler()
            glow=1+1.4*max(0,1-abs(((t*5)%1)-i/26)*9)*sm(.56,.6,t)*(1-sm(.8,.84,t))
            size(o,max(v.length,.01)+.15,glow,glow)
        for i,o in enumerate(sparks):
            u=(i/18+t*3)%1; p=tip.lerp(hp,u); q=u*T*5+t*30
            o.location=p+mathutils.Vector((0,math.cos(q)*1.8,math.sin(q)*1.8)); size(o,sm(.54,.6,t)*(1-sm(.78,.84,t)))
        u=sm(.46,.62,t); ringa(2+u*9,(1-u) if .46<t<.62 else 0); u=sm(.5,.68,t); ringb(1+u*13,(1-u) if .5<t<.68 else 0)
        b(t,.46,.26)
        for i,o in enumerate(speed):
            o.location=(mx-8-(i%3)*3,my+2+i*1.7,(i%3-1)*3); o.rotation_euler=(0,0,.42*(1-2*pull)); size(o,math.sin(math.pi*sm(.57,.79,t)))
    return run
FX=['teleport_scythe','flight_sword','storm_blade','frost_blade','shadow_dagger','forest_staff','quantum_pickaxe','quantum_shield','grapple_anchor','grapple_rod']
if __name__=='__main__':
    OUT=sys.argv[1]; n=sys.argv[2]; frames=[int(a) for a in sys.argv[3:]] or range(N)
    reset(); r=root(); r.scale=(1/16,)*3; r.rotation_euler=(math.pi/2,0,0)
    s=grp(r); d=None
    if n!='grapple_rod':
        block(s,(0,-18.5,0),62,5,22,0x585c68); block(s,(0,-15.8,0),62,.5,22,0x4a7a44)
    d=dummy(s)
    if n not in ('grapple_rod',):
        w=held(s,n,.72 if n in('forest_staff','teleport_scythe','quantum_pickaxe','flight_sword','grapple_anchor','storm_blade','frost_blade') else .85, -13 if n=='quantum_shield' else -15)
    run=globals()[n](s,d)
    camera((0,.25,0),10,4.5,14,14,(560,420))
    for f in frames:
        t=f/N
        if n=='quantum_shield':
            w.location=(-13,-4,2); w.rotation_euler=(0,1.25,0); k=sm(.3,HIT,t)*(1-sm(.4,.5,t)); w.location.x=-13+3*k
            old=None
        elif n!='grapple_rod': swing(w,t)
        run(t); render('%s/%s_%02d.png'%(OUT,n,f))
