import bpy,numpy as np; from mathutils.bvhtree import BVHTree
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/acilis/g1/gokturk.blend'); sc=bpy.context.scene
print('OBJ',[(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else 0,[m.type for m in o.modifiers],[m.name for m in o.data.materials] if o.type=='MESH' else '') for o in bpy.data.collections['GOKTURK'].all_objects])
sc.frame_set(100); dg=bpy.context.evaluated_depsgraph_get(); G={}
for o in bpy.data.collections['GOKTURK'].all_objects:
    if o.type=='MESH' and any(k in o.name for k in ('Kazak','Tisort','Kafa','Yaka')):
        e=o.evaluated_get(dg); me=e.to_mesh(); M=np.array(o.matrix_world); q=np.array([v.co for v in me.vertices])@M[:3,:3].T+M[:3,3]; G[o.name]=(q,[tuple(p.vertices) for p in me.polygons],[p.material_index for p in me.polygons]); print('BB',o.name,q.min(0).round(2),q.max(0).round(2))
cam=np.array([2.055,-1.055,1.475])   # which surface is seen first in the armpit area
trees={n:BVHTree.FromPolygons([tuple(v) for v in q],p) for n,(q,p,_) in G.items()}; from collections import Counter; K={}
for y in np.arange(-1.45,-.95,.008):
    for z in np.arange(1.15,1.40,.008):
        d=np.array([1.2,y,z])-cam; h=[(t.ray_cast(tuple(cam),tuple(d)),n) for n,t in trees.items()]; h=[(a[3],n,a[0],a[2]) for a,n in h if a[0]]
        if h:
            m=min(h,key=lambda t:t[0]); K.setdefault(m[1],[]).append((*[round(v,3) for v in m[2]],G[m[1]][2][m[3]]))
for n,v in K.items(): v=np.array(v); print('SEEN',n,len(v),'mean',v.mean(0).round(3),'range',v.min(0).round(3),v.max(0).round(3))
