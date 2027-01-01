import bpy; from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/sahne.blend')
for o in bpy.data.objects:
    if o.type not in('MESH','CURVES') : 
        if o.type=='LIGHT': print('LIGHT',o.name,o.location[:],o.data.energy,o.hide_render)
        continue
    P=[o.matrix_world@Vector(c) for c in o.bound_box]; a=[round(min(p[i] for p in P),2) for i in range(3)]; b=[round(max(p[i] for p in P),2) for i in range(3)]
    if b[0]>.9 or 'ardak' in o.name or 'Viski' in o.name: print('O',o.name,a,b,o.parent and o.parent.name,[m.name for m in o.data.materials if m][:3])
