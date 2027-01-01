"""three policemen of our own design -> polis.blend (collection POLIS): per man one skinned uniform, one skinned soft layer (gloves, balaclava, boots) and one mesh of rigid gear; carbine as its own object.
no maker's marks, no unit patches."""
import bpy,sys,os,bmesh,math,numpy as np
from mathutils import Matrix,Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/baskin/'; sys.path.insert(0,D); sys.dont_write_bytecode=True
from kemik import *
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; COL=bpy.data.collections.new('POLIS'); sc.collection.children.link(COL)
NW=W/np.maximum(W.sum(1,keepdims=True),1e-9); wsum=lambda *q:NW[:,[i for i,n in enumerate(BN) if any(t in n for t in q)]].sum(1)
armw,handw,legw=wsum('Arm','Hand'),wsum('Hand'),wsum('Leg','Foot','Toe')
# ------------------------------------------------------------------ materials
class N:
    def __init__(s,ad): s.m=bpy.data.materials.new(ad); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']; s.L=s.t.links.new
    def n(s,t,**k):
        q=s.t.nodes.new(t)
        for a,b in k.items(): setattr(q,a,b)
        return q
    def mt(s,op,*a):
        q=s.n('ShaderNodeMath',operation=op)
        for i,x in enumerate(a):
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: s.L(x,q.inputs[i])
        return q.outputs[0]
    def rest(s): return s.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']
    def noise(s,v,sc,det=3.,r=.55,ofs=(0,0,0),st=(1,1,1)):
        mp=s.n('ShaderNodeMapping'); s.L(v,mp.inputs[0]); mp.inputs['Location'].default_value=ofs; mp.inputs['Scale'].default_value=st; q=s.n('ShaderNodeTexNoise'); s.L(mp.outputs[0],q.inputs['Vector']); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=r; return q.outputs[0]
    def ramp(s,f,a,b): q=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.L(f,q.inputs[0]); q.inputs[1].default_value=a; q.inputs[2].default_value=b; return q.outputs[0]
    def mix(s,f,a,b,bl='MIX'):
        q=s.n('ShaderNodeMix',data_type='RGBA',blend_type=bl); 
        if isinstance(f,(int,float)): q.inputs[0].default_value=f
        else: s.L(f,q.inputs[0])
        for i,x in ((6,a),(7,b)):
            if isinstance(x,tuple): q.inputs[i].default_value=(*x,1)
            else: s.L(x,q.inputs[i])
        return q.outputs[2]
    def bump(s,h,dist,str_=1.):
        q=s.n('ShaderNodeBump'); q.inputs['Distance'].default_value=dist; q.inputs['Strength'].default_value=str_; s.L(h,q.inputs['Height'])
        if s.b.inputs['Normal'].links: s.L(s.b.inputs['Normal'].links[0].from_socket,q.inputs['Normal'])
        s.L(q.outputs[0],s.b.inputs['Normal'])
def kamo(ad,taban,kahve,koyu,rough=.85,dokuma=1.):
    g=N(ad); v=g.rest(); a=g.noise(v,7.5,4.,.62,(3,1,2),(1,1,.75)); b=g.noise(v,11.,4.,.66,(9,4,7),(1,1,.7)); c=g.noise(v,5.,3.,.6,(1,8,3)); col=g.mix(g.ramp(a,.44,.56),taban,kahve); col=g.mix(g.ramp(b,.55,.66),col,koyu); col=g.mix(g.mt('MULTIPLY',g.ramp(c,.52,.66),.55),col,tuple(x*1.45 for x in taban))
    kir=g.noise(v,26.,5.,.7); col=g.mix(g.mt('MULTIPLY',g.ramp(kir,.4,.75),.30),col,(.17,.145,.115)); g.L(col,g.b.inputs['Base Color']); g.b.inputs['Roughness'].default_value=rough; g.b.inputs['Specular IOR Level'].default_value=.25; g.b.inputs['Sheen Weight'].default_value=.12
    f=g.noise(v,95.,3.,.6,(0,0,0),(1,1,.35)); g.bump(f,.0022,.55*dokuma); g.bump(g.noise(v,900.,2.,.6),.00035,.8*dokuma); return g.m
def duz(ad,c1,c2,rough,metal=0.,sc_=60.,bump=.0006,sheen=0.,asin=None):
    g=N(ad); v=g.rest(); f=g.noise(v,sc_,4.,.65); col=g.mix(g.ramp(f,.35,.7),c1,c2)
    if asin: col=g.mix(g.mt('MULTIPLY',g.ramp(g.noise(v,22.,6.,.75),.58,.70),.6),col,asin)
    g.L(col,g.b.inputs['Base Color']); g.b.inputs['Metallic'].default_value=metal; r=g.mt('ADD',rough-.08,g.mt('MULTIPLY',g.noise(v,35.,4.,.7),.18)); g.L(r,g.b.inputs['Roughness']); g.b.inputs['Sheen Weight'].default_value=sheen
    if bump: g.bump(g.noise(v,700. if sheen else 420.,2.,.6),bump,.8)
    return g.m
M_=dict(ceket=kamo('Kamuflaj Ceket',(.135,.095,.086),(.070,.044,.040),(.022,.015,.016)),pantolon=kamo('Kamuflaj Pantolon',(.235,.195,.150),(.115,.080,.060),(.040,.030,.027)),
 dokuma=duz('Dokuma Kolan',(.060,.043,.038),(.088,.066,.056),.80,sc_=40.,bump=.0010,sheen=.1,asin=(.13,.105,.085)),kese=kamo('Kese Kumasi',(.105,.080,.070),(.062,.044,.038),(.028,.020,.019),dokuma=1.4),siyah=duz('Siyah Kumas',(.010,.010,.011),(.020,.020,.022),.85,sc_=90.,bump=.0008,sheen=.2),
 kum=duz('Kum Plastik',(.27,.205,.135),(.33,.255,.170),.55,sc_=30.,bump=.0003,asin=(.42,.35,.26)),kumbez=duz('Kum Bez',(.24,.185,.125),(.31,.24,.165),.86,sc_=55.,bump=.0009,sheen=.1),eldiven=duz('Eldiven',(.050,.049,.045),(.082,.078,.070),.72,sc_=45.,bump=.0010,asin=(.10,.07,.045)),bot=duz('Bot Derisi',(.060,.034,.022),(.095,.058,.038),.62,sc_=40.,bump=.0008,asin=(.15,.11,.08)),
 taban=duz('Lastik',(.014,.013,.012),(.028,.025,.022),.8,sc_=60.),plastik=duz('Siyah Plastik',(.011,.011,.012),(.020,.020,.021),.42,sc_=50.,bump=.0002),metal=duz('Silah Metali',(.018,.018,.020),(.032,.032,.034),.38,metal=.7,sc_=40.,bump=.0002,asin=(.16,.16,.17)),celik=duz('Celik',(.42,.42,.43),(.55,.55,.56),.25,metal=1.,sc_=60.,bump=.0001),zeytin=duz('Zeytin',(.060,.062,.036),(.085,.086,.052),.6,sc_=40.,bump=.0003))
