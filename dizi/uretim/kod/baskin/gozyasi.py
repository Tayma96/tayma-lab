# one tear in shot 4: wells up in the upper (left) eye, runs over the bridge of the nose and drops toward the floor.  Surface path by ray casts on the evaluated head (runs inside kur.py)
from mathutils.bvhtree import BVHTree
sc.frame_set(OF+190); dg=bpy.context.evaluated_depsgraph_get(); ev=O['Kafa'].evaluated_get(dg); mm=ev.to_mesh(); vv=[ev.matrix_world@v.co for v in mm.vertices]; BV=BVHTree.FromPolygons(vv,[tuple(p.vertices) for p in mm.polygons]); ev.to_mesh_clear(); Hd=POZ[189].zincir('Head'); Hi=np.linalg.inv(Hd); one=(Hd[:3,:3]@v3(0,-1,0))
# rest-space guide points (x, z) on the face: inner corner of the left eye -> nose bridge -> right side of the nose -> right cheek
guide=[(.0225,1.6885),(.0195,1.6875),(.0150,1.6885),(.0090,1.6895),(.0030,1.6885),(-.0030,1.6870),(-.0085,1.6850),(-.0120,1.6825),(-.0150,1.6795)]
t=np.linspace(0,len(guide)-1,44); gx=np.interp(t,range(len(guide)),[g[0] for g in guide]); gz=np.interp(t,range(len(guide)),[g[1] for g in guide]); gz=gz+.0006*np.sin(t*2.1); YL=[];YN=[]
for x,z in zip(gx,gz):
    p=(Hd@np.r_[x,-.30,z,1])[:3]; h=BV.ray_cast(Vector(p),Vector(-one),.5)
    if h[0] is None: continue
    q=np.array(h[0]); n=np.array(h[1]); n=n if n@one>0 else -n; YL.append((Hi@np.r_[q,1])[:3]); YN.append(Hi[:3,:3]@n)
YL,YN=np.array(YL),np.array(YN)
for _ in range(2): YL[1:-1]=(YL[:-2]+2*YL[1:-1]+YL[2:])/4; YN[1:-1]=(YN[:-2]+2*YN[1:-1]+YN[2:])/4
print('gozyasi yolu',len(YL),'uzunluk mm',np.linalg.norm(np.diff(YL,axis=0),axis=1).sum()*1000)
wm_=bpy.data.materials.new('Gozyasi Su'); wm_.use_nodes=True; w_=wm_.node_tree; w_.nodes.clear(); w1,w2,w3,w4,w5=[w_.nodes.new(t_) for t_ in ('ShaderNodeFresnel','ShaderNodeBsdfTransparent','ShaderNodeBsdfAnisotropic','ShaderNodeMixShader','ShaderNodeOutputMaterial')]; w1.inputs[0].default_value=1.55; w2.inputs[0].default_value=(.93,.91,.90,1); w3.inputs['Roughness'].default_value=.06; w_.links.new(w1.outputs[0],w4.inputs[0]); w_.links.new(w2.outputs[0],w4.inputs[1]); w_.links.new(w3.outputs[0],w4.inputs[2]); w_.links.new(w4.outputs[0],w5.inputs[0])      # water film: see-through plus reflection (a real refracting lens this small rendered as a dark dash)
# mesh: half-lens cross section; one shape key per frame gives head bead + thin wet trail
nn=len(YL); m_=9
def sekil(ilk,kalin):         # ilk = position of the bead along the path (0..nn-1), kalin = 0..1 amount
    V=[]
    for i in range(nn):
        tt=nrm(YL[min(i+1,nn-1)]-YL[max(i-1,0)]); n=nrm(YN[i]); s_=np.cross(tt,n); d=i-ilk; bas=math.exp(-(d/2.1)**2) if d>-2 else math.exp(-(d/3.6)**2); iz_=1./(1+math.exp(d*2.2)); w=(.0004+.0013*bas+.00055*iz_)*kalin*(1 if d<2.6 else 0); h=(.00115*bas+.00022*iz_)*kalin*(1 if d<2.6 else 0)
        for j in range(m_): a=math.pi*j/(m_-1); V.append(YL[i]+s_*math.cos(a)*w+n*(math.sin(a)*h-.00012))
    return np.array(V)
me=bpy.data.meshes.new('Gozyasi Damla'); F=[(i*m_+j,i*m_+j+1,(i+1)*m_+j+1,(i+1)*m_+j) for i in range(nn-1) for j in range(m_-1)]; me.from_pydata(sekil(0,.02).tolist(),[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(wm_); o=bpy.data.objects.new('Gozyasi Damla',me); YC.objects.link(o); o.visible_shadow=False
yer_=iz((159,0.),(176,0.),(181,1.),(186,9.),(190,14.),(197,18.),(203,29.),(208,37.),(216,40.),(240,41.)); mik=iz((159,.15),(170,.55),(179,1.),(240,.9)); o.shape_key_add(name='B',from_mix=False)
fs=list(range(159,241,2)); 
for i,f in enumerate(fs):
    k=o.shape_key_add(name=str(f),from_mix=False); k.data.foreach_set('co',sekil(yer_(f),mik(f)).astype(np.float32).ravel()); yaz_anim(me.shape_keys,f'key_blocks["{f}"].value',[0. if i else 1.,1.,0. if f<239 else 1.],[f-2,f,f+2])
mat_anim(o,[P.zincir('Head') for P in POZ],fr); goster(o,159,240)
