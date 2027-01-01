import bpy,sys,time,resource
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); import common
def rss(): return round(int(open('/proc/self/statm').read().split()[1])*4096/1e9,2), round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
C=common.append(S+'/s1/gokturk/gokturk.blend','GOKTURK'); print('MEM load',rss()); common.light(); common.cam('G'); bpy.context.scene.frame_set(60); print('MEM frame',rss())
obs=[o for o in C.objects if o.type in('MESH','CURVES')]
for o in obs: o.hide_render=True
for o in obs:
    o.hide_render=False; t=time.time(); common.render('/tmp/claude-0/s/112814600807/scratchpad/s1/gokturk/m.png',64,36,1); print('MEM',o.name,rss(),round(time.time()-t,1),flush=True)
    if rss()[1]>10: break