g=N('Gozluk Cami'); g.b.inputs['Base Color'].default_value=(.012,.013,.016,1); g.b.inputs['Roughness'].default_value=.055; g.b.inputs['Coat Weight'].default_value=1.; g.b.inputs['Coat Roughness'].default_value=.02; g.b.inputs['IOR'].default_value=1.6; M_['cam']=g.m
g=N('Yazi'); g.b.inputs['Base Color'].default_value=(.50,.49,.44,1); g.b.inputs['Roughness'].default_value=.5; M_['yazi']=g.m
g=N('Lamba'); g.b.inputs['Base Color'].default_value=(.8,.85,.9,1); g.b.inputs['Emission Color'].default_value=(.86,.93,1,1); g.b.inputs['Emission Strength'].default_value=60.; M_['lamba']=g.m
MN=list(M_)
# ------------------------------------------------------------------ piece collector
class Yig:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.w=[];s.r=[];s.n=0
    def ekle(s,v,f,mat,bone,rest=None):
        v=np.asarray(v,float); s.v.append(v); s.f+=[tuple(int(i)+s.n for i in q) for q in f]; s.m+=[MN.index(mat)]*len(f); s.r.append(v if rest is None else rest); s.n+=len(v)
        s.w.append(np.tile(np.eye(len(BN))[I[bone]],(len(v),1)) if isinstance(bone,str) else bone)
    def nesne(s,ad,sub=0,kaydir=0):
        me=bpy.data.meshes.new(ad); V=np.concatenate(s.v); me.from_pydata(V.tolist(),[],s.f); me.polygons.foreach_set('material_index',np.array(s.m,np.int32)); me.polygons.foreach_set('use_smooth',[True]*len(s.f))
        for k in MN: me.materials.append(M_[k])
        me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',(np.concatenate(s.r)+kaydir).astype(np.float32).ravel()); o=bpy.data.objects.new(ad,me); COL.objects.link(o)
        if s.w[0] is not None and s.w[0].shape[1]==len(BN):
            Wt=np.concatenate(s.w)
            for i,b in enumerate(BN):
                q=np.nonzero(Wt[:,i]>1e-3)[0]
                if len(q):
                    vg=o.vertex_groups.new(name=b); val=Wt[q,i]
                    for x in np.unique(np.round(val,3)): vg.add(q[np.round(val,3)==x].tolist(),float(x),'REPLACE')
        if sub: md=o.modifiers.new('sub','SUBSURF'); md.levels=0; md.render_levels=sub; md.use_limit_surface=False; md.quality=1
        return o
def bm_out(bm): bm.verts.index_update(); v=np.array([q.co[:] for q in bm.verts]); f=[[q.index for q in p.verts] for p in bm.faces]; bm.free(); return v,f
def kutu(sz,bev=.006,seg=3,puf=0.):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); [setattr(v,'co',Vector((v.co.x*sz[0],v.co.y*sz[1],v.co.z*sz[2]))) for v in bm.verts]
    bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=min(bev,min(sz)*.48),segments=seg,profile=.6,affect='EDGES')
    if puf:
        bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.4*max(sz)],cuts=5,use_grid_fill=True)
        for v in bm.verts:
            x,z=v.co.x/sz[0]*2,v.co.z/sz[2]*2
            if v.co.y<-sz[1]*.3: v.co.y-=puf*(1-x*x)*(1-z*z)+.0012*math.sin(z*7+x*4)
    return bm_out(bm)
def yer(v,R,p): return np.asarray(v)@np.asarray(R).T+np.asarray(p)
def boru(p,r,n=10,up=None,yassi=None,kapa=True):
    """sweep along points: round (r) or flat strap yassi=(width,thick); up = surface normal per point"""
    p=np.asarray(p,float); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; V=[]; r=np.broadcast_to(r,(len(p),))
    for i in range(len(p)):
        u=np.asarray(up[i] if up is not None and np.ndim(up)==2 else (up if up is not None else ([0,0,1] if abs(T[i][2])<.9 else [0,1,0])),float); s_=np.cross(T[i],u); s_/=np.linalg.norm(s_)+1e-12; u=np.cross(s_,T[i])
        if yassi: w,t=yassi; q=[(-w/2,-t/2),(-w/2+t*.3,t/2),(w/2-t*.3,t/2),(w/2,-t/2)]; V+=[p[i]+s_*a+u*b for a,b in q]
        else: V+=[p[i]+r[i]*(np.cos(a)*s_+np.sin(a)*u) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
    m=4 if yassi else n; F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(len(p)-1) for j in range(m)]
    if kapa: F+=[tuple(range(m))[::-1],tuple((len(p)-1)*m+j for j in range(m))]
    return np.array(V),F
def silindir(a,b,r0,r1=None,n=20,basamak=()):
    a,b=np.array(a,float),np.array(b,float); pts=[a]; rs=[r0]
    for t,r in basamak: pts.append(a+(b-a)*t); rs.append(r)
    pts.append(b); rs.append(r0 if r1 is None else r1); p=np.array(pts); T=nrm(b-a); s_=nrm(np.cross(T,[0,0,1] if abs(T[2])<.9 else [0,1,0])); u=np.cross(s_,T); V=[q+r*(np.cos(x)*s_+np.sin(x)*u) for q,r in zip(p,rs) for x in np.linspace(0,2*np.pi,n,endpoint=False)]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(p)-1) for j in range(n)]+[tuple(range(n))[::-1],tuple((len(p)-1)*n+j for j in range(n))]; return np.array(V),F
