import sys, os, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
T=math.tau
def M(c,g=False):
    return noise_mat('%06x%d'%(c,g),((c>>16)&255,(c>>8)&255,c&255),12 if g else 16,g)
P=None
def C(x,y,z,w,h,d,c,rz=0,ry=0,rx=0,g=False):
    """бокс по центру, y вверх, +z к зрителю"""
    e=empty('p',P,(x,y,z),(rx,ry,rz)); box(e,-w/2,-h/2,-d/2,w,h,d,M(c,g)); return e
def G(x,y,z,w,h,d,c,rz=0,ry=0,rx=0): return C(x,y,z,w,h,d,c,rz,ry,rx,True)
def disc(x,y,z,r,h,c,g=False):
    for a in (0,T/8): C(x,y,z,r*1.85,h,r*1.85,c,ry=a,g=g)
def lathe(prof,y0,c,x=0,z=0,g=False):
    """тело вращения: список (радиус, высота) снизу вверх"""
    y=y0
    for r,h in prof: disc(x,y+h/2,z,r,h,c,g); y+=h
def ring(x,y,z,R,t,c,n=16,g=False,flat=False):
    for i in range(n):
        a=i*T/n
        if flat: C(x+math.cos(a)*R,y,z+math.sin(a)*R,t,t,R*T/n*1.15,c,ry=-a,g=g)
        else: C(x+math.cos(a)*R,y+math.sin(a)*R,z,t,R*T/n*1.15,t,c,rz=a,g=g)
def crystal(x,y,z,r,h,c,c2=None,rz=0,g=True):
    e=empty('c',P,(x,y,z),(0,0,rz))
    global P_
    old=globals()['P']; globals()['P']=e
    disc(0,0,0,r,h*.45,c,g)
    for s in (1,-1):
        disc(0,s*h*.31,0,r*.72,h*.18,c2 or c,g); disc(0,s*h*.43,0,r*.42,h*.14,c,g); disc(0,s*h*.52,0,r*.16,h*.08,c2 or c,g)
    globals()['P']=old

def hilt(grip,wrap,guard,pom,gw=9,y=-14):
    C(0,y+3,0,1.8,7,1.8,grip)
    for k in range(4): C(0,y+1+k*1.6,0,2.3,.6,2.3,wrap,rz=.18)
    C(0,y-1.4,0,2.8,2.4,2.8,guard,ry=T/8); G(0,y-1.4,1.5,1.2,1.2,.6,pom,rz=T/8)
    C(0,y+7.4,0,gw,1.8,2.6,guard)
    for s in (-1,1): C(s*gw/2,y+8.2,0,1.8,3,2.2,guard,rz=-s*.45); G(s*gw/2+s*.7,y+10,0,1,1,1,pom,rz=T/8)
    G(0,y+7.4,1.5,2.2,2.2,.6,pom,rz=T/8); G(0,y+7.4,-1.5,2.2,2.2,.6,pom,rz=T/8)
def teleport_scythe():
    C(0,-3,0,1.8,28,1.8,0x6b3a14); 
    for y,c in ((-15,0xe0a020),(-11,0x6b3a14),(-8,0xe0a020),(8,0xe0a020),(11,0x0c2c55)): C(0,y,0,2.5,1.6,2.5,c)
    C(0,-17.5,0,2.6,2.4,2.6,0xffd050,rz=T/8)
    C(0,12,0,3.6,4,3,0x0c3c66); G(0,12,1.8,1.8,1.8,.6,0xff80e0,rz=T/8)
    pts=[(1.5,13.5,0,6,5),(6,14,-.18,5,4.6),(10,12.5,-.5,5,4),(13,9.5,-.95,4.6,3),(14.4,6,-1.35,4,2),(14.6,3,-1.6,3,1)]
    for x,y,a,w,h in pts:
        C(x,y,0,w,h,1.2,0x18b8d8,rz=a); G(x-math.sin(-a)*h*.45,y-h*.48*math.cos(a),0,w,.8,.7,0xd8ffff,rz=a); C(x+math.sin(-a)*h*.4,y+h*.45*math.cos(a),0,w,1.2,1.8,0x0c5c88,rz=a)
    C(-4,13,0,5,2.6,1.6,0x0c5c88,rz=.3); G(-7,12,0,2.4,1.4,1,0x58f0ff,rz=.5)
