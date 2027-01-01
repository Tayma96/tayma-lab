import bpy,numpy as np
from mathutils.bvhtree import BVHTree; from mathutils import Vector
D='/tmp/claude-0/s/112814600807/scratchpad/s1/gokturk/'; bpy.ops.wm.open_mainfile(filepath=D+'gokturk.blend'); sc=bpy.context.scene; bpy.data.objects['Kafa'].modifiers['sub'].show_viewport=False
def ev(n):
    e=bpy.data.objects[n].evaluated_get(dg); m=e.to_mesh(); return np.array([v.co[:] for v in m.vertices]),[tuple(p.vertices) for p in m.polygons]
arm=bpy.data.objects['Gokturk_iskelet']
for f in (97,150,223):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); H=arm.pose.bones['mixamorigHead']; M=np.array(H.matrix@H.bone.matrix_local.inverted())[:3,:3]; fw=Vector(M@np.array([0,-1,0])); X=M@np.array([1,0,0]); Z=M@np.array([0,0,1]); v,p=ev('Kafa'); T=BVHTree.FromPolygons(v.tolist(),p)
    for n in ('Goz_sol','Goz_sag'):
        w,q=ev(n); q=[k for k in q if max(k)<770]; E=BVHTree.FromPolygons(w.tolist(),q); C=(w[:770].min(0)+w[:770].max(0))/2; bad=[];gap=[]
        for a in np.linspace(-.011,.011,23):
            for b in np.linspace(-.010,.010,21):
                o=Vector(C+X*a+Z*b)+fw*.08; h=T.ray_cast(o,-fw); g=E.ray_cast(o,-fw)
                if h[0] and g[0]: gap.append((g[3]-h[3])*1000); 
                if g[0] and h[0] and g[3]<h[3]: bad.append((round((h[3]-g[3])*1000,2),round(b*1000)))
        print('GOZ',f,n,'eye in front of lid:',len(bad),'of',len(gap),'worst',max(bad) if bad else 0,'heights',sorted(set(b for _,b in bad)))
me=bpy.data.objects['Kafa'].data; P=np.array([v.co[:] for v in me.vertices]); c=np.array([d.color[:] for d in me.color_attributes['ToneBase'].data]); A=np.array([d.color[:] for d in me.color_attributes['ToneA'].data])
s=(np.abs(np.abs(P[:,0])-.034)<.008)&(P[:,1]<-.09)
for z0 in np.arange(1.680,1.712,.003):
    m=s&(np.abs(P[:,2]-z0)<.0015); print('RENK z %.3f'%z0,m.sum(),c[m,:3].mean(0).round(3),c[m,:3].min(0).round(3),'sock',A[m,2].mean().round(2))
