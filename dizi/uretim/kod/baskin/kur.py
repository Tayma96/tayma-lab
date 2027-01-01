"""builds the scene: base (approved scene as rendered on the GPU machine) + policemen + motion -> baskin.blend.  Scene frame = 240 + shot frame, so smoke and rain simply run on."""
import bpy,sys,os,json,math,random,numpy as np
from mathutils import Matrix,Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/baskin/'; sys.path[:0]=[D,S+'/s1']; sys.dont_write_bytecode=True
import common as c, kemik as km, hareket as hk, yuz4, yuz
from kemik import *
bpy.ops.wm.open_mainfile(filepath=D+'taban.blend'); sc=bpy.context.scene; O=bpy.data.objects; OF=240; FR=range(1,241); sc.frame_set(240); sc.frame_start=241; sc.frame_end=480
YC=bpy.data.collections.new('BASKIN'); sc.collection.children.link(YC)
def fcs(o): return [k for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for k in b.fcurves] if o.animation_data and o.animation_data.action else []
def key(o,p,f,v): setattr(o,p,v); o.keyframe_insert(p,frame=f+OF)
def dogrusal(o):
    for k in fcs(o):
        for q in k.keyframe_points: q.interpolation='LINEAR'
def yaz_anim(idb,path,arr,frames,grup=''):          # fast keys: arr (n,k)
    arr=np.asarray(arr,float).reshape(len(frames),-1)
    if not idb.animation_data: idb.animation_data_create()
    ad=idb.animation_data
    if not ad.action: ad.action=bpy.data.actions.new('A_'+idb.name); 
    ac=ad.action
    if not ac.slots: s=ac.slots.new(idb.id_type,idb.name[:50])
    ad.action_slot=ac.slots[0]
    if not ac.layers: ac.layers.new('L').strips.new(type='KEYFRAME')
    cb=ac.layers[0].strips[0].channelbag(ac.slots[0],ensure=True); skaler=arr.shape[1]==1 and path.endswith(('value','strength','energy','focus_distance','_end','hide_render','spot_size'))
    for i in range(arr.shape[1]):
        fc=cb.fcurves.new(path,index=0 if skaler else i); fc.keyframe_points.add(len(frames)); co=np.stack([np.asarray(frames,float)+OF,arr[:,i]],1); fc.keyframe_points.foreach_set('co',co.ravel()); fc.keyframe_points.foreach_set('interpolation',[1]*len(frames)); fc.update()
def mat_anim(o,Ms,frames):
    L=[];Q=[];SS=[];pv=None
    for m in Ms:
        l,q,s=Matrix(np.asarray(m).tolist()).decompose()
        if pv is not None and q.dot(pv)<0: q=-q
        pv=q; L.append(l[:]);Q.append(q[:]);SS.append(s[:])
    o.rotation_mode='QUATERNION'; o.scale=SS[0]; yaz_anim(o,'location',L,frames); yaz_anim(o,'rotation_quaternion',Q,frames)
def sil(idb):
    if idb.animation_data: idb.animation_data_clear()
def goster(o,a,b):       # visible in shot frames a..b
    for f,v in ((0,a>1),(a,False),(b+1,True)):
        if f==0 and a<=1: continue
        o.hide_render=v; o.keyframe_insert('hide_render',frame=f+OF)
    for k in fcs(o):
        if k.data_path=='hide_render':
            for q in k.keyframe_points: q.interpolation='CONSTANT'
def T4(p,R=np.eye(3)): m=np.eye(4); m[:3,:3]=R; m[:3,3]=p; return m
# ------------------------------------------------------------- bones
HK=np.load(D+'_hareket.npz'); names=[str(x) for x in HK['names']]; fr=list(FR)
def kemikler(arm,B):
    sil(arm); bpy.context.view_layer.update()
    for i,b in enumerate(names):
        pb=arm.pose.bones[b]; pb.rotation_mode='QUATERNION'; Q=[];L=[];pv=None
        for f in range(240):
            l,q,_=Matrix(B[f,i].tolist()).decompose()
            if pv is not None and q.dot(pv)<0: q=-q
            pv=q; Q.append(q[:]); L.append(l[:])
        yaz_anim(arm,f'pose.bones["{b}"].rotation_quaternion',Q,fr)
        if b.endswith('Hips'): yaz_anim(arm,f'pose.bones["{b}"].location',L,fr)
        else: pb.location=(0,0,0)
arm=O['Gokturk_iskelet']; rest_arm=arm.data; kemikler(arm,HK['G'])
# ------------------------------------------------------------- face
T=yuz4.rol(D); ms=[o for o in O if o.type=='MESH' and o.data.shape_keys and any(k.name=='jawOpen' or k.name=='Nefes' or k.name=='Gozbebegi' for k in o.data.shape_keys.key_blocks)]
def eye(n):
    m=O[n].data; q=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',q); q=q.reshape(-1,3); C=(q[:770].min(0)+q[:770].max(0))/2; a=q[-72:].mean(0)-C; return C,a/np.linalg.norm(a)
