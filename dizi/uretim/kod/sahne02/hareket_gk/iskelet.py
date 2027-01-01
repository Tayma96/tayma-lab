"""iskelet.py : numpy iskelet, CMU okuma, tek bacakli/kollu IK, gri cizim. Kanonik eksen: +x sol, -y on, +z yukari (modelin durusu)."""
import numpy as np,ctypes,json,os,sys
from scipy.spatial.transform import Rotation as Ro
H=os.path.dirname(os.path.abspath(__file__))+'/'; S='/tmp/claude-0/s/112814600807/scratchpad/'
Q=np.load(H+'rig_B.npz',allow_pickle=True); N=[str(x).replace('mixamorig','') for x in Q['N']]; PA=Q['P']; IX={n:i for i,n in enumerate(N)}; J=len(N)
RR=Q['rest'][:,:3,:3].astype(float); XR=Q['rest'][:,:3,3].astype(float); RR/=np.linalg.norm(RR,axis=1,keepdims=True)
GOZ=(Q['Left eye']+Q['Right eye'])/2; ZS=-.016  # taban
nr=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def Rx(a): return Ro.from_euler('x',np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
def Ry(a): return Ro.from_euler('y',np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
def Rz(a): return Ro.from_euler('z',np.asarray(a,float)[...,None] if np.ndim(a) else a,degrees=True).as_matrix()
def yon(yaw,p=0,r=0,s=0):
    "yaw 0 = +Y'ye bakar, + sola doner; p + one egilir; r + sola yatar; s govde ekseni cevresinde sola"
    return Rz(180+np.asarray(yaw,float))@Rx(p)@Ry(r)@Rz(s)
def cerceve(d,h):
    d=nr(d); h=nr(h-(h*d).sum(-1,keepdims=True)*d); return np.stack([d,h,np.cross(d,h)],-1)
L1={};L2={}
for s in('Left','Right'):
    L1['A'+s[0]]=np.linalg.norm(XR[IX[s+'ForeArm']]-XR[IX[s+'Arm']]); L2['A'+s[0]]=np.linalg.norm(XR[IX[s+'Hand']]-XR[IX[s+'ForeArm']])
    L1['B'+s[0]]=np.linalg.norm(XR[IX[s+'Leg']]-XR[IX[s+'UpLeg']]); L2['B'+s[0]]=np.linalg.norm(XR[IX[s+'Foot']]-XR[IX[s+'Leg']])
def iki(a,t,p,l1,l2,yu=.94):
    u=t-a; d=np.linalg.norm(u,axis=-1); u=nr(u); Lm=(l1+l2)*.9985; da=(l1+l2)*yu; dc=np.where(d>da,da+(Lm-da)*(1-np.exp(-np.maximum(d-da,0)/(Lm-da))),np.maximum(d,abs(l1-l2)+.02)); x=(dc**2+l1**2-l2**2)/(2*dc); h=np.sqrt(np.maximum(l1**2-x**2,0)); e=nr(p-(p*u).sum(-1,keepdims=True)*u); return a+u*x[:,None]+e*h[:,None], a+u*dc[:,None], e, d-dc
# --- el verisi
EL={}
for s in('Left','Right'):
    k=s[0]; w=XR[IX[s+'Hand']]; m=XR[IX[s+'HandMiddle1']]; i1=XR[IX[s+'HandIndex1']]; p1=XR[IX[s+'HandPinky1']]; f=nr(m-w); a=i1-p1; n=nr(np.cross(f,a)); n=n if (n*(XR[IX[s+'HandMiddle3']]-m-f*((XR[IX[s+'HandMiddle3']]-m)@f))).sum()>0 else -n; n=nr(n-f*(n@f)); EL[k]=dict(f=f,n=n,T=cerceve(f,n),av=(m*.6+w*.4)+n*.018-w)
PAR=('Index','Middle','Ring','Pinky')
def hesapla(c):
    """c: kare dizileri. pel[F,3], D_pel[F,3,3], sp[F,3] derece donus vektoru, D_kafa, ayL/ayR (bilek[F,3], D[F,3,3]), elL/elR: hedef fonksiyonu, diz, dirsek, parmak, omuz -> G[F,J,3,3] (dunya donusu, D), X[F,J,3]"""
    F=len(c['pel']); D=np.zeros((F,J,3,3)); X=np.zeros((F,J,3)); I=IX; D[:,I['Hips']]=c['Dpel']; X[:,I['Hips']]=c['pel']
    def poz(j): p=PA[j]; X[:,j]=X[:,p]+np.einsum('fab,b->fa',D[:,p],XR[j]-XR[p])
    pr='Hips'; 
    for b,w in(('Spine',.3),('Spine1',.35),('Spine2',.35)):
        poz(I[b]); D[:,I[b]]=D[:,I[pr]]@Ro.from_rotvec(c['sp']*w,degrees=True).as_matrix(); pr=b
    Dg=D[:,I['Spine2']]; rel=Ro.from_matrix(np.swapaxes(Dg,1,2)@c['Dkafa']).as_rotvec(degrees=True); a=np.linalg.norm(rel,axis=1); k=np.minimum(1,82/(a+1e-9)); c['boyun_aci']=a; rel=rel*k[:,None]
    poz(I['Neck']); D[:,I['Neck']]=Dg@Ro.from_rotvec(rel*.45,degrees=True).as_matrix(); poz(I['Head']); D[:,I['Head']]=Dg@Ro.from_rotvec(rel,degrees=True).as_matrix()
    Dk=D[:,I['Head']]; goz=X[:,I['Head']]+np.einsum('fab,b->fa',Dk,GOZ-XR[I['Head']]); c['goz']=goz; c['uzama']={}
    for s in('Left','Right'):
        k=s[0]; sg=1 if k=='L' else -1
        ju,jl,jt,jo=[I[s+q] for q in('UpLeg','Leg','Foot','ToeBase')]; poz(ju); an,Da,par=c['ay'+k]; kp=c['diz'+k]*[sg,-1,1]; pole=np.einsum('fab,fb->fa',c['Dpel'],kp)
        ax_=nr(an-X[:,ju]); best=[]; aci=np.arange(-90,91,12.)
        for q in aci: kk=iki(X[:,ju],an,Ro.from_rotvec(ax_*q,degrees=True).apply(pole),L1['B'+k],L2['B'+k],.985)[0]; best.append((q/40)**2+np.maximum(0,.068-kk[:,2])*300)
        best=np.stack(best,1); w_=np.exp(-4*(best-best.min(1,keepdims=True))); pole=Ro.from_rotvec(ax_*yum((w_*aci).sum(1)/w_.sum(1),1.6)[:,None],degrees=True).apply(pole)
        kn,bi,e,uz=iki(X[:,ju],an,pole,L1['B'+k],L2['B'+k],.985); c['uzama']['B'+k]=uz; c['ayk'+k][1][:]+=bi-an; u=nr(kn-X[:,ju]); f=nr(bi-kn); h=np.cross(e,u); hx=np.array([1.,0,0]); ur=nr(XR[jl]-XR[ju]); fr=nr(XR[jt]-XR[jl])
        D[:,ju]=cerceve(u,h)@cerceve(ur,hx).T; X[:,jl]=kn; D[:,jl]=cerceve(f,h)@cerceve(fr,hx).T; X[:,jt]=bi; D[:,jt]=Da; poz(jo); D[:,jo]=Da@Rx(-par)
    for s in('Left','Right'):
        k=s[0]; sg=1 if k=='L' else -1; om=c['omuz'+k]  # kaldir, one
        js,ja,jf,jh=[I[s+q] for q in('Shoulder','Arm','ForeArm','Hand')]; poz(js)
        for tur in range(2):
            A=X[:,js]+0; ek=np.zeros(F); on=np.zeros(F)
            if tur: v=np.einsum('fba,fb->fa',Dg,tw-X[:,ja])/(L1['A'+k]+L2['A'+k]); ek=np.clip(v[:,2]*16+2,0,20); on=np.clip(-v[:,1]*14-4,-4,14); ek=yum(ek,1.5); on=yum(on,1.5)
            D[:,js]=Dg@Ry(-sg*(om[:,0]+ek))@Rz(-sg*(om[:,1]+on)); poz(ja)
            tw,Dh,dolu=c['el'+k](dict(D=D,X=X,Dg=Dg,Dk=Dk,goz=goz,sg=sg,k=k,om=X[:,ja])); tw=tw+c.get('it'+k,0)
        kut=c['dirsek'+k]*[sg,-1,1]; pole=np.einsum('fab,fb->fa',Dg,kut); ur=nr(XR[jf]-XR[ja]); fr=nr(XR[jh]-XR[jf]); mid=XR[jh]-XR[ja]; er=-nr(mid*((XR[jf]-XR[ja])@mid)/(mid@mid)-(XR[jf]-XR[ja])); hr=np.cross(er,ur); Tr=cerceve(fr,hr).T; ax_=nr(tw-X[:,ja]); best=None; aci=np.arange(-65,66,10.)
        for q in aci:
            po=Ro.from_rotvec(ax_*q,degrees=True).apply(pole); el,bi,e,uz=iki(X[:,ja],tw,po,L1['A'+k],L2['A'+k]); f=nr(bi-el); Df=cerceve(f,np.cross(e,nr(el-X[:,ja])))@Tr; r_=Ro.from_matrix(np.swapaxes(Df,1,2)@Dh).magnitude()*57.3; cst=(dolu*r_/55)**2+(q/45)**2+np.maximum(0,.05-el[:,2])*400; best=(cst[:,None] if best is None else np.c_[best,cst])
        w_=np.exp(-3*(best-best.min(1,keepdims=True))); qa=yum((w_*aci).sum(1)/w_.sum(1),3.); pole=Ro.from_rotvec(ax_*qa[:,None],degrees=True).apply(pole)
        el,bi,e,uz=iki(X[:,ja],tw,pole,L1['A'+k],L2['A'+k]); c['uzama']['A'+k]=uz
        u=nr(el-X[:,ja]); f=nr(bi-el); h=np.cross(e,u); ur=nr(XR[jf]-XR[ja]); fr=nr(XR[jh]-XR[jf]); mid=XR[jh]-XR[ja]; er=-nr(mid*((XR[jf]-XR[ja])@mid)/(mid@mid)-(XR[jf]-XR[ja])); hr=np.cross(er,ur)
        D[:,ja]=cerceve(u,h)@cerceve(ur,hr).T; X[:,jf]=el; Df=cerceve(f,h)@cerceve(fr,hr).T; X[:,jh]=bi
        gev=Df; dh=gev@Ro.from_rotvec((Ro.from_matrix(np.swapaxes(gev,1,2)@Dh).as_rotvec())*dolu[:,None]).as_matrix()
        rv=Ro.from_matrix(dh@np.swapaxes(Df,1,2)).as_quat(); tw_=2*np.arctan2((rv[:,:3]*f).sum(1),rv[:,3]); tw_=(tw_+np.pi)%(2*np.pi)-np.pi; tw_=np.unwrap(np.where(dolu>.02,tw_,0)); tw_-=np.round(np.median(tw_)/(2*np.pi))*2*np.pi; d_=np.degrees(tw_); ds_=np.sign(d_)*np.where(np.abs(d_)>75,75+25*(1-np.exp(-(np.abs(d_)-75)/25)),np.abs(d_)); ds_=np.where(np.abs(d_)>75,ds_,d_); dh=Ro.from_rotvec(f*np.radians(ds_-d_)[:,None]).as_matrix()@dh; tw_=np.radians(ds_); c['bukum'+k]=ds_; c['ham'+k]=d_
        D[:,jf]=Ro.from_rotvec(f*(tw_*.5)[:,None]).as_matrix()@Df; D[:,jh]=dh; E=EL[k]; pk=c['parmak'+k]  # kivrim, acma, basparmak, isaret
        ax=np.cross(E['f'],E['n'])
        def zinc(js,ang,sp_,ax1):
            p=X[:,jh];R_=D[:,jh];pj=jh;mz=np.full(F,9.)
            for z,j in enumerate(js):
                p=p+np.einsum('fab,b->fa',R_,XR[j]-XR[pj]); mz=np.minimum(mz,p[:,2]-.002) if z else mz; r=Ro.from_rotvec(ax1*ang[z][:,None],degrees=True).as_matrix(); r=sp_@r if (z==0 and sp_ is not None) else r; R_=R_@r; pj=j
            return np.minimum(mz,(p+np.einsum('fab,b->fa',R_,(XR[js[2]]-XR[js[1]])*.95))[:,2])
        def kaldir(js,ang,sp_,ax1):
            of_=np.arange(0,86,8.); z=np.stack([zinc(js,[ang[0]-o*.7,ang[1]-o*.45,ang[2]-o*.3],sp_,ax1) for o in of_],1); ok=z>.007; i=np.where(ok.any(1),ok.argmax(1),z.argmax(1)); return yum(of_[i]*1.,1.2)
        for q,nm in enumerate(PAR):
            cur=pk[:,0] if q else pk[:,3]; pj=jh; js=[I[f'{s}Hand{nm}{z}'] for z in(1,2,3)]; ang=[cur*(1-.08*q*(q>0))*g-t for g,t in((72,12),(85,14),(55,14))]; acm=Ro.from_rotvec(E['n']*(pk[:,1]*(1.2-q)*9*sg)[:,None],degrees=True).as_matrix(); ko_=kaldir(js,ang,acm,ax); ang=[a_-ko_*t for a_,t in zip(ang,(.7,.45,.3))]
            for z,j in enumerate(js):
                r=Ro.from_rotvec(ax*ang[z][:,None],degrees=True).as_matrix(); r=acm@r if z==0 else r; X[:,j]=X[:,pj]+np.einsum('fab,b->fa',D[:,pj],XR[j]-XR[pj]); D[:,j]=D[:,pj]@r; pj=j
        pj=jh; js=[I[f'{s}HandThumb{z}'] for z in(1,2,3)]; ang=[pk[:,2]*t for t in(18,28,40)]; ko_=kaldir(js,ang,None,ax); ang=[a_-ko_*t for a_,t in zip(ang,(.7,.45,.3))]
        for z,j in enumerate(js): X[:,j]=X[:,pj]+np.einsum('fab,b->fa',D[:,pj],XR[j]-XR[pj]); D[:,j]=D[:,pj]@Ro.from_rotvec(ax*ang[z][:,None],degrees=True).as_matrix(); pj=j
    return D,X
def yum(a,s):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(a,s,axis=0,mode='nearest')
def yerel(D,X):
    "pose bone matrix_basis dortlusu + kalca konumu (armature uzayi)"
    G=D@RR; B=np.zeros_like(G)
    for j in range(J):
        p=PA[j]; B[:,j]=RR[j].T@G[:,j] if p<0 else (RR[p].T@RR[j]).T@np.swapaxes(G[:,p],1,2)@G[:,j]
    q=Ro.from_matrix(B.reshape(-1,3,3)).as_quat().reshape(len(D),J,4)[:,:,[3,0,1,2]]
    for f in range(1,len(q)): q[f]*=np.where((q[f]*q[f-1]).sum(-1,keepdims=True)<0,-1,1)
    return q,np.einsum('ba,fb->fa',RR[0],X[:,0]-XR[0])
# --- deri
M0=Q['poz'].astype(float); V0=np.c_[Q['V'],np.ones(len(Q['V']))]; FC=Q['F'].astype(np.int32); WW=Q['W'].astype(float); KI=Q['K']
VL=np.einsum('jab,vb->jva',np.linalg.inv(M0),V0)[:,:,:3]
AYK=KI==3; VA=np.zeros(len(V0),bool); VA[np.unique(FC[AYK])]=1
def deri(D,X,Dayak=None):
    "tek kare. Dayak: ayakkabinin ayaktan ayri donusu {'L':(D,bilek)}"
    G=D@RR; V=np.zeros((len(V0),3))
    for j in range(J):
        w=WW[:,j]; m=w>1e-4; V[m]+=w[m,None]*(VL[j,m]@G[j].T+X[j])
    if Dayak:
        for k,s in(('L',1),('R',-1)):
            j=IX[('Left' if s>0 else 'Right')+'Foot']; m=VA&(V0[:,0]*s>0); D_,p=Dayak[k]; V[m]=(VL[j,m]@(D_@RR[j]).T)+p
    return V
lib=ctypes.CDLL(H+'ras.so'); RENK=np.array([[205,165,140],[196,190,170],[95,85,75],[110,70,45],[196,190,170],[170,160,140],[170,160,140],[75,68,60],[75,68,60],[240,240,240],[240,240,240]],np.uint8)
def kutle(pts,r,renk):
    "elipsoid parcalari (goblin vekili)"
    th=np.linspace(0,np.pi,7);ph=np.linspace(0,2*np.pi,10)[:-1]; V=[];F=[]; 
    for (a,b),rr in zip(pts,r):
        a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); z=d/(l+1e-9) if l>1e-6 else np.array([0,0,1.]); x=nr(np.cross(z,[.3,.9,.1])); y=np.cross(z,x); o=len(V)
        for t in th:
            for p in ph: V.append((a+b)/2+rr*np.sin(t)*(np.cos(p)*x+np.sin(p)*y)+z*np.cos(t)*(l/2+rr))
        for i in range(6):
            for j in range(9): q=o+i*9+j; w=o+i*9+(j+1)%9; F+=[(q,w,q+9),(w,w+9,q+9)]
    return np.array(V),np.array(F),np.tile(np.array(renk,np.uint8),(len(F),1))
KAM=json.load(open(S+'s2/senaryo/kameralar.json'))
KT0={'P24':((-.15,-5.3,.30),(-.12,-6.2,.72))} # oneri: kendi ayaklari gorunsun
KDZ={'P24':.08,'P07':.07,'P09':.05,'P10':.05,'P11':.05,'P13':.05,'P16':.05} # model 1,56 m: plan 1,50 sayiyor
_b=(KI==0)&(Q['V'][FC].mean(1)[:,2]<.16); FC=FC[~_b]; KI=KI[~_b]
_gv=sum(WW[:,IX[n]] for n in('Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder'))[FC].mean(1); POV=~(((_gv>.3)&((KI<2)|(KI==4)))|(KI>8))
def kamera(f):
    for k in KAM:
        if k['b']<=f<=k['s']: break
    t=(f-k['b'])/max(1,k['s']-k['b'])
    if k['no']=='P02': t=.18*min(1,t/.6)+.82*(lambda x:x*x*(3-2*x))(max(0,(t-.6)/.4))
    elif k['no']=='P06': t=.1*t
    elif k['no']=='P09': t=min(1,t/.81); t=1-(1-t)**1.6
    else: t=t*t*(3-2*t)*.5+t*.5
    dz=np.array([0,0,KDZ.get(k['no'],0)]); o=np.array(k['c0'])*(1-t)+np.array(k['c1'])*t+dz; g=np.array(k['t0'])*(1-t)+np.array(k['t1'])*t+dz; g=np.array(KT0[k['no']][0])*(1-t)+np.array(KT0[k['no']][1])*t if k['no'] in KT0 else g; fw=nr(g-o); up=np.array([0,-1.,0]) if k['ust']=='-Y' else np.array([0,0,1.]); r=nr(np.cross(fw,up)); return o,np.stack([r,np.cross(r,fw),fw]),k['mm'],k
def resim(V,kam,w=480,h=240,ek=None,ss=2):
    o,R,mm,kk=kam; F=FC;C=RENK[KI]
    if kk and kk['no'] in('P24','P26'): F=F[POV];C=C[POV]
    if ek is not None and len(ek[0]): F=np.r_[F,ek[1]+len(V)]; V=np.r_[V,ek[0]]; C=np.r_[C,ek[2]]
    V=np.ascontiguousarray(V,np.float32);F=np.ascontiguousarray(F,np.int32);C=np.ascontiguousarray(C,np.uint8); W,Hh=w*ss,h*ss; im=np.zeros((Hh,W,3),np.uint8);Z=np.zeros((Hh,W),np.float32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); o=o.astype(np.float32);R=np.ascontiguousarray(R,np.float32)
    lib.ciz(p(V),len(V),p(F),len(F),p(C),p(o),p(R),ctypes.c_float(mm/36*W),W,Hh,p(im),p(Z)); return im.reshape(h,ss,w,ss,3).mean((1,3)).astype(np.uint8)
# --- CMU
def cmu(ad,ayna=False):
    sys.path.insert(0,S+'s1/cmu'); from bvh import load,fk
    n,pa,of,R,T,ft=load(S+f's2/senaryo/cmu/bvh/{ad}.bvh'); k=max(1,round(1/24/ft)); G,X=fk(n,pa,of,R[1::k],T[1::k]); ix={a.lower():i for i,a in enumerate(n)}; C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
    G=C@G@C.T; X=X@C.T; A=np.diag([-1.,1,1])
    if ayna: G=A@G@A; X=X@A
    es=lambda s:('right' if s=='left' else 'left') if ayna else s
    g=lambda nm:ix[nm]; L=np.mean([np.linalg.norm(of[g(s+'leg')])+np.linalg.norm(of[g(s+'foot')]) for s in('left','right')]); sc=(L1['BL']+L2['BL'])/L; X=X*sc
    o=dict(pel=X[:,g('hips')].copy(),Dpel=G[:,g('hips')]); o['Dg']=G[:,g('spine1')]; o['Dk']=G[:,g('head')]; o['sp']=Ro.from_matrix(np.swapaxes(o['Dpel'],1,2)@o['Dg']).as_rotvec(degrees=True); AL=0
    for s in('left','right'):
        K=s[0].upper(); t=es(s); a=X[:,g(t+'arm')]; la=(np.linalg.norm(of[g(t+'forearm')])+np.linalg.norm(of[g(t+'hand')]))*sc; sg=1 if K=='L' else -1
        o['el'+K]=np.einsum('fba,fb->fa',o['Dg'],X[:,g(t+'hand')]-a)/la*(L1['A'+K]+L2['A'+K])*[sg,-1,1]  # omuz uzayi: dis,on,yukari
        u=X[:,g(t+'forearm')]; w=X[:,g(t+'hand')]; m=w-a; e=(u-a)-m*((u-a)*m).sum(1,keepdims=True)/(m*m).sum(1,keepdims=True); o['dirsek'+K]=np.einsum('fba,fb->fa',o['Dg'],nr(e))*[sg,-1,1]
        o['ay'+K]=X[:,g(t+'foot')]; o['Day'+K]=G[:,g(t+'foot')]; o['hiz'+K]=np.r_[0,np.linalg.norm(np.diff(o['ay'+K],axis=0),axis=1)*24]; th=X[:,g(t+'upleg')]; kn=X[:,g(t+'leg')]; m=o['ay'+K]-th; e=(kn-th)-m*((kn-th)*m).sum(1,keepdims=True)/(m*m).sum(1,keepdims=True); o['diz'+K]=np.einsum('fba,fb->fa',o['Dpel'],nr(e))*[sg,-1,1]
    z=min(np.percentile(o['ayL'][:,2],4),np.percentile(o['ayR'][:,2],4)); 
    for q in('pel','ayL','ayR'): o[q][:,2]+=.073-ZS-z
    return o
if __name__=='__main__':
    for a,ay in(('104_53',0),('127_15',0),('77_19',1),('105_24',1),('76_09',0),('77_14',0),('140_08',0),('140_01',0)):
        o=cmu(a,bool(ay)); n=len(o['pel']); d=o['pel'][-1]-o['pel'][0]; print(a,n,'yol',d.round(2)); 
        for K in 'LR':
            bas=(o['hiz'+K]<.45)&(o['ay'+K][:,2]<.16); e=np.flatnonzero(np.diff(np.r_[0,bas.astype(int),0])); print('  ',K,[(int(x),int(y)) for x,y in zip(e[::2],e[1::2]) if y-x>1][:24])
        v=np.r_[0,np.linalg.norm(np.diff(o['pel'][:,:2],axis=0),axis=1)*24]; yw=np.degrees(np.unwrap(np.arctan2(o['Dpel'][:,0,1]*-1,-o['Dpel'][:,1,1]*-1)))
        q=np.linspace(0,n-1,14).astype(int); print('   kare',q.tolist()); print('   hiz',v[q].round(1).tolist(),'z',o['pel'][q,2].round(2).tolist()); print('   xy',[tuple(x) for x in o['pel'][q,:2].round(1).tolist()])
