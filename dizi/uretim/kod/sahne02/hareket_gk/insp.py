import bpy,sys
p=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=p)
for o in bpy.data.objects:
    print(o.type,o.name,o.parent and o.parent.name,tuple(round(x,3) for x in o.location),tuple(round(x,3) for x in o.rotation_euler),tuple(round(x,3) for x in o.scale),tuple(round(x,3) for x in o.dimensions),len(o.data.vertices) if o.type=='MESH' else '',len(o.data.polygons) if o.type=='MESH' else '',[m.type for m in o.modifiers], o.hide_render)
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        for b in o.data.bones:
            h=o.matrix_world@b.head_local;t=o.matrix_world@b.tail_local
            print('B',b.name,b.parent and b.parent.name,[round(x,3) for x in h],[round(x,3) for x in t])
