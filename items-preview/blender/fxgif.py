from PIL import Image,ImageDraw,ImageFont
import os
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
BG=(78,80,92)
N=[('flight_sword','Меч полёта'),('storm_blade','Грозовой клинок'),('frost_blade','Ледяной клинок'),('teleport_scythe','Коса телепорта'),('shadow_dagger','Кинжал тени'),('forest_staff','Посох леса'),('quantum_pickaxe','Квантовая кирка'),('quantum_shield','Квантовый щит'),('grapple_anchor','Гарпун-якорь'),('grapple_rod','Удочка захвата')]
def cell(n,t,f):
    c=Image.new('RGB',(560,420),BG); im=Image.open('../fr/fx/%s_%02d.png'%(n,f)).convert('RGBA'); c.paste(im,(0,0),im)
    ImageDraw.Draw(c).text((280,402),t,font=F,fill='white',anchor='mm'); return c
def save(frames,path):
    strip=Image.new('RGB',(frames[0].width,frames[0].height*4))
    for i,f in enumerate((8,17,22,27)): strip.paste(frames[f],(0,i*frames[0].height))
    pal=strip.quantize(255,method=Image.MEDIANCUT)
    q=[x.quantize(palette=pal,dither=Image.NONE) for x in frames]
    q[0].save(path,save_all=True,append_images=q[1:],duration=85,loop=0,optimize=True)
os.makedirs('../fxout',exist_ok=True)
for i,(n,t) in enumerate(N): save([cell(n,t,f) for f in range(40)],'../fxout/%02d %s.gif'%(i+1,t))