def flight_sword():
    # рукоять: обмотка из чередующихся колец, навершие с камнем и когтями
    C(0,-12,0,1.6,7.4,1.6,0x140f24)
    for k in range(7): C(0,-15+k*1.02,0,2.1,.5,2.1,0x5a3c8c if k%2 else 0x2c2148,rz=.16,ry=T/8)
    C(0,-16.4,0,3,1.2,3,0x2a7c78); crystal(0,-18.2,0,1.5,3.4,0x58ffc0,0xd8fff0)
    for s in (-1,1): C(s*1.9,-17.2,0,.8,2.8,1.4,0x1c5560,rz=s*.6)
    # гарда: сердцевина и по пять перьев-крыльев с каждой стороны
    C(0,-7.4,0,4.6,2.6,3,0x123c48); C(0,-7.4,0,3.2,3.6,2.4,0x1c5560)
    crystal(0,-7.4,1.9,1.3,3.6,0x70ffd0,0xe8fff8); crystal(0,-7.4,-1.9,1.3,3.6,0x70ffd0,0xe8fff8)
    for s in (-1,1):
        C(s*3.6,-6.6,0,4,1.5,2,0x2a8c84,rz=s*.3); C(s*6.6,-5.2,0,3.4,1.2,1.6,0x3cb4a0,rz=s*.55)
        for k,(x,y,l,a) in enumerate(((8.6,-2.4,7.4,.42),(7,-3.2,6.6,.62),(5.6,-4.2,5.4,.85),(4.4,-5.4,3.8,1.1))):
            z=.18*k
            C(s*x,y,z,1.3,l,.5,(0x1c6c68,0x2a9488,0x3cb4a0,0x58d8b8)[k],rz=-s*a)
            G(s*x+s*math.sin(a)*l*.5,y+math.cos(a)*l*.5,z,.8,1.4,.6,0xa8ffe0,rz=-s*a)
        G(s*9.6,-9,0,.9,.9,.9,0x58ffc0,rz=T/8)
    # клинок: тёмный обух, светлые лезвия, светящийся дол с рунами, сужается к острию
    for i,(y,w) in enumerate(((-4.6,4.2),(-2.2,4.8),(.2,5),(2.6,4.6),(5,4),(7.4,4.2),(9.8,4.4),(12.2,3.8),(14.4,3),(16.4,2.1),(18.2,1.2))):
        h=2.45 if y<13 else 2.1
        C(0,y,0,w*.62,h,1.3,0x104a4c); C(0,y,0,w,h,.7,0x1c7f78)
        for s in (-1,1): C(s*w*.5,y,0,.45,h,.45,0x8cf0d0)
    G(0,4,0,.55,17,1.55,0x58ffc0); G(0,19.7,0,.7,1.6,.6,0xe0fff4,rz=T/8)
    for y in (-2.6,1.4,5.4,9.4): G(0,y,0,1.5,1.5,1.5,0xc8ffe8,rz=T/8)
    for s in (-1,1):
        C(s*3,-3.4,0,1,3.6,.8,0x2a9488,rz=-s*.5); C(s*2.9,8.6,0,.8,2.8,.7,0x2a9488,rz=-s*.5)
    # второй ярус крыльев, ореол и летящие рядом перья
    for s in (-1,1):
        for k,(x,y,l,a) in enumerate(((11.6,.6,6,.34),(12.6,-2.4,4.6,.6))):
            C(s*x,y,-.3,1,l,.4,(0x2a9488,0x58d8b8)[k],rz=-s*a)
            G(s*x+s*math.sin(a)*l*.6,y+math.cos(a)*l*.6,-.3,.6,2,.4,0xd8fff4,rz=-s*a)
        for x,y,l in ((6.4,8,3),(8.6,12.5,2.2),(5,16,1.6)):
            G(s*x,y,0,.6,l,.4,0x8cffd8,rz=-s*.35); G(s*(x+.5),y-l*.6,0,.4,.9,.4,0x58ffc0,rz=T/8)
    ring(0,-7.4,0,5.6,.45,0x70ffd0,28,True,True)

def storm_blade():
    hilt(0x1a2a6a,0xffd040,0x1440a8,0xffee60)
    x=0
    for i,(dx,w) in enumerate(((0,4),(.9,4.2),(-.7,4.2),(.8,3.8),(-.5,3.4),(.3,2.4))):
        y=-3+i*3.6; C(dx,y,0,w,4,1.1,0x2a7ce8); G(dx-w*.1,y,0,w*.35,4,1.5,0xe8ffff); C(dx+w*.5,y,0,.7,3.4,.8,0x103a90)
    G(.2,19.4,0,1.2,2.4,1,0xffffff,rz=T/8)
    for x,y,a in ((-5,2,.7),(-6,4.4,-.6),(5.4,8,-.7),(6.6,10.4,.6),(-4.6,13,.6)): G(x,y,0,.8,3.4,.8,0xfff070,rz=a)
def frost_blade():
    hilt(0x40281c,0x2a5a98,0xbcd0e8,0x8ae8ff,8)
    for y,w,h in ((-2,4.4,6),(4,3.8,6),(10,3.4,6),(14.5,2.4,3),(17,1.2,2)):
        C(0,y,0,w,h,1.2,0xbfe6ff); G(0,y,0,.8,h,1.6,0xffffff)
    for s in (-1,1):
        for y,l in ((-3.5,4.4),(2,3.2),(8,2.4)): C(s*3,y+1,0,1.2,l,1,0x8ad0ff,rz=-s*.6); G(s*(3+l*.3),y+1+l*.45,0,.7,1.4,.7,0xffffff,rz=-s*.6)
def shadow_dagger():
    hilt(0x160c24,0x6a2ab0,0x2a1848,0xc060ff,7,-11)
    for y,x,w,h in ((-.2,0,3.2,4),(3.4,-.5,3.8,4),(7,.1,3.2,4),(10.2,.6,2.2,3),(12.4,1,1,2)):
        C(x,y,0,w,h,1.1,0x38186a); G(x+w*.45,y,0,.6,h,1.3,0xb060f0)
    for y in (1,5,9): G(0,y,0,.9,1.4,1.5,0xe0a0ff,rz=T/8)
    for s in (-1,1): C(s*3.4,-1.4,0,1,4,1,0x6a2ab0,rz=-s*.9)
def forest_staff():
    for y,x,h,c in ((-13,0,8,0x5a3a20),(-6,.4,7,0x6e4a2a),(1,-.3,8,0x5a3a20),(7,0,5,0x6e4a2a)): C(x,y,0,1.9,h,1.9,c)
    C(0,-17.6,0,2.8,2,2.8,0xd8a838,ry=T/8)
    for y in (-9,-2,5): C(0,y,0,2.6,1.2,2.6,0x3e8a30)
    C(2.6,-3,0,3,.7,.7,0x5a3a20,rz=.5); C(4.4,-1.8,0,2.6,.5,2,0x6cc040,rz=.4)
    ring(0,13.5,0,5,2,0x3c7a34,14); ring(0,13.5,0,6.2,.9,0x5a3a20,14)
    crystal(0,13.5,0,2.2,6,0x70ffa0,0xd8ffc8)
    for a in (.6,2.2,3.9,5.3): C(math.cos(a)*7,13.5+math.sin(a)*7,0,2.6,1.6,1,0x70c848,rz=a)
def quantum_pickaxe():
    C(0,-4,0,2,26,2,0x6b3a14)
    for y in (-14,-11,-8): C(0,y,0,2.7,1.4,2.7,0xffc830)
    C(0,-18,0,2.8,2.6,2.8,0x103a80,rz=T/8); C(0,10,0,4.4,4.4,3.4,0x1450a0); G(0,10,2,2,2,.6,0xff70e0,rz=T/8); G(0,10,-2,2,2,.6,0xff70e0,rz=T/8)
    for s in (-1,1):
        for x,y,a,w,h in ((4,11,-.15,4.6,3.4),(8,9.8,-.42,4.6,2.8),(11.6,7.6,-.72,4,2.1),(14,5,-1,3,1.2)):
            C(s*x,y,0,w,h,1.9,0x28c8e8,rz=s*a); G(s*x,y+h*.45,0,w,.8,2.1,0xc8ffff,rz=s*a)
    crystal(0,15,0,1.4,4,0x80f8ff)
