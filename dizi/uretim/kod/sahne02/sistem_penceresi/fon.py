import bpy,sys; S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); import common as c
bpy.ops.wm.open_mainfile(filepath=S+'/s2/stat/orman.blend'); sc=bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith(('Pencere','Durum','El','Gomlek')) or (o.type=='LIGHT' and 'isik' in o.name): o.hide_render=True
for k in bpy.data.collections:
    if k.name in ('El','Pencere Durum'): k.hide_render=True
while len(sc.compositor_effects): sc.compositor_effects.remove(sc.compositor_effects[0])
sc.frame_set(40); sc.camera.data.dof.aperture_fstop=2.2; c.render(S+'/s2/stat/yeni/d/fon.png',960,540,28,None,.9)
