"""carp.py -- step [first last] : penetration check on baskin.blend (evaluated meshes, vertices inside closed-ish surfaces), depth in mm"""
import bpy,sys,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
S='/tmp/claude-0/s/112814600807/scratchpad'; bpy.ops.wm.open_mainfile(filepath=S+'/s1/baskin/baskin.blend'); sc=bpy.context.scene; O=bpy.data.objects
A=[int(x) for x in sys.argv[sys.argv.index('--')+1:]]; st=A[0]; a,b=(A[1:3] if len(A)>2 else (1,240))
for o in O:
    if o.type=='CURVES': o.hide_viewport=True
    for m in o.modifiers:
        if m.type=='SUBSURF': m.show_viewport=False
def ev(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices); v=np.empty(n*3,np.float32); m.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; p=[tuple(q.vertices) for q in m.polygons]; e.to_mesh_clear(); return v,p
def ic(v,t):
    lo,hi=t[1]; k=np.nonzero(((v>lo)&(v<hi)).all(1))[0]; best=(0,None); k=k[::max(1,len(k)//2500)]
    for i in k:
        p=Vector(v[i]); r=t[0].find_nearest(p)
        if r[0] is None or r[3]<=best[0] or (p-r[0]).dot(r[1])>0: continue
        ok=0
        for d in (Vector((.13,.21,.97)),Vector((.91,-.33,.25)),Vector((-.6,.7,.3))):
            q=p.copy(); c=0
            while c<40:
                h=t[0].ray_cast(q,d)
                if h[0] is None: break
                c+=1; q=h[0]+d*1e-5
            ok+=c&1
        if ok==3: best=(r[3],tuple(np.round(v[i],2).tolist()))
    return best
KAZ=['Kazak','Kazak_A','Kazak_B','Kazak_4']; hero=['Kafa','Eller','Esofman','Coraplar']; pol=[f'{p}_{t}' for p in('P1','P2','P3') for t in('Uniforma','Yumusak','Techizat','Silah')]; sert=['Masa Tabla','Masa Ayak 1','Masa Ayak 2','Masa Ayak 3','Masa Ayak 4','Masa Kusak 1','Masa Kusak 2','Masa Kusak 3','Masa Kusak 4','Kapi','Kapi Kasasi','Sandalye Gokturk','Sandalye Bos','Kanepe','Tasinma Kolisi','Zemin','Sise','Duvar On','Kutu Taban']
W={}; CUT=((1,44,'1'),(45,100,'2'),(101,130,'3a'),(131,158,'3b'),(159,240,'4')); mk=sorted(sc.timeline_markers,key=lambda m:m.frame)
def cek(f): return [n for a_,b_,n in CUT if a_<=f<=b_][0]
def gorunur(p,f):
    from bpy_extras.object_utils import world_to_camera_view as wc
    cam=[m.camera for m in mk if m.frame<=f+240][-1]; sc.camera=cam; q=wc(sc,cam,Vector(p)); return 0<q.x<1 and 0<q.y<1 and q.z>0
def yaz_(x,y,d,f,w):
    k=(x,y,cek(f))
    if d>.004 and d>W.get(k,(0,))[0] and gorunur(w,f): W[k]=(d,f,w)
for f in range(a,b+1,st):
    sc.frame_set(f+240); dg=bpy.context.evaluated_depsgraph_get(); E={}
    for n in KAZ+hero+pol+sert:
        o=O.get(n)
        if o and not o.hide_render: E[n]=ev(o,dg)
    T={n:(BVHTree.FromPolygons(v.tolist(),p),(v.min(0),v.max(0))) for n,(v,p) in E.items()}
    def dene(x,y):
        d,w=ic(E[x][0],T[y])
        if w: yaz_(x,y,d,f,w)
    H=[n for n in KAZ+hero if n in E]; Pn=[n for n in pol if n in E]; R=[n for n in sert if n in E]
    for x in H+Pn:
        for y in R:
            if y=='Zemin':
                z=-E[x][0][:,2].min()
                yaz_(x,y,float(z),f,tuple(np.round(E[x][0][E[x][0][:,2].argmin()],2).tolist()))
            else: dene(x,y)
    for x in Pn:
        for y in H: dene(x,y); dene(y,x)
        for y in Pn:
            if x[:2]<y[:2]: dene(x,y); dene(y,x)
for k,(d,f,w) in sorted(W.items(),key=lambda q:-q[1][0]): print(f'IC ICE plan {k[2]}: {k[0]} -> {k[1]}: {d*1000:.0f} mm, kare {f}, yer {tuple(round(float(t),2) for t in w)}')
print('BITTI',len(W))
