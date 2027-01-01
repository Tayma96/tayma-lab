"""adim 2: seated pose solved in numpy (no Blender). D[b] = deform matrix of bone b, X[b] = local rotation about the joint in rest axes."""
import numpy as np, json, os
D_=os.path.dirname(os.path.abspath(__file__))+'/'
Z=np.load(D_+'_rig.npz'); CO=Z['co']; W=Z['W']; BN=[str(x) for x in Z['bones']]; PAR=Z['par']; REST=Z['rest']; NM=[str(x) for x in Z['names']]
W=W[:,[NM.index(b) for b in BN]] if set(BN)<=set(NM) else np.stack([W[:,NM.index(b)] if b in NM else np.zeros(len(CO)) for b in BN],1)
I={b.replace('mixamorig',''):i for i,b in enumerate(BN)}; H=REST[:,:3,3]
C4=np.c_[CO,np.ones(len(CO))]
def rot(ax,deg):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def nrm(v): return v/np.linalg.norm(v)
class Pose:
    def __init__(s): s.R={b:np.eye(3) for b in I}; s.loc=np.zeros(3)
    def fk(s):
        D=np.zeros((len(BN),4,4))
        for i,b in enumerate(BN):
            X=np.eye(4); r=s.R[b.replace('mixamorig','')]; X[:3,:3]=r; X[:3,3]=H[i]-r@H[i]
            if PAR[i]<0: X[:3,3]+=s.loc
            D[i]=X if PAR[i]<0 else D[PAR[i]]@X
        return D
    def j(s,b,D=None): D=s.fk() if D is None else D; return (D[I[b]]@np.r_[H[I[b]],1])[:3]
    def skin(s,sel=None,D=None):
        D=s.fk() if D is None else D; w=W if sel is None else W[sel]; c=C4 if sel is None else C4[sel]
        return np.einsum('vb,bij,vj->vi',w,D[:,:3],c)
    def setglobal(s,b,G):       # wanted world rotation of the bone's deform matrix
        D=s.fk(); s.R[b]=D[PAR[I[b]],:3,:3].T@G
def frame(u,n): u=nrm(u); n=nrm(n-(n@u)*u); return np.stack([u,n,np.cross(u,n)],1)
def hrest(s):
    w,i,p,m=[H[I[s+'Hand'+k]] for k in ('','Index1','Pinky1','Middle1')]; d=nrm(m-w); a=nrm((i-p)-((i-p)@d)*d); pn=np.cross(d,a)*(1 if s=='Left' else -1)
    return d,a,pn       # finger direction, toward the thumb side, out of the palm
for s in ('Left','Right'): print(s,'palm normal at rest',hrest(s)[2].round(2))
def arm(P,s,wrist,pole,hd,ha,tw=.5):
    """wrist position, elbow pole direction, hand direction and thumb-side direction"""
    A,F,HN=s+'Arm',s+'ForeArm',s+'Hand'; S=P.j(A); a,b,c=H[I[A]],H[I[F]],H[I[HN]]; l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b)
    v=wrist-S; d=np.linalg.norm(v); dd=min(d,(l1+l2)*.995); u=v/d; k=(l1*l1-l2*l2+dd*dd)/(2*dd); hgt=np.sqrt(max(l1*l1-k*k,0)); p=nrm(pole-(pole@u)*u); E=S+u*k+p*hgt
    nr=np.cross(b-a,c-b); nt=np.cross(E-S,S+u*dd-E); G1=frame(E-S,nt)@frame(b-a,nr).T; P.setglobal(A,G1); G2=frame(S+u*dd-E,nt)@frame(c-b,nr).T
    d0,a0,_=hrest(s); GH=frame(np.array(hd),np.array(ha))@frame(d0,a0).T
    ax=nrm(S+u*dd-E); rel=GH@G2.T; ang=np.degrees(np.arctan2(ax@np.array([rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]]),np.trace(rel)-1)); print(s,'reach',round(d/(l1+l2),2),'elbow',E.round(3),'forearm twist',ang.round(1))
    P.setglobal(F,rot(ax,ang*tw)@G2); P.setglobal(HN,GH); return E
