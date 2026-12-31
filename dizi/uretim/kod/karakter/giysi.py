"""adim 3: clothes.  giysi.py kazak|esofman : cloth simulation from the standing pose into the chair -> _<ad>.npz (posed + unposed shape, weights, uv)"""
import bpy,sys,json,time,bmesh,numpy as np
from mathutils import Matrix,Quaternion
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/gokturk/'; W_=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=D+'_1.blend'); arm=bpy.data.objects['Skeleton']; body=bpy.data.objects['Vucut_carpisma']
for o in list(bpy.data.objects):
    if o not in (arm,body,arm.parent): bpy.data.objects.remove(o)
def get(c,p,n): a=np.empty(len(c)*n); c.foreach_get(p,a); return a.reshape(-1,n)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nr(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
me=body.data; CO=get(me.vertices,'co',3); nv=len(CO); names=[g.name.replace('mixamorig','') for g in body.vertex_groups]; Wt=np.zeros((nv,len(names)))
for v in me.vertices:
    for g in v.groups: Wt[v.index,g.group]=g.weight
Wt/=Wt.sum(1,keepdims=True)
def wsum(*k): return Wt[:,[i for i,n in enumerate(names) if any(q in n for q in k)]].sum(1)
R={b.name.replace('mixamorig',''):np.array(b.head_local) for b in arm.data.bones}
x,y,z=CO.T; ax=np.abs(x); armw=wsum('Arm','Hand')
# distance along the arm, 0 at the shoulder joint, 1 at the elbow, 2 at the wrist
t=np.zeros(nv); rad=np.zeros(nv); ang=np.zeros(nv); best=np.full(nv,9.)
for s in ('Left','Right'):
    P=[R[s+'Arm'],R[s+'ForeArm'],R[s+'Hand']]
    for i in (0,1):
        d=P[i+1]-P[i]; q=((CO-P[i])@d)/(d@d); qc=np.clip(q,-.6 if i==0 else 0,1.6 if i==1 else 1); r=CO-P[i]-qc[:,None]*d; l=np.linalg.norm(r,axis=1); e1=nr(np.cross(d,[0,1,0])); e2=nr(np.cross(d,e1)); m=(l<best)&((x>0)==(s=='Left'))
        best[m]=l[m]; t[m]=(i+qc)[m]; rad[m]=l[m]; ang[m]=np.arctan2(r@e1,r@e2)[m]
neck=z-(1.512+(y+.06)*.36)-.006*np.sin(x*30+.8)      # 0 on the stretched collar line
if W_=='kazak':
    CUFF=1.58; keep=(z>.885)&((neck<0)|(ax>.15))&(wsum('Leg','Foot')<.80)&(wsum('Hand')<.05)&~((armw>.5)&(t>CUFF)); keep&=~((armw>.35)&(armw<=.5)&(z<1.2)); off=.0085; smooth=14
else:
    keep=(z<.985)&(z>.105)&(armw<.3)&(wsum('Hand')<.05); off=.0065; smooth=10
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
src=bm.verts.layers.int.new('src')
for v in bm.verts: v[src]=v.index
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS')
# keep the largest shell only, trim loose teeth on the border
def biggest():
    bm.verts.index_update(); seen=set(); parts=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); c=[]
        while st:
            u=st.pop(); c.append(u)
            for e in u.link_edges:
                w=e.other_vert(u)
                if w not in seen: seen.add(w); st.append(w)
        parts.append(c)
    parts.sort(key=len,reverse=True)
    if len(parts)>1: bmesh.ops.delete(bm,geom=[v for c in parts[1:] for v in c],context='VERTS')
for _ in range(3):
    biggest(); bd=[v for v in bm.verts if v.is_boundary and len(v.link_faces)<=2]; bmesh.ops.delete(bm,geom=bd,context='VERTS')
biggest(); [bm.verts.layers.deform.remove(l_) for l_ in list(bm.verts.layers.deform.values())]; g=bpy.data.meshes.new(W_); bm.to_mesh(g); bm.free(); n=len(g.vertices); idx=np.empty(n,int); g.attributes['src'].data.foreach_get('value',idx); print(W_,'verts',n,'faces',len(g.polygons))
for a in [a.name for a in g.attributes if a.name not in ('position','.edge_verts','.corner_vert','.corner_edge','src','sharp_face')]:
    try: g.attributes.remove(g.attributes[a])
    except Exception: pass
P=CO[idx]; e=np.empty(len(g.edges)*2,int); g.edges.foreach_get('vertices',e); e=e.reshape(-1,2); deg=np.bincount(e.ravel(),minlength=n)
F=np.array([tuple(p.vertices) for p in g.polygons]); fe=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,c=np.unique(fe,axis=0,return_counts=True); be=u[c==1]; bnd=np.zeros(n,bool); bnd[be.ravel()]=True
def lap(v,k,lam=.5,free=None):
    for _ in range(k):
        m=np.stack([np.bincount(e[:,0],v[e[:,1],i],n)+np.bincount(e[:,1],v[e[:,0],i],n) for i in range(v.shape[1])],1)/deg[:,None]; q=v+lam*(m-v); v=q if free is None else np.where(free[:,None],q,v)
    return v
