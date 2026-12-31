"""test renders: bakis.py cam frame w h spp out [x0,x1,y0,y1] [exposure] ; several jobs separated by '--' """
import bpy,sys,time
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); sys.dont_write_bytecode=True; import common
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; jobs=[]; cur=[]
for x in a:
    if x=='--': jobs.append(cur); cur=[]
    else: cur.append(x)
jobs.append(cur)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
t=time.time(); C=common.append(S+'/s1/gokturk/gokturk.blend','GOKTURK'); print('append',round(time.time()-t,1))
def box(n,lo,hi,c):
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(p+q)/2 for p,q in zip(lo,hi)]); o=bpy.context.object; o.scale=[q-p for p,q in zip(lo,hi)]; m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=c; m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.5; o.data.materials.append(m); return o
box('masa',(-.55,-.95,.71),(.55,-.20,.74),(.16,.08,.04,1)); box('koltuk',(-.21,-.08,.41),(.21,.34,.45),(.1,.06,.04,1)); box('pasta',(-.07,-.59,.74),(.11,-.41,.82),(.6,.5,.42,1)); box('duvar',(-2.1,2,0),(2.1,2.05,2.6),(.35,.34,.32,1)); box('zemin',(-2.1,-2.6,-.05),(2.1,2,0),(.12,.08,.05,1))
bpy.ops.mesh.primitive_cylinder_add(radius=.038,depth=.09,location=(-.20,-.40,.785),vertices=64); g=bpy.context.object; m=bpy.data.materials.new('cam'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.5,.45,.35,1); g.data.materials.append(m)
common.light(); sc=bpy.context.scene; sc.render.use_persistent_data=True
X=dict(yuz=((.02,-1.05,1.16),(0,-.17,1.235),85),yuz3=((-.45,-.85,1.2),(0,-.12,1.22),75),sol=((1.2,-.3,1.2),(0,-.08,1.1),50),sag=((-1.2,-.3,1.2),(0,-.08,1.1),50),arka=((.5,1.2,1.5),(0,0,1.1),50),eller=((.0,-1.0,1.2),(-.05,-.33,.77),60),govde=((-.35,-1.45,1.1),(-.03,0,.98),50))
for j in jobs:
    c,f,w,h,spp,out=j[0],int(j[1]),int(j[2]),int(j[3]),int(j[4]),j[5]; bd=[float(v) for v in j[6].split(',')] if len(j)>6 and j[6]!='-' else None; ex=float(j[7]) if len(j)>7 else 0
    if c in common.CAMS: common.cam(c)
    else:
        p,q,l=X[c]; o=bpy.data.objects.get('K') or bpy.data.objects.new('K',bpy.data.cameras.new('K'))
        if not o.users_collection: sc.collection.objects.link(o)
        o.location=p; o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.data.lens=l; o.data.clip_start=.01; o.data.dof.use_dof=False; sc.camera=o
    fill=bpy.data.objects.get('dolgu')
    if ex and not fill:
        L=bpy.data.lights.new('dolgu','AREA'); L.energy=18; L.size=1.; fill=bpy.data.objects.new('dolgu',L); sc.collection.objects.link(fill); fill.location=(-1.1,-1.3,2.0); fill.rotation_euler=(Vector((0,0,1))-fill.location).to_track_quat('-Z','Y').to_euler()
    if fill: fill.hide_render=not ex
    sc.frame_set(f); common.render(S+'/s1/gokturk/'+out,w,h,spp,bd,ex)