def izgara(fn,us,vs,kal=0.):
    """grid surface fn(u,v)->(point,normal); thickness kal outward gives a closed slab with rounded rim"""
    P=[];Nn=[]
    for v in vs:
        for u in us: p,q=fn(u,v); P.append(p); Nn.append(q)
    P,Nn=np.array(P),np.array(Nn); a,b=len(us),len(vs); q=lambda o:[(o+j*a+i,o+j*a+i+1,o+(j+1)*a+i+1,o+(j+1)*a+i) for j in range(b-1) for i in range(a-1)]
    if not kal: return P,q(0)
    V=np.r_[P,P+Nn*kal]; n=len(P); F=[t[::-1] for t in q(0)]+q(n); rim=[i for i in range(a)]+[j*a+a-1 for j in range(1,b)]+[(b-1)*a+i for i in range(a-2,-1,-1)]+[j*a for j in range(b-2,0,-1)]; F+=[(rim[i],rim[(i+1)%len(rim)],rim[(i+1)%len(rim)]+n,rim[i]+n) for i in range(len(rim))]; return V,F
# ------------------------------------------------------------------ body measures
tor=(armw<.3)&(CO[:,2]>.90)&(CO[:,2]<1.50); TH=np.radians(np.arange(-180,180,6)); ZS=np.arange(.91,1.49,.02); EK=np.array([0,-.025])
def govde_r():
    p=CO[tor]; th=np.arctan2(p[:,0]-EK[0],-(p[:,1]-EK[1])); r=np.hypot(p[:,0]-EK[0],p[:,1]-EK[1]); A=np.zeros((len(ZS),len(TH)))
    for i,z in enumerate(ZS):
        for j,t in enumerate(TH):
            m=(np.abs(p[:,2]-z)<.02)&(np.abs((th-t+np.pi)%(2*np.pi)-np.pi)<.09); A[i,j]=r[m].max() if m.any() else 0
    for i in range(len(ZS)): # hollows bridged: support-function hull of each slice
        x,y=A[i]*np.sin(TH),A[i]*np.cos(TH); h=np.array([(x*np.sin(t)+y*np.cos(t)).max() for t in TH]); q=np.array([min(h[k]/max(np.cos(TH[k]-t),1e-3) for k in range(len(TH)) if np.cos(TH[k]-t)>.3) for t in TH]); A[i]=q
    for _ in range(3): A=(np.roll(A,1,1)+2*A+np.roll(A,-1,1))/4; A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
    return A
GR=govde_r(); print('gogus r on',GR[20,30],'yan',GR[20,45])
def G(th,z,off=0.):       # th in degrees, 0 = front, + = his left
    t=np.radians(th); zi=np.clip((z-ZS[0])/.02,0,len(ZS)-1.001); i=int(zi); a=zi-i; ti=(np.degrees(t)+180)/6%len(TH); j=int(ti); b=ti-j; j2=(j+1)%len(TH); r=(GR[i,j]*(1-b)+GR[i,j2]*b)*(1-a)+(GR[i+1,j]*(1-b)+GR[i+1,j2]*b)*a+off; return np.array([EK[0]+r*np.sin(t),EK[1]-r*np.cos(t),z])
def GN(th,z,off=0.): a=G(th+4,z,off)-G(th-4,z,off); b=G(th,min(z+.02,1.47),off)-G(th,z-.02,off); return nrm(np.cross(a,b))
def Gf(th,z,off): n=GN(th,z,off); x=nrm(np.cross(v3(0,0,1),n)*1.); up=np.cross(n,x); return np.stack([x,-n,up],1),G(th,z,off)       # box axes: x sideways, -y outward, z up
hd=(wsum('Head')>.5); HC=v3(0,-.012,1.695)
HD=CO[hd]-HC; HU=HD/np.linalg.norm(HD,axis=1,keepdims=True); HL=np.linalg.norm(HD,axis=1)
def kafa_r(d,c=.985): m=HU@d>c; return float(HL[m].max()) if m.any() else .1
def yon2(ph,al): a,p=np.radians(al),np.radians(ph); return v3(np.sin(a)*np.sin(p),-np.sin(a)*np.cos(p),np.cos(a))
KA=np.arange(-180,181,10); AL=np.arange(0,125,8); KR=np.array([[kafa_r(yon2(p,a),.975) for a in AL] for p in KA]); KR[:,0]=KR[:,0].mean()
for _ in range(3): KR[1:-1]=(KR[:-2]+2*KR[1:-1]+KR[2:])/4; KR[0]=KR[-1]=(KR[1]+KR[-2])/2; KR[:,1:-1]=(KR[:,:-2]+2*KR[:,1:-1]+KR[:,2:])/4
def K(ph,al,off):
    a=(ph+180)%360/10; i=int(a)%36; t=a-int(a); b=np.clip(al/8,0,len(AL)-1.001); j=int(b); u=b-j; r=(KR[i,j]*(1-t)+KR[i+1,j]*t)*(1-u)+(KR[i,j+1]*(1-t)+KR[i+1,j+1]*t)*u; d=yon2(ph,al); return HC+d*(r+off)
def KN(ph,al,off):
    if al<4: return v3(0,0,1)
    return nrm(np.cross(K(ph,al+3,off)-K(ph,al-3,off),K(ph+3,al,off)-K(ph-3,al,off)))
def kask_z(ph): p=abs((ph+180)%360-180); return float(np.interp(p,[0,35,60,80,105,130,180],[1.757,1.755,1.765,1.768,1.742,1.688,1.672]))
def kask_al(ph,off=.024): # polar angle where the shell reaches its lower edge
    A=np.linspace(30,122,60); z=np.array([K(ph,a,off)[2] for a in A]); return float(np.interp(-kask_z(ph),-z,A))
