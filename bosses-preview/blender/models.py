import sys, math, os, random
sys.path.insert(0,os.path.dirname(__file__)); from lib import *
def M(n):
    T={'wood':((104,70,42),16),'bark':((70,46,28),12),'leaf':((66,140,56),26),'leaf2':((110,182,70),22),'obs':((34,26,52),10),
       'ice':((130,190,235),16),'snow':((220,240,252),10),'stone':((112,116,126),18),'dark':((74,78,90),12),'moss':((72,122,62),24),'gold':((224,180,60),18)}
    G={'glowg':(120,255,150),'glowc':(110,235,255),'whitec':(225,255,255),'glowg2':(215,255,205)}
    return noise_mat(n,G[n],14,True) if n in G else noise_mat(n,*T[n])
def B(p,x,y,z,w,h,d,m,rot=(0,0,0),at=None,name=None):
    if at is None: at=(x+w/2,y+h/2,z+d/2)
    e=empty(name or 'p',p,at,rot); box(e,x-at[0],y-at[1],z-at[2],w,h,d,M(m)); return e
def staff(r):
    g=empty('staff',r); a={}
    B(g,-1.5,20,-1.5,3,3,3,'gold'); B(g,-1,10,-1,2,10,2,'bark')
    B(g,-1.3,6,-1.3,2.6,5,2.6,'leaf'); B(g,-1,-4,-1,2,10,2,'wood'); B(g,-.6,-9,-.8,2,6,2,'wood')
    for y,s in ((14,1),(2,-1),(-5,1)):
        B(g,1 if s>0 else -4,y,-.5,3,1,1,'bark',(0,0,-s*.5)); B(g,3 if s>0 else -6,y-2,-1.5,3,1,3,'leaf2',(0,0,-s*.6))
    for s in (-1,1):
        B(g,s*3-1,-12,-1,2,4,2,'bark',(0,0,s*.55)); B(g,s*4.5-.8,-16,-.8,1.6,5,1.6,'bark'); B(g,s*3.6-.6,-20,-.6,1.2,4.5,1.2,'bark',(0,0,-s*.6))
    B(g,-2.5,-10,-1,5,1.5,2,'bark')
    gem=B(g,-2.2,-17.5,-2.2,4.4,4.4,4.4,'glowg',(.62,.78,0),name='gem')
    bits=[B(g,0,0,0,1.3,1.3,1.3,'glowg2',name='bit') for i in range(5)]
    def anim(t):
        w=math.tau*t
        gem.location.y=-15.3+math.sin(w)*.6; gem.rotation_euler=(.62,.78+w,0)
        for i,o in enumerate(bits):
            q=w+i*math.tau/5; o.location=(math.cos(q)*6.5,-15+math.sin(w*2+i)*2.5,math.sin(q)*6.5); o.rotation_euler=(w,q,0)
    return anim
def altar(r):
    g=empty('altar',r)
    B(g,-12,20,-12,24,4,24,'obs'); B(g,-10,17,-10,20,3,20,'dark')
    B(g,-6,8,-6,12,9,12,'ice')
    for sx in (-1,1):
        for sz in (-1,1):
            B(g,sx*8-2,9,sz*8-2,4,8,4,'obs'); B(g,sx*8-1.5,3,sz*8-1.5,3,7,3,'ice',(sz*-.12,.78,sx*.12)); B(g,sx*8-.8,-1,sz*8-.8,1.6,5,1.6,'snow',(sz*-.14,.78,sx*.14))
    B(g,-9,5,-9,18,3,18,'obs'); B(g,-8,4,-8,16,1,16,'snow')
    for x,z,l in ((-9,-9.4,5),(-4,-9.4,3),(3,-9.4,6),(7,-9.4,2),(8.4,-4,4),(8.4,3,3),(-9.4,1,5)): B(g,x,8,z,1,l,1,'ice')
    B(g,-.6,11,-6.4,1.2,4,.5,'glowc'); B(g,-2,12.4,-6.4,4,1.2,.4,'glowc')
    core=B(g,-2.5,-5,-2.5,5,5,5,'glowc',(.62,.78,0),name='core')
    ring=[B(g,0,0,0,1.6,3,.8,'whitec',name='rune') for i in range(6)]
    def anim(t):
        w=math.tau*t
        core.location.y=-3+math.sin(w)*1.2; core.rotation_euler=(.62,.78+w,0)
        for i,o in enumerate(ring):
            q=w+i*math.tau/6; o.location=(math.cos(q)*7,-2+math.sin(w*2+i*2)*1.2,math.sin(q)*7); o.rotation_euler=(0,-q+math.pi/2,0)
    return anim
