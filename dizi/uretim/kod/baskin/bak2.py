import bpy,sys
from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'
bpy.ops.wm.open_mainfile(filepath=S+'/s1/KORUNAN/sahne.blend'); sc=bpy.context.scene
import math
for f in (1,215,218,219,220,221,222,224,226,230,240):
    sc.frame_set(f); k=bpy.data.objects['Kapi']; q=bpy.data.objects['Kilit Karsiligi']; print(f,'KAPI',[round(math.degrees(x),1) for x in k.rotation_euler],k.location[:],'kars',[round(x,2) for x in q.matrix_world.translation],[round(math.degrees(x)) for x in q.rotation_euler])
sc.frame_set(240)
for n in ('Kutu Taban','Kutu Kapak','Sandalye Gokturk','Sandalye Bos','Kanepe','Tasinma Kolisi','Bardak'):
    o=bpy.data.objects[n]; b=[o.matrix_world@Vector(c) for c in o.bound_box]; print(n,[round(min(v[i] for v in b),2) for i in range(3)],[round(max(v[i] for v in b),2) for i in range(3)])
for o in bpy.data.objects:
    if o.type=='LIGHT': print(o.name,o.data.type,o.data.energy,o.data.color[:],o.hide_render)
sk=bpy.data.objects['Kafa'].data.shape_keys; print([k.name for k in sk.key_blocks]); print('drivers',len(sk.animation_data.drivers) if sk.animation_data else 0)
print(sk.animation_data.action if sk.animation_data else None)
print([ (k.name,round(k.value,2)) for k in sk.key_blocks if abs(k.value)>.02])
print(bpy.data.objects['Kapi'].data.materials[:], [m.name for m in bpy.data.objects['Kapi Kasasi'].data.materials])
for o in ('Bardak','Sac','Kazak'): print(o,[ (c.type) for c in bpy.data.objects[o].constraints],bpy.data.objects[o].visible_camera)
print(sc.render.use_motion_blur,sc.cycles.samples)