def bilek_r(bone,ch,t): # limb: radius of the body around bone axis at fraction t
    a,b=H[I[bone]],H[I[ch]]; d=b-a; c=a+d*t; q=CO-c; u=nrm(d); s=np.abs(q@u)<.012; m=s&(NW[:,I[bone]]+NW[:,I[ch]]>.4); r=q[m]-np.outer(q[m]@u,u); return c,u,r
def kemer(Y,bone,ch,t,off,w,mat,th=.003,n=36,wb=None):
    c,u,r=bilek_r(bone,ch,t); e1=nrm(np.cross(u,[0,1,0])); e2=np.cross(u,e1); P=[];U=[]
    for a in np.linspace(0,2*np.pi,n+1): d=np.cos(a)*e1+np.sin(a)*e2; R=(r@d).max()+off; P.append(c+d*R); U.append(d)
    Y.ekle(*boru(P,0,up=np.array(U),yassi=(w,th),kapa=False),mat,wb or bone); return c,u,r
def kapak(Y,c,n,up,w,h,d,mat,bone,kal=.004):   # hard shell pad
    n,up=nrm(n),nrm(up); x=np.cross(up,n)
    def fn(u,v): r2=(abs(u)**2.6+abs(v)**2.6); k=max(0,1-r2)**.45; return c+x*u*w/2+up*v*h/2+n*d*k,nrm(n*.9+x*u*.7+up*v*.6)
    us=np.linspace(-.98,.98,13); vs=np.linspace(-.98,.98,15); 
    f2=lambda u,v:fn(u*math.sqrt(1-v*v*.42),v*math.sqrt(1-u*u*.42)); Y.ekle(*izgara(f2,us,vs,kal),mat,bone)
    for v0 in (-.45,0,.45): Y.ekle(*boru([f2(u,v0)[0]+n*kal for u in np.linspace(-.6,.6,7)],.0022,6),mat,bone)
# ------------------------------------------------------------------ soft layers cut from the body
def yumusak(Y,mask,off,smooth,mat,koru=None):
    t=TRI[mask[TRI].all(1)]; u,inv=np.unique(t,return_inverse=True); F=inv.reshape(-1,3); P=CO[u]; n=len(u); e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=np.r_[e,e[:,::-1]]; dg=np.bincount(e[:,0],minlength=n)
    lap=lambda v,l:v+l*(np.stack([np.bincount(e[:,0],v[e[:,1],i],n) for i in range(v.shape[1])],1)/np.maximum(dg,1)[:,None]-v)
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); nn=np.zeros_like(P); [np.add.at(nn,F[:,j],fn) for j in range(3)]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12); Q=P.copy()
    for _ in range(smooth): Q=lap(Q,.5); d=((Q-P)*nn).sum(1); Q+=nn*np.maximum(0,-d)[:,None]
    for _ in range(4): nn=lap(nn,.5)
    nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12); o=off(P) if callable(off) else off; Q=Q+nn*(o[:,None] if np.ndim(o) else o); w=NW[u]
    Y.ekle(Q,F,mat,w); return Q
