import bpy,sys
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); import common
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; C=common.append(S+'/s1/gokturk/gokturk.blend','GOKTURK'); common.light(); common.cam('G'); bpy.context.scene.frame_set(150); dg=bpy.context.evaluated_depsgraph_get(); t=0
for o in C.objects:
    if o.type=='MESH': m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); t+=len(m.loop_triangles); print('SAY',o.name,len(m.loop_triangles))
    if o.type=='CURVES': print('SAY strands',o.name,len(o.data.curves))
print('SAY total tris',t); common.render(S+'/s1/gokturk/m.png',640,360,24)
