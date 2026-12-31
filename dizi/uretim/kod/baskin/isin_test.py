import bpy; from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/baskin/baskin.blend'); sc=bpy.context.scene; O=bpy.data.objects
for f,pts in ((200,((236,102),(237,103),(236,104),(235,102))),):
    sc.frame_set(f+240); cam=[m.camera for m in sorted(sc.timeline_markers,key=lambda m:m.frame) if m.frame<=f+240][-1]; dg=bpy.context.evaluated_depsgraph_get(); fr=cam.data.view_frame(scene=sc)
    for o in O:
        if o.hide_render!=o.hide_viewport: o.hide_viewport=o.hide_render
    dg=bpy.context.evaluated_depsgraph_get()
    for x,y in pts:
        X=[v.x for v in fr];Y=[v.y for v in fr]; v=Vector((min(X)+(max(X)-min(X))*x/640,(max(Y)-(max(Y)-min(Y))*y/320),fr[0].z)); d=(cam.matrix_world.to_3x3()@v).normalized(); p=cam.matrix_world.translation.copy()
        for i in range(8):
            h=sc.ray_cast(dg,p,d)
            if not h[0]: break
            print(f,(x,y),h[4].name,[round(t,3) for t in h[1]],round((h[1]-cam.matrix_world.translation).length,3)); p=h[1]+d*1e-4
