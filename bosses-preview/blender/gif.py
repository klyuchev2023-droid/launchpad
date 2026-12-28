from PIL import Image,ImageDraw,ImageFont
N=[('guardian','Страж камней'),('abyss','Хранитель бездны'),('hell','Владыка ада'),('end_guard','Страж Края'),('ice_king','Ледяной король'),('forest_keeper','Хранитель леса'),('desert_pharaoh','Фараон пустыни'),('lich','Лич'),('shadow','Тень')]
BG=(78,80,92)
def font(s): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def cell(n,title,f,size):
    c=Image.new('RGB',(480,480),BG); im=Image.open('../fr/new/%s_%02d.png'%(n,f)).convert('RGBA'); c.paste(im,(0,0),im)
    c=c.resize((size,size),Image.LANCZOS); ImageDraw.Draw(c).text((size//2,size-18),title,font=font(17),fill='white',anchor='mm'); return c
def save(frames,path):
    strip=Image.new('RGB',(frames[0].width,frames[0].height*4))
    for i,f in enumerate((0,10,24,31)): strip.paste(frames[f],(0,i*frames[0].height))
    pal=strip.quantize(255,method=Image.MEDIANCUT)
    q=[f.quantize(palette=pal,dither=Image.NONE) for f in frames]
    q[0].save(path,save_all=True,append_images=q[1:],duration=80,loop=0,optimize=True)
allf=[]
for f in range(40):
    o=Image.new('RGB',(1080,1080),BG)
    for i,(n,t) in enumerate(N): o.paste(cell(n,t,f,360),((i%3)*360,(i//3)*360))
    allf.append(o)
save(allf,'../out/Все боссы.gif')
for n,t in N: save([cell(n,t,f,480) for f in range(40)],'../out/%s.gif'%t)
