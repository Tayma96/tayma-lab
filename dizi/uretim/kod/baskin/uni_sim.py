"""uniform (jacket + trousers in one shell) : cut from the body, inflated, cloth-simulated from the standing pose into a running crouch -> _uni.npz (rest shape with real folds)"""
import bpy,sys,time,bmesh,numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/baskin/'; sys.path.insert(0,D); sys.dont_write_bytecode=True
import kemik as k; from kemik import *
N_=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 46
wsum=lambda *q:W[:,[i for i,n in enumerate(BN) if any(t in n for t in q)]].sum(1)
x,y,z=CO.T; hand=wsum('Hand'); arm_=wsum('Arm','Hand'); leg=wsum('Leg','Foot'); 
def alongarm():
    t=np.zeros(len(CO))
    for s in('Left','Right'):
        a,b=H[I[s+'ForeArm']],H[I[s+'Hand']]; d=b-a; q=((CO-a)@d)/(d@d); m=(x>0)==(s=='Left'); t[m]=q[m]
    return t
ta=alongarm(); neck=z-(1.500+(y+.06)*.40); keep=(z>.150)&((neck<0)|(np.abs(x)>.15))&(hand<.4)&~((arm_>.5)&(ta>.93))&(wsum('Foot','Toe')<.6)
def compact(keep):
    t=TRI[keep[TRI].all(1)]; u,inv=np.unique(t,return_inverse=True); return u,inv.reshape(-1,3)
idx,F=compact(keep)
# largest shell
par=np.arange(len(idx))
def lab(F,n):
    l=np.arange(n)
    while True:
        m=l[F].min(1); q=l.copy(); [np.minimum.at(q,F[:,j],m) for j in range(3)]
        if (q==l).all(): return l
        l=q
l=lab(F,len(idx)); big=np.bincount(l).argmax(); m=np.zeros(len(CO),bool); m[idx[l==big]]=True; idx,F=compact(m); n=len(idx); P=CO[idx]; w=W[idx]; w=w/w.sum(1,keepdims=True); print('uniforma',n,len(F))
E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); e2=np.r_[E,E[:,::-1]]; dg=np.bincount(e2[:,0],minlength=n)
lap=lambda v,la=.5:v+la*(np.stack([np.bincount(e2[:,0],v[e2[:,1],i],n) for i in range(3)],1)/dg[:,None]-v)
def nor(v):
    f=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); r=np.zeros_like(v); [np.add.at(r,F[:,j],f) for j in range(3)]; return r/np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-12)
NB=nor(P); Q=P.copy()
for _ in range(26): Q=lap(Q); d=((Q-P)*NB).sum(1); Q+=NB*np.maximum(0,-d)[:,None]
nn=nor(Q); 
for _ in range(6): nn=lap(nn)
nn/=np.linalg.norm(nn,axis=1,keepdims=True); trz=P[:,2]<.93; Q=Q+nn*np.where(trz,.013,.011)[:,None]
# ends: waist, cuffs, trouser ends, collar stay put; vest area too
aw,tt=arm_[idx],ta[idx]; pin=np.clip((P[:,2]-1.43)/.05,0,1)*(aw<.5); pin=np.maximum(pin,np.exp(-((P[:,2]-.965)/.022)**2)*(aw<.3)); pin=np.maximum(pin,np.clip((tt-.80)/.08,0,1)*(aw>.5)); pin=np.maximum(pin,np.clip((.215-P[:,2])/.04,0,1)); pin=np.maximum(pin,.75*((P[:,2]>1.10)&(P[:,2]<1.40)&(aw<.25)))
shr=-np.where(aw>.5,.13,np.where(trz,.12+.05*np.exp(-((P[:,2]-.42)/.12)**2),.05)); shr[pin>.9]=.0
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def pose(t): 
    A=coz(v3(0,0,.92),np.eye(3),np.eye(3),np.eye(3)) if False else None
