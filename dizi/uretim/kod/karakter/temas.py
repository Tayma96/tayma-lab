"""contact check on gokturk.blend, evaluated meshes: python temas.py -- step"""
import bpy,sys,numpy as np
D='/tmp/claude-0/s/112814600807/scratchpad/s1/gokturk/'; bpy.ops.wm.open_mainfile(filepath=D+'gokturk.blend'); sc=bpy.context.scene; W={}
from mathutils.bvhtree import BVHTree; from mathutils import Vector
for f in range(1,241,int(sys.argv[-1])):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); g=np.array(bpy.data.objects['Bardak_takip'].matrix_world.translation); E={}
    for n in ('Eller','Kazak','Tisort','Esofman','Kafa','Goz_sol','Goz_sag'):
        e=bpy.data.objects[n].evaluated_get(dg); m=e.to_mesh(); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); E[n]=v=v.reshape(-1,3); x,y,z=v.T
        if n[:3]=='Goz':
            C=(v[:770].min(0)+v[:770].max(0))/2; E[n]=(C,np.linalg.norm(v[:770]-C,axis=1).max())
        def put(k,d):
            if len(d) and d.max()>W.get(k,(0,))[0]: W[k]=(float(d.max()),f)
        t=(y<-.20)&(y>-.95)&(np.abs(x)<.55); put(n+' in table top',.74-z[t&(z>.715)]); put(n+' in table edge',-.20-y[t&(z<.735)&(z>.705)])
        if n!='Esofman': r=np.hypot(x-g[0],y-g[1]); q=(z>g[2]+.001)&(z<g[2]+.09); put(n+' in glass',.038-r[q&(r<.038)])
        if n in('Kazak','Esofman'): put(n+' in chair',.45-z[(np.abs(x)<.21)&(y>-.07)&(y<.35)&(z>.41)])
        e.to_mesh_clear()
    for n in ('Goz_sol','Goz_sag'):
        C,R=E[n]; d=np.linalg.norm(E['Kafa']-C,axis=1); s=E['Kafa'][:,1]<C[1]-.007; k=n+' lid under eyeball'; a=(R-d[s&(d<R)])
        if len(a) and a.max()>W.get(k,(0,))[0]: W[k]=(float(a.max()),f)
for k,(d,f) in sorted(W.items(),key=lambda q:-q[1][0]): print('TEMAS %-26s %.1f mm frame %d'%(k,d*1000,f))
print('TEMAS done')