EC={s:eye(n) for s,n in (('Left','Goz_sol'),('Right','Goz_sag'))}; FULL=dict(Out=2*np.arcsin(.0107/.029),In=2*np.arcsin(.0100/.029),Up=2*np.arcsin(.0082/.029),Down=2*np.arcsin(.0107/.029)); POZ=[hk.goktug(f) for f in FR]; look=[]
sak=yuz.goz_kacamak(9,1,200,1.2)
for f,P in zip(FR,POZ):
    Hd=P.zincir('Head'); s_=sak(f) if f<198 else sak(198)*0; d={}
    for s in ('Left','Right'):
        cc=(Hd@np.r_[EC[s][0],1])[:3]; q=nrm(Hd[:3,:3].T@(yuz4.bakis(f)-cc)); d[s]=rot((0,0,1),s_[0])@rot((1,0,0),s_[1])@q
    look.append(yuz.bakis_anahtar(d,{s:EC[s][1] for s in EC},FULL))
vals={ch:np.array([T.at(ch,f) for f in FR]) for ch in T.channels()}
for ch in vals:
    if ch not in ('Gozbebegi','Nefes','Yutkunma','Islak'): vals[ch]=np.clip(vals[ch],0,1)
for ch in look[0]: vals[ch]=np.array([l[ch] for l in look]).clip(0,1)
br=iz((1,1.),(20,.4),(44,1.),(58,1.2),(66,.2),(80,1.),(107,-.4),(116,.2),(122,1.),(128,.2),(134,1.),(141,0.),(148,.9),(155,.1),(163,1.),(169,.8),(176,1.2),(184,.8),(192,1.),(206,.1),(214,0.),(240,0.)); vals['Nefes']=np.array([br(f) for f in FR])
for o in ms:
    sk=o.data.shape_keys; sil(sk)
    for k in sk.key_blocks[1:]:
        if k.name in vals:
            v=vals[k.name]*(.62 if k.name.startswith('eyeLookDown') and not o.name.startswith('Goz') else 1); k.slider_min=-1; k.slider_max=2
            if np.ptp(v)<1e-5 and abs(v[0])<1e-5: k.value=0; continue
            yaz_anim(sk,f'key_blocks["{k.name}"].value',v,fr)
        else: k.value=0
for n in ('Gozyasi_sol','Gozyasi_sag'):
    o=O[n]; sil(o); md=o.modifiers['Islak']; yaz_anim(o,'modifiers["Islak"].strength',.00042*(vals['Islak']-.25),fr)
# ------------------------------------------------------------- policemen
with bpy.data.libraries.load(D+'polis.blend') as (a,b): b.collections=['POLIS']
PC=b.collections[0]; sc.collection.children.link(PC); TARA=json.load(open(D+'_fener.json')); GUN={}
for ad,olcek in (('P1',1.),('P2',1.045),('P3',.985)):
    kok=bpy.data.objects.new(ad+'_kok',None); PC.objects.link(kok); kok.scale=(olcek,)*3; ar=bpy.data.objects.new(ad+'_iskelet',rest_arm); PC.objects.link(ar); ar.parent=kok; ar.hide_render=True; kemikler(ar,HK[ad])
    for t in ('Uniforma','Yumusak','Techizat'): o=O[f'{ad}_{t}']; o.parent=kok; m=o.modifiers.new('Armature','ARMATURE'); m.object=ar; o.modifiers.move(len(o.modifiers)-1,0)
    g=O[ad+'_Silah']; g.parent=kok; mat_anim(g,HK[ad+'_silah'],fr); GUN[ad]=g