def guardian(r):
    g=empty('boss',r); torso=empty('torso',g,(0,8,0))
    B(torso,-8,-13,-5,16,11,10,'stone'); B(torso,-6,-2,-4,12,4,8,'dark')
    B(torso,-9,-15,-3,7,3,8,'stone',(0,0,-.12)); B(torso,2,-15,-3,7,3,8,'stone',(0,0,.12))
    B(torso,-3.5,-11,-5.8,7,7,1,'obs'); core=B(torso,-2,-9.5,-6.6,4,4,1,'glowc',(0,0,.785))
    for x,y,w,h in ((-7,-13.2,5,2),(3,-4,4,2),(-8.2,-6,1,5)): B(torso,x,y,-5.3,w,h,.5,'moss')
    for x,y,h in ((-6,-21,8),(-1,-23,10),(4,-20,7)): B(torso,x,y,3.5,2.5,h,2.5,'glowc',(-.35,.78,x*.03))
    head=empty('head',torso,(0,-13,-4))
    B(head,-4.5,-8,-4.5,9,8,9,'stone'); B(head,-5,-6.6,-5.2,10,2,1.5,'dark')
    B(head,-3.3,-4.6,-5,2,1.4,.8,'whitec'); B(head,1.3,-4.6,-5,2,1.4,.8,'whitec'); B(head,-3,-1.8,-5,6,1.8,1,'dark')
    B(head,-6,-11,-1,2.5,5,2.5,'dark',(0,0,-.45)); B(head,3.5,-11,-1,2.5,5,2.5,'dark',(0,0,.45)); B(head,-3,-9,-2,6,1.2,6,'moss')
    arms=[]
    for s in (-1,1):
        a=empty('arm',torso,(s*11,-10,0)); arms.append(a)
        B(a,-5,-5,-5,10,8,10,'stone'); B(a,-4,-6,-3,8,1.5,6,'moss'); B(a,-2.5,3,-2.5,5,8,5,'dark')
        B(a,-4,10,-4,8,10,8,'stone'); B(a,-4.4,12,-4.4,8.8,1.2,8.8,'glowc')
        for k in (-3,-.8,1.4): B(a,k,20,-4,1.8,3,3,'dark')
    for s in (-1,1):
        B(g,s*4.5-3,11,-3,6,8,6,'dark'); B(g,s*5-4,18,-5,8,6,9,'stone')
    stones=[B(g,0,0,0,3,3,3,'stone',name='orbit') for i in range(4)]
    def sm(a,b,x):
        u=max(0,min(1,(x-a)/(b-a))); return u*u*(3-2*u)
    def anim(t):
        w=math.tau*t; br=math.sin(w*2)
        up=sm(.4,.64,t)*(1-sm(.66,.74,t)); hit=sm(.66,.74,t)*(1-sm(.86,1,t))
        torso.location.y=8+.5*br+2.5*hit-up; torso.rotation_euler=(-.2*up+.4*hit,0,0)
        head.rotation_euler=(-.25*up+.15*hit,.25*math.sin(w),0)
        for i,a in enumerate(arms):
            sg=-1 if i==0 else 1
            a.rotation_euler=(-2.7*up-.9*hit+.05*br*sg,0,sg*(-.06-.03*br-.25*up))
        core.scale=(1+.18*math.sin(w*4)+.3*hit,)*2+(1,)
        for i,o in enumerate(stones):
            q=w+i*math.tau/4; o.location=(math.cos(q)*19,-4+math.sin(w*2+i)*3-6*up+14*hit,math.sin(q)*13); o.rotation_euler=(q,w,0)
    return anim
FN={'staff':staff,'altar':altar,'guardian':guardian}
CAM={'staff':((0,0,-0.05),3.2,28,10),'altar':((0,0,-0.6),2.5,32,24),'guardian':((0,0,0),4.0,28,10)}
if __name__=='__main__':
    OUT=sys.argv[1]; which=sys.argv[2]; frames=[int(a) for a in sys.argv[3:]] or range(40)
    reset(); anim=FN[which](root()); t,sc,az,el=CAM[which]
    camera(t,10,sc,az,el,(480,480))
    for f in frames: anim(f/40); render('%s/%s_%02d.png'%(OUT,which,f))