def border(v,k):    # smooth the border lines along themselves
    db=np.maximum(np.bincount(be.ravel(),minlength=n),1)
    for _ in range(k):
        m=np.stack([np.bincount(be[:,0],v[be[:,1],i],n)+np.bincount(be[:,1],v[be[:,0],i],n) for i in range(3)],1)/db[:,None]; v=np.where(bnd[:,None],.5*v+.5*m,v)
    return v
def normals(v): 
    fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); r=np.zeros_like(v); [np.add.at(r,F[:,j],fn) for j in range(3)]; return nr(r)
NB=np.empty(nv*3); me.vertices.foreach_get('normal',NB); NB=NB.reshape(-1,3)[idx]
Q=border(P,40); 
for _ in range(smooth):
    Q=lap(Q,1,.5,~bnd); d=((Q-P)*NB).sum(1); Q=Q+NB*np.maximum(0,-d)[:,None]      # smoothing may only bridge hollows, never cut into the body
nn=nr(lap(normals(Q),4)); Q=Q+nn*off
ti,aw=t[idx],armw[idx]; bdist=np.full(n,9.); 
# distance from the border, by relaxing along edges
bdist[bnd]=0; ln=np.linalg.norm(Q[e[:,0]]-Q[e[:,1]],axis=1)
for _ in range(14): np.minimum.at(bdist,e[:,0],bdist[e[:,1]]+ln); np.minimum.at(bdist,e[:,1],bdist[e[:,0]]+ln)
bdist=lap(bdist[:,None],2)[:,0]
if W_=='kazak':
    isneck=(Q[:,2]>1.42)&(aw<.6); iscuff=(aw>.5)&(ti>1.2); ishem=Q[:,2]<1.0; ribw=np.where(isneck,.022,np.where(iscuff,.045,np.where(ishem,.05,0)))
    rib=1-ss(bdist,ribw*.92,ribw*1.08); grow=.05+.10*ss(ti,.3,1.)*(aw>.5)+.12*ss(ti,1.05,1.35)*(aw>.5)+.05*(1-ss(Q[:,2],1.02,1.25))*(aw<.5); shr=np.where(rib>.5,np.where(isneck,-.02,.07),-grow)
    pin=np.where(isneck,1-ss(bdist,.004,.030),0)*1.+np.where(iscuff,.35+.65*(1-ss(bdist,.022,.040)),0)
else:
    lo=Q[:,2]<.2; hi=Q[:,2]>.93; rib=1-ss(bdist,.03,.034); shr=np.where(rib>.5,.04,-.07-.05*np.exp(-((Q[:,2]-.49)/.08)**2)); pin=np.where(hi,1-ss(bdist,.01,.05),0)+np.where(lo,1-ss(bdist,.01,.03),0)*.9
# knit coordinates in metres per face corner
xx,yy,zz=P.T; ys=.012; th=np.arctan2(zz-1.38,np.abs(yy-ys)); vb=np.where(zz>1.38,1.38+.115*np.clip(th,0,3),zz); a0=np.arctan2(xx,-(yy-ys)); k=ss(zz,1.33,1.43)
body_uv=lambda f:None
sl=(aw[F].mean(1)>.62) if W_=='kazak' else np.zeros(len(F),bool); legs=(W_!='kazak')
UV=np.zeros((len(F),3,2)); fr=(yy[F].mean(1)<ys); A=a0[F]; A=np.where((A-A[:,:1])>np.pi,A-2*np.pi,np.where((A-A[:,:1])<-np.pi,A+2*np.pi,A)); 
K=k[F]; ut=A*.165; ux=np.where(fr[:,None],xx[F],np.sign(A[:,:1])*np.pi*.165-xx[F])*1.12; UV[...,0]=ut*(1-K)+ux*K; UV[...,1]=vb[F]
la=ang[idx][F]; la=np.where((la-la[:,:1])>np.pi,la-2*np.pi,np.where((la-la[:,:1])<-np.pi,la+2*np.pi,la)); UV[sl,:,0]=la[sl]*.052+3; UV[sl,:,1]=ti[F][sl]*.28+5
# ---- simulation
body.name='carp'; m=body.modifiers; md=body.modifiers.new('dec','DECIMATE'); md.ratio=.35; bpy.context.view_layer.objects.active=body
bpy.ops.object.modifier_move_to_index(modifier='dec',index=0); bpy.ops.object.modifier_apply(modifier='dec')
if W_=='kazak': pass
bm=bmesh.new(); bm.from_mesh(body.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>1.60 or (W_=='kazak' and v.co.z<.62 and abs(v.co.x)<.3) or (W_!='kazak' and v.co.z>1.15)],context='VERTS'); bm.to_mesh(body.data); bm.free(); print('collider',len(body.data.vertices))
c=body.modifiers.new('c','COLLISION'); body.collision.thickness_outer=.0035; body.collision.thickness_inner=.02; body.collision.cloth_friction=12; body.collision.damping=.4
sc=bpy.context.scene; pose=json.load(open(D+'_poz.json')); F0,F1,F2=3,34,int(54)
via=json.load(open(D+'_poz_ara.json')); FV=22
for bn in pose:
    pb=arm.pose.bones[bn]; pb.rotation_mode='QUATERNION'; prev=Quaternion()
    for fr,mm in ((F0,None),(FV,via[bn]),(F1,pose[bn])):
        l,q=((0,0,0),Quaternion()) if mm is None else Matrix(mm).decompose()[:2]
        if q.dot(prev)<0: q=-q
        prev=q; pb.rotation_quaternion=q; pb.location=l; pb.keyframe_insert('rotation_quaternion',frame=fr); pb.keyframe_insert('location',frame=fr)
