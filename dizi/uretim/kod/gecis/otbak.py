import bpy
P='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/ph/'
for n in('grass_medium_01','grass_medium_02','grass_bermuda_01'):
    bpy.ops.wm.open_mainfile(filepath=P+n+'/'+n+'.blend'); print('==',n,[(o.name,o.type,len(o.data.polygons) if o.type=='MESH' else '',[round(x,2) for x in o.dimensions]) for o in bpy.data.objects],[(m.name,[x.type for x in m.node_tree.nodes]) for m in bpy.data.materials if m.node_tree],[(i.name,i.filepath) for i in bpy.data.images])