def quantum_shield():
    for y,w in ((11,20),(7,20),(3,20),(-1,18),(-5,15),(-8.5,11),(-11.5,7),(-14,3)):
        h=4 if y>-7 else 3.2; C(0,y,0,w,h,2,0x5a22c0)
        for s in (-1,1): C(s*(w/2),y,.2,2,h,3,0xf0b020)
    C(0,13.8,.2,22,2,3,0xffe070); C(0,-15.8,.2,3,1.6,3,0xf0b020)
    crystal(0,1,1.8,3.4,12,0x50e8ff,0xe0ffff)
    for s in (-1,1):
        for t in (-1,1): C(s*6.5,1+t*7.5,1.4,2,2,1.4,0xffe070,rz=T/8)
    for y in (-6,6): C(0,y,-2.6,9,1.6,1,0x4a2a12); C(-4,y,-1.6,1,1.6,2,0x4a2a12); C(4,y,-1.6,1,1.6,2,0x4a2a12)
def grapple_rod():
    for k in range(6):
        t=k/5; C(-7+10*t,-13+22*t+3*math.sin(t*3),0,2.4-t*1.2,6,2.4-t*1.2,0x6e4a1c if k%2 else 0x8a6024,rz=-.42-.3*t)
    C(-6,-10,1.8,4,4,2,0x50555f); disc(-6,-10,3,1.4,1,0xd8a828); C(-7.6,-10,3.8,3,.8,.8,0xd8a828)
    G(3.6,10,0,1.8,1.8,1.8,0xffd050,rz=T/8)
    for k in range(7): C(5+k*.2,8-k*2.4,0,.35,2.45,.35,0xc8ccd8)
    hook(6.4,-9.6,0)
def hook(x,y,z):
    ring(x,y+1.6,z,1.1,.6,0xd8dce8,10)
    C(x,y-.8,z,1.3,3.4,1.3,0x9aa2b4); C(x,y-.2,z,2.1,.7,2.1,0xffd050); G(x,y-2.8,z,1.6,1.6,1.6,0x60e8ff,rz=T/8)
    for a in (0,T/3,2*T/3):
        dx,dz=math.cos(a),math.sin(a)
        for r,h,l,w,tilt,c in ((1.4,-3.4,2,1,.95,0x9aa2b4),(2.9,-3.5,1.9,.95,1.75,0xb8c0d0),(4,-2.4,2,.85,2.5,0xd8e0f0),(4.3,-.9,1.4,.55,3.14,0xffffff)):
            e=empty('h',P,(x+dx*r,y+h,z+dz*r),(0,-a,0)); j=empty('k',e,rot=(0,0,tilt)); box(j,-w/2,-l/2,-w/2,w,l,w,M(c))
        e=empty('h',P,(x+dx*3.6,y-1.1,z+dz*3.6),(0,-a,0)); j=empty('k',e,rot=(0,0,-.7)); box(j,-.3,-.8,-.3,.6,1.6,.6,M(0xffffff,True))
def grapple_anchor():
    ring(0,11,0,3.6,1.8,0x9aa2b4,12); C(0,-2,0,2.6,19,2.6,0x8890a4); C(0,5,0,14,2.2,2.2,0x9aa2b4)
    for s in (-1,1):
        C(s*7.6,5,0,2.2,3.2,3.2,0x586074)
        for x,y,a in ((2.6,-12,.2),(6.2,-10.6,.6),(8.8,-7.8,1.05)): C(s*x,y,0,4.6,2.6,2.4,0x9aa2b4,rz=s*a)
        C(s*10.2,-4.6,0,2,4.4,1.8,0xd8e0f0,rz=s*.2); C(s*10.6,-2,0,3,1.6,1.4,0xd8e0f0,rz=T/8)
    G(0,5,1.6,2,2,.8,0x70e8ff,rz=T/8)
    for k in range(3): ring(1+k*1.6,15+k*1.8,0,1.3,.6,0x70788a,8)
def obsidian_stick():
    for i,(x,y,w) in enumerate(((-6,-11,3),(-3.4,-6.4,3.4),(-.9,-1.8,2.8),(1.8,3,3.3),(4.4,7.6,2.9),(6.6,11.6,2.2))):
        C(x,y,0,w,6,w,0x24163c if i%2 else 0x38245c,rz=-.5,ry=i*.5)
    for x,y in ((-4.6,-7.6),(.4,1.6),(3.4,4.4)): G(x,y,1.8,1,2.2,.6,0xa060f0,rz=-.5)
    crystal(8,14,0,1.3,4,0xb070ff,0xe0c0ff,-.5); crystal(-7.6,-14,0,1,3,0x8040d0,None,-.5)
def summon_whistle():
    C(0,0,0,18,5,5,0xdce4f4); C(9.6,0,0,2.6,6,6,0xaab4c8); C(-9.6,.6,0,3,3.4,4.4,0x8a94aa); C(-2,3,0,5,1.6,3,0x2c3040); C(3,-3.4,0,7,2,3,0xaab4c8)
    for x in (-6,5): C(x,0,0,1.4,5.6,5.6,0xe0a828)
    for x in (1,4,7): G(x,0,2.6,1.2,1.2,.4,0x60e8ff,rz=T/8)
    ring(-9,6.5,0,3.4,1.2,0xf0b838,12); ring(-9,11.5,0,2,.8,0xd89820,10)
def ingot(c,dk,lt,gl):
    global P
    old=P; P=empty('tilt',old,(0,0,0),(0.55,0.45,0.2))
    for y,w,d in ((-3,20,11),(-.6,18.4,9.6),(1.8,16.6,8.2)): C(0,y,0,w,2.5,d,c)
    C(0,-4.6,0,20.6,.9,11.6,dk); C(0,3.3,0,14,.7,6,lt)
    G(0,3.9,0,4,.6,4,gl,ry=T/8); 
    for x,z in ((-5,1.5),(5.5,-1),(3,2)): G(x,3.8,z,1,.5,1,0xffffff,ry=T/8)
    P=old