# ------------------------------------------------------------- torches
for n in ('Fener 0','Fener 1'): bpy.data.objects.remove(O[n])
def isin(ad,L,taban,kuv):      # visible beam: soft emission cone, thin and only dust-bright
    m=bpy.data.materials.get('Isin') or bpy.data.materials.new('Isin')
    if not m.node_tree or len(m.node_tree.nodes)<4:
        m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=lambda t,**k:(lambda q:([setattr(q,a,b) for a,b in k.items()],q)[1])(nt.nodes.new(t)); K=nt.links.new; out=N('ShaderNodeOutputMaterial'); ad_=N('ShaderNodeAddShader'); tr=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); em.inputs[0].default_value=(.75,.88,1,1); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; at=N('ShaderNodeAttribute',attribute_name='uzak'); geo=N('ShaderNodeNewGeometry'); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=4.; K(geo.outputs['Position'],nz.inputs['Vector'])
        def M(op,*a):
            q=N('ShaderNodeMath',operation=op)
            for i,x in enumerate(a):
                if isinstance(x,(int,float)): q.inputs[i].default_value=x
                else: K(x,q.inputs[i])
            return q.outputs[0]
        fac=M('POWER',M('SUBTRACT',1.,lw.outputs['Facing']),2.6); q=M('MULTIPLY',fac,at.outputs['Fac']); q=M('MULTIPLY',q,M('POWER',M('MULTIPLY',nz.outputs[0],1.6),2.2)); K(M('MULTIPLY',q,1.),em.inputs[1]); K(tr.outputs[0],ad_.inputs[0]); K(em.outputs[0],ad_.inputs[1]); K(ad_.outputs[0],out.inputs[0])
    V=[];F=[];A=[]; n=40; seg=26
    for i in range(seg+1):
        x=L*(i/seg)**1.6; r=.015+x*taban
        for j in range(n): t=2*math.pi*j/n; V.append((x,r*math.cos(t),r*math.sin(t))); A.append(kuv*(.10/(x+.10))**.95*(1-i/seg)**1.2)
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(seg) for j in range(n)]; me=bpy.data.meshes.new(ad); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.attributes.new('uzak','FLOAT','POINT').data.foreach_set('value',A); me.materials.append(m); o=bpy.data.objects.new(ad,me); YC.objects.link(o); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False; return o
def fener(ad,par,p,yn,e,aci,kuv,bone=None):
    l=bpy.data.lights.new('Fener '+ad,'SPOT'); l.spot_size=math.radians(aci); l.spot_blend=.6; l.shadow_soft_size=.016; l.color=(.86,.93,1.); l.energy=e; o=bpy.data.objects.new('Fener '+ad,l); YC.objects.link(o); k=isin('Isin '+ad,4.2,math.tan(math.radians(aci/2))*.62,kuv); M=Matrix.Translation(p)@Vector(yn).to_track_quat('X','Z').to_matrix().to_4x4(); ML=Matrix.Translation(p)@Vector(yn).to_track_quat('-Z','Y').to_matrix().to_4x4()
    for q,mm in ((o,ML),(k,M)):
        q.parent=par
        if bone: q.parent_type='BONE'; q.parent_bone=bone; pb=par.data.bones[bone]; q.matrix_parent_inverse=(pb.matrix_local@Matrix.Translation((0,pb.length,0))).inverted()
        q.matrix_basis=mm
    return o,k
fener('P2',GUN['P2'],(.412,0,-.030),(1,0,0),230,24,2.0); fener('P3',GUN['P3'],(.412,0,-.030),(1,0,0),230,24,2.2); fener('P1',O['P1_iskelet'],TARA['P1'],(-.25,-1,-.25),16,36,.40,'mixamorigHead')
k2=O['Isin P2'].copy(); k2.data=k2.data.copy(); k2.name='Isin P2b'; YC.objects.link(k2); at_=k2.data.attributes['uzak'].data; v_=np.empty(len(at_),np.float32); at_.foreach_get('value',v_); at_.foreach_set('value',v_*.38); goster(k2,101,130); goster(O['Isin P2'],1,100)
lm=bpy.data.materials.new('Mercek'); lm.use_nodes=True; ln=lm.node_tree; ln.nodes.clear(); le=ln.nodes.new('ShaderNodeEmission'); le.inputs[0].default_value=(.86,.94,1,1); le.inputs[1].default_value=170.; lo=ln.nodes.new('ShaderNodeOutputMaterial'); ln.links.new(le.outputs[0],lo.inputs[0])
for ad in ('P2','P3'):      # glowing front glass of the weapon light, seen only by the camera and in reflections
    me=bpy.data.meshes.new('Mercek '+ad); me.from_pydata([(0,.0125*math.cos(t*math.pi/12),.0125*math.sin(t*math.pi/12)) for t in range(24)],[],[tuple(range(24))]); me.materials.append(lm); o=bpy.data.objects.new('Mercek '+ad,me); YC.objects.link(o); o.parent=GUN[ad]; o.location=(.4125,0,-.030); o.visible_shadow=o.visible_diffuse=False
goster(O['Isin P1'],1,72); goster(O['Isin P3'],1,60)
pw=O['Isik Pencere']; pw.visible_transmission=False; sil(pw.data); yaz_anim(pw.data,'energy',[iz((1,33.),(44,33.),(45,36.),(100,36.),(101,40.),(158,40.),(159,30.),(240,24.))(f) for f in FR],fr)
# ------------------------------------------------------------- door, chair, table, box
for n in ('Kapi','Kilit Karsiligi'):
    for k in fcs(O[n]):
        for q in k.keyframe_points: q.co.x+=20; q.handle_left.x+=20; q.handle_right.x+=20
        k.update()