FING=('Thumb','Index','Middle','Ring','Pinky')
def own(s,f): return np.nonzero(W[:,[I[f'{s}Hand{f}{k}'] for k in (1,2,3)]].sum(1)>.6)[0]
def seg(s,f,k): return np.nonzero(W[:,[I[f'{s}Hand{f}{j}'] for j in range(k,4)]].sum(1)>.6)[0]
def curl(P,s,f,dist,mx=(70,95,65),spread=0.,press=.0006,start=(0,0,0)):
    """close joint after joint until the flesh touches"""
    d0,a0,pn=hrest(s); ax=np.cross(d0,pn)      # turns finger direction toward the palm
    if f=='Thumb': 
        q=[H[I[f'{s}HandThumb{k}']] for k in (1,2,3)]; ax=nrm(np.cross(q[1]-q[0],pn*.5-a0))
    out=[]
    for k in (2,3): P.R[f'{s}Hand{f}{k}']=rot(ax,start[k-1])
    for k in (1,2,3):
        b=f'{s}Hand{f}{k}'; sel=seg(s,f,k); base=rot(pn,spread) if k==1 else np.eye(3); lo,hi=start[k-1],mx[k-1]; g=None
        for a in np.linspace(lo,hi,24):
            P.R[b]=rot(ax,a)@base; m=dist(P.skin(sel)).min()
            if m<-press: break
            g=a
        if g is None: g=lo
        P.R[b]=rot(ax,g)@base; out.append(round(float(g)))
    sel=own(s,f); print('  ',s,f,out,'gap mm',(dist(P.skin(sel)).min()*1000).round(2)); return out