def teleport_ingot(): ingot(0x2cc8a8,0x0e5a50,0x90ffe0,0xd0fff0)
def quantum_ingot(): ingot(0x40c0f0,0x1440a0,0xa0f8ff,0xe0ffff)
def infinite_ingot():
    ingot(0xf050b8,0x801060,0xffa8e0,0xffd8f4); ring(0,9,0,3,1,0xff80d8,10,True); ring(5,9,0,2,.8,0xffb0e8,8,True); ring(-5,9,0,2,.8,0xffb0e8,8,True)
def shadow_ingot():
    ingot(0x6830b8,0x241048,0xa878f0,0xc890ff)
    for x,z in ((-9,5),(8,-5),(9,4)): crystal(x,4,z,1.2,5,0x9050e0,None,x*.03)
def void_dust():
    disc(0,-9,0,10,2,0x1c1030); disc(0,-7,0,8,2,0x2c1848); disc(0,-5,0,5.6,2,0x3a2060); disc(0,-3,0,3,2,0x4a2878)
    r=random.Random(5)
    for i in range(34):
        a=r.random()*T; q=r.random()*11; y=-5+r.random()*16*(1-q/13); s=.6+r.random()*1.3
        C(math.cos(a)*q,y,math.sin(a)*q,s,s,s,r.choice((0x6a30c0,0xb070ff,0x301858)),rz=a,ry=q,g=i%3==0)
def star_shard():
    crystal(0,0,0,4.4,22,0x88d0ff,0xe8ffff); crystal(0,0,0,3,18,0xb8e8ff,None,T/4)
    for a in (T/8,3*T/8,5*T/8,7*T/8): G(math.cos(a)*5,math.sin(a)*5,0,1.4,6,1.4,0xffffff,rz=a-T/4)
def echo_crystal():
    crystal(0,2,0,4.6,22,0x20b8b8,0x80fff0); crystal(-6,-4,1,2.4,12,0x108890,0x40e0d8,.4); crystal(6,-5,-1,2.6,11,0x189098,0x60f0e0,-.45); disc(0,-11,0,8,2.4,0x0c3038)
def heart(c,dk,lt,gl):
    rows=((8,[(-8.4,-1.6),(1.6,8.4)]),(5.6,[(-10.4,-.2),(.2,10.4)]),(3.2,[(-10.8,10.8)]),(.8,[(-10,10)]),(-1.6,[(-8.4,8.4)]),(-4,[(-6.4,6.4)]),(-6.4,[(-4.4,4.4)]),(-8.8,[(-2.2,2.2)]))
    for y,segs in rows:
        for a,b in segs:
            C((a+b)/2,y,0,b-a,2.4,5,c); 
            if b-a>5: C((a+b)/2,y,0,(b-a)*.68,2.4,7.4,c)
    C(-6,6.4,3.8,3,2.4,.8,lt); G(0,1.6,4,3.4,3.4,.8,gl,rz=T/8); G(0,1.6,-4,3.4,3.4,.8,gl,rz=T/8)
def stone_heart():
    heart(0xe02848,0x600818,0xffc0d0,0xffd860)
    for x,y in ((-10,-3),(10,-2),(8,-8),(-7,-9)): C(x,y,0,3,3,3,0x80848c,rz=x,ry=y)
def blizzard_heart():
    heart(0x70c8f8,0x103870,0xe8ffff,0xffffff)
    for i in range(6):
        a=i*T/6; G(math.cos(a)*14,math.sin(a)*14,0,.8,3.6,.8,0xe8ffff,rz=a); G(math.cos(a)*14,math.sin(a)*14,0,.8,3.6,.8,0xe8ffff,rz=a+1.57)
def ice_heart():
    crystal(0,0,0,6.4,20,0x2c78d8,0xa8e0ff); crystal(0,0,4.6,2.6,10,0xffffff,0xc0f0ff)
    for s in (-1,1): crystal(s*8,-2,0,2,10,0x70b8ff,0xe0ffff,-s*.35)
def frost_charm():
    lathe([(4,1.4),(7,2),(8.4,4),(7.6,3),(5.6,2.4),(3,2)],-10,0xa8d8ff,g=True); lathe([(2.4,3)],4.8,0xd8f0ff); lathe([(3.4,1.4),(2.6,2.4)],7.8,0x2c5c9c)
    ring(0,13,0,2,.8,0xbcd0e8,10)
    for a in (0,1.05,-1.05): G(0,-2,8.6,1,9,.6,0xffffff,rz=a)
def ember_drop():
    lathe([(3.6,1.6),(6.6,2),(8,3.6),(7,3),(5,2.6),(3.4,2.4),(2,2.4),(1,2)],-11,0xf05818,g=True)
    G(0,-4,7.6,5,5,1.4,0xffd040,rz=T/8)
    for x,y,s in ((-7,6,1.8),(6,9,1.4),(3,12,1),(-4,12,1.2),(8,1,1)): G(x,y,0,s,s*1.8,s,0xffa020,rz=x*.08)
def ringitem(band,dk,gem,gem2):
    ring(0,-4,0,7.6,3,band,20); ring(0,-4,0,7.6,1,dk,20)
    for x in (-3,3): C(x,5,0,1.6,4,3.4,dk,rz=-x*.08)
    C(0,4,0,7,2,4,band); crystal(0,9.4,0,3.2,10,gem,gem2)
def void_ring():
    ringitem(0x7020d0,0x300868,0xc060ff,0xf0c8ff)
    for x,y in ((-10,7),(10,4),(8,13),(-8,-12)): G(x,y,0,1.2,1.2,1.2,0xa050f0,rz=T/8)
def dimension_ring():
    ringitem(0xf0c028,0x6a4008,0x30e8d8,0xd8fff8); ring(0,9.4,0,7,.7,0x80fff0,18,True,True)
