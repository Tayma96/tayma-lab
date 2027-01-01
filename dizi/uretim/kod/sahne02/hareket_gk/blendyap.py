import bpy,sys,os,json,numpy as np; H='/tmp/claude-0/s/112814600807/scratchpad/s2/hareket_gk/'; sys.path.insert(0,H); sys.dont_write_bytecode=True
S='/tmp/claude-0/s/112814600807/scratchpad/'; bpy.ops.wm.open_mainfile(filepath=S+'s2/gokturk/gB.blend')
r=bpy.data.objects['Skeleton']; r.parent=None
for o in list(bpy.data.objects):
    if o is not r: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
z0=np.load(H+'rig_B.npz',allow_pickle=True); V,F,W,N=z0['V'],z0['F'],z0['W'],[str(n) for n in z0['N']]; M=z0['poz'];R=z0['rest']
# govde durus pozundan kemik durusuna
A=np.einsum('jab,jbc->jac',R,np.linalg.inv(M)); V4=np.c_[V,np.ones(len(V))]; V1=np.einsum('vj,jab,vb->va',W,A,V4)[:,:3]
m=bpy.data.meshes.new('GK_gri'); m.from_pydata(V1.tolist(),[],F.tolist()); o=bpy.data.objects.new('GK_gri (onizleme)',m); bpy.context.scene.collection.objects.link(o); o.parent=r; md=o.modifiers.new('a','ARMATURE'); md.object=r
for j,n in enumerate(N):
    g=o.vertex_groups.new(name=n)
    for i in np.flatnonzero(W[:,j]>.003): g.add([int(i)],float(W[i,j]),'REPLACE')
for i,c in enumerate([(.6,.4,.3,1),(.55,.52,.42,1),(.12,.1,.08,1),(.2,.08,.03,1)]): mt=bpy.data.materials.new(f'gri{i}'); mt.diffuse_color=c; m.materials.append(mt)
m.polygons.foreach_set('material_index',[int({0:0,9:0,10:0,1:1,4:1,5:1,6:1,2:2,7:2,8:2,3:3}[int(k)]) for k in z0['K']])
import uygula; z=uygula.uygula(r); uygula.denetle(r,z)
import importlib
K=json.load(open(S+'s2/senaryo/kameralar.json')); bpy.ops.wm.save_as_mainfile(filepath=H+'gk_hareket.blend',compress=True); print('TAMAM')

f=lambda x,y:.06*np.sin(1.3*x+.4)*np.cos(1.1*y)+.03*np.sin(3.1*y+x)
z2=uygula.uygula(r,zemin=f); print('ARAZI denemesi (kaydedilmedi)'); uygula.denetle(r,z2)
