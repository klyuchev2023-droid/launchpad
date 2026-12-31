import sys
from PIL import Image,ImageDraw
import fx
names=sys.argv[2:]
o=Image.new('RGB',(4*560,len(names)*420),(78,80,92))
for j,n in enumerate(names):
    for i,f in enumerate((8,18,22,27)):
        im=Image.open('../fr/fx/%s_%02d.png'%(n,f)); o.paste(im,(i*560,j*420),im)
    ImageDraw.Draw(o).text((5,j*420+5),n,fill='white')
o.resize((1680,len(names)*315)).save(sys.argv[1])
