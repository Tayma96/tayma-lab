import bpy,numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad'
bpy.ops.wm.open_mainfile(filepath=S+'/k/h1.blend')
a=bpy.data.objects['Skeleton']; print(a.matrix_world, a.parent)
M=a.matrix_world
for b in a.data.bones: print(b.name,b.parent.name if b.parent else '-',[round(x,3) for x in M@b.head_local],[round(x,3) for x in M@b.tail_local],[round(x,2) for x in (M.to_3x3()@b.x_axis).normalized()])
for o in bpy.data.objects:
    print(o.name,o.type,o.parent.name if o.parent else None,[ (m.name,m.type) for m in o.modifiers],[round(x,4) for x in o.matrix_world.to_scale()], len(o.data.vertices) if o.type=='MESH' else '',len(o.data.polygons) if o.type=='MESH' else '')
    if o.type=='MESH':
        print('  mats',[m.name for m in o.data.materials],'vg',len(o.vertex_groups),'sk',len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0, 'uv',[u.name for u in o.data.uv_layers])
        co=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); co=(np.array(o.matrix_world)@np.c_[co,np.ones(len(co))].T).T[:,:3]; print('  bb',co.min(0).round(3),co.max(0).round(3))
o=bpy.data.objects['Fitted body']; print([k.name for k in o.data.shape_keys.key_blocks]); print(o.data.shape_keys.animation_data, a.animation_data)
