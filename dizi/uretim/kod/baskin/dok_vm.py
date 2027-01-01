import bpy,sys,json,numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/baskin/'
bpy.ops.wm.open_mainfile(filepath=S+'/s1/sahne.blend'); sc=bpy.context.scene; sc.frame_set(240); a=bpy.data.objects['Gokturk_iskelet']
np.savez(D+'_p240.npz',names=[b.name for b in a.pose.bones],D=np.array([np.array(b.matrix@b.bone.matrix_local.inverted()) for b in a.pose.bones]),world=np.array(a.matrix_world))
V={}
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys: V[o.name]={k.name:k.value for k in o.data.shape_keys.key_blocks}
    if o.type=='LIGHT': print(o.name,o.data.energy)
json.dump(V,open(D+'_k240.json','w'))
for n in ('Kutu Taban','Kutu Kapak','Sandalye Gokturk','Bardak','Kapi'): print(n,bpy.data.objects[n].matrix_world.translation[:],bpy.data.objects[n].rotation_euler[:])
def curves(o):
    ac=o.animation_data.action if o.animation_data else None
    return [(fc.data_path,fc.array_index) for l in ac.layers for s in l.strips for b in s.channelbags for fc in b.fcurves] if ac else []
print('duman',[ (n.name,n.type) for n in bpy.data.materials['Duman'].node_tree.nodes][:5],bpy.data.materials['Duman'].node_tree.animation_data)
print(bpy.data.objects['Kazak'].matrix_world, bpy.data.objects['Gokturk_kok'].matrix_world)
gl=bpy.data.objects['Goz_sol'].data; print([m.name for m in gl.materials])