sn=O['Sandalye Gokturk']; b0=np.array(sn.matrix_world); piv=v3(0,.215,0); Ms=[]
kay=iz((1,0.),(22,0.),(44,.09),(66,.10),(72,.13),(88,.62),(94,.66)); yat=iz((1,0.),(69,0.),(75,9.),(81,36.),(87,88.),(89,84.5),(91,88.),(93,87.)); yanx=iz((1,0.),(70,0.),(90,.16)); dn=iz((1,0.),(70,0.),(92,14.))
for f in FR: Ms.append(T4(v3(yanx(f),kay(f),0))@T4(v3(b0[0,3],b0[1,3],0))@T4(piv)@T4(v3(0,0,0),rot((0,0,1),dn(f))@rot((1,0,0),-yat(f)))@T4(-piv)@T4(v3(0,0,0),b0[:3,:3]))
sil(sn); mat_anim(sn,Ms,fr)
itme=bpy.data.objects.new('Masa_itme',None); YC.objects.link(itme); mx=iz((1,v3(0,0,0)),(75,v3(0,0,0)),(78,v3(.020,-.030,.004)),(80,v3(.026,-.038,0)),(86,v3(.030,-.042,0)),(100,v3(.030,-.042,0)),(101,v3(-.012,-.042,0)),(240,v3(-.012,-.042,0))); yaz_anim(itme,'location',[mx(f) for f in FR],fr)
for o in bpy.data.collections['MASA'].objects:
    if o.parent is None and not o.name.startswith(('Bardak','Kutu')): w=o.matrix_world.copy(); o.parent=itme; o.matrix_parent_inverse=Matrix(); o.matrix_world=w
sb=O['Sandalye Bos']; m0_=np.array(sb.matrix_world); it=iz((1,0.),(28,0.),(32,1.),(240,1.)); sil(sb); mat_anim(sb,[T4(m0_[:3,3]+v3(-.012,.040,0)*it(f),rot((0,0,1),5*it(f))@m0_[:3,:3]) for f in FR],fr)
# soft things that press on the floor are flattened by it instead of sinking in
yb=bpy.data.node_groups.new('Yere Basma','GeometryNodeTree'); yb.is_modifier=True; yb.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); yb.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
nd=lambda t_:yb.nodes.new(t_); gi,go,sp,ps,sx,cx,mx_=nd('NodeGroupInput'),nd('NodeGroupOutput'),nd('GeometryNodeSetPosition'),nd('GeometryNodeInputPosition'),nd('ShaderNodeSeparateXYZ'),nd('ShaderNodeCombineXYZ'),nd('ShaderNodeMath'); mx_.operation='SMOOTH_MAX'; mx_.inputs[1].default_value=.003; mx_.inputs[2].default_value=.012
yk=yb.links.new; yk(gi.outputs[0],sp.inputs[0]); yk(ps.outputs[0],sx.inputs[0]); yk(sx.outputs[0],cx.inputs[0]); yk(sx.outputs[1],cx.inputs[1]); yk(sx.outputs[2],mx_.inputs[0]); yk(mx_.outputs[0],cx.inputs[2]); yk(cx.outputs[0],sp.inputs['Position']); yk(sp.outputs[0],go.inputs[0])
for n in ('Esofman','Coraplar','Kazak','P1_Uniforma','P1_Yumusak','P2_Uniforma','P2_Yumusak'):
    m=O[n].modifiers.new('Yer','NODES'); m.node_group=yb; i_=[q.type for q in O[n].modifiers].index('ARMATURE'); O[n].modifiers.move(len(O[n].modifiers)-1,i_+1); print(n,np.abs(np.array(O[n].matrix_world)-np.eye(4)).max().round(3),[q.type for q in O[n].modifiers])
for n,g in (('Kutu Taban',0),('Kutu Kapak',2)):
    o=O[n]; m0=np.array(o.matrix_world); Ms=[]; t=iz((1,0.),(27+g,0.),(30+g,.42),(35+g,.8),(43+g,1.)); hop=iz((1,0.),(27+g,0.),(30+g,.05 if g else .012),(34+g,0.),(36+g,.012 if g else 0),(38+g,0.))
    for f in FR: Ms.append(T4(m0[:3,3]+v3(-.20-.05*g,1.15+.12*g,0)*t(f)+[0,0,hop(f)],rot((0,0,1),(170-90*g)*t(f))@m0[:3,:3]))
    sil(o); mat_anim(o,Ms,fr)
# ------------------------------------------------------------- glass: tips, rolls, falls, breaks
bd=O['Bardak']
for q in list(bd.constraints): bd.constraints.remove(q)
R_=.0405; KIR=110; Ms=[]; yol=iz((1,v3(-.20,-.40)),(75,v3(-.20,-.40)),(78,v3(-.17,-.43)),(84,v3(-.02,-.505)),(92,v3(.24,-.61)),(101,v3(.585,-.735)))
for f in FR:
    dv=iz((1,0.),(75,0.),(80,60.),(82,90.),(240,90.))(f)
    if f<=101: xy=yol(f); z=.7403+.0*f+R_*math.sin(math.radians(dv)); don=float(np.linalg.norm(xy-v3(-.17,-.43)))/R_*57.3 if f>78 else 0; tl=0
    else: t=(f-101)/24.; xy=v3(.585,-.735)+v3(1.45,-.62)*t*1.; z=.7403+R_-.5*9.81*t*t-.05*t; don=260+(f-101)*22; tl=(f-101)*13
    e=nrm(v3(.94,-.35,0)); s_=nrm(np.cross(v3(0,0,1),e)); Rg=rot(s_,tl)@rot(np.cross(s_,v3(0,0,1))*-1,-dv)@rot((0,0,1),don); base=T4(np.r_[xy,max(z,.03)],Rg)@T4(v3(0,0,-.045*dv/90)); Ms.append(base)
