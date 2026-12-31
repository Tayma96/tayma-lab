# builds gecis/goz.blend : extreme close-up of Goektuerk's left eye, frames 1-44.   goz_kur.py -- [frame:w:h:spp ...]
import bpy,sys,math,random; from mathutils import Vector,Matrix; import numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad'; G=S+'/s1/gecis/'; sys.path.insert(0,S+'/s1'); import common as c
bpy.ops.wm.open_mainfile(filepath=S+'/s1/KORUNAN/gokturk.blend'); sc=bpy.context.scene; O=bpy.data.objects
KEEP={'Kafa','Goz_sol','Goz_sag','Kirpikler','Kaslar','Gozyasi_sol','Gozyasi_sag','Gokturk_iskelet','Gokturk_kok'}
for o in list(O):
    if o.name not in KEEP: O.remove(o,do_unlink=True)
sc.frame_set(1); arm=O['Gokturk_iskelet']
if arm.animation_data:
    bpy.context.view_layer.update(); P={b.name:b.matrix_basis.copy() for b in arm.pose.bones}; arm.animation_data_clear()
    for b in arm.pose.bones: b.matrix_basis=P[b.name]
V=dict(eyeWideLeft=.45,browInnerUp=.25,eyeSquintLeft=.04)
for n in('Kafa','Goz_sol','Goz_sag','Kirpikler','Gozyasi_sol','Gozyasi_sag'):
    k=O[n].data.shape_keys if n in O else None
    if not k: continue
    k.animation_data_clear()
    for q in k.key_blocks[1:]: q.value=V.get(q.name,0)