B1=coz(v3(0,0,.79),yon((0,-.3,1),(0,-1,0)),yon((0,-.5,1),(-.1,-1,0)),yon((0,-.2,1),(0,-1,0)),dict(Left=dict(w=v3(.05,-.62,1.13),pole=v3(.6,.2,-1),hd=v3(0,-1,.2),ha=v3(-.8,0,1)),Right=dict(w=v3(-.12,-.36,1.15),pole=v3(-.9,.1,-1),hd=v3(.1,-1,0),ha=v3(.4,0,1))),dict(Left=dict(w=v3(.13,-.40,.11),pole=v3(.1,-1,0),toe=v3(.1,-1,0),up=v3(0,0,1)),Right=dict(w=v3(-.13,.34,.18),pole=v3(-.1,-1,0),toe=v3(0,-.8,-.6),up=v3(0,-.6,.8))))
R1={b:aa(r) for b,r in B1.R.items()}; loc1=B1.loc.copy()
F0,F1=3,30
def at(f):
    t=np.clip((f-F0)/(F1-F0),0,1); t=t*t*(3-2*t); Pz=Poz(); Pz.R={b:rot(a,g*t) for b,(a,g) in R1.items()}; Pz.loc=loc1*t; return Pz.fk()
def deform(v,ww,D): M=np.einsum('vb,bij->vij',ww,D); return np.einsum('vij,vj->vi',M,np.c_[v,np.ones(len(v))])[:,:3]
# collider: reduced body with per-frame positions
import gor; LV,LT=gor.LV,gor.LT; ck=(CO[LV][:,2]<1.56); cu=np.nonzero(ck)[0]; mp=-np.ones(len(LV),int); mp[cu]=np.arange(len(cu)); CT=mp[LT]; CT=CT[(CT>=0).all(1)]; CV=CO[LV[cu]]; CW=W[LV[cu]]/W[LV[cu]].sum(1,keepdims=True)
def mesh(nm,v,f): me=bpy.data.meshes.new(nm); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); return o
co=mesh('carp',CV,CT); un=mesh('uni',Q,F)
for ob,v,ww in ((co,CV,CW),(un,Q,w)):
    ob.shape_key_add(name='B'); 
    for f in range(F0,F1+1,3):
        kb=ob.shape_key_add(name=str(f),from_mix=False); kb.data.foreach_set('co',deform(v,ww,at(f)).astype(np.float32).ravel())
        for g,vv in ((f-3,0),(f,1),(f+3,0 if f<F1 else 1)): kb.value=vv; kb.keyframe_insert('value',frame=g)
    for a in ob.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for q in a.keyframe_points: q.interpolation='LINEAR'
co.modifiers.new('c','COLLISION'); co.collision.thickness_outer=.003; co.collision.thickness_inner=.02; co.collision.cloth_friction=10
vs=un.vertex_groups.new(name='sh'); vp=un.vertex_groups.new(name='pin'); a,b=float(shr.min()),float(shr.max())
for i in range(n): vs.add([i],float((shr[i]-a)/(b-a)),'REPLACE'); vp.add([i],float(np.clip(pin[i],0,1)),'REPLACE')
cm=un.modifiers.new('cl','CLOTH'); s=cm.settings; s.quality=5; s.mass=.3; s.tension_stiffness=20; s.compression_stiffness=14; s.shear_stiffness=8; s.bending_stiffness=.9; s.tension_damping=s.compression_damping=8; s.shear_damping=6; s.bending_damping=.6; s.air_damping=2.5; s.vertex_group_mass='pin'; s.pin_stiffness=1.; s.vertex_group_shrink='sh'; s.shrink_min=a; s.shrink_max=b
cs=cm.collision_settings; cs.distance_min=.003; cs.collision_quality=2; cs.use_self_collision=False; cm.point_cache.frame_end=N_+5
t0=time.time()
for f in range(1,N_+1):
    sc.frame_set(f)
    if f%6==0: print(f,round(time.time()-t0,1),flush=True)
    if time.time()-t0>420: print('kesildi',f); break
ev=un.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V=np.empty(n*3); ev.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.einsum('vb,bij->vij',w,at(F1)); R_=np.einsum('vij,vj->vi',np.linalg.inv(M),np.c_[lap(V,.25),np.ones(n)])[:,:3]; dd=np.linalg.norm(R_-Q,axis=1); print('fark mm',np.median(dd)*1000,dd.max()*1000)
bad=dd>.07; R_[bad]=Q[bad]; np.savez(D+'_uni.npz',v=R_,F=F,W=w.astype(np.float32),ust=~trz,Q=Q)
