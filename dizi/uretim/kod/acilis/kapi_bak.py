import bpy; S='/tmp/claude-0/s/112814600807/scratchpad'
for fn in ('/s1/acilis/sahne1.blend',):
    bpy.ops.wm.open_mainfile(filepath=S+fn); sc=bpy.context.scene
    K=[o for o in bpy.data.objects if 'kap' in o.name.lower() and o.animation_data and o.animation_data.action]
    for o in K:
        r=[]
        for f in (1,45,66,80,100,150): sc.frame_set(f); r.append((f,[round(x,2) for x in o.rotation_euler],[round(x,2) for x in o.location]))
        ks=[(k.data_path,k.array_index,[(round(q.co.x),round(q.co.y,2)) for q in k.keyframe_points][:8]) for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for k in b.fcurves]; print('KAPI',o.name,r,ks)