if W_=='kazak':     # the table rises to its place at the end
    bpy.ops.mesh.primitive_cube_add(size=1); T=bpy.context.object; T.scale=(1.1,.75,.10); T.location=(0,-.575,.60); T.keyframe_insert('location',frame=28); T.location=(0,-.575,.69); T.keyframe_insert('location',frame=38); T.modifiers.new('c','COLLISION'); T.collision.thickness_outer=.002
ob=bpy.data.objects.new(W_,g); sc.collection.objects.link(ob); g.vertices.foreach_set('co',Q.astype(np.float32).ravel()); g.update()
gn=[names[i] for i in range(len(names))]; WG=Wt[idx]
for i,nm in enumerate(names):
    vv=np.nonzero(WG[:,i]>1e-4)[0]
    if len(vv):
        vg=ob.vertex_groups.new(name='mixamorig'+nm)
        for v in vv: vg.add([int(v)],float(WG[v,i]),'REPLACE')
smin,smax=float(shr.min()),float(shr.max()); vs=ob.vertex_groups.new(name='sh'); vp=ob.vertex_groups.new(name='pin')
for v in range(n): vs.add([v],float((shr[v]-smin)/(smax-smin)),'REPLACE'); vp.add([v],float(np.clip(pin[v],0,1)),'REPLACE')
ob.modifiers.new('a','ARMATURE').object=arm; cm=ob.modifiers.new('cl','CLOTH'); s=cm.settings; s.quality=7; s.mass=.25 if W_=='kazak' else .2; s.tension_stiffness=12; s.compression_stiffness=9; s.shear_stiffness=5; s.bending_stiffness=.35 if W_=='kazak' else .2; s.tension_damping=6; s.compression_damping=6; s.shear_damping=5; s.bending_damping=.5; s.air_damping=2.
s.vertex_group_mass='pin'; s.pin_stiffness=1.; s.vertex_group_shrink='sh'; s.shrink_min=smin; s.shrink_max=smax
cs=cm.collision_settings; cs.distance_min=.0035; cs.collision_quality=3; cs.use_self_collision=True; cs.self_distance_min=.003; cs.self_friction=8; cm.point_cache.frame_end=F2+5
t0=time.time()
for f in range(1,(int(sys.argv[-2]) if sys.argv[-2].isdigit() else F2)+1):
    sc.frame_set(f)
    if f%4==0:
        q=get(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices,'co',3); dm=np.array([np.array(arm.pose.bones['mixamorig'+nm].matrix@arm.data.bones['mixamorig'+nm].matrix_local.inverted()) if 'mixamorig'+nm in arm.pose.bones else np.eye(4) for nm in names]); lb=(np.einsum('vb,bij->vij',WG,dm)@np.c_[Q,np.ones(n)][...,None])[:,:3,0]
        print(f,round(time.time()-t0,1),[(q[c].mean(0).round(2).tolist(),lb[c].mean(0).round(2).tolist()) for c in ((bdist<.02)&(aw>.5)&(Q[:,0]>0),(bdist<.02)&(aw>.5)&(Q[:,0]<0))] if W_=='kazak' else '',flush=True)
    if time.time()-t0>200: print('stopped at',f); break
ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); V=get(ev.data.vertices,'co',3) if len(ev.data.vertices)==n else None
dm=np.array([np.array(arm.pose.bones['mixamorig'+nm].matrix@arm.data.bones['mixamorig'+nm].matrix_local.inverted()) if 'mixamorig'+nm in arm.pose.bones else np.eye(4) for nm in names])
MM=np.einsum('vb,bij->vij',WG,dm); lbs=(MM@np.c_[Q,np.ones(n)][...,None])[:,:3,0]; print('moved from skinning mm: median',np.median(np.linalg.norm(V-lbs,axis=1))*1000,'max',np.linalg.norm(V-lbs,axis=1).max()*1000)
# relax single spikes only
V2=lap(V,1,.35); rest=(np.linalg.inv(MM)@np.c_[V2,np.ones(n)][...,None])[:,:3,0]
np.savez(D+f'_{W_}.npz',posed=V2,rest=rest,F=F,W=WG,names=['mixamorig'+q for q in names],uv=UV,rib=rib,bdist=bdist,lbs=lbs)
