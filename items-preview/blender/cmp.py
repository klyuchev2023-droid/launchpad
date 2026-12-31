import struct,glob,os
M='/home/claude/work/mod/eternalsnow/src/main/resources/assets/eternalsnow/boss3d/'
def read(p):
    b=open(p,'rb').read(); o=0
    def u(f):
        nonlocal o
        r=struct.unpack_from(f,b,o); o+=struct.calcsize(f); return r
    hdr=u('>iiffff'); out=[hdr[2:]]
    for _ in range(u('>i')[0]):
        par,leg,head,mv=u('>iBBB'); out.append((par,leg,head,mv,u('>9f')))
        for _ in range(u('>i')[0]): out.append(u('>6fii')[:6])
        if mv: out.append(u('>%df'%(9*80)))
    return out,o==len(b),hdr[:2]
for f in glob.glob('/tmp/claude-0/show/bosses_old/*.bin'):
    a=read(f); n=read(M+os.path.basename(f)); print(os.path.basename(f), 'same' if a[0]==n[0] else 'DIFF', n[1], n[2])