def stone_amulet():
    ring(0,-3,0,7,2.6,0xe8a818,18); disc(0,-3,0,.1,.1,0); 
    for y,w in ((1.4,5),(-.8,9),(-3,11),(-5.2,9),(-7.4,5)): G(0,y,0,w,2.2,2.6,0x28a0f8)
    G(-1.6,-1,1.6,3,3,.6,0xd8ffff,rz=T/8)
    for s in (-1,1):
        for k in range(5): C(s*(2+k*1.9),6+k*2.1,0,2.8,1.1,1.1,0xffe070 if k%2 else 0xc88810,rz=s*.82)
    for a in (0,T/4,T/2,3*T/4): C(math.cos(a)*7.4,-3+math.sin(a)*7.4,0,2.6,2.6,3.6,0x8a8e98,rz=T/8)
def end_pearl():
    lathe([(3.4,1.6),(6,2),(7.4,2.6),(7.8,3),(7.4,2.6),(6,2),(3.4,1.6)],-7.7,0xc038e0,g=True)
    G(-2.6,2.6,7,3,3,1.2,0xffe0ff,rz=T/8); ring(0,0,0,10.6,1.2,0xf0b030,22,False,True)
    for a in (.5,2.6,4.7): crystal(math.cos(a)*11,math.sin(a*2)*3,math.sin(a)*11,1,3.6,0xff90ff)
def forest_seed():
    lathe([(2,1.6),(5,2.4),(7,4),(6.6,3)],-12,0x2e9a40,g=False); lathe([(7.6,2),(6.4,2),(4,1.6),(1.6,1.2)],-1,0x8a5c20)
    G(0,-6,6.8,3,5,.8,0xc8ffb0,rz=0)
    C(0,8,0,1,6,1,0x5a3a20); C(3,10,0,5,.9,3,0x60d050,rz=.5); C(-3,12,0,5,.9,3,0x90f070,rz=-.55); G(.3,13,0,1.4,1.4,1.4,0xd8ff90,rz=T/8)
def pharaoh_scarab():
    for z,w,h,y in ((-5,8,3,0),(-2,12,4.4,0),(1,13,5,0),(4,11,4.4,0),(6.6,7,3,0)):
        C(0,z*1.4,0,w,3.4,h,0x1c4cb0)
    C(0,-1,2.8,1,17,1,0xffd040); C(0,11.4,0,7,4,3.6,0xe0a828); C(0,14,0,4,2,2.6,0xc88818)
    for s in (-1,1):
        G(s*1.8,12,2,1.4,1.4,.8,0x40fff0)
        for y,a in ((6,.45),(-1,0),(-7,-.45)): C(s*8.4,y,-1,5,1.3,1.3,0xe0a828,rz=s*a); C(s*11,y+s*0+a*4,-1,1.3,3.4,1.3,0xc88818,rz=-s*a)
        for k in range(3): C(s*(8+k*.8),2+k*3.4,-2.6,9-k*1.6,2.4,.8,0x30c8c0 if k==1 else 0xffd040,rz=s*(.3+k*.3))
    G(0,2,3.4,3.6,3.6,.8,0xffe878,rz=T/8)
def lich_phylactery():
    crystal(0,0,0,3.6,11,0x50ff98,0xd8ffe8)
    for y in (-9,8): disc(0,y,0,7.4,2,0x404048); disc(0,y+(2 if y>0 else -2),0,5,2,0x585860)
    for a in (T/8,3*T/8,5*T/8,7*T/8):
        C(math.cos(a)*6.6,-.5,math.sin(a)*6.6,1.4,16,1.4,0x70707a); C(math.cos(a)*7,7.6,math.sin(a)*7,2,2,2,0xced0c2,ry=-a)
    C(0,13,0,5,4.4,4.6,0xced0c2)
    for s in (-1,1): G(s*1.2,13,2.4,1.4,1.4,.4,0x50ffa0)
    ring(0,-.5,0,9.6,.6,0x50ff98,20,True,True)
def shadow_shard():
    crystal(0,1,0,4.4,24,0x2c2050,0x9070e0,-.18,False); crystal(-5,-4,2,2.2,13,0x1c1434,0x6048a8,.5,False); crystal(5.6,-3,-1,2,11,0x241a44,0xb090ff,-.7,False)
    for x,y in ((0,3),(.8,-3),(-.6,8)): G(x,y,4.4,1.2,3,.6,0xc8a8ff,rz=-.18)
    for x,y,s in ((-9,6,1.6),(9,8,1.2),(8,-10,1.8),(-8,-11,1)): G(x,y,0,s,s,s,0x8050d0,rz=x,ry=y)
def book(cover,dk,trim,gl,star):
    for s in (-1,1): C(0,0,s*3,16,21,1.6,cover)
    C(.6,0,0,14.4,19.4,4.6,0xf4ecd8); C(-7.8,0,0,2.4,21,7.6,dk)
    for y in (-7,0,7): C(-8.4,y,0,1.8,1.4,8,trim)
    for y in (-9,9): C(.4,y,4,11,1.6,.6,trim)
    for s in (-1,1):
        for t in (-1,1): C(s*6.6,t*9.2,3.2,3,3,1.6,trim)
    C(8.4,0,0,1.8,3,8.2,trim)
    if star:
        for a in (0,1.05,-1.05): G(.5,0,4.2,1.6,11,.6,gl,rz=a)
    else: crystal(.5,0,4.6,3,11,gl,0xd8fff8)
    C(3,-11.6,0,1.6,4,.5,0xd03848)
def quantum_atlas(): book(0x5828b0,0x281060,0xffd050,0x30e8d8,False)
def traveler_journal(): book(0x4090e0,0x1c4c88,0xc89838,0xffffff,True)
def teleport_scroll():
    C(0,0,0,15,18,.8,0xfff0c0)
    for y,c in ((10,0xf0b030),(-10,0xc88010)):
        C(0,y,.6,17,3.6,3.6,c); C(0,y,.6,17.2,2.6,2.6,c,rx=T/8)
        for s in (-1,1): C(s*9.4,y,.6,2,4.6,4.6,0x6a3808); C(s*11,y,.6,1.4,2,2,0xffd860)
    ring(0,0,.8,4.4,.9,0x7828d8,14,True)
    for a in range(5): G(math.cos(a*T/5+T/4)*2.4,math.sin(a*T/5+T/4)*2.4,.8,1.4,1.4,.6,0xa850ff,rz=T/8)
    G(0,0,.8,1.6,1.6,.8,0x40f0e0,rz=T/8)
