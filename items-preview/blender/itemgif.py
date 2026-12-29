from PIL import Image,ImageDraw,ImageFont
import os, items3d as m
TEX='/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/textures/item/'
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
BG=(78,80,92)
EGG={'quantum_zombie_spawn_egg','quantum_skeleton_spawn_egg','quantum_creeper_spawn_egg','quantum_silverfish_spawn_egg'}
def cell(n,title,f):
    c=Image.new('RGB',(300,340),BG); d=ImageDraw.Draw(c)
    im=Image.open('../fr/it/%s_%02d.png'%(n,f)).convert('RGBA').resize((300,300),Image.LANCZOS); c.paste(im,(0,16),im)
    d.rectangle((6,6,63,63),fill=(139,139,139),outline=(55,55,55),width=3)
    if n not in EGG:
        ic=Image.open(TEX+n+'.png').convert('RGBA'); ic=ic.crop((0,0,ic.width,ic.width)).resize((48,48),Image.NEAREST); c.paste(ic,(11,11),ic)
    else: d.text((35,35),'яйцо',font=F(14),fill='white',anchor='mm')
    d.text((150,326),title,font=F(16),fill='white',anchor='mm'); return c
os.makedirs('../itout',exist_ok=True)
for k,(page,items) in enumerate(m.LIST):
    cols=4 if len(items)!=9 else 3; rows=(len(items)+cols-1)//cols
    frames=[]
    for f in range(m.N):
        o=Image.new('RGB',(cols*300,rows*340),BG)
        for i,(n,t) in enumerate(items): o.paste(cell(n,t,f),((i%cols)*300,(i//cols)*340))
        frames.append(o)
    pal=frames[0].quantize(255,method=Image.MEDIANCUT)
    q=[x.quantize(palette=pal,dither=Image.NONE) for x in frames]
    q[0].save('../itout/%d %s.gif'%(k+1,page),save_all=True,append_images=q[1:],duration=110,loop=0,optimize=True)
    frames[0].save('../page%d.png'%(k+1))
