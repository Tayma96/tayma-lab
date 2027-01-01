"""adim 1: skin + rig + shape keys alive.  h1.blend -> _1.blend (rest pose) + _rig.npz for the numpy pose solver"""
import bpy, sys, bmesh, json, numpy as np
from mathutils import Matrix, Vector
sys.dont_write_bytecode=True
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/gokturk/'
sys.path[:0]=[S+'/a1',S+'/a2']
import relief, tone
bpy.ops.wm.open_mainfile(filepath=S+'/k/h1.blend')
bpy.data.objects.remove(bpy.data.objects['Icosphere'])
arm=bpy.data.objects['Skeleton']
for pb in arm.pose.bones: pb.matrix_basis.identity()
def get(c,p,n): a=np.empty(len(c)*n); c.foreach_get(p,a); return a.reshape(-1,n)
# resting expression baked into the basis; remaining key range shortened so that 1.0 is still exactly closed
EX=dict(browDownLeft=.32,browDownRight=.22,eyeSquintLeft=.25,eyeSquintRight=.3,mouthPressLeft=.2,mouthPressRight=.28,mouthFrownLeft=.12,mouthFrownRight=.08,noseSneerLeft=.06,eyeBlinkLeft=.10,eyeBlinkRight=.08)
obs=[o for o in bpy.data.objects if o.type=='MESH']
for o in obs:
    kb=o.data.shape_keys.key_blocks; B=get(kb[0].data,'co',3); K={k.name:get(k.data,'co',3)-B for k in kb[1:]}
    NB=B+sum(v*K[k] for k,v in EX.items())
    kb[0].data.foreach_set('co',NB.astype(np.float32).ravel()); o.data.vertices.foreach_set('co',NB.astype(np.float32).ravel())
    for k in kb[1:]: k.data.foreach_set('co',(NB+(1-EX.get(k.name,0))*K[k.name]).astype(np.float32).ravel()); k.value=0
    o.data.update()
h=bpy.data.objects['Fitted body']; me=h.data
# ---- weld seams with the shape layers alive
bm=bmesh.new(); bm.from_mesh(me); n0=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); print('welded',n0-len(bm.verts),'open',sum(e.is_boundary for e in bm.edges))
for f in bm.faces: f.smooth=True
bm.to_mesh(me); bm.free(); me=h.data; print('keys',len(me.shape_keys.key_blocks),'verts',len(me.vertices))
if me.attributes.get('custom_normal'): me.attributes.remove(me.attributes['custom_normal'])
# ---- vertex colour from the texture (same recipe as p8.py)
def src(m,sock):
    n=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0].inputs[sock]; seen=[l.from_node for l in n.links]
    while seen:
        x=seen.pop()
        if x.type=='TEX_IMAGE': return x.image
        for i in x.inputs: seen+=[l.from_node for l in i.links]
col=src(me.materials[0],'Base Color'); W0,H0=col.size
px=np.empty(W0*H0*4,dtype=np.float32); col.pixels.foreach_get(px); px=px.reshape(-1,4); blk=px[:,:3].max(1)<.12; av=np.median(px[~blk][::97,:3],0); px[blk,:3]=av; px=px.reshape(H0,W0,4); print('avg',av)
nl=len(me.loops); uvs=get(me.uv_layers[0].data,'uv',2); lv=np.empty(nl,int); me.loops.foreach_get('vertex_index',lv)
lt=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt); fi=np.repeat(np.arange(len(lt)),lt)
cen=np.stack([np.bincount(fi,uvs[:,k])/lt for k in (0,1)],1); iu=uvs*.6+cen[fi]*.4
lc=px[np.clip((iu[:,1]*H0).astype(int),0,H0-1),np.clip((iu[:,0]*W0).astype(int),0,W0-1),:3]; del px
ed=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); nv=len(me.vertices)
def med(vi,c):
    o=np.argsort(vi,kind='stable'); vi=vi[o]; c=c[o]; st=np.searchsorted(vi,np.arange(nv)); en=np.searchsorted(vi,np.arange(nv),side='right'); return np.array([np.median(c[a:b],0) if b>a else av for a,b in zip(st,en)])
vc=med(lv,lc)
for _ in range(2): vc=med(np.concatenate([ed[:,0],ed[:,1],np.arange(nv)]),np.concatenate([vc[ed[:,1]],vc[ed[:,0]],vc]))
lin=np.where(vc<=.04045,vc/12.92,((vc+.055)/1.055)**2.4)
me.color_attributes.new('SkinCol','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate([lin,np.ones((nv,1))],1).astype(np.float32).ravel())
# ---- weights + bones for the numpy solver
names=[g.name for g in h.vertex_groups]; Wm=np.zeros((nv,len(names)),np.float32)
for v in me.vertices:
    for g in v.groups: Wm[v.index,g.group]=g.weight
Wm/=np.maximum(Wm.sum(1,keepdims=True),1e-9)
F=[tuple(p.vertices) for p in me.polygons]; tri=[(f[0],f[i],f[i+1]) for f in F for i in range(1,len(f)-1)]
bones=[b.name for b in arm.data.bones]; par=[bones.index(b.parent.name) if b.parent else -1 for b in arm.data.bones]
np.savez(D+'_rig.npz',co=get(me.vertices,'co',3),tri=np.array(tri),W=Wm,names=names,bones=bones,par=par,rest=np.array([np.array(b.matrix_local) for b in arm.data.bones]),col=vc)
# ---- split: head (keys, relief, tone), hands, whole body as cloth collider
co=get(me.vertices,'co',3); hand_g=[i for i,n in enumerate(names) if any(s in n for s in ('ForeArm','Hand'))]; hw=Wm[:,hand_g].sum(1)
def split(name,keep,keys):
    o=h.copy(); o.data=h.data.copy(); o.name=name; o.data.name=name; bpy.context.scene.collection.objects.link(o)
    if not keys: o.shape_key_clear()
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
hands=split('Eller',hw>.45,False); full=split('Vucut_carpisma',np.ones(nv,bool),False)
bm=bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.40 or abs(v.co.x)>.24],context='VERTS'); bm.to_mesh(h.data); bm.free(); print('head verts',len(h.data.vertices),'hands',len(hands.data.vertices))
# ---- material from p8 (node base) then relief and tone in rest pose
with bpy.data.libraries.load(S+'/k/p8.blend') as (a,b): b.materials=['Skin']
sk=b.materials[0]
for o in (h,hands): o.data.materials.clear(); o.data.materials.append(sk); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
for o in (h,hands): md=o.modifiers.new('sub','SUBSURF'); md.levels=1; md.render_levels=1
relief.apply(h,sk,1.0)
eyeK={}
for n in ('Left eye','Right eye'):
    o=bpy.data.objects[n]; eyeK[n]={k.name:get(k.data,'co',3) for k in o.data.shape_keys.key_blocks}
