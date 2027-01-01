import bpy,os
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/baskin/baskin.blend')
for i in bpy.data.images:
    if i.source in('FILE','SEQUENCE') and not i.packed_file: print('DIS resim',i.name,bpy.path.abspath(i.filepath),os.path.exists(bpy.path.abspath(i.filepath)),i.users)
for c in (bpy.data.volumes,bpy.data.cache_files,bpy.data.libraries,bpy.data.fonts):
    for v in c: print('DIS',type(v).__name__,v.name,getattr(v,'filepath',''))
sc=bpy.context.scene; print('DIS ayar',sc.frame_start,sc.frame_end,sc.render.fps,sc.view_settings.view_transform,sc.view_settings.look,round(sc.view_settings.exposure,2),[(m.name,m.frame) for m in sorted(sc.timeline_markers,key=lambda m:m.frame)])
