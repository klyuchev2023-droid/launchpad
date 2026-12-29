import bpy, math, random, mathutils
SC=1/16
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=False
    s.cycles.transparent_max_bounces=16; s.render.film_transparent=True
    s.view_settings.view_transform='Standard'
    s.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); s.world=w
    return s
def empty(name,parent=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.scene.collection.objects.link(o)
    o.parent=parent; o.location=loc; o.rotation_euler=rot; return o
def root():
    # координаты Minecraft (y вниз, лицо в -z) -> Blender
    r=empty('root'); r.scale=(SC,SC,SC); r.rotation_euler=(-math.pi/2,0,0); return r
def material(img,glow=False):
    m=bpy.data.materials.new(img.name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    N=nt.nodes.new; L=nt.links.new
    tex=N('ShaderNodeTexImage'); tex.image=img; tex.interpolation='Closest'
    geo=N('ShaderNodeNewGeometry'); dot=N('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'
    L(geo.outputs['True Normal'],dot.inputs[0]); dot.inputs[1].default_value=mathutils.Vector((-0.35,-0.55,0.75)).normalized()
    mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-0.3; mr.inputs['From Max'].default_value=1
    mr.inputs['To Min'].default_value=1 if glow else 0.38; mr.inputs['To Max'].default_value=1 if glow else 1.12
    L(dot.outputs['Value'],mr.inputs['Value'])
    em=N('ShaderNodeEmission'); L(tex.outputs['Color'],em.inputs['Color']); L(mr.outputs['Result'],em.inputs['Strength'])
    tr=N('ShaderNodeBsdfTransparent'); mix=N('ShaderNodeMixShader'); out=N('ShaderNodeOutputMaterial')
    L(tex.outputs['Alpha'],mix.inputs[0]); L(tr.outputs[0],mix.inputs[1]); L(em.outputs[0],mix.inputs[2]); L(mix.outputs[0],out.inputs[0])
    return m
def noise_mat(name,base,var=18,glow=False,seed=None,n=16):
    if name in bpy.data.materials: return bpy.data.materials[name]
    rnd=random.Random(seed or name); img=bpy.data.images.new(name,n,n,alpha=True)
    px=[]
    for i in range(n*n):
        d=rnd.choice((-var,-var//2,0,0,var//2,var))
        px+=[max(0,min(255,c+d))/255 for c in base]+[1]
    img.pixels=px; img.pack()
    m=material(img,glow); m.name=name; return m
def mesh(name,verts,faces,uvs,mat,parent):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    uvl=me.uv_layers.new()
    i=0
    for f in uvs:
        for uv in f: uvl.data[i].uv=uv; i+=1
    me.materials.append(mat)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.parent=parent; return o
def box(parent,x,y,z,w,h,d,mat,uv=None,dil=0.0,name='box'):
    x0,y0,z0,x1,y1,z1=x-dil,y-dil,z-dil,x+w+dil,y+h+dil,z+d+dil
    V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    # каждая грань: лево-верх, право-верх, право-низ, лево-низ (глядя снаружи)
    F={'north':(0,1,2,3),'south':(5,4,7,6),'west':(4,0,3,7),'east':(1,5,6,2),'top':(4,5,1,0),'bottom':(3,2,6,7)}
    if uv is None:
        R={k:((0,0,1,1)) for k in F}
    else:
        u,v=uv
        P={'top':(u+d,v,w,d),'bottom':(u+d+w,v,w,d),'west':(u,v+d,d,h),'north':(u+d,v+d,w,h),'east':(u+d+w,v+d,d,h),'south':(u+2*d+w,v+d,w,h)}
        R={k:(a/64,1-(b+e)/64,(a+c)/64,1-b/64) for k,(a,b,c,e) in P.items()}
    faces=[];uvs=[]
    for k,f in F.items():
        a,b,c,e=R[k]; faces.append(f[::-1]); uvs.append([(a,b),(c,b),(c,e),(a,e)])
    return mesh(name,V,faces,uvs,mat,parent)
def camera(target,dist,scale,az=28,el=12,res=(360,360)):
    s=bpy.context.scene
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=scale
    o=bpy.data.objects.new('cam',cam); s.collection.objects.link(o)
    a,e=math.radians(az),math.radians(el); t=mathutils.Vector(target)
    pos=t+mathutils.Vector((-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist
    o.location=pos; o.rotation_euler=(t-pos).to_track_quat('-Z','Y').to_euler()
    s.camera=o; s.render.resolution_x,s.render.resolution_y=res; return o
def render(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)