mat_anim(bd,Ms,fr); 
for o in [bd]+[x for x in O if x.parent is bd]: goster(o,1,KIR-1)
O['Bardak Viski'].hide_render=False
for o in O:
    if o.name=='Bardak Viski': sil(o); goster(o,1,78)
GM=O['Bardak'].data.materials[0]; rnd=np.random.default_rng(3); vur=np.r_[v3(.585,-.735)+v3(1.45,-.62)*(9./24),0.]; print('BARDAK DUSER',vur)
def parcalar(col,ad,mt,shapes,v0,f0,sek=.32,surt=.45):       # small rigid bits, ballistic, one bounce, come to rest
    for i,((v,fc),p,vel) in enumerate(zip(shapes,*v0)):
        me=bpy.data.meshes.new(f'{ad} {i}'); me.from_pydata(np.asarray(v).tolist(),[],fc); me.materials.append(mt); o=bpy.data.objects.new(f'{ad} {i}',me); col.objects.link(o); p=np.array(p,float); vel=np.array(vel,float); ax=nrm(rnd.normal(0,1,3)); w=rnd.uniform(300,1400); R=rot(rnd.normal(0,1,3),rnd.uniform(0,360)); r=.004; M=[]; yatik=False; h=np.abs(np.asarray(v)).min(0)
        for f in range(f0-1,241):
            M.append(T4(p.copy(),R))
            for _ in range(4):
                dt=1/96.
                if not yatik:
                    vel[2]-=9.81*dt; p=p+vel*dt; R=rot(ax,w*dt)@R
                    if p[2]<r and vel[2]<0:
                        p[2]=r; vel=vel*[surt+.25,surt+.25,-sek*rnd.uniform(.5,1.2)]; w*=.5
                        if abs(vel[2])<.35:
                            yatik=True; k=np.argmin([np.ptp(np.asarray(v)[:,j]) for j in range(3)]); n=R[:,k]; ax2=np.cross(n,[0,0,1.*np.sign(n[2]+1e-9)]); 
                            if np.linalg.norm(ax2)>1e-4: R=rot(ax2,np.degrees(np.arcsin(min(1,np.linalg.norm(ax2)))))@R
                            q=(np.asarray(v)@R.T)[:,2].min(); p[2]=-q+.0008; vel[2]=0
                else: vel=vel*.90; p=p+vel*[1,1,0]*dt
        mat_anim(o,M,list(range(f0-1,241))); goster(o,f0,240) if f0>1 else None
sh=[];P0=[];V0=[]
na=11
for ring,(z0,z1) in enumerate(((0,.016),(.016,.05),(.05,.09))):
    a=0
    while a<360:
        da=rnd.uniform(20,55) if ring else 72; a1=min(360,a+da); r=.037; n=5; V=[]
        for k in range(n):
            t=math.radians(a+(a1-a)*k/(n-1)); j0,j1=rnd.uniform(-.006,.006,2)*(ring>0)
            for rr,zz in ((r,z0+j0),(r-.0028 if ring else .006,z0+j0),(r-.0028 if ring else .006,z1+j1),(r,z1+j1)): V.append((rr*math.cos(t),rr*math.sin(t),zz))
        F=[(k*4+m,k*4+(m+1)%4,(k+1)*4+(m+1)%4,(k+1)*4+m) for k in range(n-1) for m in range(4)]+[(0,1,2,3)[::-1],tuple((n-1)*4+m for m in range(4))]; V=np.array(V); ce=V.mean(0); sh.append((V-ce,F)); P0.append(vur+[ce[0],ce[2]-.045,abs(ce[1])+.012]); d=nrm(ce*[1,1,.3]+rnd.normal(0,.012,3)); V0.append(v3(.75,-.30,0)*rnd.uniform(.3,1.1)+d*[1,1,0]*rnd.uniform(.4,1.7)+[0,0,rnd.uniform(.5,2.3)]); a=a1
for i in range(26):
    V=rnd.normal(0,1,(5,3))*[.0035,.0035,.0012]; F=[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(1,4,3),(1,3,2)]; sh.append((V,F)); P0.append(vur+rnd.normal(0,.02,3)*[1,1,0]+[0,0,.01]); V0.append(v3(.7,-.3,0)*rnd.uniform(0,1)+rnd.normal(0,1.1,3)*[1,1,0]+[0,0,rnd.uniform(.6,2.8)])