def teleport_stone():
    st,dk,lt,ice=0x56646e,0x2a333c,0x8494a0,0x9cd8ec
    # ступенчатое основание с угловыми камнями
    C(0,-16,0,17,2,17,dk); C(0,-14.2,0,14,1.8,14,st); C(0,-12.7,0,11.4,1.4,11.4,lt)
    for x in (-1,1):
        for z in (-1,1):
            C(x*7,-13.8,z*7,3,3,3,st); C(x*7,-11.6,z*7,1.8,1.6,1.8,lt); G(x*7,-10.2,z*7,1,1.4,1,0x58d8ff,ry=T/8)
    # столб с рёбрами и тремя поясами
    C(0,-4,0,8,16,8,st)
    for x in (-1,1):
        for z in (-1,1): C(x*4,-4,z*4,1.8,16,1.8,dk)
    for y,w in ((-11,10.6),(2.6,10.6),(4.4,12)): C(0,y,0,w,1.3,w,lt)
    for y in (-9.6,1.2): C(0,y,0,9.4,.6,9.4,ice)
    # на каждой грани ниша со светящейся руной
    for a in range(4):
        q=a*T/4; sx,sz=math.sin(q),math.cos(q); tx,tz=math.cos(q),-math.sin(q)
        def face(u,y,w,h,c,rz=0,out=4.15,g=False):
            if rz and a%2:   # на боковых гранях поворот идёт вокруг другой оси
                C(sx*out+tx*u,y,sz*out+tz*u,.5,h,w,c,rx=rz,g=g); return
            C(sx*out+tx*u,y,sz*out+tz*u,w,h,.5,c,ry=q,rz=rz,g=g)
        face(0,-4.2,4.6,9.4,dk)
        face(0,-4.2,.8,7,0x58d8ff,out=4.5,g=True); face(0,-1.6,2.8,.8,0x58d8ff,out=4.5,g=True)
        face(0,-4.4,2,2,0xc8f4ff,T/8,4.7,True); face(0,-7,2.4,.7,0x58d8ff,out=4.5,g=True)
        for u in (-1.3,1.3): face(u,-6.2,.7,1.6,0x58d8ff,out=4.5,g=True)
    # чаша и парящий кристалл
    C(0,6,0,9,2,9,dk)
    for x in (-1,1):
        for z in (-1,1):
            C(x*5,7,z*5,2,3.4,2,st); C(x*4.4,9.4,z*4.4,1.5,2.6,1.5,lt,rz=x*.35,rx=-z*.35)
    G(0,7.4,0,4,1,4,0x58d8ff,ry=T/8)
    crystal(0,14.4,0,3,11,0x60e0ff,0xe8ffff)
    ring(0,14.4,0,6.4,.7,0x90f0ff,24,True,True); ring(0,11,0,4.4,.5,0x58d8ff,18,True,True)
    for a in range(4):
        q=a*T/4+T/8
        crystal(math.cos(q)*9,9+2*(a%2),math.sin(q)*9,1,4,0x90f0ff,0xe0ffff)
def arena_stone():
    k,d,st,lt,red,hot,w,gold=0x1c1824,0x322c40,0x605a68,0x8a8494,0xb01828,0xf03840,0xffd0c8,0xd8a030
    C(0,-16,0,17,2,17,k); C(0,-14.2,0,14,1.8,14,d); C(0,-12.7,0,11,1.4,11,st)
    for x in (-1,1):
        for z in (-1,1):
            # четыре изогнутых шипа по углам
            C(x*7,-12,z*7,3,6,3,d); C(x*6.6,-6.6,z*6.6,2.2,5,2.2,k,rz=x*T/16); C(x*5.8,-2.4,z*5.8,1.4,4,1.4,st,rz=x*T/16)
            G(x*5.2,.4,z*5.2,1,1.6,1,hot,ry=T/8)
    C(0,-4,0,8,16,8,d)
    for x in (-1,1):
        for z in (-1,1): C(x*4,-4,z*4,1.8,16,1.8,k)
    for y in (-11,3.4): C(0,y,0,11,1.4,11,st); C(0,y+1,0,9,.6,9,gold)
    for s in (-1,1):
        # на гранях скрещённые клинки со светящимся камнем
        for r in (T/8,-T/8):
            C(0,-4,s*4.4,1,10,.5,lt,rz=r)
        G(0,-4,s*4.8,2.2,2.2,.5,hot,rz=T/8)
        for r in (T/8,-T/8):
            C(s*4.4,-4,0,.5,10,1,lt,rx=r)
        G(s*4.8,-4,0,.5,2.2,2.2,hot,rx=T/8)
    C(0,6,0,10,2,10,k); G(0,7.3,0,5,.8,5,red,ry=T/8)
    # парящее сердце голема
    for y,wid in ((10,3),(11.8,6),(13.6,8.4),(15.4,10)): G(0,y,0,wid,1.8,4,red)
    for s in (-1,1): G(s*2.8,17.2,0,4.4,1.8,4,red); G(s*2.8,18.7,0,2.6,1.2,3,hot)
    G(0,14,2.2,3,3,.6,hot,rz=T/8); G(0,14,-2.2,3,3,.6,hot,rz=T/8); G(-2.6,16.6,2.2,1.4,1.4,.5,w)
    ring(0,13.5,0,7.4,.8,hot,16,True,True)
    for x,y,z,s in ((-8,11,3,2),(8,15,-2,1.8),(6,9,7,1.4),(-6,17,-6,1.6)): C(x,y,z,s,s,s,lt,rz=.5,ry=.5)
