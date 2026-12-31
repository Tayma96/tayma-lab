import bpy,sys; from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); import common as c
bpy.ops.wm.open_mainfile(filepath=S+'/s1/KORUNAN/gokturk.blend'); sc=bpy.context.scene; O=bpy.data.objects
for o in O:
    if o.type in('MESH','CURVES','ARMATURE'): print('OB',o.name,o.type,o.parent and o.parent.name,[round(x,3) for x in o.matrix_world.translation],[(m.type,m.name) for m in o.modifiers],[s.name for s in o.material_slots])
sc.frame_set(236); dg=bpy.context.evaluated_depsgraph_get()
sk=O['Goz_sol'].data.shape_keys; print('ANIM',sk.animation_data and sk.animation_data.action, {k.name:round(k.value,3) for k in sk.key_blocks if k.value>.001})
sk=O['Kafa'].data.shape_keys; print('ANIMK',sk.animation_data and sk.animation_data.action, {k.name:round(k.value,3) for k in sk.key_blocks if k.value>.001})
import numpy as np
for n in('Goz_sol','Goz_sag'):
    e=O[n].evaluated_get(dg); m=e.to_mesh(); mi=np.array([p.material_index for p in m.polygons]); V=np.array([e.matrix_world@v.co for v in m.vertices])
    for k in range(3):
        idx=sorted({v for p in m.polygons if p.material_index==k for v in p.vertices}); q=V[idx]; print(n,k,O[n].material_slots[k].name,'n',len(idx),'min',q.min(0).round(4),'max',q.max(0).round(4),'mean',q.mean(0).round(4))
    e.to_mesh_clear(); print([a.name+':'+a.data_type+':'+a.domain for a in O[n].data.attributes])
for m in ('ToneIris Left eye','ToneEye Left eye'):
    nt=bpy.data.materials[m].node_tree
    for x in nt.nodes:
        print(m[4:8],x.name.replace('ToneIris Left eye ',''),x.type,getattr(x,'operation',''),getattr(x,'attribute_name',''),{i.name+str(k):(round(i.default_value,4) if isinstance(i.default_value,float) else '') if not i.is_linked else '<'+i.links[0].from_node.name+'.'+i.links[0].from_socket.name for k,i in enumerate(x.inputs) if hasattr(i,'default_value') and x.type not in('BSDF_PRINCIPLED',)})
