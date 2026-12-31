# simulated sweater: shots 2 and 3 as baked world shapes, shot 4 as settled shape on the skeleton (runs inside kur.py)
kz=O['Kazak']; kz.data.shape_keys
def yumusat(V,F_,k=1,la=.3):
    e=np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,0]]]); e=np.r_[e,e[:,::-1]]; n=V.shape[1]; dg=np.bincount(e[:,0],minlength=n)[:,None]
    for i in range(len(V)):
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
