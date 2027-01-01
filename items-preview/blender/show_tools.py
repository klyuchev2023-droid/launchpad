"""Картинка новых инструментов."""
import sys, os, math
sys.path.insert(0,'/home/claude/work/sc')
from lib import *
import items3d as I
from PIL import Image
names=[n for t,l in I.LIST if t=='Руды бездны' for n,_ in l]
for n in names:
    reset(); r=root(); r.scale=(1/16,)*3; r.rotation_euler=(math.pi/2,0,0)
    spin=empty('spin',r); I.P=spin; getattr(I,n)(); spin.rotation_euler=(0,.45,0)
    camera((0,0,0),10,2.7,0,12,(320,320)); render('/tmp/claude-0/tool_%s.png'%n)
sheet=Image.new('RGBA',(320*6,640),(44,52,74,255))
for i,n in enumerate(names):
    sheet.alpha_composite(Image.open('/tmp/claude-0/tool_%s.png'%n).convert('RGBA'),(320*(i%6),320*(i//6)))
sheet.save('/tmp/claude-0/show/Новые инструменты.png')