def quantum_wings():
    C(0,-1,0,4,9,3,0x141030); G(0,0,1.8,2,2,.8,0x70e8ff,rz=T/8); G(0,-7,0,1.6,3,1.6,0xffd860)
    for s in (-1,1):
        C(s*5,5,0,9,2.2,2,0x161030,rz=s*.7); C(s*11,8.4,0,8,1.8,1.6,0x161030,rz=s*.15)
        for k,(x,y,l,a) in enumerate(((14.6,2,13,.1),(11.4,.6,14,.28),(8.2,-.4,13,.48),(5.4,-1.4,11,.7))):
            C(s*x,y,-k*.3,2.8,l,.9,0x42289c if k%2 else 0x6c40c8,rz=s*a); G(s*x-math.sin(-s*a)*l*.5,y-math.cos(a)*l*.5,-k*.3,2,2,1,0xb890ff,rz=T/8)
        C(s*14.6,10.6,0,1,4,1,0xe8e0ff,rz=-s*.4)
def egg(base,spot,eye,kind):
    prof=[(4,1.6),(6.6,2),(8,3),(8.4,3.4),(7.8,3),(6.6,2.6),(5,2.2),(3,1.8),(1.4,1)]
    lathe(prof,-10.3,base)
    r=random.Random(kind)
    for i in range(16):
        y=r.uniform(-8,6); a=r.uniform(0,T); rad=8.2 if y<0 else 8.2-y*.55
        if abs(math.atan2(math.sin(a-T/4),math.cos(a-T/4)))<.7 and -4<y<4: continue
        C(math.cos(a)*rad,y,math.sin(a)*rad,2.2,2.2,2.2,spot,ry=-a)
    for s in (-1,1): G(s*2.6,0,8,2.2,1.8,1.2,eye)
    if kind==1:
        for k in (-1,0,1): C(k*2,-3,8,1.4,1,1,0x1c3020)
    if kind==2:
        C(0,-3,8,6,1.4,1,0x303438); ring(0,13,0,2.4,.7,0xd8dcd0,8)
    if kind==3:
        C(0,-3.4,8,2.4,3,1,0x081810); 
        for s in (-1,1): C(s*2,-4.4,7.8,1.6,2.4,1,0x081810)
    if kind==4:
        for s in (-1,1): C(s*5,9,2,1,7,1,spot,rz=-s*.6); G(s*7,12,2,1.4,1.4,1.4,eye)
def quantum_zombie_spawn_egg(): egg(0x2a8a80,0x6830b0,0xe070ff,1)
def quantum_skeleton_spawn_egg(): egg(0xc8d0d8,0x40c8e8,0x40f0ff,2)
def quantum_creeper_spawn_egg(): egg(0x30b868,0x281848,0xd0ff90,3)
def quantum_silverfish_spawn_egg(): egg(0x788098,0xa050e8,0xff70e0,4)

# ---------- инструменты из руд бездны и рог ----------
ABY=dict(dk=0x0b5c66,mid=0x17b8b0,lt=0x7ff5dd,hi=0xd8fff6,grip=0x3a2a1c,wrap=0x2a7c78)
STA=dict(dk=0x6b3c10,mid=0xd8952a,lt=0xffd76a,hi=0xfff6d0,grip=0x2a1c30,wrap=0x8a58c8)
def _stick(c,star,y0=-18,y1=10):
    C(0,(y0+y1)/2,0,1.8,y1-y0,1.8,c['grip'])
    for y in (y0+3,y0+5,y0+7): C(0,y,0,2.3,.8,2.3,c['wrap'],rz=.16)
    C(0,y0,0,3,2,3,c['dk'],ry=T/8); G(0,y0-1.8,0,1.6,1.6,1.6,c['lt'],rz=T/8)
    C(0,y1-2,0,2.8,1.4,2.8,c['mid'])
    if star:
        for k,y in enumerate((-6,-1,4)): G((-1)**k*1.1,y,.8,.6,.6,.6,c['hi'],rz=T/8)
def _gem(c,y,star):
    crystal(0,y,1.9,1.2,3.6,c['lt'],c['hi']); crystal(0,y,-1.9,1.2,3.6,c['lt'],c['hi'])
    if star:
        for a in (0,T/4,T/2,T*3/4): G(math.cos(a)*3.2,y+math.sin(a)*3.2,0,1,1,1,c['hi'],rz=T/8)
def _sword(c,star):
    hilt(c['grip'],c['wrap'],c['dk'],c['lt'],gw=11 if star else 9,y=-14)
    for y,w in ((-3,4.4),(2,4.2),(7,4),(12,3.6),(16,2.8)):
        C(0,y,0,w,5.2,1.2,c['mid']); G(-w/2,y,0,.7,5.2,.7,c['hi']); G(w/2,y,0,.7,5.2,.7,c['hi']); C(0,y,0,1,5.2,1.7,c['dk'])
    C(0,19.4,0,2,2,1,c['lt']); G(0,21,0,1.3,1.3,.8,c['hi'],rz=T/8)
    if star:
        for s in (-1,1): C(s*3.4,-3,0,1.4,6,1,c['lt'],rz=-s*.45); G(s*5,0,0,1.2,1.2,1.2,c['hi'],rz=T/8)
        for y in (1,7,13): G(0,y,1,1.2,1.2,.5,c['hi'],rz=T/8); G(0,y,-1,1.2,1.2,.5,c['hi'],rz=T/8)
def _pickaxe(c,star):
    _stick(c,star); C(0,10,0,4.2,4.4,3,c['dk']); _gem(c,10,star)
    for s in (-1,1):
        for x,y,a,w,h in ((4,11,-.15,4.6,3.2),(8,9.8,-.42,4.6,2.6),(11.4,7.6,-.74,4,2),(13.6,5,-1.05,3,1.2)):
            C(s*x,y,0,w,h,1.8,c['mid'],rz=s*a); G(s*x,y+h*.45,0,w,.7,2,c['hi'],rz=s*a)
    if star: crystal(0,15,0,1.4,4.4,c['lt'],c['hi'])
