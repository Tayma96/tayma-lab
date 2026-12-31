"""numpy body solver for every actor in this scene (method of s1/gokturk/poz.py, but driven by world directions instead of angles).
Aktor(scale).coz(...) -> dict bone -> 3x3 local rotation + hips offset;  basis() -> matrix_basis for Blender."""
import numpy as np, os
D_=os.path.dirname(os.path.abspath(__file__))+'/'
Z=np.load(D_+'_rig.npz'); CO=Z['co']; TRI=Z['tri']; W=Z['W']; BN=[str(x) for x in Z['bones']]; PAR=Z['par']; REST=Z['rest']; NM=[str(x) for x in Z['names']]
W=np.stack([W[:,NM.index(b)] if b in NM else np.zeros(len(CO)) for b in BN],1); I={b.replace('mixamorig',''):i for i,b in enumerate(BN)}; H=REST[:,:3,3]; C4=np.c_[CO,np.ones(len(CO))]
T4=np.argsort(-W,1)[:,:4]; W4=np.take_along_axis(W,T4,1); W4/=W4.sum(1,keepdims=True)
FING=('Thumb','Index','Middle','Ring','Pinky')
def v3(*a): return np.array(a,float)
def nrm(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-9)
def rot(ax,deg):
    ax=nrm(ax); a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def frame(u,n): u=nrm(u); n=nrm(n-(n@u)*u); return np.stack([u,n,np.cross(u,n)],1)
def yon(up,front):          # body orientation: rest is front -Y, up +Z, left +X.  up is kept exactly
    u=nrm(up); f=np.asarray(front,float); f=nrm(f-(f@u)*u); return np.stack([np.cross(u,f),-f,u],1)
def aa(R):
    c=(np.trace(R)-1)/2; a=np.arccos(np.clip(c,-1,1)); ax=v3(R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]); n=np.linalg.norm(ax)
    if n<1e-7: return v3(0,0,1),0.
    return ax/n,np.degrees(a)
def ara(A,B,t): ax,a=aa(B@A.T); return rot(ax,a*t)@A
def hrest(s):
    w,i,p,m=[H[I[s+'Hand'+k]] for k in ('','Index1','Pinky1','Middle1')]; d=nrm(m-w); a=nrm((i-p)-((i-p)@d)*d); pn=np.cross(d,a)*(1 if s=='Left' else -1); return d,a,pn
HR={s:hrest(s) for s in ('Left','Right')}
class Poz:
    def __init__(s): s.R={b:np.eye(3) for b in I}; s.loc=np.zeros(3)
    def fk(s):
        D=np.zeros((len(BN),4,4))
        for i,b in enumerate(BN):
            X=np.eye(4); r=s.R[b.replace('mixamorig','')]; X[:3,:3]=r; X[:3,3]=H[i]-r@H[i]
            if PAR[i]<0: X[:3,3]+=s.loc
            D[i]=X if PAR[i]<0 else D[PAR[i]]@X
        return D
    def zincir(s,b):        # deform matrix of one bone only (fast)
        c=[]; i=I[b]
        while i>=0: c.append(i); i=PAR[i]
        M=np.eye(4)
        for i in reversed(c):
            X=np.eye(4); r=s.R[BN[i].replace('mixamorig','')]; X[:3,:3]=r; X[:3,3]=H[i]-r@H[i]+(s.loc if PAR[i]<0 else 0); M=M@X
        return M
    def j(s,b): return (s.zincir(b)@np.r_[H[I[b]],1])[:3]
    def setg(s,b,G): p=PAR[I[b]]; s.R[b]=(s.zincir(BN[p].replace('mixamorig',''))[:3,:3].T if p>=0 else np.eye(3))@G
    def skin(s,D=None,sel=None):
        D=s.fk() if D is None else D; sel=slice(None) if sel is None else sel; c=C4[sel]; D3=D[:,:3]; return sum(W4[sel][:,k,None]*np.einsum('vij,vj->vi',D3[T4[sel][:,k]],c) for k in range(4))
def uzuv(P,A,F,N,tgt,pole,GN=None,tw=.5):
    """two-bone reach: A->F->N, joint F goes toward pole. GN = wanted world rotation of N"""
    S=P.j(A); a,b,c=H[I[A]],H[I[F]],H[I[N]]; l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b); v=tgt-S; d=np.linalg.norm(v); dd=np.clip(d,abs(l1-l2)*1.05,(l1+l2)*.997); u=v/d; k=(l1*l1-l2*l2+dd*dd)/(2*dd); hg=np.sqrt(max(l1*l1-k*k,0)); p=nrm(pole-(pole@u)*u); E=S+u*k+p*hg
    nr=np.cross(b-a,c-b); nt=np.cross(E-S,S+u*dd-E)
    if 'Leg' in F: nr=v3(-1,0,0)*np.sign(nr@v3(-1,0,0)) if abs(nrm(nr)@v3(1,0,0))>.3 else v3(-1,0,0); 
    G1=frame(E-S,nt)@frame(b-a,nr).T; P.setg(A,G1); G2=frame(S+u*dd-E,nt)@frame(c-b,nr).T
    if GN is None: P.setg(F,G2); return d/(l1+l2)
    ax=nrm(S+u*dd-E); rel=GN@G2.T; ang=np.degrees(np.arctan2(ax@v3(rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]),np.trace(rel)-1)); P.setg(F,rot(ax,ang*tw)@G2); P.setg(N,GN); return d/(l1+l2)
