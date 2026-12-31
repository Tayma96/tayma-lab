"""tear on the right cheek: height field glued to the skin -> yas.npz (world positions per frame)"""
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
S='/tmp/claude-0/s/112814600807/scratchpad'; A=S+'/s1/acilis/'; bpy.ops.wm.open_mainfile(filepath=A+'g/gokturk.blend')
k=bpy.data.objects['Kafa']; arm=bpy.data.objects['Gokturk_iskelet']; sc=bpy.context.scene
for o in bpy.data.objects:
    if o not in (k,arm): o.hide_viewport=True; [setattr(m,'show_viewport',False) for m in o.modifiers]
def ev():
    dg=bpy.context.evaluated_depsgraph_get(); e=k.evaluated_get(dg); me=e.to_mesh(); q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',q); me.calc_loop_triangles()
    t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); e.to_mesh_clear(); return q.reshape(-1,3).astype(float),t.reshape(-1,3)
act=k.data.shape_keys; arm.data.pose_position='REST'; act.animation_data.action and None
mute=[(b,b.mute) for b in act.key_blocks]; [setattr(b,'mute',True) for b in act.key_blocks]; sc.frame_set(1); V0,TR=ev(); [setattr(b,'mute',m) for b,m in mute]; arm.data.pose_position='POSE'
bvh=BVHTree.FromPolygons([tuple(v) for v in V0],[tuple(int(i) for i in t) for t in TR])
Pz=np.array([1.6880,1.683,1.675,1.662,1.648,1.634,1.620,1.606,1.594]); Px=-np.array([.0352,.0360,.0374,.0392,.0398,.0386,.0362,.0338,.0325])
z=np.linspace(Pz[0],Pz[-1],420); x=np.interp(-z,-Pz,Px); ker=np.hanning(41); ker/=ker.sum(); x=np.convolve(np.pad(x,20,'edge'),ker,'valid'); x+=.00035*np.sin(z*420)+.0002*np.sin(z*977+1.)
C=np.array([bvh.ray_cast((a,-.3,b),(0,1,0))[0][:] for a,b in zip(x,z)]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; L=s[-1]; NU=19; U=np.linspace(-.0025,.0025,NU)
tan=np.gradient(C,axis=0); tan/=np.linalg.norm(tan,axis=1)[:,None]; tri=np.empty((len(C),NU),int); W=np.empty((len(C),NU,3))
for i in range(len(C)):
    n=np.array(bvh.find_nearest(C[i])[1][:]); n*=-np.sign(n[1]) if n[1]>0 else 1; b=np.cross(tan[i],n); b/=np.linalg.norm(b)
    for j,u in enumerate(U):
        p,_,t,_=bvh.find_nearest(C[i]+b*u); a,bb,c=V0[TR[t]]; p=np.array(p); T=np.linalg.lstsq(np.stack([bb-a,c-a],1),p-a,rcond=None)[0]; tri[i,j]=t; W[i,j]=(1-T.sum(),T[0],T[1])
# head of the drop along the path (m): gathers on the lid, spills, runs, catches on the cheek, runs on
F0,F1=150,216; fr=np.arange(F0,F1+1); kf=[(150,.0010),(178,.0016),(183,.0050),(188,.0170),(192,.0300),(195,.0375),(200,.0395),(203,.0425),(207,.0590),(211,.0740),(216,min(L-.004,.0860))]
from numpy import interp
head=interp(fr,*zip(*kf)); head=np.convolve(np.pad(head,2,'edge'),[.1,.2,.4,.2,.1],'valid'); size=interp(fr,[150,166,178,184,200,216],[0,.45,.9,1.,.92,.74]); rng=np.random.default_rng(4)
wv=interp(s,np.linspace(0,L,60),1+.28*rng.normal(size=60)); br=interp(s,np.linspace(0,L,90),rng.random(90)); OUT=[]
for f,h0,g in zip(fr,head,size):
    sc.frame_set(int(f)); V,_=ev(); a,b,c=(V[TR[tri][...,i]] for i in range(3)); P=a*W[...,:1]+b*W[...,1:2]+c*W[...,2:]
    n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n/=np.linalg.norm(n,axis=2)[...,None]
    if f==F0: sg=np.sign((n@np.array([0,-1.,0])).mean())
    n=n*sg; d=(s-h0)[:,None]; lw=np.where(d>0,.0018,.0040)*g+1e-6; ww=(.00168*np.where(d>0,1,np.clip(1+d/.009,.35,1)))*g+1e-6
    r2=(d/lw)**2+(U[None]/ww)**2; drop=.00115*g*np.sqrt(np.clip(1-r2,0,1))
    age=np.clip((h0-s)/.05,0,1)[:,None]; hw=.00095*wv[:,None]*(1-.35*age); film=.00018*(1-.45*age)*np.sqrt(np.clip(1-(U[None]/hw)**2,0,1))*(s[:,None]<h0)*np.where(br[:,None]>.10+.22*age,1,.0)*min(1,max(0,(f-178)/4))
    H=np.maximum(drop,film); H=np.where(H>2e-6,H+.00003,-.00025); OUT.append((P+n*H[...,None]).astype(np.float32))
np.savez_compressed(A+'yas.npz',P=np.array(OUT),fr=fr,L=L); print('YAS',np.array(OUT).shape,'L',round(L,4),'head',head[::8].round(4),'sign',sg,'tip216',C[np.searchsorted(s,head[-1])].round(3))