TARA={}
def polis(ad,no,kask='kum',kiyma=0,isik=False,dolu=0):
    ofs=np.array([no*3.7,no*1.9,no*5.3])
    # uniform
    q=np.load(D+'_uni.npz'); Y=Yig(); Fq=q['F']; mt=q['ust'][Fq].mean(1)>.5; Y.v=[q['v']]; Y.w=[q['W']]; Y.r=[q['Q']]; Y.f=[tuple(int(a) for a in t) for t in Fq]; Y.m=[MN.index('ceket' if a else 'pantolon') for a in mt]; Y.n=len(q['v']); Y.nesne(ad+'_Uniforma',1,ofs)
    # soft
    Y=Yig(); z=CO[:,2]
    yumusak(Y,(z>1.475)&(armw<.12)&(np.abs(CO[:,0])<.12),.0042,16,'siyah'); yumusak(Y,(handw>.42),lambda P:np.full(len(P),.0021),3,'eldiven'); yumusak(Y,(legw>.5)&(z<.275)&(z>=0),lambda P:np.where(P[:,2]<.10,.0085,.0075),30,'bot'); Y.nesne(ad+'_Yumusak',0,ofs)
    # rigid gear
    Y=Yig(); B='Spine2'
    def panel(c,wd,z0,z1,off,kal,mat):   # plate bag, flatter than the body
        def fn(u,v):
            zz=z0+(z1-z0)*v; w=wd*(1-.42*np.clip((v-.72)/.28,0,1)**1.4); th=c+u*w; pt=G(th,zz,off); return pt,GN(th,zz,off)
        Y.ekle(*izgara(fn,np.linspace(-1,1,17),np.linspace(0,1,17),kal),mat,B)
        for k in range(7):         # webbing rows with stitched cells
            zz=z0+.022+k*.038
            if zz>z1-.075: break
            for s0 in np.linspace(-.92,.62,6): Y.ekle(*boru([G(c+(s0+t*.29)*wd,zz,off+kal+.0012+.0022*math.sin(math.pi*t)) for t in np.linspace(0,1,5)],0,up=np.array([GN(c+(s0+t*.29)*wd,zz) for t in np.linspace(0,1,5)]),yassi=(.024,.0022)),'dokuma',B)
    panel(0,40,1.085,1.425,.020,.032,'kese'); panel(180,42,1.085,1.445,.020,.034,'kese')
    for sg in (1,-1):       # side bands, shoulder straps
        def fn(u,v): th=sg*(36+u*108); zz=1.095+.135*v; return G(th,zz,.015),GN(th,zz)
        Y.ekle(*izgara(fn,np.linspace(0,1,17),np.linspace(0,1,7),.012),'kese',B)
        for k in range(3): Y.ekle(*boru([G(sg*(44+t*92),1.115+.044*k,.0295) for t in np.linspace(0,1,16)],0,up=np.array([GN(sg*(44+t*92),1.115+.044*k) for t in np.linspace(0,1,16)]),yassi=(.024,.0024)),'dokuma',B)
        xs=.092*sg; ys=np.linspace(-.115,.095,13); tz=np.array([CO[tor&(np.abs(CO[:,0]-xs)<.025)&(np.abs(CO[:,1]-y_)<.018)][:,2].max(initial=1.40) for y_ in ys]); tz=np.convolve(np.pad(tz,2,'edge'),np.ones(5)/5,'valid'); pth=np.r_[[G(sg*24,1.40,.046)],np.stack([xs+0*ys,ys,tz+.030],1),[G(180-sg*22,1.42,.050)]]; up=np.r_[[GN(sg*24,1.4)],np.stack([0*ys,(ys+.01)*4,1+0*ys],1),[GN(180-sg*22,1.42)]]; Y.ekle(*boru(pth,0,up=up,yassi=(.062,.016)),'kese',B); Y.ekle(*boru(pth+up/np.linalg.norm(up,axis=1,keepdims=True)*.010,0,up=up,yassi=(.026,.004)),'dokuma',B)
    def kese(th,zz,sz,off=.052,mat='kese',kapakli=True,puf=.004,bone=B):
        R,p=Gf(th,zz,off+sz[1]/2); v,f=kutu(sz,.007,3,puf); Y.ekle(yer(v,R,p),f,mat,bone)
        if kapakli: v,f=kutu((sz[0]*1.04,sz[1]*1.10,sz[2]*.34),.005,3,.002); Y.ekle(yer(v,R,p+R@v3(0,-.002,sz[2]*.36)),f,mat,bone); v,f=kutu((.020,.004,sz[2]*.40),.0015,2); Y.ekle(yer(v,R,p+R@v3(0,-sz[1]*.62-puf*.6,sz[2]*.16)),f,'dokuma',bone)
        return R,p
    for i,th in enumerate((-25,-1,23)):     # magazines with elastic
        R,p=kese(th,1.150,(.074,.030,.115),kapakli=(no+i)%3==0)
        if (no+i)%3: 
            v,f=kutu((.062,.021,.060),.004,2); Y.ekle(yer(v,R,p+R@v3(0,.001,.070)),f,'plastik',B); Y.ekle(*boru([p+R@v3(x_,-.020-.010*math.cos(x_*36),.052+.030*math.cos(x_*40)) for x_ in np.linspace(-.036,.036,9)],.0022,6),'siyah',B)
    R,p=kese(66+no*4,1.165,(.062,.038,.130),.030,'siyah',False); Y.ekle(*silindir(p+R@v3(.018,0,.06),p+R@v3(.026,.02,.235),.0055,.0035,8,((.25,.0045),)),'plastik',B); Y.ekle(*silindir(p+R@v3(-.012,0,.06),p+R@v3(-.012,0,.082),.008,.007,10),'plastik',B)
    kese(-70+no*5,1.155,(.115,.052,.125),.030); kese(-14,1.268,(.120,.022,.060),.052,'kese',no!=1)
    if no!=0: kese(158,1.16,(.120,.045,.115),.054)
    kese(196,1.15,(.085,.034,.125),.054,'kese')
    if no==2: kese(178,1.28,(.13,.05,.10),.054)
    # name fields, own lettering
    def yazi(th,zz,w,h,off,yz):
        R,_=Gf(th,zz,off); 
        def fn(u,v): t=th+(u-.5)*w/.155*57.3*(1 if abs(th)<90 else .95); q=zz+(v-.5)*h; return G(t,q,off),GN(t,q)
        Y.ekle(*izgara(fn,np.linspace(0,1,15),np.linspace(0,1,5),.003),'siyah',B)
        cu=bpy.data.curves.new('y','FONT'); cu.body='POLİS'; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=1.; cu.resolution_u=3; o=bpy.data.objects.new('y',cu); sc.collection.objects.link(o); bpy.context.view_layer.update(); me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.25],cuts=2); v,f=bm_out(bm); bpy.data.objects.remove(o)
        a,b=v.min(0),v.max(0); v=(v-(a+b)/2)/(b-a)[[0,1,1]]; bold=1.0
        P=np.array([fn(.5+q[0]*.84*bold,.5+q[1]*.66)[0]+fn(.5+q[0]*.84,.5+q[1]*.66)[1]*.0042 for q in v]); Y.ekle(P,f,'yazi',B)
    yazi(-2,1.366,.142,.046,.0555,0); yazi(180,1.345,.215,.075,.0560,0)
    # sling over the chest, belt, holster
    ts=np.linspace(0,1,22); sl=lambda t:G(58-106*t,1.44-.42*t,.060+.022*math.sin(math.pi*t)**.5); Y.ekle(*boru([sl(t) for t in ts],0,up=np.array([GN(58-106*t,1.44-.42*t) for t in ts]),yassi=(.036,.003)),'dokuma',B)
    an=np.linspace(-180,180,61); Y.ekle(*boru([G(a,.985,.016) for a in an],0,up=np.array([GN(a,.985) for a in an]),yassi=(.048,.006),kapa=False),'dokuma','Hips'); R,p=Gf(0,.985,.024); v,f=kutu((.062,.012,.046),.004,3); Y.ekle(yer(v,R,p),f,'metal','Hips')
    for th in (118,146): R,p=kese(th,.965,(.075,.035,.11),.018,'kese',True,bone='Hips')
    R,p=kese(178,.975,(.10,.03,.075),.018,'siyah',True,bone='Hips')
    Lb='RightUpLeg'; R,p=v3(0,0,0),None; c,u,r=bilek_r(Lb,'RightLeg',.33); d=v3(-1,.12,0); d=nrm(d-(d@u)*u); e=(r@d).max(); Rh=np.stack([np.cross(d,-u)*-1,-d,-u],1); p=c+d*(e+.030); v,f=kutu((.075,.012,.16),.006,3); Y.ekle(yer(v,Rh,p-d*.012),f,'kum',Lb); v,f=kutu((.046,.034,.150),.007,3); Y.ekle(yer(v,Rh,p+d*.012-v3(0,0,.01)),f,'zeytin',Lb); v,f=kutu((.030,.028,.085),.006,3); Y.ekle(yer(v,Rh@rot((0,1,0),-18),p+d*.014+v3(0,.028,.092)),f,'plastik',Lb)
    for t in (.26,.42): kemer(Y,Lb,'RightLeg',t,.017,.036,'kumbez')
    for s,sg in (('Left',1),('Right',-1)):       # knee and elbow pads
        k_=H[I[s+'Leg']]; c,u,r=bilek_r(s+'UpLeg',s+'Leg',.99); fr=nrm(v3(.05*sg,-1,.05)); e=(r@fr).max(); kapak(Y,k_+fr*(e+.012)+v3(0,0,.005),fr,v3(0,0,1),.135,.185,.036,'kum',s+'Leg')
        for t in (.09,-.06): 
            if t>0: kemer(Y,s+'Leg',s+'Foot',t+.05,.014,.030,'kumbez')
            else: kemer(Y,s+'UpLeg',s+'Leg',.90,.017,.030,'kumbez')
        a,b=H[I[s+'ForeArm']],H[I[s+'Hand']]; ou=nrm(-(H[I[s+'Arm']]+H[I[s+'Hand']])/2+a); ax=nrm(b-H[I[s+'Arm']]); c,u,r=bilek_r(s+'Arm',s+'ForeArm',.99); e=(r@ou).max(); kapak(Y,a+ou*(e+.012),ou,ax,.095,.135,.026,'zeytin',s+'ForeArm',.003); kemer(Y,s+'ForeArm',s+'Hand',.22,.013,.026,'kumbez')
        kemer(Y,s+'ForeArm',s+'Hand',.955,.0045,.030,'eldiven',.0035); c,u,r=bilek_r(s+'ForeArm',s+'Hand',.955)
        # knuckle guard + finger pads on the back of the hand
        d0,a0,pn=HR[s]; ks=np.array([H[I[f'{s}Hand{f}1']] for f in ('Index','Middle','Ring','Pinky')]); hv=CO[(handw>.6)&((CO[:,0]>0)==(sg>0))]
        def ust(q): m=np.linalg.norm((hv-q)-np.outer((hv-q)@pn,pn),axis=1)<.007; return q-pn*(-((hv[m]-q)@pn).min() if m.any() else .012)
        kp=np.array([ust(q+d0*.003) for q in ks])-pn*.0035; pp=np.r_[[kp[0]+a0*.010+pn*.004],kp,[kp[-1]-a0*.009+pn*.004]]; tt=np.linspace(0,len(pp)-1,22); pp=np.stack([np.interp(tt,range(len(pp)),pp[:,i]) for i in range(3)],1); Y.ekle(*boru(pp,0,up=-pn,yassi=(.024,.0065)),'plastik',s+'Hand')
        for f in ('Index','Middle','Ring','Pinky'):
            for kk in (1,2):
                a_,b_=H[I[f'{s}Hand{f}{kk}']],H[I[f'{s}Hand{f}{kk+1}']]; m=ust(a_*.42+b_*.58)-pn*.0020; dd=nrm(b_-a_); R=np.stack([np.cross(pn,dd),pn,dd],1); v,f_=kutu((.0125,.0040,np.linalg.norm(b_-a_)*.52),.0016,2); Y.ekle(yer(v,R,m),f_,'eldiven',f'{s}Hand{f}{kk}')
        # boots: sole with heel and lug edge, laces
        ft=(NW[:,I[s+'Foot']]+NW[:,I[s+'ToeBase']]>.5)&(CO[:,2]<.05); q=CO[ft][:,:2]; an2=np.linspace(0,2*np.pi,49)[:-1]; cc=q.mean(0); hu=[]
        sup=np.array([(q@np.array([np.cos(t),np.sin(t)])).max() for t in an2]); hu=np.array([(cc+np.array([np.cos(t),np.sin(t)])*(min((sup[k]-cc@np.array([np.cos(an2[k]),np.sin(an2[k])]))/max(np.cos(an2[k]-t),1e-2) for k in range(48) if np.cos(an2[k]-t)>.2)+.0095)) for t in an2])
        lay=[(-.022,.0),(-.020,.002),(-.004,.0025),(.002,.0045),(.008,.0040),(.010,-.001)]; V=[]; 
        for zz,o in lay: dd=(hu-cc)/np.linalg.norm(hu-cc,axis=1,keepdims=True); V+=[(*(hu[i]+dd[i]*(o+(.0012 if i%2 and zz<0 else 0))),zz) for i in range(48)]
        F=[(l*48+i,l*48+(i+1)%48,(l+1)*48+(i+1)%48,(l+1)*48+i) for l in range(len(lay)-1) for i in range(48)]+[tuple(range(48))[::-1],tuple(5*48+i for i in range(48))]; V=np.array(V); fw=H[I[s+'ToeBase']]-H[I[s+'Foot']]; tb=np.clip(((V-H[I[s+'Foot']])@nrm(fw*[1,1,0])-.095)/.05,0,1); w=np.zeros((len(V),len(BN))); w[:,I[s+'ToeBase']]=tb; w[:,I[s+'Foot']]=1-tb; Y.ekle(V,F,'taban',w)
        for i,zz in enumerate(np.linspace(.115,.245,7)):
            m=(legw>.5)&(np.abs(CO[:,2]-zz)<.008)&((CO[:,0]>0)==(sg>0)); c0=CO[m].mean(0); 
            for y2 in (1,-1): P=[c0+(lambda d:d*(((CO[m]-c0)@d).max()+.0095))(nrm(v3(np.sin(t),-np.cos(t),0)))+v3(0,0,.006*y2*(t/.5)) for t in np.linspace(-.5,.5,9)]; Y.ekle(*boru(P,.0021,6),'dokuma',s+('Foot' if zz<.10 else 'Leg'))
    # hood roll behind the neck
    an=np.radians(np.linspace(-138,138,25)); hp=np.stack([.098*np.sin(an),.012+.088*np.cos(an),1.478+.030*np.cos(an)-.010*np.abs(np.sin(an))],1); rr=.030*np.clip(1.25-np.abs(an)/2.6,.35,1)*(1+.10*np.sin(an*9)); Y.ekle(*boru(hp,rr,14),'ceket',B)
    # ---------------- head
    B='Head'; mk={'kum':'kum','kamo':'ceket','kumkamo':'pantolon'}[kask]
    def fk(u,v): ph=u*360-180; al=v*kask_al(ph); return K(ph,al,.024),KN(ph,al,.024)
    Y.ekle(*izgara(fk,np.linspace(0,1,73),np.linspace(.02,1,26)),mk,B)
    top=[K(p,1.5,.024) for p in np.linspace(-180,170,20)]; Y.ekle(np.array(top),[tuple(range(20))],mk,B)
    ed=[K(p,kask_al(p),.0235) for p in np.linspace(-180,180,91)]; Y.ekle(*boru(ed,.0042,8,kapa=False),'plastik',B); ed2=[K(p,kask_al(p)-1,.013) for p in np.linspace(-180,180,91)]; Y.ekle(*boru(ed2,.010,8,kapa=False),'siyah',B)
    for sg in (1,-1):          # rails with cutouts, ear cups, strap
        ph=np.linspace(58,128,12); 
        for da,wd in ((-5,.010),(-13,.007)): Y.ekle(*boru([K(sg*p,kask_al(p)+da,.0285) for p in ph],0,up=np.array([KN(sg*p,kask_al(p)+da,.0285) for p in ph]),yassi=(wd,.007)),'kum' if kask=='kum' else 'plastik',B)
        for p in ph[::2]: Y.ekle(*boru([K(sg*p,kask_al(p)+a,.0285) for a in (-13,-9,-5)],0,up=KN(sg*p,kask_al(p)-9,.02),yassi=(.006,.007)),'kum' if kask=='kum' else 'plastik',B)
        m=(np.abs(HD[:,2]+.010)<.02)&(np.abs(HD[:,1]-.02)<.02); ex=np.abs(HD[m][:,0]).max(); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=18,v_segments=12,radius=1.); v,f=bm_out(bm); v=np.sign(v)*np.abs(v)**.72; Y.ekle(v*[.021,.034,.044]+HC+v3(sg*(ex+.006),.022,-.014),f,'zeytin',B); Y.ekle(v*[.006,.022,.030]+HC+v3(sg*(ex+.026),.022,-.014),f,'plastik',B)
        cp=[K(sg*62,kask_al(62)-2,.012)]+[HC+(lambda d:d*(kafa_r(d,.99)+.0075))(nrm(d_)) for d_ in (v3(.080*sg,-.045,-.03),v3(.066*sg,-.066,-.075),v3(.036*sg,-.088,-.108),v3(0,-.092,-.114))]; Y.ekle(*boru(cp,0,up=np.array([nrm(np.array(c_)-HC) for c_ in cp]),yassi=(.018,.0025)),'kumbez',B)
    mic=[HC+v3(.098,.0,-.03),HC+v3(.094,-.05,-.052),HC+v3(.062,-.098,-.062),HC+v3(.035,-.118,-.064)]; Y.ekle(*boru(mic,.0022,6),'plastik',B); v,f=kutu((.016,.010,.012),.004,3); Y.ekle(v+mic[-1],f,'siyah',B)
    R=np.stack([v3(1,0,0),-KN(0,58,.024),nrm(np.cross(v3(1,0,0),-KN(0,58,.024)))],1); pm=K(0,kask_al(0)-17,.027); nn_=KN(0,kask_al(0)-17,.024); up_=nrm(v3(0,0,1)-nn_*nn_[2]); R=np.stack([v3(1,0,0),-nn_,up_],1); v,f=kutu((.044,.008,.040),.003,2); Y.ekle(yer(v,R,pm),f,'plastik',B); v,f=kutu((.028,.010,.026),.003,2); Y.ekle(yer(v,R,pm+nn_*.006),f,'metal',B)
    for a,b,c_,d_ in ((-22,22,14,34),(38,80,16,38),(-80,-38,16,38),(150,210,30,55)): Y.ekle(*izgara(lambda u,v:(K(a+(b-a)*u,c_+(d_-c_)*v,.0245),KN(a+(b-a)*u,c_+(d_-c_)*v,.024)),np.linspace(0,1,9),np.linspace(0,1,7),.0018),'kumbez' if kask!='kamo' else 'dokuma',B)
    v,f=kutu((.028,.034,.016),.005,3); Y.ekle(yer(v,np.eye(3),K(180,16,.031)),f,'plastik',B)
    # goggles
    zl=1.6925; fy=lambda x:-.157+3.4*x*x+36*x**4; H_l=lambda x:.0315-.9*x*x*1.9; 
    def lens(u,v): x=(u-.5)*.158; h=H_l(x)+.0005; zz=zl+(v-.5)*2*h-(.012*math.exp(-(x/.012)**2) if v<.5 else 0)*(-1)*(1-2*v); return v3(x,fy(x)+.35*(v-.5)**2*.05,zz),nrm(v3(x*9,-1,(v-.5)*.35))
    Y.ekle(*izgara(lens,np.linspace(0,1,33),np.linspace(0,1,13),.0015),'cam',B)
    rim=[lens(u,1)[0] for u in np.linspace(0,1,25)]+[lens(1,v)[0] for v in np.linspace(.9,.1,5)]+[lens(u,0)[0] for u in np.linspace(1,0,25)]+[lens(0,v)[0] for v in np.linspace(.1,1,6)]; rim=np.array(rim); Y.ekle(*boru(rim,.0062,8,kapa=False),'plastik',B); Y.ekle(*boru(rim*[.955,1,1]+[0,.014,0],.0095,8,kapa=False),'siyah',B); Y.ekle(*boru(rim*[.93,1,1]+[0,.030,0],.0085,8,kapa=False),'siyah',B)
    st=[v3(.081,-.128,zl)]+[K(p,kask_al(p)-a,.031) for p,a in ((52,-1),(66,4),(90,10),(120,16),(150,20),(180,22),(210,20),(240,16),(270,10),(294,4),(308,-1))]+[v3(-.081,-.128,zl)]; tt=np.linspace(0,len(st)-1,60); st=np.stack([np.interp(tt,range(len(st)),np.array(st)[:,i]) for i in range(3)],1); st=np.r_[[st[0]],(st[:-2]+st[1:-1]+st[2:])/3,[st[-1]]]; Y.ekle(*boru(st,0,up=np.array([nrm(q-HC) for q in st]),yassi=(.026,.003)),'siyah',B)
    if isik: a=K(-70,kask_al(70)-20,.045); Y.ekle(*silindir(a+v3(0,.035,0),a+v3(0,-.030,0),.0115,.014,16,((.6,.0115),(.68,.014))),'plastik',B); Y.ekle(*silindir(a+v3(0,-.0295,0),a+v3(0,-.0308,0),.0118,.0118,16),'lamba',B); TARA[ad]=(a+v3(0,-.034,0)).tolist()
    Y.nesne(ad+'_Techizat',0,ofs)