def _axe(c,star):
    _stick(c,star); C(0,9,0,3.6,6,2.8,c['dk']); _gem(c,9,star)
    for x,h,col in ((3,6,c['mid']),(5.4,9,c['mid']),(7.8,12,c['mid'])): C(x,9,0,2.6,h,1.6,col)
    G(9.6,9,0,1,13,1.2,c['hi']); G(8.4,15.6,0,2.4,1,1,c['hi'],rz=-.5); G(8.4,2.4,0,2.4,1,1,c['hi'],rz=.5)
    C(-3.4,9,0,3,3,2.2,c['mid']); C(-5.6,9,0,1.8,1.8,1.4,c['lt'],rz=T/8)
    if star:
        for x,y in ((5,14.6),(5,3.4),(-7.6,9)): G(x,y,0,1.2,1.2,1.2,c['hi'],rz=T/8)
def _shovel(c,star):
    _stick(c,star,y1=8); C(0,8.4,0,4,2.4,2.6,c['dk']); _gem(c,8.4,False)
    for y,w in ((11,7),(14,7.4),(16.8,6),(18.8,3.6)): C(0,y,0,w,3,1.4,c['mid'])
    for s in (-1,1): G(s*3.8,12.6,0,.8,6.4,1,c['hi']); G(s*2.6,18,0,.8,3.4,1,c['hi'],rz=s*.75)
    C(0,13.6,0,1.2,8,1.9,c['lt'])
    if star: G(0,21.2,0,1.6,1.6,1.2,c['hi'],rz=T/8); G(0,14,1.2,1.8,1.8,.5,c['hi'],rz=T/8)
def _hoe(c,star):
    _stick(c,star); C(0,10,0,3.6,3.8,2.8,c['dk']); _gem(c,10,star)
    C(5,11,0,7,3,1.8,c['mid']); C(10,10.4,0,4,3.4,1.8,c['mid'],rz=-.25); C(11.6,7.4,0,2.4,4,1.4,c['lt'],rz=-.2)
    G(5,12.6,0,7,.7,2,c['hi']); G(12.4,7.2,0,.8,4.4,1.6,c['hi'],rz=-.2); C(-3,10,0,2.6,2.2,2.2,c['lt'])
def abyssite_sword(): _sword(ABY,False)
def abyssite_pickaxe(): _pickaxe(ABY,False)
def abyssite_axe(): _axe(ABY,False)
def abyssite_shovel(): _shovel(ABY,False)
def abyssite_hoe(): _hoe(ABY,False)
def starsteel_sword(): _sword(STA,True)
def starsteel_pickaxe(): _pickaxe(STA,True)
def starsteel_axe(): _axe(STA,True)
def starsteel_shovel(): _shovel(STA,True)
def starsteel_hoe(): _hoe(STA,True)
def dragon_horn():
    pts=((-8,-8,2.4),(-6,-9.4,2.8),(-3.4,-9.8,3.2),(-.6,-9.2,3.8),(2,-7.8,4.4),(4.4,-5.6,5),(6.2,-2.8,5.6),(7.4,.4,6.2),(8,3.8,6.8))
    for i,(x,y,r) in enumerate(pts):
        C(x,y,0,r,r,r,0xe8e0c8 if i%3 else 0x58c8c0,rz=-.5+i*.24)
    C(-9.8,-6.6,0,2,2,2,0x8a58c8,rz=-.8); C(-10.8,-5.4,0,2.8,.9,2.8,0xffd76a,rz=-.8)
    C(8.4,7.4,0,8,1.6,8,0xffd76a,rz=-.12); G(8.5,8.4,0,5.2,.6,5.2,0x2a1c30,rz=-.12)
    for i in (2,5,7): x,y,r=pts[i]; G(x,y,r/2+.2,1.2,1.2,.5,0x70ffe8,rz=T/8)

LIST=[('Оружие и инструменты',[('teleport_scythe','Коса телепорта'),('flight_sword','Меч полёта'),('storm_blade','Грозовой клинок'),('frost_blade','Ледяной клинок'),('shadow_dagger','Кинжал тени'),('forest_staff','Посох леса'),('quantum_pickaxe','Квантовая кирка'),('quantum_shield','Квантовый щит'),('grapple_rod','Удочка захвата'),('grapple_anchor','Гарпун-якорь'),('obsidian_stick','Обсидиановая палка'),('summon_whistle','Призывной свисток')]),
 ('Материалы и сердца',[('void_dust','Пустотная пыль'),('star_shard','Звёздный осколок'),('echo_crystal','Кристалл эха'),('stone_heart','Сердце камня'),('blizzard_heart','Сердце вьюги'),('ice_heart','Ледяное сердце'),('frost_charm','Ледяной оберег'),('ember_drop','Пламенная капля')]),
 ('Талисманы и кольца',[('void_ring','Кольцо пустоты'),('dimension_ring','Кольцо измерения'),('stone_amulet','Амулет камня'),('end_pearl','Жемчужина Края'),('forest_seed','Семя леса'),('pharaoh_scarab','Скарабей фараона'),('lich_phylactery','Филактерия лича'),('shadow_shard','Осколок тени'),('quantum_wings','Крылья ада')]),
 ('Руды бездны',[('abyssite_sword','Абисситовый меч'),('abyssite_pickaxe','Абисситовая кирка'),('abyssite_axe','Абисситовый топор'),('abyssite_shovel','Абисситовая лопата'),('abyssite_hoe','Абисситовая мотыга'),('starsteel_sword','Звёздный меч'),('starsteel_pickaxe','Звёздная кирка'),('starsteel_axe','Звёздный топор'),('starsteel_shovel','Звёздная лопата'),('starsteel_hoe','Звёздная мотыга'),('dragon_horn','Рог дракона')]),
 ('Книги и камень',[('quantum_atlas','Квантовый атлас'),('traveler_journal','Дневник путешественника'),('teleport_scroll','Свиток телепорта'),('teleport_stone','Телепорт-камень')])]
N=24
if __name__=='__main__':
    OUT=sys.argv[1]; n=sys.argv[2]
    reset(); r=root(); r.scale=(1/16,)*3; r.rotation_euler=(math.pi/2,0,0)
    spin=empty('spin',r); P=spin
    globals()[n]()
    camera((0,0,0),10,2.7,0,12,(320,320))
    for f in range(N):
        spin.rotation_euler=(0,T*f/N,0); render('%s/%s_%02d.png'%(OUT,n,f))