HIP,SPI,NECK,HEAD,ONLY=13,(5,2,-1),15,9,False
def build(glass=(-.20,-.40),tilt=1.,verbose=True):
    P=Pose(); T=.74
    P.R['Hips']=rot((1,0,0),HIP)@rot((0,0,1),2.5)
    def legs():
        for s,sg in (('Left',1),('Right',-1)):
            P.setglobal(s+'UpLeg',rot((0,0,1),sg*(9 if s=='Left' else 13))@rot((1,0,0),-84)); P.setglobal(s+'Leg',rot((0,0,1),sg*5)@rot((1,0,0),9 if s=='Left' else -6)); P.setglobal(s+'Foot',rot((0,0,1),sg*(8 if s=='Left' else 14)))
    legs()
    for b,a,y in zip(('Spine','Spine1','Spine2'),SPI,(-1.2,.8,1.)): P.R[b]=rot((1,0,0),a)@rot((0,1,0),y)
    P.setglobal('Neck',rot((1,0,0),NECK)@rot((0,1,0),2)); P.setglobal('Head',rot((0,0,1),-3)@rot((0,1,0),3.5)@rot((1,0,0),HEAD))
    P.R['LeftShoulder']=rot((0,0,1),-7)@rot((0,1,0),3); P.R['RightShoulder']=rot((0,0,1),9)@rot((0,1,0),-1.5)
    seat=np.nonzero((CO[:,2]>.60)&(CO[:,2]<1.0)&(np.abs(CO[:,0])<.25))[0]; z=P.skin(seat); P.loc[2]+=.427-np.sort(z[:,2])[5]      # 2.5 cm of flesh pressed flat on the seat
    ch=np.nonzero((CO[:,2]>1.2)&(CO[:,2]<1.42)&(np.abs(CO[:,0])<.12))[0]; P.loc[1]+=-.098-P.skin(ch)[:,1].min()
    eye=lambda:np.mean([P.fk()[I['Head']]@np.r_[x,-.112,1.692,1] for x in (.034,-.034)],0)[:3]; P.loc[0]-=eye()[0]*.6
    v=P.skin(); bk=(np.abs(CO[:,0])<.03)&(CO[:,1]>0); hd_=v[bk&(CO[:,2]>1.68)]; hb=hd_[hd_[:,1].argmax()]; bu=v[bk&(CO[:,2]>.85)&(CO[:,2]<1.0)]; hp=bu[bu[:,1].argmax()]; bc=v[bk&(CO[:,2]>1.05)&(CO[:,2]<1.56)]; tt=(bc[:,2]-hp[2])/(hb[2]-hp[2]); hump=bc[:,1]-(hp[1]+tt*(hb[1]-hp[1])); er=P.fk()[I['Head']]@np.r_[.08,-.015,1.685,1]
    print('eyes',eye().round(3),'hump cm',(hump.max()*100).round(1),'at z',bc[hump.argmax()][2].round(2),'ear y',er[1].round(3),'shoulder y',P.j('LeftArm')[1].round(3),P.j('RightArm')[1].round(3),'chest y',P.skin(ch)[:,1].min().round(3),'hips',P.j('Hips').round(3),'knees',P.j('LeftLeg').round(3))
    if ONLY: return P
    print('shoulders',P.j('LeftArm').round(3),P.j('RightArm').round(3))
    # --- right hand round the glass: the palm comes from outside, the thumb on his side
    import io,contextlib
    def q_arm(*a):
        with contextlib.redirect_stdout(io.StringIO()): arm(P,*a)
    gx,gy=glass; ga=np.array([gx,gy,0]); cyl=lambda p:np.where((p[:,2]>T)&(p[:,2]<T+.09),np.hypot(p[:,0]-gx,p[:,1]-gy)-.0389,.05); tab=lambda p:np.where(p[:,1]<-.20,p[:,2]-T,.05); both=lambda p:np.minimum(cyl(p),tab(p))
    hd=nrm(np.array([.42,-1.,-.04])); ha=nrm(np.array([.02,.0,1.])); d0,a0,pn0=hrest('Right'); n=frame(hd,ha)@frame(d0,a0).T@pn0; pole=np.array([-.45,.35,-1.])
    selp=np.nonzero(W[:,I['RightHand']]>.12)[0]; low=np.nonzero(W[:,[I[k] for k in I if k.startswith('RightHand') and 'Thumb' not in k]+[I['RightForeArm']]].sum(1)>.6)[0]; ok=None
    for f in FING[1:]:
        for k,a in ((1,18),(2,15),(3,8)): P.R[f'RightHand{f}{k}']=rot(np.cross(d0,pn0),a)
    z=T+.05
    for off in np.linspace(.110,.035,40):
        w=ga-n*off-hd*.090; w[2]=z; q_arm('Right',w,pole,hd,ha,.55); m=tab(P.skin(low)).min(); z-=m-.0005; w[2]=z; q_arm('Right',w,pole,hd,ha,.55)
        if cyl(P.skin(selp)).min()<-.0003: break
        ok=w
    arm(P,'Right',ok,pole,hd,ha,.55); print('right wrist',ok.round(3),'palm gap',(cyl(P.skin(selp)).min()*1000).round(1),'palm n',n.round(2))
    for f,sp in (('Index',4),('Middle',0),('Ring',-2),('Pinky',-4)): curl(P,'Right',f,cyl,mx=(70,60,40),spread=sp,start=(-22,4,3))
    arms={'Right':(ok.copy(),pole.copy(),hd.copy(),ha.copy(),.55)}
    # thumb: search four angles so that the pad meets the near side of the glass
    r=np.random.default_rng(1); sel=own('Right','Thumb'); s3=seg('Right','Thumb',3); q=[H[I[f'RightHandThumb{k}']] for k in (1,2,3)]; t1=nrm(q[1]-q[0]); fx=nrm(np.cross(t1,pn0)); tgt=ga+np.r_[.0382*nrm(np.array([.25,.97])),T+.066]
    def th(x): P.R['RightHandThumb1']=rot(fx,x[0])@rot(d0,x[1])@rot(t1,x[2]); P.R['RightHandThumb2']=rot(fx,x[3]); P.R['RightHandThumb3']=rot(fx,x[4])
    def cost(x): th(x); D=P.fk(); v=P.skin(sel,D); tip=P.skin(s3,D); g=cyl(v); return 60*max(0,-g.min()-.0006)+3*abs(cyl(tip).min())+np.linalg.norm(tip-tgt,axis=1).min()+.00006*(abs(x)*np.array([.6,.6,1,1,1])).sum()
    lo,hi=np.array([-60,-70,-30,-15,-10.]),np.array([60,70,30,50,55.]); best=(9,None)
    for _ in range(700):
        x=r.uniform(lo,hi); c=cost(x); best=min(best,(c,x),key=lambda t:t[0])
    sg=12.
    for i in range(900):
        x=np.clip(best[1]+r.normal(0,sg,5)*(r.random(5)<.5),lo,hi); c=cost(x); best=min(best,(c,x),key=lambda t:t[0]); sg=max(.5,sg*.996)
    th(best[1]); print('   thumb',best[1].round(),'cost',round(best[0],4),'gap mm',(cyl(P.skin(sel)).min()*1000).round(2),'pad to target mm',(np.linalg.norm(P.skin(s3)-tgt,axis=1).min()*1000).round(1))
    x0=best[1].copy(); tgt=tgt+np.array([-.004,.0,-.013]); best=(cost(x0),x0); sg=4.
    for i in range(400):
        x=np.clip(best[1]+r.normal(0,sg,5)*(r.random(5)<.5),lo,hi); c=cost(x); best=min(best,(c,x),key=lambda t:t[0]); sg=max(.3,sg*.992)
    thumb=(x0,best[1],fx,d0,t1); th(x0); print('   thumb rub end',best[1].round())
    # --- left forearm along the table edge, hand palm down, fingers toward the phone
    hd=nrm(np.array([-1.,-.50,.07])); ha=nrm(np.array([-.50,1.,.12])); w=np.array([.125,-.275,T+.04]); pole=np.array([.55,.3,-1.]); low=np.nonzero(W[:,[I['LeftHand'],I['LeftForeArm']]].sum(1)>.6)[0]
    for _ in range(8): q_arm('Left',w,pole,hd,ha,.28); w[2]-=tab(P.skin(low)).min()+.0010
    arm(P,'Left',w,pole,hd,ha,.28); print('left wrist',w.round(3))
    for f,sp,st in (('Index',-2,(4,13,6)),('Middle',-1,(6,18,9)),('Ring',2,(8,22,10)),('Pinky',2,(8,17,11))): curl(P,'Left',f,tab,mx=(60,st[1]+16,st[2]+8),spread=sp,start=(-35,st[1],st[2]))
    arms['Left']=(w.copy(),pole.copy(),hd.copy(),ha.copy(),.28)
    curl(P,'Left','Thumb',tab,mx=(25,12,14),start=(-20,4,6))
    P.arms=arms; P.thumb=thumb; return P