def silah(ad,no):
    Y=Yig(); E=lambda v,f,m:Y.ekle(np.asarray(v),f,m,np.zeros((len(v),1)))
    def b(c,s,m,bev=.003,R=None): v,f=kutu(s,bev,2); E(yer(v,np.eye(3) if R is None else R,c),f,m)
    ry=lambda a:rot((0,1,0),a)
    b((.055,0,.018),(.205,.034,.052),'metal'); b((.05,0,-.012),(.17,.030,.030),'metal'); b((.05,0,.047),(.205,.022,.008),'metal',.0015)
    for i in range(10): b((-.04+i*.020,0,.0525),(.010,.021,.006),'metal',.001)
    E(*silindir((.155,0,.022),(.405,0,.022),.0245,.0245,8),'plastik')
    for i in range(12): b((.170+i*.020,0,.0485),(.010,.021,.007),'metal',.001); b((.170+i*.020,.0245,.022),(.011,.005,.018),'metal',.001); b((.170+i*.020,-.0245,.022),(.011,.005,.018),'metal',.001)
    E(*silindir((.40,0,.022),(.500,0,.022),.0085),'metal'); E(*silindir((.488,0,.022),(.545,0,.022),.0115,.0115,14,((.3,.0125),(.35,.0100),(.5,.0125),(.55,.0100),(.75,.0125))),'metal')
    E(*silindir((.545,0,.022),(.5455,0,.022),.0055,.0055,12),'siyah')
    for i,(x,z,a) in enumerate(((.083,-.045,4),(.088,-.085,8),(.097,-.125,13),(.108,-.160,18))): b((x,0,z),(.058,.022,.048),'plastik',.003,ry(-a))
    b((-.040,0,-.060),(.036,.028,.095),'plastik',.009,ry(20)); b((.010,0,-.036),(.052,.010,.004),'metal',.0015); b((.034,0,-.024),(.004,.010,.024),'metal',.0015); b((.004,0,-.022),(.005,.006,.020),'metal',.002,ry(-12))
    E(*silindir((-.045,0,.018),(-.215,0,.018),.0145,.0145,16),'metal'); b((-.215,0,.006),(.120,.036,.050),'plastik',.010); b((-.235,0,-.028),(.075,.028,.045),'plastik',.010,ry(-24)); b((-.281,0,-.010),(.016,.040,.112),'taban',.006)
    b((.045,0,.066),(.050,.030,.018),'metal'); E(*silindir((.010,0,.086),(.082,0,.086),.0165,.0165,20,((.15,.0165),(.18,.0145),(.8,.0145),(.84,.0165))),'metal'); E(*silindir((.0823,0,.086),(.0826,0,.086),.0145),'cam'); E(*silindir((.0095,0,.086),(.0092,0,.086),.0145),'cam'); b((.045,-.020,.086),(.014,.012,.014),'metal',.003)
    if no!=1: b((-.030,0,.062),(.032,.028,.014),'metal'); E(*silindir((-.062,0,.086),(-.004,0,.086),.0150,.0150,20,((.2,.0135),(.75,.0135),(.8,.015))),'plastik')
    b((.335,0,-.010),(.040,.020,.016),'metal'); E(*silindir((.300,0,-.030),(.405,0,-.030),.0125,.0190,20,((.55,.0125),(.72,.0190))),'plastik'); E(*silindir((.4035,0,-.030),(.4042,0,-.030),.0165,.0165,20),'lamba'); b((.225,0,-.030),(.022,.026,.060),'plastik',.007,ry(-10))
    t=np.linspace(0,1,24); P=np.stack([.30-.52*t,-.030-.012*np.sin(np.pi*t),.004-.17*np.sin(np.pi*t)**.8*(1+.2*t)],1); E(*boru(P,0,up=np.tile([0,1.,0],(24,1)),yassi=(.028,.0025)),'dokuma')
    o=Y.nesne(ad+'_Silah',0,no*2.); o.modifiers.new('n','WEIGHTED_NORMAL').keep_sharp=True; return o
