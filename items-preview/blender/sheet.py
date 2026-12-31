import sys
from PIL import Image,ImageDraw
frames=[int(a) for a in sys.argv[2:]]; names='abyss hell end_guard ice_king forest_keeper desert_pharaoh lich shadow'.split()
o=Image.new('RGB',(480*4,480*2*len(frames)),(90,90,100))
for j,f in enumerate(frames):
    for i,n in enumerate(names):
        im=Image.open('../fr/new/%s_%02d.png'%(n,f)); p=((i%4)*480,(i//4)*480+j*960); o.paste(im,p,im); ImageDraw.Draw(o).text((p[0]+5,p[1]+5),n+' %d'%f,fill='white')
o.save(sys.argv[1])
