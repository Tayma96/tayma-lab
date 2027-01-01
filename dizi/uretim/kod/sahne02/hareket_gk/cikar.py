import bpy,sys,numpy as np
S='/tmp/claude-0/s/112814600807/scratchpad/'; O=S+'s2/hareket_gk/'
for X in 'ABC':
    bpy.ops.wm.open_mainfile(filepath=S+f's2/gokturk/g{X}.blend')
    r=bpy.data.objects['Skeleton']; dg=bpy.context.evaluated_depsgraph_get()
    N=[b.name for b in r.data.bones]; P=[N.index(b.parent.name) if b.parent else -1 for b in r.data.bones]
    R=np.array([b.matrix_local for b in r.data.bones]); M=np.array([r.pose.bones[n].matrix for n in N])
    print(X,np.array(r.matrix_world).round(3).tolist(),'rest-pose fark',np.abs(R-M).max().round(4))
    Q=dict(N=N,P=P,rest=R,poz=M)
    if X=='B':
        b=bpy.data.objects['Fitted body']; 
        for m in b.modifiers: 
            if m.type=='SUBSURF': m.show_viewport=False
        g={v.index:v.name for v in b.vertex_groups}
        W=np.zeros((len(b.data.vertices),len(N)),np.float32)
        for v in b.data.vertices:
            for q in v.groups:
                n=g[q.group]
                if n in N: W[v.index,N.index(n)]+=q.weight
        W/=W.sum(1,keepdims=True)+1e-9
        V=[];F=[];Wl=[];Kl=[];o0=0
        from mathutils import kdtree
        e=b.evaluated_get(dg); me=e.to_mesh(); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        kd=kdtree.KDTree(len(co)); [kd.insert(c,i) for i,c in enumerate(co)]; kd.balance()
        dims=co.min(0),co.max(0); print('govde',dims)
        for nm in ['Fitted body','Gomlek','Pantolon','Ayakkabi','Yaka','Manset.0','Manset.1','Paca kivrimi.0','Paca kivrimi.1','Sac','Left eye','Right eye']:
            ob=bpy.data.objects.get(nm)
            if ob is None or ob.type!='MESH': print('yok',nm); continue
            for m in ob.modifiers:
                if m.type in('SUBSURF','SOLIDIFY'): m.show_viewport=False
            t=bpy.data.objects.new('t',bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))); t.matrix_world=ob.matrix_world; bpy.context.scene.collection.objects.link(t)
            n=len(t.data.polygons); tgt={'Fitted body':16000,'Gomlek':5000,'Pantolon':3500,'Ayakkabi':1500}.get(nm,600)
            d=t.modifiers.new('d','DECIMATE'); d.ratio=min(1,tgt/(n*2 if nm!='Fitted body' else n)); te=t.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); te.calc_loop_triangles()
            v=np.array([t.matrix_world@x.co for x in te.vertices]); f=np.array([x.vertices for x in te.loop_triangles])
            ww=np.zeros((len(v),len(N)),np.float32)
            for i,p in enumerate(v):
                for c,j,dd in kd.find_n(p,4): ww[i]+=W[j]/(dd+1e-4)
            ww/=ww.sum(1,keepdims=True); print(nm,len(v),len(f),v.min(0).round(3),v.max(0).round(3))
            V.append(v);F.append(f+o0);Wl.append(ww);Kl+= [len(V)-1]*len(f); o0+=len(v)
        Q.update(V=np.concatenate(V),F=np.concatenate(F),W=np.concatenate(Wl),K=np.array(Kl),cins=r['x'] if 'x' in r else '')
        for en in ('Left eye','Right eye'):
            eo=bpy.data.objects[en]; c=np.array([eo.matrix_world@v.co for v in eo.data.vertices]); Q[en]=(c.min(0)+c.max(0))/2; print(en,Q[en])
    np.savez_compressed(O+f'rig_{X}.npz',**Q)