def el_G(s,hd,ha): d0,a0,_=HR[s]; return frame(hd,ha)@frame(d0,a0).T
def parmak(P,s,ang,thumb=(0,0,0,0),spread=(4,0,-2,-4)):
    """ang: closing angles (k1,k2,k3) for all four fingers or a dict per finger; thumb: (close, oppose, mid, tip)"""
    d0,a0,pn=HR[s]; ax=np.cross(d0,pn); fx=nrm(np.cross(nrm(H[I[s+'HandThumb2']]-H[I[s+'HandThumb1']]),pn))
    for f,sp in zip(FING[1:],spread):
        q=ang[f] if isinstance(ang,dict) else ang
        for k in (1,2,3): P.R[f'{s}Hand{f}{k}']=rot(ax,q[k-1])@(rot(pn,sp*(1 if s=='Left' else -1)) if k==1 else np.eye(3))
    P.R[s+'HandThumb1']=rot(fx,thumb[0])@rot(d0,thumb[1]*(1 if s=='Left' else -1)); P.R[s+'HandThumb2']=rot(fx,thumb[2]); P.R[s+'HandThumb3']=rot(fx,thumb[3])
def coz(hp,hG,cG,kG,kol={},bacak={},omuz={},nk=.5,P=None):
    """hp = hips joint, hG/cG/kG = world orientation of hips, chest, head. kol[side]=dict(w,pole,hd,ha,tw), bacak[side]=dict(w,pole,toe,up)"""
    P=P or Poz(); P.R['Hips']=hG; P.loc=np.asarray(hp,float)-H[I['Hips']]
    for b,t in (('Spine',.35),('Spine1',.7),('Spine2',1.)): P.setg(b,ara(hG,cG,t))
    P.setg('Neck',ara(cG,kG,nk)); P.setg('Head',kG)
    for s in ('Left','Right'): P.R[s+'Shoulder']=omuz.get(s,np.eye(3))
    out={}
    for s,a in kol.items(): out[s]=uzuv(P,s+'Arm',s+'ForeArm',s+'Hand',np.asarray(a['w'],float),np.asarray(a['pole'],float),el_G(s,a['hd'],a['ha']),a.get('tw',.5))
    for s,a in bacak.items():
        G=frame(a['toe'],a['up'])@frame(v3(0,-1,0),v3(0,0,1)).T; out[s+'L']=uzuv(P,s+'UpLeg',s+'Leg',s+'Foot',np.asarray(a['w'],float),np.asarray(a['pole'],float),G,.15)
    P.erim=out; return P
def basis(P):
    o={}
    for i,b in enumerate(BN):
        r=P.R[b.replace('mixamorig','')]; X=np.eye(4); X[:3,:3]=r; X[:3,3]=H[i]-r@H[i]+(P.loc if PAR[i]<0 else 0); o[b]=np.linalg.inv(REST[i])@X@REST[i]
    return o
def iz(*k):
    """keys (frame, value) -> smooth function without overshoot (monotone cubic)"""
    x=np.array([q[0] for q in k],float); y=np.array([np.asarray(q[1],float) for q in k]); sh=y.shape[1:]; y=y.reshape(len(x),-1)
    if len(x)==1: return lambda f:y[0].reshape(sh) if sh else float(y[0,0])
    h=np.diff(x)[:,None]; d=np.diff(y,axis=0)/h; m=np.zeros_like(y)
    for i in range(1,len(x)-1):
        a,b=d[i-1],d[i]; w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; ok=a*b>0; m[i][ok]=((w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)))[ok]
    def fn(f):
        i=int(np.clip(np.searchsorted(x,f,side='right')-1,0,len(x)-2)); H_=h[i,0]; t=np.clip((f-x[i])/H_,0,1); r=(2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*H_*m[i]+(-2*t**3+3*t*t)*y[i+1]+(t**3-t*t)*H_*m[i+1]; return r.reshape(sh) if sh else float(r[0])
    return fn
def izG(*k):   # keyed orientations (frame, up, front)
    u=iz(*[(q[0],nrm(q[1])) for q in k]); f=iz(*[(q[0],nrm(q[2])) for q in k]); return lambda t:yon(u(t),f(t))
def gur(seed,per,amp,dim=1):
    r=np.random.default_rng(seed); k=r.normal(0,1,(int(700/per)+8,dim))
    def fn(f):
        x=(f+100)/per; i=int(np.floor(x)); t=x-i; t=t*t*(3-2*t); q=amp*(k[i]*(1-t)+k[i+1]*t); return float(q[0]) if dim==1 else q
    return fn
