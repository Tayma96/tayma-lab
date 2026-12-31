"""sweater simulation on the real motion.  kumas.py -- A : shot 2 (grabbed at the right shoulder and pulled)   -- B : fall, floor, arms behind the back (+ settled shape for shot 4)
targets and colliders are computed in numpy (LBS), Blender only runs the cloth -> _kumas_A.npz / _kumas_B.npz (world positions per frame)"""
import bpy,sys,time,numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/baskin/'; sys.path.insert(0,D); sys.dont_write_bytecode=True
import hareket as hk, gor; from kemik import *
MOD=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=D+'taban.blend'); ob=bpy.data.objects['Kazak']; me=ob.data; n=len(me.vertices)
def get(c,p,k): a=np.empty(len(c)*k,np.float32); c.foreach_get(p,a); return a.reshape(-1,k).astype(float)
R0=get(me.shape_keys.key_blocks[0].data,'co',3); rib=np.empty(n,np.float32); me.attributes['kaburga'].data.foreach_get('value',rib); w=np.zeros((n,len(BN)))
gn=[g.name for g in ob.vertex_groups]
for v in me.vertices:
    for g in v.groups:
        if gn[g.group] in BN: w[v.index,BN.index(gn[g.group])]=g.weight
w/=np.maximum(w.sum(1,keepdims=True),1e-9); F=np.array([tuple(p.vertices) for p in me.polygons]); print('kazak',n,F.shape)
E=np.concatenate([F[:,[i,(i+1)%F.shape[1]]] for i in range(F.shape[1])]); se=np.sort(E,1); u,c=np.unique(se,axis=0,return_counts=True); be=u[c==1]; bnd=np.zeros(n,bool); bnd[be.ravel()]=True
aw=w[:,[i for i,b in enumerate(BN) if 'Arm' in b or 'Hand' in b]].sum(1); boyun=(R0[:,2]>1.40)&(aw<.6)&(rib>.4); manset=(aw>.5)&(rib>.4)&(R0[:,2]<1.36)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
Wn=W/W.sum(1,keepdims=True); LV,LT=gor.LV,gor.LT; hnd=Wn[LV][:,[i for i,b in enumerate(BN) if 'Hand' in b]].sum(1); ck=(CO[LV][:,2]<1.60)&(CO[LV][:,2]>(.70))|((hnd>.3)); cu=np.nonzero(ck)[0]; mp=-np.ones(len(LV),int); mp[cu]=np.arange(len(cu)); CT=mp[LT]; CT=CT[(CT>=0).all(1)]; CV=CO[LV[cu]]; CW=Wn[LV[cu]]
def deform(v,ww,Dm): M=np.einsum('vb,bij->vij',ww,Dm); return np.einsum('vij,vj->vi',M,np.c_[v,np.ones(len(v))])[:,:3]
def karis(P0,P1_,t): 
    Q=Poz(); Q.R={b:ara(P0.R[b],P1_.R[b],t) for b in P0.R}; Q.loc=P0.loc*(1-t)+P1_.loc*t; return Q
if MOD=='A': ilk,son,on=44,100,14
else: ilk,son,on=101,150,26
KARE=list(range(ilk-on,son+1))
def poz(f):
    if f>=ilk: return hk.goktug(f)
    if MOD=='A': return hk.goktug(f)
    a,b=hk.goktug(92),hk.goktug(101); t=np.clip((f-(ilk-on))/(on-4.),0,1); return karis(a,b,t*t*(3-2*t))