def kelepce():      # two steel rings with ratchet arms and a hinge chain; rings open around local Y
    for nm in ('Kelepce_Sag','Kelepce_Sol'):
        Y=Yig(); a=np.linspace(-2.6,2.6,40); R=.0315
        for zz in (-.0042,.0042): Y.ekle(*boru([(R*1.12*np.cos(t),R*.92*np.sin(t),zz) for t in a[:26]],0,up=np.array([[np.cos(t),np.sin(t),0] for t in a[:26]]),yassi=(.0024,.0045)),'celik',np.zeros((200,1))[:26*4])
        Y.ekle(*boru([(R*1.10*np.cos(t),R*.90*np.sin(t),0) for t in np.linspace(.3,6.2,46)],0,up=np.array([[np.cos(t),np.sin(t),0] for t in np.linspace(.3,6.2,46)]),yassi=(.0050,.0034)),'celik',np.zeros((46*4,1)))
        v,f=kutu((.020,.026,.0125),.003,3); Y.ekle(v+[.040,0,0],f,'celik',np.zeros((len(v),1))); v,f=silindir((.049,0,-.006),(.049,0,.006),.0045); Y.ekle(v,f,'celik',np.zeros((len(v),1))); Y.nesne(nm)
polis('P1',0,'kamo',isik=True); polis('P2',1,'kum'); polis('P3',2,'kumkamo')
for i,a in enumerate(('P1','P2','P3')): silah(a,i)
kelepce(); import json; json.dump(TARA,open(D+'_fener.json','w'))
print([(o.name,len(o.data.vertices)) for o in COL.objects]); bpy.ops.wm.save_as_mainfile(filepath=D+'polis.blend',compress=True)
