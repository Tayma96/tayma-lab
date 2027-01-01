"""carpisma.py -- [step]: penetration check in sahne.blend, deformed meshes, every step-th frame. Prints depth in mm per pair."""
import bpy, sys, numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/sahne.blend'); sc=bpy.context.scene
A=sys.argv[sys.argv.index('--')+1:]; step=int(A[0]) if A else 4; first=int(A[1]) if len(A)>1 else 1; last=int(A[2]) if len(A)>2 else 240
for o in bpy.data.objects:
    if o.type=='CURVES': o.hide_viewport=True
hero=[o for o in bpy.data.collections['GOKTURK'].all_objects if o.type=='MESH' and not o.hide_render and not o.name.startswith('Gozyasi')]
rest=[o for n in('MASA','ODA') for o in bpy.data.collections[n].all_objects if o.type=='MESH' and not o.hide_render]
print('KARAKTER',[(o.name,len(o.data.vertices)) for o in hero])
def ev(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices); v=np.empty(n*3); m.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    p=[tuple(q.vertices) for q in m.polygons]; e.to_mesh_clear(); return v,p
def inside(v,t):   # deepest vertex behind the surface; odd number of hits along two rays means inside
    lo,hi=t[1]; k=np.nonzero(((v>lo)&(v<hi)).all(1))[0]; best=(0,None)
    for i in k[::max(1,len(k)//4000)]:
        p=Vector(v[i]); r=t[0].find_nearest(p)
        if r[0] is None or r[3]<=best[0]: continue
        ok=0
        for d in (Vector((.13,.21,.97)),Vector((.91,-.33,.25))):
            q=p.copy(); c=0
            while c<40:
                h=t[0].ray_cast(q,d)
                if h[0] is None: break
                c+=1; q=h[0]+d*1e-5
            ok+=c&1
        if ok==2: best=(r[3],tuple(np.round(v[i],3)))
    return best
W={}
for f in range(first,last+1,step):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); H={o.name:ev(o,dg) for o in hero}; box=np.concatenate([h[0] for h in H.values()]); lo,hi=box.min(0)-.01,box.max(0)+.01
    for o in rest:
        b=np.array([o.matrix_world@Vector(c) for c in o.bound_box])
        if (b.max(0)<lo).any() or (b.min(0)>hi).any(): continue
        v,p=ev(o,dg)
        if not p: continue
        t=(BVHTree.FromPolygons(v.tolist(),p),(v.min(0),v.max(0)))
        for n,(hv,hp) in H.items():
            d,w=inside(hv,t)
            if d>.0005 and d>W.get((n,o.name),(0,))[0]: W[(n,o.name)]=(d,f,w)
for k,(d,f,w) in sorted(W.items(),key=lambda x:-x[1][0]): print(f'IC ICE {k[0]} -> {k[1]}: {d*1000:.1f} mm, kare {f}, yer {w}')
print('BITTI', len(W),'cakisma')