parcalar(YC,'Cam',GM,sh,(P0,V0),KIR)
# whisky drops and puddle
vm=O['Bardak Viski'].data.materials[0]; sh=[];P0=[];V0=[]
import bmesh
def kure(r):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r); bm.verts.index_update(); v=np.array([q.co[:] for q in bm.verts])*[1,1,1.3]; f=[[q.index for q in p.verts] for p in bm.faces]; bm.free(); return v,f
for i in range(30): sh.append(kure(rnd.uniform(.0014,.0042))); P0.append(vur+[0,0,.02]); V0.append(v3(.8,-.3,0)*rnd.uniform(.2,1.4)+rnd.normal(0,.7,3)*[1,1,0]+[0,0,rnd.uniform(.6,2.4)])
parcalar(YC,'Viski Damla',vm,sh,(P0,V0),KIR,.05,.1)
# ------------------------------------------------------------- splinters + dust from the lock side of the door frame
wm=O['Kapi Kasasi'].data.materials[0]; sm=bpy.data.materials.new('Kiymik'); sm.use_nodes=True; sm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.27,.14,1); sm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8; sh=[];P0=[];V0=[]
for i in range(110):
    L=rnd.uniform(.02,.13)*(1 if i>14 else 1.9); w=L*rnd.uniform(.06,.16)+.0025; V=[(-L/2,-w,0),(-L/2*.8,w,.3*w),(-L/2*.9,0,w),(L/2,0,.2*w),(0,-w*1.2,w*.3),(0,w*1.1,-w*.4)]; F=[(0,4,2),(4,3,2),(2,3,1),(1,3,5),(0,1,5),(0,5,4),(4,5,3),(0,2,1)]; sh.append((V,F)); z=rnd.normal(1.2,.16) if i%4 else rnd.uniform(.9,1.75); P0.append(v3(-.80,-2.53,z)+rnd.normal(0,.03,3)+v3(-.1,.45,0)*rnd.uniform(0,1)); V0.append(v3(rnd.normal(-.25,.8),rnd.uniform(1.2,5.2),rnd.uniform(-.4,2.4)))
parcalar(YC,'Kiymik',sm,sh,(P0,V0),1)
def toz(ad,n,merk,yay,hiz,son,r0,r1):
    V=[];F=[];K=[[],[],[]]; 
    for i in range(n):
        v,f=kure(rnd.uniform(r0,r1)); p=np.array(merk)+rnd.normal(0,1,3)*yay; q=np.array(hiz)*rnd.uniform(.2,1.2)+rnd.normal(0,.35,3); b=len(V); V+=(v+p).tolist(); F+=[[a+b for a in t] for t in f]
        for j,(tt,g) in enumerate(((.35,.02),(.9,.08),(2.4,.25))): K[j]+=(v+np.maximum(p+q*(1-math.exp(-tt*2.2))/2.2*2+rnd.normal(0,.05,3)*tt-[0,0,g],[-9,-9,.003])).tolist()
    me=bpy.data.meshes.new(ad); me.from_pydata(V,[],F); m=bpy.data.materials.get('Toz') or bpy.data.materials.new('Toz'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.75,.72,.68,1); me.materials.append(m); o=bpy.data.objects.new(ad,me); YC.objects.link(o); o.visible_shadow=False; o.shape_key_add(name='B')
    fs=(son+8,son+22,son+58)
    for j in range(3):
        k=o.shape_key_add(name=str(j),from_mix=False); k.data.foreach_set('co',np.array(K[j],np.float32).ravel()); pr=son if j==0 else fs[j-1]
        for f_,vv in ((pr,0),(fs[j],1))+(((fs[j+1],0),) if j<2 else ()): k.value=vv; k.keyframe_insert('value',frame=f_+OF)
    dogrusal(o.data.shape_keys); return o
goster(toz('Toz Kapi',2200,(-.95,-2.45,1.25),(.22,.12,.45),(.05,1.9,.15),0,.0005,.0016),1,60); goster(toz('Toz Yer',260,(1.15,-.45,.02),(.28,.28,.01),(.05,-.05,.55),107,.0004,.0011),107,158)
# ------------------------------------------------------------- handcuffs on his wrists
def bilek(P,s): 
    p=P.j(s+'Hand'); a=nrm(p-P.j(s+'ForeArm')); return p-a*.004,a
for nm,s,oth in (('Kelepce_Sag','Right','Left'),('Kelepce_Sol','Left','Right')):
    Ms=[]
    for f,P in zip(FR,POZ):
        p,a=bilek(P,s); q,_=bilek(P,oth); x=nrm((q-p)-((q-p)@a)*a); G=np.stack([x,np.cross(a,x),a],1); m=T4(p+x*.004,G)
        if s=='Left' and f<146: t=iz((1,1.),(131,1.),(139,.55),(143,.06),(146,0.))(f); m=T4(p+x*.004+v3(0,0,.075)*t+(q-p)*.35*t,G@rot((0,1,0),40*t))
        Ms.append(m)
    o=O[nm]; mat_anim(o,Ms,fr); goster(o,131 if s=='Left' else 122,240)
