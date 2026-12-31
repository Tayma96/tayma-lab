import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
for c in bpy.data.collections: print('COL',c.name,len(c.objects),[x.name for x in c.children])
for o in bpy.context.scene.objects:
    print(o.name,o.type,'par',o.parent.name if o.parent else None,'loc',[round(x,3) for x in o.matrix_world.translation],'dim',[round(x,3) for x in o.dimensions],'V',len(o.data.vertices) if o.type=='MESH' else '', 'mods',[m.type for m in o.modifiers],'keys',len(o.data.shape_keys.key_blocks) if o.type=='MESH' and o.data.shape_keys else 0,'anim',bool(o.animation_data and o.animation_data.action))
