import bpy,numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/acilis/sahne3.blend'); sc=bpy.context.scene; sc.frame_set(200); dg=bpy.context.evaluated_depsgraph_get()
for n in ('Damla','Kafa','Gozyasi_sag'):
    o=bpy.data.objects[n].evaluated_get(dg); me=o.to_mesh(); q=np.array([v.co for v in me.vertices]); M=np.array(o.matrix_world); w=q@M[:3,:3].T+M[:3,3]; print('BB',n,w.min(0).round(4),w.max(0).round(4),'loc',M[:3,3].round(3),'hide',o.hide_render)
k=bpy.data.objects['Damla'].data.shape_keys; print('KEY',[(b.name,round(b.value,2)) for b in k.key_blocks if b.value>.01])
from mathutils.bvhtree import BVHTree; from mathutils import Vector
o=bpy.data.objects['Kafa'].evaluated_get(dg); t=BVHTree.FromObject(o,dg); d=bpy.data.objects['Damla'].evaluated_get(dg).to_mesh(); I=o.matrix_world.inverted()
h=np.array([(lambda r:(I@v.co-r[0]).dot(r[1]))(t.find_nearest(I@v.co)) for v in list(d.vertices)[::3]]); print('HEIGHT mm min/max',(h.min()*1e3).round(2),(h.max()*1e3).round(2),'above skin',int((h>0).sum()),'of',len(h))
