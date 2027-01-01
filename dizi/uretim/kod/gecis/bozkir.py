# the new world: wet steppe at dawn, balbal. builds gecis/bozkir.blend.  bozkir.py -- [frame:w:h:spp ...] -> t_boz%03d.png + .exr
import bpy,sys,math,os; import numpy as np; from mathutils import Vector,Euler
S='/tmp/claude-0/s/112814600807/scratchpad'; G=S+'/s1/gecis/'; PH=G+'ph/'; sys.path.insert(0,S+'/s1'); import common as c
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; O=bpy.data.objects; rng=np.random.default_rng(3); sc.render.fps=24; sc.frame_start=180; sc.frame_end=262
def link(o,col=None): (col or sc.collection).objects.link(o); return o
def mesh(n,v,f,mat=None,smooth=True):
    m=bpy.data.meshes.new(n); m.from_pydata(v if isinstance(v,list) else v.tolist(),[],f if isinstance(f,list) else f.tolist()); 
    if smooth: m.shade_smooth()
    if mat: m.materials.append(mat)
    return bpy.data.objects.new(n,m)
# --- terrain height ---
_r=np.random.default_rng(12); _T=_r.normal(size=(64,64))
def vn(x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);a=x-i;b=y-j;a=a*a*a*(a*(6*a-15)+10);b=b*b*b*(b*(6*b-15)+10);T=lambda p,q:_T[p%64,q%64]; return (T(i,j)*(1-a)+T(i+1,j)*a)*(1-b)+(T(i,j+1)*(1-a)+T(i+1,j+1)*a)*b
PUD=[(-1.5,5.2,1.25,.50),(-.35,7.4,.90,.40),(-3.6,8.6,1.7,.6),(.75,4.0,.42,.17),(-2.6,13.,2.6,.8)]
def hgt(x,y):
    r=np.hypot(x,y); h=.050*vn(x/1.1,y/1.1)+.024*vn(x/.37+9,y/.37)+.013*vn(x/.15+5,y/.15+2)*(r<20)+.13*vn(x/5+3,y/5+7)*np.clip(r/12,.25,1)+.9*vn(x/38+1,y/38+5)*np.clip((r-14)/50,0,1)+9*(vn(x/170+20,y/170+3)+.55)*np.clip((r-90)/260,0,1)
    p=np.zeros_like(h)
    for(a,b,rx,ry) in PUD: q=((x-a)/rx)**2+((y-b)/ry)**2+.45*vn(x*1.6+a,y*1.6); p=np.maximum(p,np.clip(1.5-q,0,1.2))
    return h*(1-.6*np.clip(p,0,1))-.17*p
def img(p,nc=False):
    i=bpy.data.images.load(p,check_existing=True); 
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; return m,N,m.node_tree.links,N['Principled BSDF']
# ground
m,N,L,b=mat('Toprak'); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.5,.5,.5); L.new(tc.outputs['Object'],mp.inputs[0]); T={}
for k,nc in(('Diffuse',0),('nor_gl',1),('Rough',1)): t=N.new('ShaderNodeTexImage'); t.image=img(PH+f'grass_path_2/grass_path_2_{k}.jpg',nc); L.new(mp.outputs[0],t.inputs[0]); T[k]=t
g=N.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; g.inputs[7].default_value=(.42,.39,.25,1); L.new(T['Diffuse'].outputs[0],g.inputs[6]); L.new(g.outputs[2],b.inputs['Base Color']); nm=N.new('ShaderNodeNormalMap'); L.new(T['nor_gl'].outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal']); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.62; L.new(T['Rough'].outputs[0],q.inputs[0]); L.new(q.outputs[0],b.inputs['Roughness']); GR=m
def grid(n,x0,x1,y0,y1,nx,ny,f=lambda t:t):
    x=np.linspace(x0,x1,nx); y=y0+(y1-y0)*f(np.linspace(0,1,ny)); X,Y=np.meshgrid(x,y); 
    if n=='Uzak': X=X*(.12+.88*(Y-y0)/(y1-y0)); 
    V=np.stack([X,Y,hgt(X,Y)-(.05 if n=='Uzak' else 0)],-1).reshape(-1,3); i=np.arange(nx*ny).reshape(ny,nx); return link(mesh(n,V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),GR))
