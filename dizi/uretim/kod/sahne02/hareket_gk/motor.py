"""motor.py : anahtar karelerden kanal dizileri (kalca, omurga, kafa, el/ayak hedefleri), nefes, CMU bindirmesi"""
from iskelet import *
from scipy.interpolate import PchipInterpolator as PC
F0,F1=-20,1718; T=np.arange(F0,F1+1); NF=len(T); at=lambda f:f-F0
def ip(ks,d=None):
    "ks: [(f,deger)] -> dizi"
    ks=sorted(ks,key=lambda k:k[0]); f=np.array([k[0] for k in ks],float); v=np.array([k[1] for k in ks],float); assert (np.diff(f)>0).all(),('ayni kare',[int(a) for a,b in zip(f,np.diff(f)) if b<=0])
    if len(f)==1: return np.repeat(v,NF,0)
    return PC(f,v,axis=0)(np.clip(T,f[0],f[-1]))
def iq(ks):
    ks=sorted(ks,key=lambda k:k[0]); q=Ro.from_matrix(np.array([k[1] for k in ks])).as_quat()
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0: q[i]*=-1
    a=ip([(k[0],x) for k,x in zip(ks,q)]); return Ro.from_quat(a).as_matrix()
def uf(up,fw):
    up=nr(np.array(up,float)); fw=np.array(fw,float); fw=nr(fw-up*(fw@up)); left=np.cross(fw,-up); return np.stack([left,-fw,up],-1)
def don(o): return uf(*o) if isinstance(o[0],(tuple,list)) else yon(*o)
sm=lambda x:(lambda t:t*t*t*(10-15*t+6*t*t))(np.clip(x,0,1))
def karis(A,B,w): # donus karisimi
    return A@Ro.from_rotvec(Ro.from_matrix(np.swapaxes(A,1,2)@B).as_rotvec()*w[:,None]).as_matrix()
def kosular(ks,an):
    ks=sorted(ks,key=lambda k:k[0]); R=[[ks[0]]]
    for k in ks[1:]:
        if an(k)==an(R[-1][0]): R[-1].append(k)
        else: R.append([k])
    return R
def agirlik(R):
    W=[]
    for i,r in enumerate(R):
        w=np.ones(NF)
        if i: a,b=R[i-1][-1][0],r[0][0]; w*=sm((T-a)/(b-a))
        if i<len(R)-1: a,b=r[-1][0],R[i+1][0][0]; w*=1-sm((T-a)/(b-a))
        W.append(w)
    return W
CARP=[(1095,1116),(1247,1262)]
CW=np.zeros(NF)
for _a,_b in CARP: CW=np.maximum(CW,sm((T-_a+4)/4)*sm((_b+4-T)/4))
def puruz(a,s,carp=.45):
    "gecis yumusatma: carpmada az, disarida s kare"
    w=(1-CW)[:,None] if a.ndim>1 else 1-CW; return yum(a,s)*w+yum(a,carp)*(1-w)
def puruzD(D,s):
    q=Ro.from_matrix(D).as_quat()
    for i in range(1,len(q)): q[i]*=-1 if q[i]@q[i-1]<0 else 1
    return Ro.from_quat(puruz(q,s)).as_matrix()
def yay(p,w0=15.,ze=.62,on=2):
    "ardindan gelen hareket: hedefi sonumlu yay izler (az tasma, oturma), gecikme 'on' kare onden giderek kapanir"
    h=1/96.; x=p[0].copy(); v=np.zeros(p.shape[1]); o=np.zeros_like(p); g=np.r_[p[on:],np.repeat(p[-1:],on,0)]
    for i in range(len(p)):
        for _ in range(4): v+=h*(w0*w0*(g[i]-x)-2*ze*w0*v); x=x+h*v
        o[i]=x
    return o
