import bpy,numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/acilis/g/gokturk.blend')
for n in ('Kafa','Gozyasi_sol','Gozyasi_sag','Goz_sol'):
    o=bpy.data.objects[n]; me=o.data; q=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',q); q=q.reshape(-1,3)
    print(n,len(q),'poly',len(me.polygons),'min',q.min(0).round(4),'max',q.max(0).round(4),'par',o.parent and o.parent.name,o.parent_type,o.parent_bone,'mods',[(m.type,m.name) for m in o.modifiers],'mats',[m.name for m in me.materials])
k=bpy.data.objects['Kafa']; me=k.data; q=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',q); q=q.reshape(-1,3)
# rest-pose profile below the eye: front surface y for columns of x, both sides
for x in (.030,.036,.042,-.030,-.036,-.042):
    row=[]
    for z in np.arange(1.70,1.55,-.012):
        w=(abs(q[:,0]-x)<.003)&(abs(q[:,2]-z)<.004)&(q[:,1]<-.03); row.append(round(float(q[w,1].min()),4) if w.any() else None)
    print('X',x,row)
print('KEYS',len(me.shape_keys.key_blocks)); m=me.materials[0]; print('MAT',[ (n.name,n.type) for n in m.node_tree.nodes][:60])