tone.run(1.0,.3,eye_light=False)
for n,K in eyeK.items():        # the iris is new geometry: give it the rigid motion of its eyeball in every key
    o=bpy.data.objects[n]; m=o.data; B=K['Basis']; n0=len(B); co=get(m.vertices,'co',3); A1=np.c_[B,np.ones(n0)]; print(n,'verts',n0,'->',len(co),'keys',len(m.shape_keys.key_blocks))
    for k in m.shape_keys.key_blocks:
        X=np.linalg.lstsq(A1,K[k.name],rcond=None)[0]; q=np.concatenate([K[k.name],np.c_[co[n0:],np.ones(len(co)-n0)]@X]); k.data.foreach_set('co',q.astype(np.float32).ravel())
        d=np.abs(K[k.name]-B).max()
        if d>1e-4: print('   ',k.name,round(float(d),4),'fit err',round(float(np.abs(A1@X-K[k.name]).max()),5))
def fib(name,c):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=.42; return m
la=bpy.data.objects['Articulated lashes']; la.data.materials.clear(); la.data.materials.append(fib('Kirpik',(.012,.008,.006,1)))
# ---- hands use the same skin material: fill the attributes it reads
m=hands.data; P=get(m.vertices,'co',3); n=len(P); names2=[g.name for g in hands.vertex_groups]
rest={b.name:np.array(b.head_local) for b in arm.data.bones}; red=np.zeros(n)
for k,v in rest.items():
    if 'Hand' in k and k[-1] in '123': red=np.maximum(red,(.75 if k[-1]=='3' else .5)*np.exp(-(np.linalg.norm(P-v,axis=1)/.014)**2))
tip=0
for s in ('Left','Right'):
    for f in ('Thumb','Index','Middle','Ring','Pinky'):
        a,b=rest[f'mixamorig{s}Hand{f}2'],rest[f'mixamorig{s}Hand{f}3']; t=b+(b-a)*.9; red=np.maximum(red,.8*np.exp(-(np.linalg.norm(P-t,axis=1)/.012)**2))
def fa(nm,ty,key,v): m.attributes.new(nm,ty,'POINT').data.foreach_set(key,np.asarray(v,np.float32).ravel())
o1=np.ones(n); z=np.zeros(n); sc=get(m.attributes['SkinCol'].data,'color',4)
fa('ToneBase','FLOAT_COLOR','color',sc); fa('ToneA','FLOAT_COLOR','color',np.stack([red,.2*o1,z,z],1)); fa('ToneB','FLOAT_COLOR','color',np.stack([z,.12*o1,z,z],1)); fa('tone_rest','FLOAT_VECTOR','vector',P)
R=(P-np.array([0,-.10,1.65]))*1000; fa('sk_rest','FLOAT_VECTOR','vector',R); fa('sk_tens','FLOAT_VECTOR','vector',R); fa('sk_line','FLOAT_COLOR','color',np.stack([z,10*o1,.5*o1,z],1))
for k,v in dict(nose=0,forehead=.55,cheek=.25,jaw=0,lid=.45,lip=0,neck=.5,ear=0,bare=1,puff=0).items(): fa('sk_'+k,'FLOAT','value',v*o1)
# ---- drop nodes that feed nothing (old texture chain)
for mt in bpy.data.materials:
    if not mt.node_tree: continue
    nt=mt.node_tree; keep=set(); st=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL']
    while st:
        x=st.pop()
        if x in keep: continue
        keep.add(x); st+=[l.from_node for i in x.inputs for l in i.links]
    for x in list(nt.nodes):
        if x not in keep and x.type!='FRAME' and x.name!='TIPSY': nt.nodes.remove(x)
# ---- small strands and tear lines ride on the head bone, the node group adds the facial motion
pb=arm.pose.bones['mixamorigHead']; bpy.context.view_layer.update()
bi=(arm.matrix_world@pb.matrix@Matrix.Translation((0,pb.bone.length,0))).inverted()
for o in list(bpy.data.objects):
    if o.type=='CURVES' or o.name.startswith('Tear '): o.parent=arm; o.parent_type='BONE'; o.parent_bone=pb.name; o.matrix_parent_inverse=bi
bpy.data.objects.remove(bpy.data.objects['Individual brow hairs'])
bpy.ops.outliner.orphans_purge(do_recursive=True)
print([(o.name,o.type,o.parent.name if o.parent else None) for o in bpy.data.objects]); print([(i.name,i.size[:]) for i in bpy.data.images])
bpy.ops.wm.save_as_mainfile(filepath=D+'_1.blend',compress=False)