def el(ks,K):
    R=kosular(ks,lambda k:(k[1],k[3] is None)); W=agirlik(R); sg=1 if K=='L' else -1; E=EL[K]; av=E['av']; par=[]
    for r in R:
        sp=r[0][1]; M=np.array([sg,-1,1.]) if sp!='w' else np.ones(3); p=ip([(k[0],np.array(k[2])*M) for k in r]); p=yay(p) if sp=='c' else puruz(p,.8) if sp!='w' else p; q=None
        if r[0][3] is not None: q=puruzD(iq([(k[0],cerceve(np.array(k[3],float)*M,np.array(k[4],float)*M)@E['T'].T) for k in r]),1.2)
        par.append((sp,p,q))
    def fn(c):
        tw=np.zeros((NF,3)); do=np.zeros(NF); D=None
        for (sp,p,q),w in zip(par,W):
            S_={'w':np.repeat(np.eye(3)[None],NF,0),'c':c['Dg'],'h':c['Dk'],'p':c['D'][:,0],'u':c['D'][:,IX['LeftUpLeg']],'b':c['D'][:,IX['LeftLeg']]}[sp]; o={'w':0,'c':c['om'],'h':c['goz'],'p':c['X'][:,0],'u':c['X'][:,IX['LeftLeg']],'b':c['X'][:,IX['LeftLeg']]}[sp]; P=np.einsum('fab,fb->fa',S_,p)+o
            if q is not None: DD=S_@q; P=P-np.einsum('fab,b->fa',DD,av); D=DD if D is None else karis(D,DD,np.where(do+w>1e-6,w/(do+w+1e-9),0)); do=do+w
            tw+=w[:,None]*P
        v=np.linalg.norm(np.gradient(tw,axis=0),axis=1)*1000; w=yum(sm((v-10)/30),1.)*(1-CW*.6); tw=tw+(yum(tw,1.5)-tw)*w[:,None]; D=D if D is not None else c['Dg']; D=karis(D,puruzD(D,1.5),w)
        return tw,D,np.clip(yum(do,1.),0,1)
    return fn
AN=XR[IX['LeftFoot']]; 
def ayak(ks,K,kay):
    "ks: (f,mod,pos,oryant) mod s: taban ref noktasi, (h,p,r); a: bilek konumu. kay: ayakkabinin topuktan geri kalmasi"
    sg=1 if K=='L' else -1; an=AN*[sg,1,1]; ref=np.array([an[0],an[1],ZS]); ball=np.array([an[0]+.006*sg,-.13,ZS]); heel=np.array([an[0]-.004*sg,.055,ZS])
    ks=list({k[0]:k for k in ks}.values()); R=kosular(ks,lambda k:k[1]); W=agirlik(R); P=np.zeros((NF,3)); D=None; to=np.zeros(NF); pt=np.zeros(NF); Ps=np.zeros((NF,3)); Ds=None
    for r,w in zip(R,W):
        p=ip([(k[0],k[2]) for k in r]); q=iq([(k[0],don(k[3])) for k in r]); pi=ip([(k[0],k[3][1] if not isinstance(k[3][0],tuple) else 0) for k in r]) if r[0][1]=='s' else np.zeros(NF)
        if r[0][1]=='s':
            h=iq([(k[0],yon(k[3][0])) for k in r]); pv=np.where(pi[:,None]>0,ball,heel); pp=p+np.einsum('fab,fb->fa',h,pv-ref)+np.einsum('fab,fb->fa',q,an-pv); qs=q@Rx(-np.maximum(pi,0)*kay); ps=p+np.einsum('fab,fb->fa',h,pv-ref)+np.einsum('fab,fb->fa',qs,an-pv)
        else: pp=p;qs=q;ps=p
        g=np.where(to+w>1e-6,w/(to+w+1e-9),0); D=q if D is None else karis(D,q,g); Ds=qs if Ds is None else karis(Ds,qs,g); to+=w; P+=w[:,None]*pp; Ps+=w[:,None]*ps; pt+=w*np.clip(pi,0,40)*.55
    dz=np.linalg.norm(np.gradient(P,axis=0),axis=1)*1000+np.linalg.norm(np.gradient(D.reshape(NF,9),axis=0),axis=1)*40; w=yum(sm((dz-1.5)/8),1.)*(1-CW*.5)*(1-sm((T-1140)/4)*sm((1172-T)/4))  # yalniz havadaki ayak
    P=P+(yum(P,1.15)-P)*w[:,None]; Ps=Ps+(yum(Ps,1.15)-Ps)*w[:,None]; D=karis(D,puruzD(D,1.3),w); Ds=karis(Ds,puruzD(Ds,1.3),w); pt=yum(pt,1.)
    return (P,D,pt),(Ds,Ps)