O['Kafa'].modifiers['sub'].levels=O['Kafa'].modifiers['sub'].render_levels=2
# pupil: dies wide open
eye=O['Goz_sol']; pk=eye.data.shape_keys.key_blocks['Gozbebegi']; pk.slider_max=3
def key(o,p,f,v): setattr(o,p,v); o.keyframe_insert(p,frame=f)
for f,v in((1,.30),(12,.34),(30,1.0),(44,1.25)): key(pk,'value',f,v)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=eye.evaluated_get(dg); m=e.to_mesh(); co=np.array([e.matrix_world@v.co for v in m.vertices])
idx=lambda k:sorted({v for p in m.polygons if p.material_index==k for v in p.vertices}); ball=co[idx(0)]; pup=co[idx(2)]
A=np.c_[2*ball,np.ones(len(ball))]; s=np.linalg.lstsq(A,(ball**2).sum(1),rcond=None)[0]; cen=Vector(s[:3])
u,w,vt=np.linalg.svd(pup-pup.mean(0)); ax=Vector(vt[2]); ax=ax if ax.dot(Vector(pup.mean(0))-cen)>0 else -ax; tip=Vector(pup.mean(0)); print('GOZ merkez',cen,'eksen',ax,'gozbebegi',tip,'yaricap',np.ptp(pup,0))
e.to_mesh_clear()
# new iris: painted strands
im=bpy.data.images.load(G+'goz_iris.png'); ih=bpy.data.images.load(G+'goz_iris_h.png'); ih.colorspace_settings.name='Non-Color'
mt=bpy.data.materials['ToneIris Left eye']; nt=mt.node_tree; N=nt.nodes; L=nt.links; b=[x for x in N if x.type=='BSDF_PRINCIPLED'][0]; at=[x for x in N if x.type=='ATTRIBUTE'][0]
mp=N.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY_ADD'; mp.inputs[1].default_value=(1/1.04,1/1.04,0); mp.inputs[2].default_value=(.5,.5,0); L.new(at.outputs['Vector'],mp.inputs[0])
t=N.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Cubic'; L.new(mp.outputs[0],t.inputs[0]); h=N.new('ShaderNodeTexImage'); h.image=ih; h.interpolation='Cubic'; L.new(mp.outputs[0],h.inputs[0])
g=N.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; g.inputs[7].default_value=(.62,.55,.50,1); L.new(t.outputs[0],g.inputs[6]); L.new(g.outputs[2],b.inputs['Base Color'])
B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=1; B.inputs['Distance'].default_value=.00022; L.new(h.outputs[0],B.inputs['Height']); L.new(B.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.42
b.inputs['Subsurface Weight'].default_value=0
ee=bpy.data.materials['ToneEye Left eye'].node_tree.nodes
for x in ee:
    if x.type=='BUMP': x.inputs['Strength'].default_value=.05
# skin: finer pores for the macro distance
sk=O['Kafa'].material_slots[0].material; nt=sk.node_tree; N=nt.nodes; L=nt.links; b=[x for x in N if x.type=='BSDF_PRINCIPLED'][0]; nl=b.inputs['Normal'].links; src=nl[0].from_socket if nl else None
tc=N.new('ShaderNodeTexCoord'); vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=2700; nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=900; nn.inputs['Detail'].default_value=6
wv=N.new('ShaderNodeVectorMath'); wv.operation='ADD'; ns=N.new('ShaderNodeVectorMath'); ns.operation='SCALE'; ns.inputs['Scale'].default_value=.0006; L.new(nn.outputs['Color'],ns.inputs[0]); L.new(tc.outputs['Object'],nn.inputs['Vector']); L.new(tc.outputs['Object'],wv.inputs[0]); L.new(ns.outputs[0],wv.inputs[1]); L.new(wv.outputs[0],vo.inputs['Vector'])
ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(nn.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.55; mr=N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.16; L.new(vo.outputs['Distance'],mr.inputs['Value']); L.new(mr.outputs[0],ad.inputs[2])
B=N.new('ShaderNodeBump'); B.inputs['Strength'].default_value=.17; B.inputs['Distance'].default_value=.00005; L.new(ad.outputs[0],B.inputs['Height']); L.new(B.outputs[0],b.inputs['Normal'])
if src: L.new(src,B.inputs['Normal'])
# frame of the shot: floor level, the head lies on its cheek. up of the picture = world up when he lies there
up0=Vector((0,0,1)); side=ax.cross(up0).normalized(); upv=side.cross(ax).normalized(); roll=math.radians(74); U=(upv*math.cos(roll)+side*math.sin(roll)).normalized(); R_=ax.cross(U)*-1
R_=U.cross(ax).normalized()   # right of the picture for a camera that looks along -ax
def pos(r,u,d): return tip+R_*r+U*u+ax*d
def look(o,p,t,up=U):
    z=(p-t).normalized(); x=up.cross(z).normalized(); y=z.cross(x); M=Matrix((x,y,z)).transposed().to_4x4(); M.translation=p; o.matrix_world=M
cd=bpy.data.cameras.new('Kamera Goz'); cam=O.new('Kamera Goz',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.lens=100; cd.sensor_width=36; cd.clip_start=.0005; cd.dof.use_dof=True; cd.dof.aperture_fstop=5.6
width=lambda f:float(np.exp(np.interp(f+np.linspace(-5,5,21),(1,9,16,23,30,37,44),np.log([.040,.0365,.029,.0195,.0128,.0098,.0085]))).mean())
def sm(x): x=max(0,min(1,x)); return x*x*(3-2*x)
for f in range(1,45):
    t=(f-1)/43; W=width(f)     # visible width at the iris, metres
    d=W*100/36; k=W/.046; hh=lambda s:sum(math.sin(f*a+s*b)*q for a,b,q in((.11,1.7,.6),(.23,2.9,.4)))*.00035*k
    look(cam,pos(.10*d*(1-sm(t*1.2))+hh(1),-.16*d*(1-sm(t*1.2))+hh(2),d),tip+R_*(-.0018*(1-sm(t*1.5)))+U*(.0006*(1-sm(t*1.5)))); cam.rotation_mode='QUATERNION'
    for p in('location','rotation_quaternion'): cam.keyframe_insert(p,frame=f)
    key(cd.dof,'focus_distance',f,d-.0004); key(cd.dof,'aperture_fstop',f,9.*max(.45,k**.45))
def area(n,shape,sx,sy,col,p,t):
    l=bpy.data.lights.new(n,'AREA'); l.shape=shape; l.size=sx; l.size_y=sy; l.color=col; o=O.new(n,l); sc.collection.objects.link(o); look(o,p,t); o.visible_camera=False; return o
# torch: small hard disc, sweeps from lower left to upper right, dies
T=area('Fener','DISK',.034,.034,(.88,.95,1.),pos(-.2,.0,.4),tip); T.rotation_mode='QUATERNION'; T.data.spread=math.radians(34)
for f in range(1,45):
    a=(f-1)/21; a=a*.8+.2*sm(a); x=-.30+.56*a; y=.02+.17*a-.10*a*a+.004*math.sin(f*1.3); look(T,pos(x,y,.34),tip); 
    for p in('location','rotation_quaternion'): T.keyframe_insert(p,frame=f)
for f,v in((1,.034),(9,.050),(15,.046),(18,.044),(21,.030),(24,.012),(28,0),(44,0)): key(T.data,'energy',f,v)
W=area('Pencere','RECTANGLE',.22,.42,(.34,.60,1.),pos(.42,.30,.42),tip)
for f,v in((1,1.1),(18,1.6),(30,1.9),(38,.5),(44,.10)): key(W.data,'energy',f,v)
F=area('Zemin','RECTANGLE',.7,.25,(.55,.62,.8),pos(-.1,-.32,.25),tip); F.visible_glossy=False
for f,v in((1,.10),(20,.10),(40,.02)): key(F.data,'energy',f,v)
# the candle smoke that he still "sees": mirrored in the cornea. Picture = first pictures of the smoke shot
import os
q=G+'fx/ayna/a_0001.png'
me=bpy.data.meshes.new('Duman Ayna'); w_,h_=.386,.386; me.from_pydata([pos(-w_/2,-h_/2,.21),pos(w_/2,-h_/2,.21),pos(w_/2,h_/2,.21),pos(-w_/2,h_/2,.21)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
for i,x in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=x
D=O.new('Duman Ayna',me); sc.collection.objects.link(D); M=bpy.data.materials.new('Duman Ayna'); M.use_nodes=True; N=M.node_tree.nodes; L=M.node_tree.links; N.clear(); ou=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); tr=N.new('ShaderNodeBsdfTransparent'); ad=N.new('ShaderNodeAddShader'); L.new(em.outputs[0],ad.inputs[0]); L.new(tr.outputs[0],ad.inputs[1]); L.new(ad.outputs[0],ou.inputs[0])
if os.path.exists(q):
    im=bpy.data.images.load(q); im.source='SEQUENCE'; im.colorspace_settings.name='Non-Color'; t=N.new('ShaderNodeTexImage'); t.image=im; t.image_user.frame_duration=44; t.image_user.frame_start=1; t.image_user.use_auto_refresh=True; t.extension='CLIP'; gm=N.new('ShaderNodeGamma'); gm.inputs[1].default_value=2; L.new(t.outputs[0],gm.inputs[0]); L.new(gm.outputs[0],em.inputs[0])
else: em.inputs[0].default_value=(.02,.02,.02,1)
for f,v in((1,14.),(16,24.),(28,36.),(44,42.)): em.inputs[1].default_value=v; em.inputs[1].keyframe_insert('default_value',frame=f)
D.data.materials.append(M); D.data.transform(Matrix.Translation(-pos(0,0,.21))); D.location=pos(0,0,.21)
for f in range(1,45): k_=width(max(f,28))/.0134; D.scale=(k_,k_,k_); D.keyframe_insert('scale',frame=f)
D.name='Duman Ayna'; D.visible_camera=D.visible_shadow=D.visible_diffuse=False
# the last tear: wells over the lower lid and runs down, follows the skin
for m_ in O['Kafa'].modifiers:
    if m_.type=='SUBSURF': m_.show_viewport=True; m_.levels=m_.render_levels
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); kf=O['Kafa'].evaluated_get(dg); inv=kf.matrix_world.inverted()
def skin(r,u):
    a=pos(r,u,.05); hit,p_,n_,i_=kf.ray_cast(inv@a,(inv.to_3x3()@(-ax)).normalized()); 
    if not hit: return None
    return kf.matrix_world@p_,(kf.matrix_world.to_3x3()@n_).normalized()
PR=[(-.0062,-.0030),(-.0072,-.0052),(-.0076,-.0076),(-.0074,-.0100),(-.0066,-.0125),(-.0060,-.0155)]; q=np.linspace(0,1,64); pr=np.array([np.interp(q,np.linspace(0,1,len(PR)),[p_[k] for p_ in PR]) for k in(0,1)]); pr[0]+=.00012*np.sin(q*17)+.00008*np.sin(q*39)
C_=[skin(*pr[:,i]) for i in range(64)]; print('GOZYASI',sum(x is not None for x in C_))
if all(C_):
    P_=np.array([x[0] for x in C_]); N_=np.array([x[1] for x in C_]); k5=np.ones(9)/9; sg=lambda A:np.stack([np.convolve(np.pad(A[:,j],4,mode='edge'),k5,'valid') for j in range(3)],1); P_=sg(P_); N_=sg(N_); T_=np.gradient(P_,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]; S_=np.cross(N_,T_); nA=14
    def shape(h):       # h = position of the bead 0..1
        wd=np.where(q<h,.00040+.00012*np.sin(q*31+1)+.00006*np.sin(q*73),0.); bead=np.exp(-((q-h)/np.where(q<h,.075,.040))**2); wd=(wd*np.clip((h+.02-q)/.06,0,1)+.00105*bead)*np.clip(q/.05,.15,1); ht=wd*.72+.00030*bead; an=np.linspace(-.35,math.pi+.35,nA); return (P_[:,None]+S_[:,None]*(np.cos(an)[None,:,None]*wd[:,None,None])+N_[:,None]*(np.sin(an)[None,:,None]*ht[:,None,None]+.00010)).reshape(-1,3)
    ST_=np.linspace(.20,.80,13); i=np.arange(64*nA).reshape(64,nA); me=bpy.data.meshes.new('Son Damla'); me.from_pydata(shape(ST_[0]).tolist(),[],np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4).tolist()); me.shade_smooth(); dm=O.new('Son Damla',me); sc.collection.objects.link(dm); dm.shape_key_add(name='Basis')
    for j in range(1,13):
        kb=dm.shape_key_add(name=f'd{j}'); kb.data.foreach_set('co',shape(ST_[j]).astype(np.float32).ravel()); f0=1+(j-1)*2.4
        for f_,v_ in((f0-2.4+1.4,0),(f0+1.4,1),(f0+3.8,0 if j<12 else 1)): kb.value=v_; kb.keyframe_insert('value',frame=f_)
    # two soft lights that only the tear sees: water shows itself by what it mirrors, not by its colour
    rc=bpy.data.collections.new('Yalniz Damla'); rc.objects.link(dm)
    for nm,p_,sx,sy,e_,cl in(('Damla Isik 1',pos(-.22,.16,.20),.05,.34,6.,(.80,.90,1.)),('Damla Isik 2',pos(.20,-.10,.22),.04,.22,2.,(1.,.86,.70))):
        l_=area(nm,'RECTANGLE',sx,sy,cl,p_,Vector(P_[34])); l_.light_linking.receiver_collection=rc
        for f_,v_ in((1,e_),(18,e_),(28,0.)): key(l_.data,'energy',f_,v_)
    M=bpy.data.materials.new('Gozyasi Damla'); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=1; b.inputs['Roughness'].default_value=.01; b.inputs['IOR'].default_value=1.336; me.materials.append(M); N=M.node_tree.nodes; L=M.node_tree.links; tr=N.new('ShaderNodeBsdfTransparent'); lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); L.new(b.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],[x for x in N if x.type=='OUTPUT_MATERIAL'][0].inputs[0])
w=sc.world or bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.5,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.0012; print('YAS',[(round(x,4)) for x in P_[20]] if all(C_) else 0)
sc.frame_start=1; sc.frame_end=44; sc.render.fps=24; r=sc.render; r.use_motion_blur=False; sc.cycles.samples=128
c.render(G+'t_m.png',64,32,1); sc.view_settings.exposure=.3; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=G+'goz.blend',compress=True)
for a in sys.argv[sys.argv.index('--')+1:]:
    f,W_,H_,n=map(int,a.split(':')); sc.frame_set(f); c.render(f'{G}t_goz{f:03d}.png',W_,H_,n,exposure=.3)
