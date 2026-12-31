"""adim 4b: clothes objects + materials (runs inside kur.py). Names: Kazak, Tisort, Esofman, Coraplar"""
import numpy as np, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def _node(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
class _G:
    def __init__(s,nt): s.nt=nt
    def m(s,op,*a):
        n=s.nt.nodes.new('ShaderNodeMath'); n.operation=op
        for i,x in enumerate(a):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: s.nt.links.new(x,n.inputs[i])
        return n.outputs[0]
def _mat(name,col,col2,sw,sh,depth,ribw=4,sheen=.35,fuzz=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; L=nt.links.new; g=_G(nt); M=g.m; b=nt.nodes['Principled BSDF']
    uv=_node(nt,'ShaderNodeUVMap',uv_map='Orgu').outputs[0]; at=lambda n:_node(nt,'ShaderNodeAttribute',attribute_name=n)
    def noise(sc,det=2.,v=uv,r=.55):
        n=_node(nt,'ShaderNodeTexNoise'); L(v,n.inputs['Vector']); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=r; return n
    w=_node(nt,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); w0=_node(nt,'ShaderNodeVectorMath',operation='SUBTRACT'); L(noise(55.,3.).outputs['Color'],w0.inputs[0]); w0.inputs[1].default_value=(.5,.5,.5); L(w0.outputs[0],w.inputs[0]); w.inputs[1].default_value=(.0045,.0045,0); L(uv,w.inputs[2])
    s=_node(nt,'ShaderNodeSeparateXYZ'); L(w.outputs[0],s.inputs[0]); U,V=M('DIVIDE',s.outputs[0],sw),M('DIVIDE',s.outputs[1],sh); rib=at('kaburga').outputs['Fac']
    ax=M('ABSOLUTE',M('SUBTRACT',M('FRACT',U),.5)); leg=M('SQRT',M('MAXIMUM',M('SINE',M('MULTIPLY',ax,6.2832)),0.)); t=M('FRACT',M('ADD',V,M('MULTIPLY',ax,1.35))); yarn=M('POWER',M('MAXIMUM',M('SINE',M('MULTIPLY',t,3.1416)),0.),.55); st=M('MULTIPLY',leg,yarn)
    rb=M('MULTIPLY',M('SMOOTH_MIN',M('ADD',M('MULTIPLY',M('SINE',M('MULTIPLY',U,6.2832/ribw)),1.1),.5),1.,.3),M('MULTIPLY',rib,1.5))
    pv=_node(nt,'ShaderNodeTexVoronoi'); L(uv,pv.inputs['Vector']); pv.inputs['Scale'].default_value=170.; pc=_node(nt,'ShaderNodeSeparateColor'); L(pv.outputs['Color'],pc.inputs[0]); pat=noise(9.,2.).outputs[0]
    rs=_node(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); L(pv.outputs['Distance'],rs.inputs[0]); rs.inputs[1].default_value=.10; rs.inputs[2].default_value=.30; rs.inputs[3].default_value=1.; rs.inputs[4].default_value=0.
    pill=M('MULTIPLY',M('MULTIPLY',rs.outputs[0],M('GREATER_THAN',pc.outputs[0],.86)),M('GREATER_THAN',pat,.50))
    fz=noise(1700.,3.,r=.7).outputs[0]; H=M('ADD',M('ADD',st,rb),M('ADD',M('MULTIPLY',fz,.55*fuzz),M('MULTIPLY',pill,.9*fuzz)))
    bp=_node(nt,'ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=depth; bp.inputs['Filter Width'].default_value=.6; L(H,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    cell=_node(nt,'ShaderNodeCombineXYZ'); L(M('FLOOR',U),cell.inputs[0]); L(M('FLOOR',M('ADD',V,M('MULTIPLY',ax,1.35))),cell.inputs[1]); wn=_node(nt,'ShaderNodeTexWhiteNoise'); L(cell.outputs[0],wn.inputs[0])
    f=M('ADD',M('MULTIPLY',wn.outputs[0],.45),M('ADD',M('MULTIPLY',noise(420.,2.).outputs[0],.35),M('MULTIPLY',noise(6.,3.).outputs[0],.35)))
    mx=_node(nt,'ShaderNodeMix',data_type='RGBA'); L(f,mx.inputs[0]); mx.inputs[6].default_value=(*col,1); mx.inputs[7].default_value=(*col2,1)
    sd=_node(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); sd.inputs[0].default_value=1.; L(mx.outputs[2],sd.inputs[6]); cc=_node(nt,'ShaderNodeCombineColor'); dk=M('ADD',.42,M('MULTIPLY',st,.62)); [L(dk,cc.inputs[i]) for i in range(3)]; L(cc.outputs[0],sd.inputs[7])
    pl=_node(nt,'ShaderNodeMix',data_type='RGBA'); L(M('MULTIPLY',pill,.5),pl.inputs[0]); L(sd.outputs[2],pl.inputs[6]); pl.inputs[7].default_value=(*[min(1,c*1.8) for c in col2],1); L(pl.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.88; b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.45; b.inputs['Sheen Tint'].default_value=(*[min(1,c*3+.2) for c in col2],1); return m
def _finish(o,mat,thick):
    o.parent=arm; md=o.modifiers.new('Armature','ARMATURE'); md.object=arm; o.data.materials.clear(); o.data.materials.append(mat)
    s=o.modifiers.new('sub','SUBSURF'); s.levels=1; s.render_levels=1
    k=o.modifiers.new('kalinlik','SOLIDIFY'); k.thickness=thick; k.offset=1.; k.use_rim=True
    for p in o.data.polygons: p.use_smooth=True
def _garment(key,name,mat,thick):
    K=dict(np.load(D+f'_{key}.npz')); Zp=np.load(D+'_poz.npz'); Zr=np.load(D+'_rig.npz'); bn=[str(q) for q in Zr['bones']]
    Dm=np.array([Zp['D'][bn.index(str(q))] if str(q) in bn else np.eye(4) for q in K['names']]); V=(np.einsum('vb,bij->vij',K['W'],Dm)@np.c_[K['rest'],np.ones(len(K['rest']))][...,None])[:,:3,0]
    if name=='Kazak':           # iron the pinched line under the collar
        e_=np.concatenate([K['F'][:,[0,1]],K['F'][:,[1,2]],K['F'][:,[2,0]]]); e_=np.r_[e_,e_[:,::-1]]; dg_=np.bincount(e_[:,0],minlength=len(V)); w_=(np.clip((.085-K['bdist'])/.03,0,1)*np.clip((K['bdist']-.004)/.01,0,1)*(V[:,2]>1.0))[:,None]
        for _ in range(14): V=V+.6*w_*(np.stack([np.bincount(e_[:,0],V[e_[:,1],i],len(V)) for i in range(3)],1)/dg_[:,None]-V)
    tr=BVHTree.FromPolygons(Zp['v'].tolist(),Zr['tri'].tolist()); mv=0
    for i in range(len(V)):          # out of the body, off the table, off the chair
        h,nn,_,d=tr.find_nearest(Vector(V[i]),.03)
        if h is not None:
            s=(Vector(V[i])-h).dot(nn)
            if s<.0022: V[i]+=np.array(nn)*(.0022-s); mv+=1
    e=np.unique(np.sort(np.concatenate([K['F'][:,[0,1]],K['F'][:,[1,2]],K['F'][:,[2,0]]]),1),axis=0); 
    t=(V[:,1]<-.185)&(V[:,2]<.7475+thick)&(V[:,2]>.70); V[t,2]=.7475+thick; c=(V[:,2]<.4525+thick)&(V[:,1]>-.16)&(np.abs(V[:,0])<.26); V[c,2]=.4525+thick; print(name,'pushed',mv,'table',t.sum(),'chair',c.sum())
    K['rest']=(np.linalg.inv(np.einsum('vb,bij->vij',K['W'],Dm))@np.c_[V,np.ones(len(V))][...,None])[:,:3,0]
    me=bpy.data.meshes.new(name); me.from_pydata(K['rest'].tolist(),[],K['F'].tolist()); n=len(me.vertices); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    me.uv_layers.new(name='Orgu').data.foreach_set('uv',K['uv'].astype(np.float32).ravel()); me.attributes.new('kaburga','FLOAT','POINT').data.foreach_set('value',K['rib'].astype(np.float32))
    W=K['W']
    for i,nm in enumerate(K['names']):
        v=np.nonzero(W[:,i]>1e-4)[0]
        if len(v):
            g=o.vertex_groups.new(name=str(nm)); [g.add([int(j)],float(W[j,i]),'REPLACE') for j in v]
    _finish(o,mat,thick); print(name,n); return o,K
kz,Kk=_garment('kazak','Kazak',_mat('Kazak Orgu',(.052,.066,.050),(.125,.145,.108),.0052,.0040,.0011),.0032)
if os.path.exists(D+'_esofman.npz'): _garment('esofman','Esofman',_mat('Esofman Kumas',(.012,.014,.019),(.028,.031,.040),.0016,.0012,.0003,3,.25,.6),.0016)
def _slice(name,planes,off,smooth,mat,thick,lim=None):
    """close-fitting layer cut from the body with clean plane cuts"""
    b=bpy.data.objects['Vucut_carpisma']; o=b.copy(); o.data=b.data.copy(); o.name=name; o.data.name=name; o.modifiers.clear(); bpy.context.scene.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(o.data)
    if lim: bmesh.ops.delete(bm,geom=[v for v in bm.verts if not lim(v.co)],context='VERTS')
    for co,no in planes: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    for _ in range(smooth): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update(); nn={v:v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co+=nn[v]*off(v.co)
    bm.to_mesh(o.data); bm.free(); me=o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    P=np.array([v.co[:] for v in me.vertices]); vi=np.array([l.vertex_index for l in me.loops]); u=np.arctan2(P[:,0],-P[:,1]-.02)*.075
    me.uv_layers.new(name='Orgu').data.foreach_set('uv',np.stack([u,P[:,2]],1)[vi].astype(np.float32).ravel()); _finish(o,mat,thick); return o,P
import math
pn=Vector((0,-.36,1)).normalized(); top=Vector((0,-.06,1.526)); hgt=lambda c:(Vector(c)-top).dot(pn)
ts,P=_slice('Tisort',[(top,pn),((0,0,1.40),(0,0,-1))],lambda c:.0026+.0014*(1 if hgt(c)>-.016 else 0),6,_mat('Tisort Pamuk',(.40,.385,.34),(.56,.545,.50),.0011,.0008,.00018,3,.1,.4),.0014,lambda c:c.z>1.36 and abs(c.x)<.19 and c.z<1.60)
rb=np.array([1. if hgt(c)>-.016 else 0. for c in P]); ts.data.attributes.new('kaburga','FLOAT','POINT').data.foreach_set('value',rb.astype(np.float32))
_slice('Coraplar',[((0,0,.20),(0,0,1))],lambda c:.003,10,_mat('Corap',(.05,.05,.055),(.09,.09,.10),.0016,.0012,.0003,3,.2,.6),.0015,lambda c:c.z<.24)
# breathing: the chest swells a little, shape key 'Nefes' on sweater and T-shirt
for o in (kz,ts):
    me=o.data; P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); w=np.exp(-((P[:,2]-1.30)/.11)**2)*np.exp(-(P[:,0]/.17)**2)*np.where(P[:,1]<.02,1.,.35)
    o.shape_key_add(name='Basis',from_mix=False); k=o.shape_key_add(name='Nefes',from_mix=False); k.data.foreach_set('co',(P+N*(w*.009)[:,None]+np.array([0,-.003,.003])*w[:,None]).astype(np.float32).ravel())
