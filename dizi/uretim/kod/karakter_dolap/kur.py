"""adim 5: put everything together -> gokturk.blend (collection GOKTURK)"""
import bpy,json,sys,os
from mathutils import Matrix,Vector
sys.dont_write_bytecode=True
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/acilis/g1/'; sys.path[:0]=[D]
bpy.ops.wm.open_mainfile(filepath=D+'_1.blend'); arm=bpy.data.objects['Skeleton']

for b,m in json.load(open(D+'_poz.json')).items(): arm.pose.bones[b].rotation_mode='QUATERNION'; arm.pose.bones[b].matrix_basis=Matrix(m)
AD={'Skeleton':'Goktur_iskelet','Fitted body':'Kafa','Left eye':'Goz_sol','Right eye':'Goz_sag','Teeth':'Disler','Articulated lashes':'Kirpikler','Beard':'Sakal','Brow strands':'Kaslar','Tear Left eye':'Gozyasi_sol','Tear Right eye':'Gozyasi_sag','Evan-01':'Gokturk_kok'}
AD['Skeleton']='Gokturk_iskelet'
for a,b in AD.items(): bpy.data.objects[a].name=b
import numpy as _np
_m=bpy.data.objects['Kafa'].data; _p=_np.empty(len(_m.vertices)*3); _m.vertices.foreach_get('co',_p); _p=_p.reshape(-1,3); _c=_np.empty(len(_p)*4); _m.color_attributes['ToneB'].data.foreach_get('color',_c); _c=_c.reshape(-1,4); _c[:,3]*=_np.clip((1.6885-_p[:,2])/.004,0,1); _m.color_attributes['ToneB'].data.foreach_set('color',_c.astype(_np.float32).ravel())   # wet zone only at the lower lid, the upper lid shows skin when closed
_t=_m.color_attributes['ToneBase']; _q=_np.empty(len(_p)*4); _t.data.foreach_get('color',_q); _q=_q.reshape(-1,4); _w=(_np.abs(_np.abs(_p[:,0])-.034)<.0205)&(_p[:,1]<-.085)&(_p[:,2]>1.683)&(_p[:,2]<1.7045); _q[_w,:3]=_np.maximum(_q[_w,:3],[.35,.140,.088]); _t.data.foreach_set('color',_q.astype(_np.float32).ravel())      # painted lash shadow inside the lid fold becomes visible when the eye closes
for f in ('sac.py','giysi_ekle.py','oyun.py'):
    if os.path.exists(D+f): exec(compile(open(D+f).read(),D+f,'exec'),globals())
import bmesh as _bm
_o=bpy.data.objects['Tisort']; _b=_bm.new(); _b.from_mesh(_o.data); _n=len(_b.verts)
_bm.ops.delete(_b,geom=[v for v in _b.verts if v.co.z<1.425 or abs(v.co.x)>.125],context='VERTS'); print('TISORT',_n,'->',len(_b.verts)); _b.to_mesh(_o.data); _b.free()
bpy.data.objects.remove(bpy.data.objects['Vucut_carpisma']); C=bpy.data.collections.new('GOKTURK'); bpy.context.scene.collection.children.link(C)
for o in list(bpy.data.objects):
    for c in list(o.users_collection): c.objects.unlink(o)
    C.objects.link(o)
for c in list(bpy.data.collections):
    if c is not C and not c.objects: bpy.data.collections.remove(c)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
for o in C.objects:
    for m_ in o.modifiers:
        if m_.type=='SUBSURF': m_.use_limit_surface=False; m_.quality=1      # the limit-surface tables cost 4 GB on triangle meshes
sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=234; sc.render.fps=24
print([(i.name,i.size[:],i.users) for i in bpy.data.images])
bpy.ops.wm.save_as_mainfile(filepath=D+'gokturk.blend',compress=False); print('SAVED')