class Yuru:
    "ayak anahtar listesi + adim yardimcisi"
    def __init__(s,ilk): s.k=list(ilk)
    def ek(s,*a): s.k+=a; return s
    def adim(s,f0,f1,xy,h,kal=.06,geri=False,yuk=.0):
        o=s.k[-1]; p0=np.array(o[2],float); p1=np.array([xy[0],xy[1],yuk]); n=f1-f0; h0=o[3][0]; r=o[3][2] if len(o[3])>2 else 0
        if f0>o[0]: s.k.append((f0,'s',tuple(p0),(h0,0,r)))
        a=max(1,round(n*.28)); b=max(a+1,round(n*.6)); g=lambda t:tuple(p0*(1-t)+p1*t)
        if geri: s.k+=[(f0+a,'s',(*g(.04)[:2],kal*.5),(h0,-10,r)),(f0+b,'s',(*g(.62)[:2],kal),(h0*.4+h*.6,14,r)),(f1,'s',tuple(p1),(h,20,0)),(f1+max(2,n//3),'s',tuple(p1),(h,0,0))]
        else: s.k+=[(f0+a,'s',(*g(.02)[:2],kal*.35),(h0,30,r)),(f0+b,'s',(*g(.6)[:2],kal),(h0*.4+h*.6,16,r)),(f1,'s',tuple(p1+[0,0,.004]),(h,-14,0)),(f1+2,'s',tuple(p1),(h,0,0))]
        return s
def nefes(ks):
    v=ip(ks); ph=np.cumsum(v[:,0]/24)*2*np.pi; return (np.sin(ph)+.18*np.sin(2*ph+.6))*v[:,1]
def suz(a,lo,hi): return yum(a,lo)-yum(a,hi)
def can(): # 77_01 kaydindan canli bekleme kipirtisi
    o=cmu('77_01'); n=len(o['pel']); sp=suz(o['sp'],1,18); hk=suz(Ro.from_matrix(np.swapaxes(o['Dg'],1,2)@o['Dk']).as_rotvec(degrees=True),1,18); px=suz(o['pel'],2,24)
    sp=np.clip(sp,-6,6);hk=np.clip(hk,-8,8);px=np.clip(px,-.02,.02); i=np.abs((np.arange(NF)*.8)%(2*(n-1))-(n-1)); g=lambda a:np.stack([np.interp(i,np.arange(n),a[:,k]) for k in range(a.shape[1])],1); return g(sp),g(hk),g(px)
def bind(ad,ayna,esle,kz,c,son=5):
    "CMU govde sapmasi: esle=[(sahne,kayit)], kazanc kz -> c['sp'],c['pel'] z, c['ek_Dpel'] eklenir"
    o=cmu(ad,ayna); f=[a for a,b in esle]; g=[b for a,b in esle]; i=np.interp(T,f,g); w=np.clip((T-f[0])/son,0,1)*np.clip((f[-1]-T)/son,0,1); w=sm(w)*kz; n=len(o['pel']); k=np.arange(n); al=lambda a:np.stack([np.interp(i,k,a[:,q]) for q in range(a.shape[1])],1)
    a,b=int(min(g)),int(max(g)); d=lambda a_:a_-yum(a_,14)
    c['sp']+=al(d(o['sp']))*w[:,None]; yw=Ro.from_matrix(o['Dpel']).as_euler('ZXY',degrees=True); yw[:,0]=np.degrees(np.unwrap(np.radians(yw[:,0]))); e=al(d(yw))*w[:,None]; c['ekpel']+=e; c['pel'][:,2]+=al(d(o['pel']))[:,2]*w