YER1=grid('Yakin',-17,17,-1,20,620,420); YER2=grid('Uzak',-620,620,17,900,400,300,lambda t:t**2.2)
m,N,L,b=mat('Su'); b.inputs['Base Color'].default_value=(.012,.014,.012,1); b.inputs['Roughness'].default_value=.015; b.inputs['IOR'].default_value=1.33; b.inputs['Transmission Weight'].default_value=.0; nt=N.new('ShaderNodeTexNoise'); nt.noise_dimensions='4D'; nt.inputs['Scale'].default_value=9; dr=nt.inputs['W'].driver_add('default_value').driver; dr.expression='frame*0.02'; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.05; bp.inputs['Distance'].default_value=.02; L.new(nt.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
link(mesh('Su',[(-16,1,-.125),(16,1,-.125),(16,19,-.125),(-16,19,-.125)],[(0,1,2,3)],m))
# --- balbal ---
Z=np.load(G+'tas.npz'); ob=mesh('Balbal',Z['v'],Z['f'].tolist()+Z['cap'].tolist()); a=ob.data.attributes.new('oyuk','FLOAT','POINT'); a.data.foreach_set('value',np.clip(Z['cav']*90+.5,0,1)); link(ob)
SX,SY=2.75,8.6; ob.location=(SX,SY,float(hgt(np.array([SX]),np.array([SY]))[0])-.02); ob.rotation_euler=(math.radians(2.0),math.radians(-3.6),math.radians(180-22))
m,N,L,b=mat('Tas'); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.8,.8,.8); L.new(tc.outputs['Object'],mp.inputs[0]); T={}
for k,nc in(('Diffuse',0),('nor_gl',1),('Rough',1)): t=N.new('ShaderNodeTexImage'); t.image=img(PH+f'lichen_rock/lichen_rock_{k}.jpg',nc); t.projection='BOX'; t.projection_blend=.3; L.new(mp.outputs[0],t.inputs[0]); T[k]=t
at=N.new('ShaderNodeAttribute'); at.attribute_name='oyuk'; mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.95; mr.inputs['To Min'].default_value=1.12; mr.inputs['To Max'].default_value=.30; L.new(at.outputs['Fac'],mr.inputs[0])
g=N.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs[0].default_value=1; L.new(T['Diffuse'].outputs[0],g.inputs[6]); L.new(mr.outputs[0],g.inputs[7]); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.72; hs.inputs['Value'].default_value=1.25; L.new(g.outputs[2],hs.inputs['Color'])
sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0]); wt=N.new('ShaderNodeMapRange'); wt.inputs['From Min'].default_value=.1; wt.inputs['From Max'].default_value=1.0; wt.inputs['To Min'].default_value=.55; L.new(sx.outputs[2],wt.inputs[0]); g2=N.new('ShaderNodeMix'); g2.data_type='RGBA'; g2.blend_type='MULTIPLY'; g2.inputs[0].default_value=1; L.new(hs.outputs[0],g2.inputs[6]); L.new(wt.outputs[0],g2.inputs[7]); L.new(g2.outputs[2],b.inputs['Base Color'])
nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.8; L.new(T['nor_gl'].outputs[0],nm.inputs['Color']); bp=N.new('ShaderNodeBump'); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=70; ns.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],ns.inputs['Vector']); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.004; L.new(ns.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); rr=N.new('ShaderNodeMath'); rr.operation='MULTIPLY'; rr.inputs[1].default_value=.72; L.new(T['Rough'].outputs[0],rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Roughness']); ob.data.materials.append(m)
# --- grass clumps made of single blades ---
def gmat(n,c0,c1,c2,tr):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); A=N.new('ShaderNodeAttribute'); A.attribute_name='ton'; I=N.new('ShaderNodeObjectInfo'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(A.outputs['Vector'],sp.inputs[0])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(*c0,1); e[1].color=(*c2,1); k=e.new(.5); k.color=(*c1,1); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.55; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.45; L.new(I.outputs['Random'],mu.inputs[0]); L.new(sp.outputs[0],ad.inputs[0]); L.new(mu.outputs[0],ad.inputs[2]); L.new(ad.outputs[0],r.inputs[0])
    dk=N.new('ShaderNodeMix'); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; dk.inputs[0].default_value=1; mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.22; mr.inputs['To Max'].default_value=1.1; mr.inputs['From Max'].default_value=.55; L.new(sp.outputs[1],mr.inputs[0]); L.new(r.outputs[0],dk.inputs[6]); L.new(mr.outputs[0],dk.inputs[7])
    p=N.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.32; L.new(dk.outputs[2],p.inputs['Base Color']); t=N.new('ShaderNodeBsdfTranslucent'); L.new(dk.outputs[2],t.inputs[0]); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=tr; L.new(p.outputs[0],x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
M1=gmat('Ot',(.060,.085,.026),(.135,.135,.048),(.34,.27,.13),.42); M2=gmat('Tuy',(.30,.25,.15),(.42,.37,.25),(.52,.47,.36),.6)
def clump(n,k,hmin,hmax,w,lean,rad,mt,plume=False):
    V=[];F=[];C=[]; seg=7
    for i in range(k):
        a=rng.uniform(0,6.283); r=rad*math.sqrt(rng.random()); bx,by=r*math.cos(a),r*math.sin(a); d=a+rng.normal()*.9; H=rng.uniform(hmin,hmax); ln=lean*rng.uniform(.3,1.6); tone=rng.random(); face=rng.uniform(0,6.283); b0=len(V); ww=w*rng.uniform(.6,1.3); kink=rng.uniform(.0,.5) if rng.random()<.2 else 0
        for s in range(seg+1):
            t=s/seg; bend=ln*(t**2.1+kink*max(0,t-.6)*2); x=bx+math.cos(d)*bend*H; y=by+math.sin(d)*bend*H; z=H*(t-.34*min(1.4,bend)**2*t); wd=ww*(1-t**1.7)*.5+.0002
            if plume and t>.55: wd=.0045*math.sin((t-.55)/.45*math.pi)**.6*rng.uniform(.6,1.2)+.0002
            px,py=math.cos(face+t*1.2)*wd,math.sin(face+t*1.2)*wd; V+= [(x-px,y-py,z),(x+px,y+py,z)]; C+=[(tone,t,0)]*2
            if s: j=b0+2*s; F.append((j-2,j-1,j+1,j))
    o=mesh(n,V,F,mt); a=o.data.attributes.new('ton','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(C,np.float32).ravel()); return o
col=bpy.data.collections.new('Otlar')
for i in range(4): link(clump(f'a{i}',70,.10,.30,.0045,.55,.11,M1),col)
for i in range(4): link(clump(f'b{i}',46,.28,.62,.0036,.55,.08,M1),col)
for i in range(3): link(clump(f'c{i}',15,.55,.95,.0016,.60,.045,M2,True),col)
for i in range(3): link(clump(f'd{i}',220,.18,.55,.010,.45,.42,M1),col)
P=[];ROT=[];SC=[];TY=[]
def scat(n,y0,y1,pw,types,sc0,sc1,dens):
    y=y0+(y1-y0)*rng.random(n)**pw; x=(rng.random(n)*2-1)*(y*.72+.9); h=hgt(x,y); cl=vn(x/1.6+40,y/1.6)*.5+vn(x/.6,y/.6+30)*.35; k=(rng.random(n)<np.clip(dens+cl,.04,1))&(h>-.128+.02*rng.random(n)); x,y,h=x[k],y[k],h[k]; e=len(x)
    d=np.hypot(x-SX,(y-SY)*1.3); k=d>.42; x,y,h=x[k],y[k],h[k]; e=len(x); P.append(np.stack([x,y,h-np.where(y>20,.09,.01)],1)); ROT.append(rng.uniform(0,6.283,e)); SC.append(rng.uniform(sc0,sc1,e)); TY.append(rng.choice(types,e))
scat(26000,1.1,9,.75,[0,1,2,3],.45,1.15,.72); scat(4200,1.5,11,.7,[4,5,6,7],.50,1.0,.34); scat(520,2.2,12,.7,[8,9,10],.75,1.15,.32); scat(60000,8,30,.70,[0,1,2,3],.8,1.5,.72); scat(9000,8,34,.70,[4,5,6,7],.7,1.2,.36); scat(2200,10,40,.7,[8,9,10],.9,1.3,.30); scat(42000,24,85,.72,[11,12,13],.55,1.3,.80)
P=np.concatenate(P); ROT=[np.concatenate(ROT)]; SC=[np.concatenate(SC)]; TY=[np.concatenate(TY)]
from mathutils.bvhtree import BVHTree
B_=[BVHTree.FromPolygons([v.co[:] for v in g.data.vertices],[p.vertices[:] for p in g.data.polygons]) for g in(YER1,YER2)]; ok=np.zeros(len(P),bool)      # every tuft stands on the ground that is really drawn
for i,p_ in enumerate(P):
    z_=[h[0].z for h in(b_.ray_cast(Vector((p_[0],p_[1],60)),Vector((0,0,-1))) for b_ in B_) if h[0]]
    if z_: P[i,2]=max(z_)-.012*(1+p_[1]/20); ok[i]=True
P=P[ok]; ROT=[ROT[0][ok]]; SC=[SC[0][ok]]; TY=[TY[0][ok]]
pts=bpy.data.meshes.new('Ot Nokta'); pts.from_pydata(P.tolist(),[],[]); 
for n,t,v in(('rz','FLOAT',np.concatenate(ROT)),('bo','FLOAT',np.concatenate(SC)),('tur','INT',np.concatenate(TY))): a=pts.attributes.new(n,t,'POINT'); a.data.foreach_set('value',v)
po=link(bpy.data.objects.new('Ot Nokta',pts)); print('OT',len(P))
t=bpy.data.node_groups.new('Ruzgar','GeometryNodeTree'); t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=t.nodes; L=t.links; gi=N.new('NodeGroupInput'); go=N.new('NodeGroupOutput'); ip=N.new('GeometryNodeInstanceOnPoints'); ci=N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=col; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True; ip.inputs['Pick Instance'].default_value=True
def attr(n,ty): x=N.new('GeometryNodeInputNamedAttribute'); x.data_type=ty; x.inputs['Name'].default_value=n; return x.outputs[0]
L.new(gi.outputs[0],ip.inputs['Points']); L.new(ci.outputs[0],ip.inputs['Instance']); L.new(attr('tur','INT'),ip.inputs['Instance Index']); L.new(attr('bo','FLOAT'),ip.inputs['Scale']); cb=N.new('ShaderNodeCombineXYZ'); L.new(attr('rz','FLOAT'),cb.inputs[2]); e2=N.new('FunctionNodeEulerToRotation'); L.new(cb.outputs[0],e2.inputs[0]); L.new(e2.outputs[0],ip.inputs['Rotation'])
# wind: gust front that travels over the field + small own flutter
st=N.new('GeometryNodeInputSceneTime'); ps=N.new('GeometryNodeInputPosition'); vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs[0].default_value=(-2.6,-.9,0); L.new(st.outputs['Seconds'],vm.inputs['Scale']); ad=N.new('ShaderNodeVectorMath'); L.new(ps.outputs[0],ad.inputs[0]); L.new(vm.outputs[0],ad.inputs[1]); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.42; n1.inputs['Detail'].default_value=2; L.new(ad.outputs[0],n1.inputs['Vector'])
n2=N.new('ShaderNodeTexNoise'); n2.noise_dimensions='4D'; n2.inputs['Scale'].default_value=2.3; L.new(ps.outputs[0],n2.inputs['Vector']); sw=N.new('ShaderNodeMath'); sw.operation='MULTIPLY'; sw.inputs[1].default_value=1.25; L.new(st.outputs['Seconds'],sw.inputs[0]); L.new(sw.outputs[0],n2.inputs['W'])
def ma(op,a,b=None):
    x=N.new('ShaderNodeMath'); x.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): x.inputs[i].default_value=v
        else: L.new(v,x.inputs[i])
    return x.outputs[0]
g=ma('MULTIPLY',ma('MAXIMUM',ma('SUBTRACT',n1.outputs[0],.36),0.),.95); fl=ma('MULTIPLY',ma('SUBTRACT',n2.outputs[0],.5),.42); cb2=N.new('ShaderNodeCombineXYZ'); L.new(ma('MULTIPLY',ma('ADD',g,fl),-.35),cb2.inputs[0]); L.new(ma('ADD',g,fl),cb2.inputs[1]); ri=N.new('GeometryNodeRotateInstances'); L.new(ip.outputs[0],ri.inputs[0]); e3=N.new('FunctionNodeEulerToRotation'); L.new(cb2.outputs[0],e3.inputs[0]); L.new(e3.outputs[0],ri.inputs['Rotation']); ri.inputs['Local Space'].default_value=False; L.new(N.new('GeometryNodeInputPosition').outputs[0],ri.inputs['Pivot Point']); L.new(ri.outputs[0],go.inputs[0]); po.modifiers.new('Ruzgar','NODES').node_group=t
# --- sky, light, camera ---
im=img(PH+'sky4k.hdr'); W_,H_=im.size; px=np.empty(W_*H_*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(H_,W_,4)[...,:3]; bnd=px[int(H_*.505):int(H_*.56)].mean((0,2)); k=np.ones(121)/121; bnd=np.convolve(np.r_[bnd[-60:],bnd,bnd[:60]],k,'valid'); uu=(np.argmax(bnd)+.5)/W_; print('PARLAK u',uu,'ort',px[H_//2:].mean((0,1)))
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; te=N.new('ShaderNodeTexEnvironment'); te.image=im; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(tc.outputs[0],mp.inputs[0]); L.new(mp.outputs[0],te.inputs[0]); L.new(te.outputs[0],N['Background'].inputs[0])
# Blender: direction (cos a, sin a) -> u = .5 - a/2pi  (a from +X). glow must sit at +Y (a=90 deg) minus a little to the left
GLOW=math.radians(90+3.); aim=2*math.pi*(.5-uu); mp.inputs['Rotation'].default_value=(0,0,aim-GLOW); K=.30/px[H_//2:].mean(); N['Background'].inputs[1].default_value=K
l=bpy.data.lights.new('Safak','SUN'); l.energy=.55; l.angle=math.radians(9); l.color=(1.,.66,.42); s=link(bpy.data.objects.new('Safak',l)); s.visible_glossy=False; s.rotation_euler=Vector((-math.cos(GLOW),-math.sin(GLOW),-math.sin(math.radians(5)))).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('Gok Dolgu','AREA'); l.shape='DISK'; l.size=5; l.energy=260; l.color=(.72,.84,1.); s=link(bpy.data.objects.new('Gok Dolgu',l)); s.location=(-3.6,3.4,5.2); s.rotation_euler=(Vector((SX,SY,1.5))-s.location).to_track_quat('-Z','Y').to_euler(); s.visible_glossy=False; s.visible_camera=False
cd=bpy.data.cameras.new('Kamera Bozkir'); cam=link(bpy.data.objects.new('Kamera Bozkir',cd)); sc.camera=cam; cd.lens=30; cd.sensor_width=36; cd.clip_start=.05; cd.clip_end=3000; cd.dof.use_dof=True; cd.dof.focus_distance=8.6; cd.dof.aperture_fstop=2.8
z0=float(hgt(np.array([0.]),np.array([0.]))[0])
for f in range(180,263,2):
    q=(f-180)/82; n=lambda s,A:A*sum(math.sin(f*a+s*b)*k for a,b,k in((.045,1.7,.6),(.10,2.9,.3),(.23,4.1,.1))); cam.location=(-.12+.16*q+n(1,.006),-.10+.50*q,z0+.98+.05*q+n(2,.006)); cam.rotation_euler=(math.radians(90+4.8+.5*q)+n(3,.0012),n(4,.001),math.radians(-.6)+n(5,.0012)); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
vl=sc.view_layers[0]; vl.use_pass_mist=True; w.mist_settings.start=0; w.mist_settings.depth=400; w.mist_settings.falloff='QUADRATIC'
sc.render.use_motion_blur=False; y=sc.cycles
def rend(f,W,H,spp,path):
    c.render(G+'t_m.png',32,16,1) if not getattr(rend,'d',0) else None; rend.d=1; sc.render.film_transparent=True; r=sc.render; r.resolution_x=W; r.resolution_y=H; y.samples=spp; y.max_bounces=5; y.transparent_max_bounces=8; i=r.image_settings; 
    if hasattr(i,'media_type'): i.media_type='MULTI_LAYER_IMAGE'
    i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='ZIP'; r.filepath=path; sc.frame_set(f); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    c.render(G+'t_m.png',32,16,1); sc.render.film_transparent=True; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=G+'bozkir.blend',compress=True)
    for a in sys.argv[sys.argv.index('--')+1:]:
        f,W,H,n=map(int,a.split(':')); rend(f,W,H,n,f'{G}t_boz{f:03d}.exr'); print('KARE',f)
    cam_=sc.camera; sc.frame_set(230); print('KAM',[list(r) for r in cam_.matrix_world])