Y_=[]
for f,P in zip(FR,POZ): (p,a),(q,b)=bilek(P,'Right'),bilek(P,'Left'); Y_.append((p,q))
for j in range(3):          # hinge links between the rings
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*.015,v.co.y*.0045,v.co.z*.011))) for v in bm.verts]; bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.0016,segments=2,affect='EDGES'); me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials['Celik']); o=bpy.data.objects.new(f'Kelepce Mafsal {j}',me); YC.objects.link(o); Ms=[]
    for (p,q) in Y_: x=nrm(q-p); L=np.linalg.norm(q-p); y=nrm(np.cross(v3(0,0,1),x)); t=.5+(j-1)*.17; Ms.append(T4(p+x*L*t,np.stack([x,y,np.cross(x,y)],1)@rot((1,0,0),35*(j-1))))
    mat_anim(o,Ms,fr); goster(o,146,240)
# ------------------------------------------------------------- lights for the cuts
def alan(ad,loc,tgt,e,sz,col,keys):
    l=bpy.data.lights.new(ad,'AREA'); l.size=sz; l.color=col; o=bpy.data.objects.new(ad,l); YC.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=o.visible_glossy=False; yaz_anim(l,'energy',[e*keys(f) for f in FR],fr); return o
pc=lambda *a:(lambda f:next((v for x,y,v in a if x<=f<=y),0.))
dl=O['Dolgu'].data; sil(dl); yaz_anim(dl,'energy',[2.8*pc((1,44,.6),(45,100,.55),(101,240,.35))(f) for f in FR],fr)
alan('Hol Isigi',(-1.35,-3.55,2.35),(-1.2,-2.9,.6),34,.5,(.62,.80,1.),pc((1,240,1.)))
alan('Dolgu Yuz2',(1.9,-1.3,1.9),(0,0,1.2),4.5,.9,(.42,.66,1.),pc((45,100,1.)))
alan('Dolgu Yer',(2.0,-1.35,.75),(1.1,-.4,.1),1.5,.6,(.42,.66,1.),pc((101,130,1.),(131,158,1.),(159,240,.7)))
alan('Goz Isigi',(1.96,-.80,.33),(1.13,-.62,.13),.60,.10,(.80,.90,1.),pc((159,240,1.))).visible_glossy=True       # small light that lives in his eye
json.dump({'goz':(POZ[239].zincir('Head')@np.r_[EC['Left'][0],1])[:3].tolist()},open(D+'_son.json','w'))
# police light creeping over his cheek in shot 4: the torch of the second man, from behind the table, plus a slow blue-white drift
l=bpy.data.lights.new('Isik Yanak','SPOT'); l.spot_size=math.radians(30); l.spot_blend=.8; l.shadow_soft_size=.05; l.color=(.86,.93,1.); o=bpy.data.objects.new('Isik Yanak',l); YC.objects.link(o); Ms=[]
g1,g2=gur(301,11,.06,3),gur(302,5,.012,3); hed=iz((101,v3(1.1,-.5,.15)),(130,v3(1.1,-.5,.15)),(131,v3(.72,.02,.32)),(158,v3(.72,.02,.32)),(159,v3(1.02,-.35,.15)),(170,v3(1.22,-.66,.17)),(182,v3(1.12,-.45,.2)),(196,v3(1.24,-.70,.16)),(210,v3(1.18,-.60,.18)),(240,v3(1.25,-.70,.17)))
for f in FR: p=(v3(2.02,-1.75,1.45) if f<131 else (v3(1.6,-.9,1.7) if f<159 else v3(1.99,-1.02,.72)))+g1(f)*[1,1,.6]; Ms.append(np.array(Matrix.Translation(p)@(Vector(hed(f)+g2(f))-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()))
mat_anim(o,Ms,fr); yaz_anim(l,'energy',[pc((101,130,60),(131,158,70),(159,240,40))(f)*(1+.10*gur(303,3,1.)(f)) for f in FR],fr)
# ------------------------------------------------------------- cameras
def kamera(ad,a,b,lens,pos,tgt,odak,fst,sars,seed,egik=lambda f:0.,el=lambda f:1.):       # egik = tilt in degrees, el = how much the hands shake at all
    cd=bpy.data.cameras.new('Kamera '+ad); o=bpy.data.objects.new('Kamera '+ad,cd); YC.objects.link(o); cd.lens=lens; cd.sensor_width=36; cd.clip_start=.01; cd.dof.use_dof=True; cd.dof.aperture_fstop=fst; Ms=[];F_=[]; n1,n2,n3=gur(seed,13,1.,3),gur(seed+1,4.5,1.,3),gur(seed+2,2.,1.,3)
    for f in range(a,b+1):
        h=sars(f); g_=el(f); p=pos(f)+(n1(f)*.006+n2(f)*.0022*(1+2*h)+n3(f)*.007*h)*g_; t=tgt(f)+(n1(f+50)*.008+n2(f+50)*.004*(1+2*h)+n3(f+50)*.022*h)*g_; M=Matrix.Translation(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(math.radians(float(n2(f+9)[0]*(.25+1.4*h)*g_+egik(f))),4,'Z'); Ms.append(np.array(M)); F_.append(max(.05,float((odak(f)-p)@np.array(M)[:3,:3]@v3(0,0,-1)) if False else float(np.dot(odak(f)-p,nrm(t-p)))))
    mat_anim(o,Ms,list(range(a,b+1))); yaz_anim(cd,'dof.focus_distance',F_,list(range(a,b+1))); m=sc.timeline_markers.new('Kamera '+ad,frame=a+OF); m.camera=o; return o
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
kf=lambda ad,b:(lambda f:np.array((hk.OYUNCU[ad][0](f)[0].j(b)))*hk.OYUNCU[ad][1]); hb=lambda b:(lambda f:POZ[f-1].j(b))
kamera('1',1,44,28,iz((1,v3(.18,1.30,1.38)),(44,v3(.12,1.22,1.42))),iz((1,v3(-.72,-2.6,1.12)),(30,v3(-.72,-2.6,1.12)),(44,v3(-.80,-2.6,1.20))),kf('P1','Head'),2.8,lambda f:math.exp(-(f-1)/4.)+.35*max(0,(f-34)/10),500,iz((1,-2.),(44,-4.5)))
goz=lambda f:(POZ[f-1].zincir('Head')@np.r_[EC['Left'][0],1])[:3]
kamera('2',45,100,32,iz((45,v3(1.62,-.74,1.28)),(70,v3(1.58,-.70,1.29)),(100,v3(1.72,-1.02,1.12))),iz((45,v3(.02,.06,1.26)),(70,v3(.02,.08,1.24)),(82,v3(.14,.12,1.22)),(91,v3(.42,.14,1.00)),(100,v3(.78,.02,.62))),goz,2.8,lambda f:.8*math.exp(-abs(f-59)/3.)+.9*math.exp(-max(0,f-75)/9.)*(f>=74),510,iz((45,4.5),(74,5.5),(100,8.5)))
kamera('3a',101,130,25,iz((101,v3(1.93,-1.42,.22)),(130,v3(1.90,-1.36,.20))),iz((101,v3(.90,-.18,.56)),(108,v3(.90,-.20,.44)),(130,v3(.92,-.22,.46))),hb('Head'),2.8,lambda f:1.2*math.exp(-abs(f-107)/3.),520,iz((101,-8.),(130,-5.)))
kamera('3b',131,158,42,iz((131,v3(1.08,-.66,.80)),(158,v3(1.05,-.60,.76))),iz((131,v3(.72,.02,.30)),(158,v3(.72,.03,.29))),hb('LeftHand'),2.8,lambda f:.5*math.exp(-abs(f-144)/2.),530,iz((131,4.),(158,3.)),lambda f:.7)
kamera('4',159,240,60,lambda f:v3(2.03,-.562,.135),iz((159,v3(1.17,-.585,.130)),(176,v3(1.185,-.612,.122)),(240,v3(1.185,-.612,.122))),goz,2.8,lambda f:0.,540,el=lambda f:max(0.,1-(f-159)/17.)**2)      # long lens, floor level; the hands come to rest, then the camera stands completely still
for n in ('Kamera C','Kamera G'): bpy.data.objects.remove(O[n])
for f_ in ('kumas_ekle.py','gozyasi.py'):
    if os.path.exists(D+f_): exec(compile(open(D+f_).read(),D+f_,'exec'),globals())
# bright lamps bloom a little, as on a real lens
def isilti():
    g=bpy.data.node_groups.new('Isilti','CompositorNodeTree'); g.interface.new_socket('Image',in_out='INPUT',socket_type='NodeSocketColor'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); a=g.nodes.new('NodeGroupInput'); b=g.nodes.new('NodeGroupOutput'); q=g.nodes.new('CompositorNodeGlare')
    for k_,v_ in (('Type','Bloom'),('Quality','High'),('Threshold',2.5),('Smoothness',.3),('Strength',.22),('Size',.55),('Maximum',30.)):
        try: q.inputs[k_].default_value=v_
        except Exception as e_: print('GLARE',k_,e_,[i.name for i in q.inputs])
    g.links.new(a.outputs[0],q.inputs['Image']); g.links.new(q.outputs[0],b.inputs[0]); sc.compositing_node_group=g; sc.render.use_compositing=True
isilti()
sc.view_settings.exposure=.3; sc.camera=O['Kamera 1']; sc.frame_set(241)
bpy.ops.wm.save_as_mainfile(filepath=D+'baskin.blend',compress=False); print('KURULDU',len(O))
