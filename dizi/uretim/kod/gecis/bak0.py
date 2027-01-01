import bpy
S='/tmp/claude-0/s/112814600807/scratchpad'
bpy.ops.wm.open_mainfile(filepath=S+'/s1/KORUNAN/gokturk.blend')
for o in bpy.data.objects:
    print('OB',o.name,o.type,[round(x,3) for x in o.matrix_world.translation],o.parent and o.parent.name,[round(x,3) for x in o.dimensions],[m.type for m in o.modifiers],len(o.data.vertices) if o.type=='MESH' else '')
for n in('Kafa','Goz_sol','Goz_sag','Kirpikler','Kaslar'):
    o=bpy.data.objects[n]; print('==',n,[s.name for s in o.material_slots],[k.name for k in o.data.shape_keys.key_blocks][:80] if o.type=='MESH' and o.data.shape_keys else '', o.data.animation_data)
    for s in o.material_slots:
        for x in s.material.node_tree.nodes: print('   ',s.name,x.name,x.type, x.image.filepath+str(tuple(x.image.size)) if x.type=='TEX_IMAGE' and x.image else '')
