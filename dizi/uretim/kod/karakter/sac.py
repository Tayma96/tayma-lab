"""adim 4a: head hair in rest space, parented to the head bone. Runs inside kur.py (uses arm, Kafa) before the pose matters: works on the basis shape."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def _hair():
    rg=np.random.default_rng(17); h=bpy.data.objects['Kafa']; me=h.data
    def get(c,p,n): a=np.empty(len(c)*n); c.foreach_get(p,a); return a.reshape(-1,n)
    ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); nr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
    CO=get(me.vertices,'co',3); NO=get(me.vertices,'normal',3); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); T=T[CO[T][:,:,2].mean(1)>1.60]
    tree=BVHTree.FromPolygons([Vector(v) for v in CO],[tuple(t) for t in T]); a,b,c=CO[T[:,0]],CO[T[:,1]],CO[T[:,2]]; A=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    # hairline: height on the front, rounded temple corner, sideburn, round the ear, nape
    Y=[-.120,-.105,-.094,-.082,-.070,-.058,-.048,-.041,-.034,-.026,-.018,-.004,.012,.024,.036,.055,.10]; ZL=[1.765,1.7655,1.767,1.769,1.764,1.748,1.722,1.697,1.672,1.664,1.676,1.712,1.710,1.690,1.655,1.622,1.612]
    def dist(P):
        x,y,z=P.T; w=.0045*np.sin(x*150+1.)+.003*np.sin(x*330+2)+.0025*np.sin(y*260); peak=-.006*np.exp(-(x/.016)**2)*(y<-.08); return z-np.interp(y,Y,ZL)-w*(y<-.05)-peak
    def sample(n):
        t=rg.choice(len(A),n,p=A/A.sum()); r=rg.random((n,2)); q=np.sqrt(r[:,0]); w=np.stack([1-q,q*(1-r[:,1]),q*r[:,1]],1)[:,:,None]; return (CO[T[t]]*w).sum(1),nr((NO[T[t]]*w).sum(1))
    cr=np.array([.018,.050,1.808])       # crown whorl
    def flow(P,N):
        """combing direction: from the crown outward, fringe pushed to his left, his right side (x<0) lies flat (the hat)"""
        x,y,z=P.T; d=P-cr; d=d-(d*N).sum(1,keepdims=True)*N; d=nr(d); sw=np.stack([-d[:,1],d[:,0],0*x],1)*.45; top=ss(z,1.745,1.785); front=ss(-y,.02,.09)*top
        v=d+sw*top[:,None]*.6+np.stack([.55*front,-.25*front,0*x],1)+np.array([0,.18,-.55])*(1-top)[:,None]; v=v-(v*N).sum(1,keepdims=True)*N; return nr(v)
    nG=520; P,N=sample(60000); dd=dist(P); ear=(np.abs(P[:,0])>.0735)&(P[:,2]<1.716)&(P[:,1]>-.036)&(P[:,1]<.022); ok=(dd>-.002)&~ear; P,N=P[ok],N[ok]
    keep=[]; 
    for i in range(len(P)):          # spaced guides
        if len(keep)>=nG: break
        if not keep or np.min(np.linalg.norm(P[keep]-P[i],axis=1))>.0085*rg.uniform(.7,1.2): keep.append(i)
    GP,GN=P[keep],N[keep]; g=len(GP); K=14
    def length(P): 
        z=P[:,2]; y=P[:,1]; top=ss(z,1.70,1.775); return .026+.044*top+.014*ss(-y,.03,.09)*top+.012*ss(y,.04,.09)*(z<1.70)
    lay=np.where(GP[:,0]<-.02,1.,0.)*.8    # flattened side
    L=length(GP)*rg.uniform(.72,1.22,g); D=flow(GP,GN); mess=rg.normal(0,1,(g,3)); mess=nr(mess); ang=rg.normal(0,.42,g)*(1-.4*lay); B=np.cross(GN,D); D=nr(D*np.cos(ang)[:,None]+B*np.sin(ang)[:,None])
    lift=np.clip(rg.normal(.46,.16,g),.12,.85)*(1-.62*lay); lift*=.40+.60*ss(GP[:,2],1.72,1.775); stick=(GP[:,2]>1.77)&(rg.random(g)<.07)&(lay==0); lift[stick]=.95
    G=np.empty((g,K,3)); G[:,0]=GP; v=nr(D*(1-lift[:,None])+GN*lift[:,None]); st=L/(K-1); wav=rg.uniform(0,6.28,g); amp=rg.uniform(.02,.16,g); side=nr(np.cross(GN,D))
    minh=.0030+.012*rg.random(g)*(1-.75*lay)*(.3+.7*ss(GP[:,2],1.71,1.77))
    sd_=1-ss(GP[:,2],1.755,1.795)
    for k in range(1,K):
        u=k/(K-1); p=G[:,k-1]+v*st[:,None]
        for i in range(g):
            q,nn,_,_=tree.find_nearest(Vector(p[i])); hgt=(p[i]-np.array(q))@np.array(nn); want=minh[i]*min(1,u*3)
            if hgt<want: p[i]+=np.array(nn)*(want-hgt)
            f=np.array(nn); v[i]=v[i]-f*max(0,v[i]@f)*(.16+.20*sd_[i])                 # bend over, follow the skull
        G[:,k]=p; v=nr(v+np.array([0,0,-1.])*((.16+.20*sd_)*(1-.4*lay))[:,None]+side*(amp*np.cos(wav+u*5.))[:,None]+mess*.05)
    # children: blend of the nearest guides, clumped toward the tip
    n=38000; P,N=sample(int(n*3.2)); dd=dist(P); ear=(np.abs(P[:,0])>.0735)&(P[:,2]<1.716)&(P[:,1]>-.036)&(P[:,1]<.022)
    q=ss(dd+rg.normal(0,.0035,len(P)),-.004,.020)*(~ear); ok=rg.random(len(P))<q; P,N,dd=P[ok][:n],N[ok][:n],dd[ok][:n]; n=len(P)
    pts=np.empty((n,K,3)); u=np.linspace(0,1,K); O=G-G[:,:1]
    for s in range(0,n,4000):
        e=slice(s,min(n,s+4000)); d2=((P[e][:,None]-GP[None])**2).sum(2); i=np.argpartition(d2,3,1)[:,:3]; r=np.take_along_axis(d2,i,1); o=np.argsort(r,1); i=np.take_along_axis(i,o,1); r=np.take_along_axis(r,o,1); w=1/(r+4e-6); w/=w.sum(1,keepdims=True)
        bl=(O[i]*w[:,:,None,None]).sum(1); m=len(i); cl=(rg.uniform(.35,.92,m)[:,None]*u[None]**1.3)[:,:,None]; tip=G[i[:,0]]-P[e][:,None]; pts[e]=P[e][:,None]+bl*(1-cl)+tip*cl*np.linspace(0,1,K)[None,:,None]**.5
    ln=rg.uniform(.55,1.12,n)*(.35+.65*ss(dd,-.002,.018)); fz=nr(rg.normal(0,1,(n,3))); ph=rg.uniform(0,6.28,n); wild=(rg.random(n)<.05)*2.2+1; pts=pts[:,:1]+(pts-pts[:,:1])*ln[:,None,None]
    pts+=fz[:,None]*(.0018*wild[:,None]*u[None]**1.5+.0006*np.sin(u[None]*9+ph[:,None])*u[None])[:,:,None]
    flat=pts[:,2:].reshape(-1,3)
    for j in range(len(flat)):
        q,nn,_,d=tree.find_nearest(Vector(flat[j]),.012)
        if q is not None:
            h_=(flat[j]-np.array(q))@np.array(nn)
            if h_<.0012: flat[j]+=np.array(nn)*(.0012-h_)
    pts[:,2:]=flat.reshape(n,K-2,3); pts[:,0]-=N*.0006
    # darker scalp under the hair, so the roots do not shine through
    dv=dist(CO); eV=(np.abs(CO[:,0])>.0725)&(CO[:,2]<1.718)&(CO[:,1]>-.038)&(CO[:,1]<.024); sh=(ss(dv,-.002,.022)*(~eV)*(CO[:,2]>1.6))[:,None]; tb=me.color_attributes['ToneBase']; q=np.empty(len(CO)*4); tb.data.foreach_get('color',q); q=q.reshape(-1,4); q[:,:3]*=1-sh*np.array([.72,.76,.78]); tb.data.foreach_set('color',q.astype(np.float32).ravel())
    m=bpy.data.materials.new('Sac'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); b=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.parametrization='MELANIN'; i=nt.nodes.new('ShaderNodeHairInfo'); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=.86; r.inputs[4].default_value=.985
    nt.links.new(i.outputs['Random'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Melanin']); b.inputs['Melanin Redness'].default_value=.35; b.inputs['Roughness'].default_value=.34; b.inputs['Radial Roughness'].default_value=.45; b.inputs['Random Roughness'].default_value=.3; nt.links.new(b.outputs[0],o.inputs[0])
    cu=bpy.data.hair_curves.new('Sac'); cu.add_curves([K]*n); cu.position_data.foreach_set('vector',pts.astype(np.float32).ravel()); ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); rr=(1-.72*u**2.5)[None]*(5.4e-5*rg.uniform(.75,1.25,n)*(.6+.4*ss(dd,0,.02)))[:,None]; ra.data.foreach_set('value',rr.astype(np.float32).ravel())
    ob=bpy.data.objects.new('Sac',cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(m)
    k_=bpy.data.objects['Sakal']; ob.parent=k_.parent; ob.parent_type='BONE'; ob.parent_bone=k_.parent_bone; ob.matrix_parent_inverse=k_.matrix_parent_inverse
    print('Sac guides',g,'strands',n)
_hair()