def basis(P):
    out={}
    for i,b in enumerate(BN):
        r=P.R[b.replace('mixamorig','')]; X=np.eye(4); X[:3,:3]=r; X[:3,3]=H[i]-r@H[i]+(P.loc if PAR[i]<0 else 0); out[b]=(np.linalg.inv(REST[i])@X@REST[i]).tolist()
    return out
def prev(P,path='s.jpg',views=None):
    import splat; S=splat.Scene(); v=P.skin(); S.mesh(v,Z['tri'],(.85,.62,.5),5e6); hs=W[:,[I[k] for k in I if 'Hand' in k]].sum(1)>.5; t=Z['tri'][hs[Z['tri']].all(1)]; S.mesh(v,t,(.85,.62,.5),4e7)
    S.box((-.55,-.95,.71),(.55,-.20,.74),(.4,.5,.6)); S.box((-.21,-.12,.41),(.21,.32,.45),(.3,.6,.5)); S.box((-.07,-.59,.74),(.11,-.41,.82),(.8,.4,.4)); S.box((-.335,-.675,.74),(-.265,-.525,.748),(.2,.2,.3)); S.cyl(-.2,-.4,.74,.83,.0378,(.9,.8,.3))
    V=views or [((0,-2.6,1.15),(0,0,.85),50),((2.6,-.1,.95),(0,-.05,.85),50),((-2.6,-.1,.95),(0,-.05,.85),50),((-.05,-.45,1.75),(-.05,-.33,.74),50),((-.05,-1.0,1.0),(-.2,-.36,.78),70),((-.05,.15,1.1),(-.17,-.36,.78),60),((-.75,-.45,.95),(-.2,-.36,.78),70),((.1,-.9,1.1),(.05,-.3,.75),70),((-.2,-.4,1.3),(-.2,-.4,.78),70)]
    splat.sheet([S.shot(*q) for q in V],3,D_+path)
if __name__=='__main__':
    P=build(); json.dump(basis(P),open(D_+'_poz.json','w')); np.savez(D_+'_poz.npz',D=P.fk(),v=P.skin()); prev(P)
    import pickle; pickle.dump(dict(R=P.R,loc=P.loc,arms=P.arms,thumb=P.thumb),open(D_+'_poz.pkl','wb'))
    for sd,wv in (('Left',(.30,-.38,1.02)),('Right',(-.33,-.38,1.02))): a=P.arms[sd]; arm(P,sd,np.array(wv),np.array([.8 if sd=='Left' else -.8,.3,-.8]),a[2],a[3],.4)
    json.dump(basis(P),open(D_+'_poz_ara.json','w'))
