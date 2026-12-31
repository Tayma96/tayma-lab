# simulated sweater: shots 2 and 3 as baked world shapes, shot 4 as settled shape on the skeleton (runs inside kur.py)
kz=O['Kazak']; kz.data.shape_keys
def yumusat(V,F_,k=1,la=.3):
    e=np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]]); e=np.r_[e,e[:,::-1]]; n=V.shape[1]; dg=np.bincount(e[:,0],minlength=n)[:,None]
    for i in range(len(V)):
        for _ in range(6):      # only sharp dents (finger-sized pits left by the solver) are pulled flat
            L=np.stack([np.bincount(e[:,0],V[i][e[:,1],j],n) for j in range(3)],1)/dg-V[i]; g=np.linalg.norm(L,axis=1); m=np.clip((g-.0022)/.002,0,1); m=np.maximum(m,np.bincount(e[:,0],m[e[:,1]],n)/dg[:,0])[:,None]; V[i]+=.6*L*m
        for _ in range(k): V[i]+=la*(np.stack([np.bincount(e[:,0],V[i][e[:,1],j],n) for j in range(3)],1)/dg-V[i])
    return V
def temiz(o): 
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
if os.path.exists(D+'_kumas_A.npz') and os.path.exists(D+'_kumas_B.npz'):
    for md_,a,b in (('A',45,100),('B',101,158)):
        z=np.load(D+f'_kumas_{md_}.npz'); V=yumusat(z['v'].astype(float),z['F']); ilk=int(z['ilk']); o=kz.copy(); o.data=kz.data.copy(); o.name='Kazak_'+md_; kz.users_collection[0].objects.link(o); o.parent=None; o.matrix_world=Matrix(); o.shape_key_clear(); o.modifiers.remove(o.modifiers['Armature']); temiz(o)
        o.data.vertices.foreach_set('co',V[a-ilk].astype(np.float32).ravel()); o.shape_key_add(name='B',from_mix=False)
        for f in range(a,b+1):
            k=o.shape_key_add(name=str(f),from_mix=False); k.data.foreach_set('co',V[min(f-ilk,len(V)-1)].astype(np.float32).ravel())
            fs=[f-1,f,f+1]; yaz_anim(o.data.shape_keys,f'key_blocks["{f}"].value',[0. if f>a else 1.,1.,0. if f<b else 1.],fs)
        o.data.update(); goster(o,a,b)
    z=np.load(D+'_kumas_B.npz'); o=kz.copy(); o.data=kz.data.copy(); o.name='Kazak_4'; kz.users_collection[0].objects.link(o); q=yumusat(z['rest4'][None],z['F'])[0]; ks=o.data.shape_keys.key_blocks; eski=np.empty(len(q)*3,np.float32); ks[0].data.foreach_get('co',eski); fark=q.astype(np.float32)-eski.reshape(-1,3)
    for k in ks: t=np.empty(len(q)*3,np.float32); k.data.foreach_get('co',t); k.data.foreach_set('co',t+fark.ravel())
    o.data.update(); sil(o.data.shape_keys); yaz_anim(o.data.shape_keys,'key_blocks["Nefes"].value',vals['Nefes'],fr); goster(o,159,240); goster(kz,1,44); print('KUMAS eklendi')
# T-shirt: only the collar is ever seen, except while the sweater is dragged off the shoulder (shot 2); the hidden rest is switched off so it cannot poke through
ts=O['Tisort.001']; ts2=ts.copy(); ts2.data=ts.data.copy(); ts2.name='Tisort_2'; ts.users_collection[0].objects.link(ts2)
if ts2.data.shape_keys: sil(ts2.data.shape_keys); yaz_anim(ts2.data.shape_keys,'key_blocks["Nefes"].value',vals['Nefes'],fr)
for t_,zz,xx in ((ts,1.425,.125),(ts2,1.30,.235)):
    tb=t_.data.shape_keys.key_blocks[0].data if t_.data.shape_keys else t_.data.vertices; g_=t_.vertex_groups.new(name='yaka'); ii=[i for i,v_ in enumerate(tb) if v_.co.z>zz and abs(v_.co.x)<xx]; g_.add(ii,1.,'REPLACE'); mk_=t_.modifiers.new('Yaka','MASK'); mk_.vertex_group='yaka'; print('YAKA',len(ii),'/',len(tb))
goster(ts2,45,100)
for f_,v_ in ((1,False),(45,True),(101,False)): ts.hide_render=v_; ts.keyframe_insert('hide_render',frame=f_+OF)
for k_ in fcs(ts):
    for q_ in k_.keyframe_points: q_.interpolation='CONSTANT'
# skin under the clothes: chest and shoulders of the head mesh are drawn in a little so no skin shows through the simulated knit
kf_=O['Kafa'].data.shape_keys.key_blocks; b0_=np.empty(len(kf_[0].data)*3,np.float32); kf_[0].data.foreach_get('co',b0_); b0_=b0_.reshape(-1,3); a_=np.clip((1.435-b0_[:,2])/.05,0,1); a_=(a_*a_*(3-2*a_)*np.clip((np.abs(b0_[:,0])*1.0+.02)/.08,0,1))[:,None]; ce_=np.stack([b0_[:,0]*0,b0_[:,0]*0+.055,b0_[:,2]-.02],1); fk_=((ce_-b0_)*.22*a_).astype(np.float32); print('GOGUS',int((a_>0).sum()),float(np.linalg.norm(fk_,axis=1).max()))
for k_ in kf_: t=np.empty(len(b0_)*3,np.float32); k_.data.foreach_get('co',t); k_.data.foreach_set('co',t+fk_.ravel())
O['Kafa'].data.vertices.foreach_set('co',(b0_+fk_).ravel())
# ... and what still lies outside the knit is made invisible (faces keep their place, hair binding stays valid)
gm=bpy.data.materials.new('Gorunmez'); gm.use_nodes=True; gn_=gm.node_tree; gn_.nodes.clear(); a1=gn_.nodes.new('ShaderNodeBsdfTransparent'); a2=gn_.nodes.new('ShaderNodeOutputMaterial'); gn_.links.new(a1.outputs[0],a2.inputs[0]); km_=O['Kafa'].data; km_.materials.append(gm); gi_=len(km_.materials)-1; gs=0
for p_ in km_.polygons:
    q_=b0_[list(p_.vertices)]
    if (q_[:,2]<1.395).all() or ((q_[:,2]<1.43)&(np.abs(q_[:,0])>.095)).all(): p_.material_index=gi_; gs+=1
print('GORUNMEZ',gs,'/',len(km_.polygons),'z',b0_[:,2].min(),'x',np.abs(b0_[:,0]).max())