PZ={f:poz(f).fk() for f in KARE}; tgt={f:deform(R0,w,PZ[f]) for f in KARE}; car={f:deform(CV,CW,PZ[f]) for f in KARE}
pin=np.zeros(n); pin[manset]=1.; pin[boyun]=.10 if MOD=='A' else .30
if MOD=='A':
    P66=hk.goktug(66); V66=tgt[66]; q0=(P66.zincir('Spine2')@v3(-.105,.125,1.44,1))[:3]; d=np.linalg.norm(V66-q0,axis=1); yama=d<.060; pin[boyun&(R0[:,0]<.03)]=.03; pin[yama]=np.clip(1.25-d[yama]/.060,.3,1.); print('tutulan nokta',yama.sum())
    for f in KARE:
        if f<62: continue
        P,_=hk.P1(f); a=P.zincir('RightHand'); mid=P.zincir('RightHandMiddle1'); el=(mid@np.r_[H[I['RightHandMiddle1']],1])[:3]; pn=a[:3,:3]@HR['Right'][2]; av=el+pn*.030; t=np.clip((f-62)/5,0,1); t=t*t*(3-2*t)
        # the cloth is bunched into the fist: patch shrinks and turns with the hand
        V=tgt[f]; ce=(PZ[f][I['Spine2']]@np.r_[v3(-.105,.125,1.44),1])[:3]; off=V[yama]-ce; tgt[f]=V.copy(); tgt[f][yama]=V[yama]*(1-t)+(av+off*.42)*t
def mesh(nm,v,f): m=bpy.data.meshes.new(nm); m.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new(nm,m); sc.collection.objects.link(o); return o
def canlan(o,A,base):
    o.shape_key_add(name='B')
    for i,f in enumerate(KARE):
        k=o.shape_key_add(name=str(f),from_mix=False); k.data.foreach_set('co',A[f].astype(np.float32).ravel())
        for g,vv in ((i,0),(i+1,1),(i+2,0)): k.value=vv; k.keyframe_insert('value',frame=g)
    for a in o.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for q in a.keyframe_points: q.interpolation='LINEAR'
co=mesh('carp',car[KARE[0]],CT); un=mesh('kz',R0,F); canlan(co,car,CV); canlan(un,tgt,R0)
co.modifiers.new('c','COLLISION'); co.collision.thickness_outer=.0045; co.collision.thickness_inner=.03; co.collision.cloth_friction=9; co.collision.damping=.5
if MOD=='B':
    bpy.ops.mesh.primitive_cube_add(size=1); z=bpy.context.object; z.scale=(6,6,.2)
    for g,h in ((1,-.45),(on-2,-.10),(on,-.10)): z.location=(0,0,h); z.keyframe_insert('location',frame=g)
    z.modifiers.new('c','COLLISION'); z.collision.thickness_outer=.003; z.collision.cloth_friction=25
vp=un.vertex_groups.new(name='pin')
for i in np.nonzero(pin>0)[0]: vp.add([int(i)],float(pin[i]),'REPLACE')
cm=un.modifiers.new('cl','CLOTH'); s=cm.settings; s.quality=(9 if MOD=='A' else 7); s.mass=.28; s.tension_stiffness=9; s.compression_stiffness=6; s.shear_stiffness=3.5; s.bending_stiffness=.30; s.tension_damping=s.compression_damping=5; s.shear_damping=4; s.bending_damping=.5; s.air_damping=1.5; s.vertex_group_mass='pin'; s.pin_stiffness=1.
cs=cm.collision_settings; cs.distance_min=.0035; cs.collision_quality=3; cs.use_self_collision=True; cs.self_distance_min=.003; cs.self_friction=6; cm.point_cache.frame_end=len(KARE)+5
OUT=[]; t0=time.time()
for i,f in enumerate(KARE):
    sc.frame_set(i+1); ev=un.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V=get(ev.vertices,'co',3); OUT.append(V.astype(np.float32))
    if i%8==0: print(f,round(time.time()-t0,1),'uzaklik mm',round(float(np.median(np.linalg.norm(V-tgt[f],axis=1))*1000),1),round(float(np.linalg.norm(V-tgt[f],axis=1).max()*1000)),flush=True)
OUT=np.array(OUT); ek={}
if MOD=='B':       # settled shape back to rest pose of the last frame
    M=np.einsum('vb,bij->vij',w,PZ[son]); ek['rest4']=np.einsum('vij,vj->vi',np.linalg.inv(M),np.c_[OUT[-1],np.ones(n)])[:,:3]
np.savez(D+f'_kumas_{MOD}.npz',v=OUT[on:],ilk=ilk,F=F,**ek); print('KUMAS',MOD,OUT[on:].shape)
