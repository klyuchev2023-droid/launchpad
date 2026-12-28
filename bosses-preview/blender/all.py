import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import models, newbosses
OUT=sys.argv[1]; which=sys.argv[2]; frames=[int(a) for a in sys.argv[3:]] or range(40)
FN=dict(newbosses.NEW, guardian=models.guardian)
reset(); anim=FN[which](root())
camera((0,0,0.2 if which=='desert_pharaoh' else 0.08),10,{'desert_pharaoh':5.3,'shadow':5.2}.get(which,4.8),28,11,(480,480))
for f in frames: anim(f/40); render('%s/%s_%02d.png'%(OUT,which,f))
