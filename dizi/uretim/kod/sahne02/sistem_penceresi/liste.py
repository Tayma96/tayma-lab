import bpy
bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/112814600807/scratchpad/s2/stat/orman.blend')
def y(c,n=0):
    print('KOL',' '*n,c.name,c.hide_render,[(o.name,o.type,tuple(round(v,2) for v in o.matrix_world.translation)) for o in c.objects][:14],len(c.objects)); [y(k,n+2) for k in c.children]
y(bpy.context.scene.collection); c=bpy.context.scene.camera; print('KAM',c.name,c.data.lens,c.rotation_euler[:],bpy.context.scene.frame_end)
