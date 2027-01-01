"""all body motion of the scene in numpy -> _hareket.npz.  Shots: 1 = 1-44, 2 = 45-100, 3a = 101-130, 3b = 131-158, 4 = 159-240.
python3 hareket.py [preview list]"""
import numpy as np, sys, os
from kemik import *
SHOT={'1':(1,44),'2':(45,100),'3a':(101,130),'3b':(131,158),'4':(159,240)}
X,Y,Zv=v3(1,0,0),v3(0,1,0),v3(0,0,1)
Q=np.load(D_+'_p240.npz'); QN=[str(x).replace('mixamorig','') for x in Q['names']]; QD={n:Q['D'][i] for i,n in enumerate(QN)}
def qg(b): return QD[b][:3,:3]
def qj(b): return (QD[b]@np.r_[H[I[b]],1])[:3]
def upf(G): return G[:,2],-G[:,1]
L0={b:qg(BN[PAR[i]].replace('mixamorig','')).T@qg(b) for b,i in I.items() if PAR[i]>=0}      # his local rotations in the last approved picture
def el0(s): d,a,_=HR[s]; g=qg(s+'Hand'); return g@d,g@a
def don(G): return lambda *v:G@v3(*v)
# =================================================================== GOKTURK
h_=nrm(v3(.5,-.866,0)); sol_=v3(-h_[1],h_[0],0)          # on the floor: direction of the head, direction of his left side
YAT=v3(.80,.02,.150)                                       # hips joint on the floor
def goktug(f):
    u0,f0=upf(qg('Hips')); cu0,cf0=upf(qg('Spine2')); ku0,kf0=upf(qg('Head')); hp0=qj('Hips')
    (dl,al),(dr,ar)=el0('Left'),el0('Right'); wl0,wr0=qj('LeftHand'),qj('RightHand')
    if f<=100:
        kor=np.interp(f,[1,8,40,60,72],[.4,1,.8,1,.4]); t1=gur(1,2.2,.0028,3)(f)*kor
        hp=iz((1,hp0),(9,hp0+[.0,.022,.004]),(24,hp0+[0,.05,.05]),(44,hp0+[.0,.085,.20]),(57,hp0+[.01,.10,.235]),(66,hp0+[.03,.09,.185]),(74,hp0+[.10,.12,.20]),(84,hp0+[.30,.15,.12]),(93,hp0+[.55,.12,-.02]),(100,hp0+[.74,.06,-.13]))(f)
        hG=izG((1,u0,f0),(9,u0+[0,.05,0],f0),(28,v3(0,-.30,1),v3(-.05,-1,0)),(44,v3(.0,-.24,1),v3(-.10,-1,0)),(57,v3(.02,-.15,1),v3(-.12,-1,0)),(66,v3(.10,-.28,1),v3(.0,-1,0)),(76,v3(.22,-.05,1),v3(-.25,-1,0)),(86,v3(.62,-.10,.85),v3(.15,-1,-.1)),(100,v3(.75,-.72,.35),v3(.3,-.6,-.75)))(f)
        cG=izG((1,cu0,cf0),(6,cu0+[0,.10,0],cf0+[-.04,0,0]),(26,v3(.02,-.12,1),v3(-.20,-1,.03)),(44,v3(.03,.02,1),v3(-.24,-1,.08)),(56,v3(.03,.05,1),v3(-.18,-1,.10)),(60,v3(.05,.0,1),v3(-.12,-1,0)),(67,v3(.17,-.34,1),v3(.02,-1,-.25)),(72,v3(.14,-.22,1),v3(-.04,-1,-.15)),(78,v3(-.02,.16,1),v3(-.50,-1,.10)),(87,v3(.70,-.08,.75),v3(.05,-1,-.2)),(100,v3(.75,-.75,.12),v3(.2,-.3,-.92)))(f)
        kG=izG((1,ku0,kf0),(5,ku0+[.02,.10,0],kf0+[0,.02,.03]),(24,v3(.05,.04,1),v3(-.42,-1,-.0)),(44,v3(.04,.10,1),v3(-.46,-1,.05)),(55,v3(.03,.12,1),v3(-.40,-1,.02)),(59,v3(.06,.0,1),v3(-.10,-1,-.18)),(66,v3(.24,-.42,1),v3(.16,-1,-.50)),(71,v3(.16,-.20,1),v3(.10,-1,-.22)),(78,v3(-.16,.02,1),v3(.38,-1,.02)),(84,v3(.30,.05,.9),v3(.30,-1,.05)),(100,v3(.80,-.62,.10),v3(.62,.0,-.70)))(f)
        P=coz(hp,hG,cG,kG); C=P.zincir('Spine2'); c=lambda x,y,z:(C@v3(x,y,z,1))[:3]
        # right hand: leaves the glass, comes up open, then grabs the chest, then is pulled back
        g=f
        wr=iz((1,wr0),(7,wr0+[-.005,.03,.03]),(20,v3(-.27,-.36,1.02)),(34,v3(-.31,-.33,1.27)),(44,v3(-.31,-.29,1.36)),(54,v3(-.31,-.29,1.40)),(59,v3(-.25,-.27,1.34)))(f) if f<59 else None
        chest=lambda:c(-.045,-.195,1.315)
        if f>=59:
            a=iz((59,0.),(65,1.))(f); b=iz((72,0.),(82,1.))(f); w1=v3(-.25,-.27,1.34)*(1-a)+chest()*a+v3(0,-.05,0)*np.sin(a*np.pi); wr=w1*(1-b)+c(-.33,-.16,1.12)*b
        hr=iz((1,dr),(9,v3(.2,-1,.35)),(22,v3(-.05,-.55,1)),(56,v3(-.08,-.42,1)),(64,C[:3,:3]@v3(.92,.0,.30)),(72,C[:3,:3]@v3(.92,.0,.30)),(82,C[:3,:3]@v3(-.4,-.4,-.8)))(f)
        hra=iz((1,ar),(9,v3(.1,.1,1)),(22,v3(.9,-.3,.2)),(56,v3(.95,-.2,.1)),(64,C[:3,:3]@v3(-.3,-.12,1)),(72,C[:3,:3]@v3(-.3,-.12,1)),(82,C[:3,:3]@v3(.5,-.8,0)))(f)
        # left hand: starts to follow, stops at breast height, trembles, sinks against the body
        tr=gur(7,1.7,.005,3)(f)*np.interp(f,[24,40,60,80],[0,1,1.3,0])
        wl=iz((1,wl0),(8,wl0+[.02,.03,.02]),(24,v3(.19,-.31,.90)),(40,v3(.25,-.30,1.015)),(48,v3(.26,-.30,1.055)),(54,v3(.25,-.29,1.03)),(60,v3(.22,-.24,.98)))(f)
        if f>54: a=iz((54,0.),(64,1.))(f); wl=wl*(1-a)+c(.13,-.235,1.13)*a
        hl=iz((1,dl),(24,v3(-.45,-1,.25)),(46,v3(-.30,-1,.35)),(58,v3(-.75,-.7,-.05)),(68,C[:3,:3]@v3(-.9,-.25,.15)))(f); hla=iz((1,al),(24,v3(-.5,.3,1)),(46,v3(-.6,.2,1)),(68,C[:3,:3]@v3(.1,-.25,1)))(f)
        if f>84: b=iz((84,0.),(97,1.))(f); wl=wl*(1-b)+c(.36,-.34,1.40)*b; hl=hl*(1-b)+b*v3(.8,-.5,-.1); hla=hla*(1-b)+b*v3(.3,.8,.2)
        kol=dict(Left=dict(w=wl+t1+tr,pole=iz((1,v3(.55,.3,-1)),(60,v3(.7,.5,-1)))(f),hd=nrm(hl),ha=nrm(hla),tw=.4),Right=dict(w=wr+t1,pole=iz((1,v3(-.45,.35,-1)),(30,v3(-.8,.2,-1)),(82,v3(-.8,.8,-.3)))(f),hd=nrm(hr),ha=nrm(hra),tw=.5))
        # feet stay on the floor until he is pulled over
        fl,fr=qj('LeftFoot'),qj('RightFoot'); tl,trr=qg('LeftFoot')@v3(0,-1,0),qg('RightFoot')@v3(0,-1,0); ul,ur=qg('LeftFoot')@Zv,qg('RightFoot')@Zv
        bac=dict(Left=dict(w=iz((1,fl),(72,fl),(82,fl+[.22,.10,.05]),(92,fl+[.40,.32,.03]),(100,fl+[.30,.80,.05]))(f),pole=iz((1,v3(.15,-1,.35)),(100,v3(.6,-.8,-.4)))(f),toe=iz((1,tl),(84,tl),(100,v3(.3,-.2,-1)))(f),up=iz((1,ul),(84,ul),(100,v3(-.3,.9,-.1)))(f)),
             Right=dict(w=iz((1,fr),(68,fr),(76,fr+[.10,.12,.07]),(88,fr+[.30,.25,.06]),(100,fr+[.42,.95,.06]))(f),pole=iz((1,v3(-.2,-1,.35)),(100,v3(.5,-.8,-.4)))(f),toe=iz((1,trr),(80,trr),(100,v3(.3,-.2,-1)))(f),up=iz((1,ur),(80,ur),(100,v3(-.3,.9,-.1)))(f)))
        ol,or_=iz((1,1.),(12,1.6),(56,1.3),(64,2.6),(80,1.))(f),iz((1,1.),(12,1.6),(60,1.4),(80,1.))(f)
        om=dict(Left=rot(Y,-4.5*ol+3)@rot(Zv,-7),Right=rot(Y,4*or_-1.5)@rot(Zv,9))
        P=coz(hp,hG,cG,kG,kol,bac,om)
        a=float(np.clip((f-3)/14,0,1)); op=dict(Thumb=0)
        for s in ('Left','Right'):
            R0={k:v for k,v in L0.items() if k.startswith(s+'Hand') and k!=s+'Hand'}; tut=iz((59,0.),(66,1.))(f) if s=='Right' else iz((54,.15),(66,1.))(f)
            br=gur(20+(s=='Left'),3,5.)(f); parmak(P,s,(12+38*tut+br,14+34*tut+br,8+20*tut),(-8+14*tut,-5+15*tut,6+10*tut,8),(7,2,-3,-8))
            for k,v in R0.items(): P.R[k]=ara(v,P.R[k],a*a*(3-2*a))
        return P
    # --------------------------------------------- on the floor
    n=f-100; son=iz((101,0.),(196,0.),(212,1.),(240,1.))(f)      # 1 = no tension left
    vur=np.exp(-max(0,f-107)/5.)*(f>=107)
    dz=iz((101,.26),(107,.0),(110,.020),(114,.0))(f); dy=iz((101,-.10),(109,.0))(f)
    ex=0 if f<159 else (gur(31,3.,1.)(f)*.5+np.sin((f-159)*.55)*.5)*iz((159,.7),(172,1.),(190,.8),(200,.0))(f)            # cramp shaking the body
    br=iz((116,.0),(122,1.),(128,.1),(134,1.),(141,0.),(148,.9),(155,.1),(163,1.),(169,.75),(176,1.15),(184,.85),(192,1.05),(204,.15),(212,.0))(f) if f>116 else 0
    hp=YAT+[0,0,dz]+h_*dy
    hG=yon(h_+iz((101,v3(0,0,.18)),(107,v3(0,0,.0)))(f)+.0*Zv,v3(0,0,-1)+sol_*.05)
    cG=yon(h_+iz((101,v3(0,0,.10)),(106,v3(0,0,-.19)),(110,v3(0,0,-.125)),(158,v3(0,0,-.135)))(f)+Zv*(.010*br+.004*ex),v3(0,0,-1)+sol_*(.10+.01*ex)+h_*.02)
    nz=rot(Zv,-20); yuz_up=nz@h_; yuz_on=nz@sol_
    kG=izG((101,h_+.45*Zv,-Zv+sol_*.7),(106,yuz_up+.24*Zv,yuz_on-.55*Zv),(109,yuz_up-.02*Zv,yuz_on-.05*Zv),(112,yuz_up+.07*Zv,yuz_on+.0*Zv),(116,yuz_up-.01*Zv,yuz_on+.02*Zv),(196,yuz_up-.01*Zv,yuz_on+.02*Zv),(214,yuz_up-.025*Zv,yuz_on-.05*Zv),(240,yuz_up-.025*Zv,yuz_on-.05*Zv))(f)
    # strain: the chin comes up and forward, then everything lets go
    st=iz((159,.3),(166,1.),(174,.5),(181,1.1),(192,.8),(206,0.),(240,0.))(f) if f>=159 else 0; kG=rot(kG[:,0],-5.*st+.9*ex)@kG
    P=coz(hp,hG,cG,kG); C=P.zincir('Spine2'); B=P.zincir('Spine'); b=lambda x,y,z:(B@v3(x,y,z,1))[:3]; Bd=lambda x,y,z:B[:3,:3]@v3(x,y,z)
    kel=iz((101,0.),(116,.0),(130,1.))(f)            # 0 = arms where he fell, 1 = behind the back
    sg=dict(Left=1,Right=-1); kol={}
    twl=.0 if f<131 else 0
    for s in ('Left','Right'):
        q=sg[s]; k=iz((101,0.),(108,0.),(121 if s=='Right' else 127,1.))(f)
        yer=(v3(1.30,-.42,.088) if s=='Left' else v3(.62,-.62,.088)) if f>=107 else (v3(1.30,-.42,.088+.02*(107-f)) if s=='Left' else v3(.62,-.62,.088+.03*(107-f)))
        ark=b(.052*q,.190,1.085)+(.0025*gur(40+q,2.5,1.,3)(f)*(1-son)); mid=b(.36*q,.10,1.12)+[0,0,.10]
        w=(1-k)**2*yer+2*k*(1-k)*mid+k*k*ark
        d0=nrm(v3(.3,-1,0)) if s=='Left' else nrm(v3(-.2,-1,0)); a0=nrm(-sol_*q)
        kol[s]=dict(w=w,pole=nrm((1-k)*(sol_*q+.2*Zv)+k*Bd(1.*q,.75,-.1)),hd=nrm((1-k)*d0+k*Bd(-.42*q,.18,-.80)),ha=nrm((1-k)*a0+k*Bd(.05*q,1.,.15)),tw=.6)
    ay=lambda q,t:YAT-h_*(.845)+sol_*q*t
    tz=lambda s0:iz((101,.14),(107,.075),(112,.12),(118,.082))(f)
    bac=dict(Left=dict(w=ay(1,.17)*[1,1,0]+[0,0,tz(0)],pole=nrm(-Zv+.35*sol_),toe=nrm(-h_*1.-.30*Zv+.30*sol_),up=nrm(-Zv+.3*h_)),Right=dict(w=(ay(-1,.13)+h_*.012)*[1,1,0]+[0,0,tz(1)],pole=nrm(-Zv-.35*sol_),toe=nrm(-h_*1.-.30*Zv-.35*sol_),up=nrm(-Zv+.3*h_)))
    kk=iz((108,0.),(127,1.))(f); om=dict(Left=rot(Zv,24*kk)@rot(Y,-4*(1-kk)),Right=rot(Zv,-24*kk)@rot(Y,4*(1-kk)))
    P=coz(hp,hG,cG,kG,kol,bac,om)
    for s in ('Left','Right'):
        ger=(1-son)*(1 if s=='Right' else .55); q=gur(50+sg[s],4,9.)(f)*(1-son); parmak(P,s,(22+20*ger+q,28+26*ger+q,14+12*ger),(6*ger,4,10,12),(5,1,-2,-5))
    return P
# =================================================================== POLICE
def adimlar(yol,yon_,T0,T,off,gen=.115):
    """foot plants for a runner; yol(f)=xy, yon_(f)=heading vector"""
    def ayak(s,f):
        q=1 if s=='Left' else -1; ph=T0+(0 if s=='Left' else T); n=np.floor((f-ph)/(2*T)); tk=ph+2*T*n
        def bas(t): tt=t+T*.45; d=nrm(np.r_[yon_(tt),0]); l=v3(-d[1],d[0],0); p=np.r_[yol(tt),0]+l*q*gen+d*off; return p,d
        p0,d0=bas(tk); p1,d1=bas(tk+2*T); u=(f-tk-T*1.05)/(T*.95); yurt=np.linalg.norm(p1-p0)
        if u<=0: 
            r=np.clip((f-tk-T*.55)/(T*.5),0,1)*min(1,yurt/.3); return p0,d0,0.,34*r*r,.168*np.sin(np.radians(34*r*r))
        t=u*u*(3-2*u); return p0*(1-t)+p1*t,nrm(d0*(1-t)+d1*t),(.05+.16*np.sin(np.pi*min(1,u*1.1)))*min(1,yurt/.35)*(1-u**4),(34*(1-u)**1.5-16*u*(1-u)*2)*min(1,yurt/.3),.168*np.sin(np.radians(34*(1-u)**1.5*min(1,yurt/.3)))
    return ayak
TABAN=.022      # sole thickness
SIL=dict(dip=v3(-.30,0,-.02),kab=v3(-.088,-.030,-.058),on=v3(.150,.028,-.072))       # carbine: x forward, z up, origin above the grip
def silah_G(aim,roll=0): x=nrm(aim); y=nrm(np.cross(Zv,x)); G=np.stack([x,y,np.cross(x,y)],1); return G@rot(X,roll)
def nisanci(f,yol,yn,aim,hz,ayak,s=1.,alcak=0.,egil=.42,bakis=None):
    """policeman with the carbine in the shoulder. returns pose, gun matrix (in his own unscaled space)"""
    d=nrm(np.r_[yn(f),0]); l=v3(-d[1],d[0],0); a=nrm(aim(f)); ah=nrm(v3(a[0],a[1],0)); al=v3(-ah[1],ah[0],0)
    F={k:ayak(k,f) for k in('Left','Right')}; bob=.018*np.cos((f)*2*np.pi/8.); hp=np.r_[yol(f),0]/s+Zv*(hz+bob)
    hG=yon(Zv+d*egil*.6,nrm(d*.75+ah*.4)); cG=yon(Zv+d*egil*.5+ah*egil*.5+al*.0,nrm(ah*.95-al*.45)); kG=yon(Zv+ah*(.30)+(-al)*.16-ah*a[2]*.4,(nrm(bakis(f)) if bakis else a)+Zv*-.02)
    P=coz(hp,hG,cG,kG); C=P.zincir('Spine2'); om=(C@v3(-.125,-.125,1.415,1))[:3]; Gs=silah_G(a,4); o=om-Gs@SIL['dip']-Zv*alcak
    Gm=np.eye(4); Gm[:3,:3]=Gs; Gm[:3,3]=o; at=lambda p:o+Gs@p
    kol=dict(Right=dict(w=at(SIL['kab']),pole=nrm(-Zv-al*.55),hd=Gs@nrm(v3(1,.10,-.10)),ha=Gs@nrm(v3(.12,-.10,1)),tw=.5),Left=dict(w=at(SIL['on']),pole=nrm(-Zv+al*.35),hd=Gs@nrm(v3(1,-.28,.22)),ha=Gs@nrm(v3(-.1,1,.12)),tw=.55))
    bac={k:dict(w=(p/[s,s,1])+Zv*(.089+TABAN+z+e),pole=nrm(dd+l*(.12 if k=='Left' else -.12)),toe=rot(np.cross(Zv,dd),pit)@dd,up=rot(np.cross(Zv,dd),pit)@Zv) for k,(p,dd,z,pit,e) in F.items()}
    P=coz(hp,hG,cG,kG,kol,bac,dict(Left=rot(Zv,-10),Right=rot(Zv,6)))
    parmak(P,'Right',dict(Index=(18,22,12),Middle=(62,72,40),Ring=(64,74,40),Pinky=(64,74,40)),(28,25,25,30)); parmak(P,'Left',(38,48,30),(18,10,20,20))
    return P,Gm
def P2(f):
    s=1.045
    if f<=100: 
        yol=iz((-6,v3(-1.26,-4.15,0)[:2]),(8,v3(-1.22,-3.40,0)[:2]),(17,v3(-1.06,-2.55,0)[:2]),(30,v3(-.05,-2.12,0)[:2]),(44,v3(.62,-1.72,0)[:2]),(60,v3(.92,-1.45,0)[:2]),(100,v3(.95,-1.45,0)[:2]))
        yn=iz((1,v3(.1,1,0)[:2]),(14,v3(.45,.9,0)[:2]),(28,v3(.95,.35,0)[:2]),(46,v3(-.25,1,0)[:2]),(60,v3(-.55,.85,0)[:2]))
        hedef=iz((1,v3(-.2,.9,1.40)),(9,v3(.10,1.15,1.44)),(15,v3(-.9,.9,1.30)),(20,v3(.55,1.05,1.42)),(26,v3(.35,.9,1.36)),(34,v3(.12,.4,1.42)),(44,v3(.05,.2,1.36)),(58,v3(.02,.05,1.34)),(76,v3(.08,.08,1.36)),(100,v3(.7,-.1,.55)))
        aim=lambda t:hedef(t)-np.r_[yol(t),1.38]+gur(61,4,.05,3)(t); ay=adimlar(yol,yn,2,8,.05)
        return nisanci(f,yol,yn,aim,.80,ay,s)
    dur=lambda x,y,hx,hy:(lambda t:v3(x,y),lambda t:v3(hx,hy))
    yol,yn=dur(-.55,-1.32,1.,.35); ay=adimlar(yol,yn,2,8,.05)
    return nisanci(f,yol,yn,lambda t:v3(1.1,-.5,.45)-v3(-.55,-1.32,1.35)+gur(62,7,.03,3)(t),.82,ay,s)
def P3(f):
    s=.985; yol=iz((-6,v3(-.35,-3.75)),(8,v3(-.55,-3.70)),(21,v3(-1.16,-3.62)),(33,v3(-1.20,-2.50)),(43,v3(-1.24,-1.92)),(100,v3(-1.20,-1.84))); yn=iz((1,v3(.05,1)),(30,v3(-.1,1)),(44,v3(.45,.9)))
    hedef=iz((1,v3(-1.0,0,1.4)),(16,v3(-.9,.6,1.38)),(24,v3(.05,1.1,1.44)),(31,v3(-1.5,1.2,1.2)),(38,v3(.08,1.15,1.43)),(44,v3(-.05,1.0,1.36)),(70,v3(.05,0,1.3)),(100,v3(.7,-.2,.5)))
    return nisanci(f,yol,yn,lambda t:hedef(t)-np.r_[yol(t),1.36]+gur(63,5,.04,3)(t),.79,adimlar(yol,yn,6,8,.05),s)
_G={}
def G_(f):
    if f not in _G: _G[f]=goktug(f)
    return _G[f]
def P1(f):
    """the one who takes him: hands free, carbine hangs on the sling"""
    s=1.
    g=G_(f); C=g.zincir('Spine2'); c=lambda x,y,z:(C@v3(x,y,z,1))[:3]
    if f<=100:
        yol=iz((-6,v3(-1.18,-3.20)),(5,v3(-1.15,-2.62)),(14,v3(-1.02,-1.75)),(24,v3(-.90,-.80)),(34,v3(-.80,-.02)),(44,v3(-.70,.20)),(62,v3(-.60,.27)),(74,v3(-.60,.30)),(84,v3(-.48,.31)),(92,v3(-.12,.34)),(100,v3(.12,.36)))
        yn=iz((1,v3(.05,1)),(20,v3(.15,1)),(34,v3(.55,.8)),(46,v3(1,-.05)),(80,v3(1,-.18)),(100,v3(.9,-.5))); ay=adimlar(yol,yn,3,7 if f<44 else 9,.04)
        d=nrm(np.r_[yn(f),0]); l=v3(-d[1],d[0],0); eg=iz((1,.55),(24,.45),(40,.35),(60,.32),(84,.45),(100,1.0))(f); hz=iz((1,.79),(40,.82),(84,.80),(100,.62))(f)
        hed=c(0,0,1.45); hp=np.r_[yol(f),hz+.02*np.cos(f*2*np.pi/7)*(f<44)]
        hG=yon(Zv+d*eg*.7,d); cG=yon(Zv+d*eg+l*.08*np.sin(f*np.pi/7)*(f<40),d+l*.22*np.sin(f*np.pi/7)*(f<40)); bk=nrm(hed-hp-Zv*.72); kG=yon(Zv+d*(eg*.6),bk+Zv*-.05)
        P=coz(hp,hG,cG,kG); K=P.zincir('Spine2'); k=lambda x,y,z:(K@v3(x,y,z,1))[:3]; kd=lambda *v:K[:3,:3]@v3(*v); sw=np.sin((f-3)*np.pi/7)
        # running arms, then both hands forward
        a=iz((22,0.),(40,.75),(56,.85),(65,1.))(f)
        wL=k(.27,-.30-.16*sw,1.16+.05*sw)*(1-a)+a*(iz((40,k(.17,-.52,1.36)),(65,k(.17,-.52,1.36)))(f)); wR=k(-.27,-.30+.16*sw,1.16-.05*sw)*(1-a)+a*k(-.17,-.52,1.36)
        # contact: left glove round his right upper arm, right glove closed in the sweater behind the right shoulder
        t=iz((55,0.),(65,1.))(f); cekm=iz((66,0.),(76,1.),(88,.5),(100,.15))(f)
        ua=(g.zincir('RightArm')@np.r_[H[I['RightArm']]*.45+H[I['RightForeArm']]*.55,1])[:3]; axu=nrm(g.j('RightForeArm')-g.j('RightArm'))
        dL=nrm(C[:3,:3]@v3(.35,-.75,-.05)); dL=nrm(dL-(dL@axu)*axu*.8); aL=nrm(-axu); nL=np.cross(dL,aL)
        TL=ua-dL*.085-nL*.062; TR=c(-.105,.125,1.44)+nrm(k(0,-.1,1.4)-c(-.105,.125,1.44))*(.060+.075*cekm)-d*.09
        bw=np.sin(np.pi*t); wL=wL*(1-t)+TL*t-d*.13*bw; wR=wR*(1-t)+TR*t-d*.17*bw+l*.07*bw; dR=nrm(d*1.+Zv*-.10); aR=nrm(Zv+l*.35)
        kol=dict(Left=dict(w=wL,pole=nrm(-Zv+l*.8),hd=nrm(kd(-.1,-1,.25)*(1-t)+dL*t),ha=nrm(kd(-.5,0,1)*(1-t)+aL*t)),Right=dict(w=wR,pole=nrm(-Zv-l*.8),hd=nrm(kd(.1,-1,.25)*(1-t)+dR*t),ha=nrm(kd(.5,0,1)*(1-t)+aR*t)))
        F={q:ay(q,f) for q in('Left','Right')}; bac={q:dict(w=p+Zv*(.089+TABAN+z+e),pole=nrm(dd+l*(.12 if q=='Left' else -.12)),toe=rot(np.cross(Zv,dd),pit)@dd,up=rot(np.cross(Zv,dd),pit)@Zv) for q,(p,dd,z,pit,e) in F.items()}
        P=coz(hp,hG,cG,kG,kol,bac); parmak(P,'Left',tuple(np.array((18,24,14))*(1-t)+np.array((46,52,34))*t),(10+14*t,0,10,20*t)); parmak(P,'Right',tuple(np.array((18,24,14))*(1-t)+np.array((70,82,52))*t),(12+20*t,20*t,20*t,30*t))
    else:
        # kneeling over him: right knee on the lower back, left foot on the floor at his left side
        B=g.zincir('Spine'); b=lambda x,y,z:(B@v3(x,y,z,1))[:3]; Bd=lambda x,y,z:B[:3,:3]@v3(x,y,z)
        geri=iz((101,0.),(196,0.),(206,.15),(222,1.),(240,1.15))(f) if f>=159 else 0            # he notices: weight comes off, he leans down to look
        base=YAT*[1,1,0]; hp=(iz((101,base-h_*.42-sol_*.12+[0,0,.70]),(109,base-h_*.36-sol_*.06+[0,0,.55]),(116,base-h_*.36-sol_*.06+[0,0,.53]))(f) if f<159 else base-h_*.08-sol_*.02+[0,0,.53])+h_*.05*geri+Zv*.006*gur(71,9,1.)(f)
        ileri=iz((101,.9),(109,1.15),(130,1.0),(158,1.0))(f) if f<159 else 2.0; d=h_; l=sol_
        hG=yon(Zv+d*(.55 if f<159 else 1.0+1.0*geri),d+l*.05-Zv*.3*(f>=159)); cG=yon(Zv+d*(ileri+1.3*geri)+l*(.05+.10*geri),d+l*(.05+.18*geri)); Kh=iz((101,b(0,.1,1.2)),(196,b(0,.1,1.1)),(206,g.j('Head')),(240,g.j('Head')))(f) if f>=159 else b(0,.1,1.12)
        P=coz(hp,hG,cG,cG); kj=P.j('Head'); kG=yon(Zv+d*.9+l*.05,Kh-kj); K=P.zincir('Spine2'); k=lambda x,y,z:(K@v3(x,y,z,1))[:3]
        hl,hr=g.j('LeftHand'),g.j('RightHand'); kol={}
        # hands: hold both wrists; the right one works the cuffs; at the end the left glove goes to his shoulder
        fa=lambda s:nrm(g.j(s+'ForeArm')-g.j(s+'Hand'))
        up=iz((101,.10),(112,.03),(120,0.))(f); el=iz((106,0.),(119,1.))(f); ac=iz((101,.075),(131,.125),(158,.125))(f); gl=hl+fa('Left')*ac; gr=hr+fa('Right')*ac
        dl_=nrm(d*.6-l*.35-Zv*.7); al_=nrm(-l*1.+Zv*.1-d*.2)
        TL=gl-dl_*.088+Zv*(.070+up); dr_=nrm(d*.75+l*.30-Zv*.62); ar_=nrm(l*1.+Zv*.1); kl=iz((131,0.),(139,1.),(147,1.),(158,.3))(f) if 131<=f<=158 else 0
        TR=gr-dr_*.090+Zv*(.070+up)+(gl-gr)*.50*kl+Zv*.035*kl
        SL,SR=b(.09,.17,1.24),b(-.09,.17,1.24); TL=TL*el+(1-el)*(SL-dl_*.09+Zv*.06); TR=TR*el+(1-el)*(SR-dr_*.09+Zv*.06)
        if f>=159: KU=c(.115,.140,1.37); db=nrm(d*.70+l*.12-Zv*.40); TL=KU-db*.085+Zv*.045; dl_=db; al_=nrm(-l+Zv*.05)
        if geri>0: hs=(g.zincir('Neck')@v3(.064,-.018,1.587,1))[:3]; ds=nrm(-d*.10+l*.02-Zv*.95); q=np.clip(geri,0,1); q=q*q*(3-2*q); TL=TL*(1-q)+(hs-ds*.172+Zv*.022-d*.01)*q+Zv*.17*np.sin(np.pi*q)+d*.14*np.sin(np.pi*q); dl_=nrm(dl_*(1-q)+ds*q); al_=nrm(al_*(1-q)+nrm(l*.9+.15*Zv)*q)
        kol=dict(Left=dict(w=TL,pole=nrm(l*1.+Zv*.1-d*.3),hd=dl_,ha=al_),Right=dict(w=TR,pole=nrm(-l*1.+Zv*.1-d*.3),hd=dr_,ha=ar_))
        diz=b(-.03,.165,.96)         # knee point on his back
        ayR=base-h_*(.64-(.14 if f>=159 else 0)-.10*geri)-sol_*.20+Zv*.235; ayL=base-h_*(.12-(.12 if f>=159 else 0)-.15*geri)+sol_*.40+Zv*(.089+TABAN)
        ayL=iz((101,ayL-h_*.30+sol_*.05+Zv*.1),(108,ayL))(f)
        bac=dict(Left=dict(w=ayL,pole=nrm(d*1.+l*.45+Zv*.6),toe=nrm(d+l*.35),up=Zv),Right=dict(w=ayR,pole=nrm(d*1.-Zv*.12),toe=nrm(-d*.25-Zv*.95),up=nrm(-d*.95+Zv*.25)))
        gq=min(geri,1); P=coz(hp,hG,cG,kG,kol,bac)
        if geri>0:              # index and middle finger tips really touch the side of his neck
            hed=(g.zincir('Neck')@v3(.064,-.018,1.587,1))[:3]+Zv*.012+d*.012+v3(.004,0,0)
            for _ in range(5):
                parmak(P,'Left',dict(Index=(44-34*gq,50-34*gq,32-22*gq),Middle=(44-30*gq,50-34*gq,32-22*gq),Ring=(44+10*gq,50+10*gq,32),Pinky=(44+16*gq,50+14*gq,32)),(22+10*gq,8,12,20)); uc=np.mean([(P.zincir(f'LeftHand{n_}3')@np.r_[H[I[f'LeftHand{n_}3']]*2-H[I[f'LeftHand{n_}2']],1])[:3] for n_ in ('Index','Middle')],0)
                kol['Left']['w']=kol['Left']['w']+(hed-uc)*(q if _==0 else 0) if q<1 else kol['Left']['w']+(hed-uc); P=coz(hp,hG,cG,kG,kol,bac)
        parmak(P,'Left',dict(Index=(44-34*gq,50-34*gq,32-22*gq),Middle=(44-30*gq,50-34*gq,32-22*gq),Ring=(44+10*gq,50+10*gq,32),Pinky=(44+16*gq,50+14*gq,32)),(22+10*gq,8,12,20)); parmak(P,'Right',(46,52,34),(24,8,12,20))
    K=P.zincir('Spine2'); Gm=np.eye(4); sall=gur(77,6,4.)(f); A=rot(K[:3,:3]@v3(0,-1,0),sall)
    Gm[:3,:3]=A@K[:3,:3]@np.stack([nrm(v3(.50,-.10,-.90)),nrm(np.cross(nrm(v3(-.12,-1.,0.)),nrm(v3(.50,-.10,-.90)))),nrm(v3(-.12,-1,0.))],1)@rot(X,180); Gm[:3,3]=(K@v3(.02,-.285,1.10,1))[:3]
    return P,Gm
OYUNCU=dict(P1=(P1,1.),P2=(P2,1.045),P3=(P3,.985))
if __name__=='__main__':
    import gor
    A=sys.argv[1:]
    KAM={'1':((.16,1.27,1.40),(-.72,-2.6,1.12),28),'2':((1.62,-.72,1.30),(.0,.06,1.27),32),'3a':((1.93,-1.42,.20),(.88,-.18,.46),25),'3b':((1.12,-.78,.86),(.74,.0,.36),42),'4':((1.83,-.545,.125),(1.17,-.545,.150),37),'y':((2.0,-3.2,2.4),(.3,-.2,.5),32),'yan':((3.2,-.6,1.),(0,-.2,.8),32),'ust':((.9,-.3,3.0),(.8,-.2,0),40)}
    if A and A[0]=='yaz':
        o={}
        for ad,fn in (('G',goktug),('P1',P1),('P2',P2),('P3',P3)):
            r=[fn(f) for f in range(1,241)]; Ps=[q if ad=='G' else q[0] for q in r]; B=[basis(p) for p in Ps]; o[ad]=np.array([[b[n] for n in BN] for b in B])
            if ad!='G': o[ad+'_silah']=np.array([q[1] for q in r])
        np.savez(D_+'_hareket.npz',names=BN,**o); print('yazildi'); sys.exit()
    kam=A[0]; fr=[int(x) for x in A[1].split(',')]; ims=[]; col=dict(G=(.45,.75,.5),P1=(.85,.5,.35),P2=(.5,.55,.9),P3=(.8,.75,.4)); kim=(A[2] if len(A)>2 else 'G,P1,P2,P3').split(',')
    for f in fr:
        k=kam if kam in KAM and kam!='oto' else [q for q,(a,b) in SHOT.items() if a<=f<=b][0]; M=list(gor.ODA)
        if 'G' in kim: M.append((gor.govde(goktug(f)),col['G']))
        for ad,(fn,s) in OYUNCU.items():
            if ad in kim and not(ad=='P3' and f>100):
                P,g=fn(f); M.append((gor.govde(P,s),col[ad])); v,t=gor.kutu((-.30,-.02,-.04),(.48,.02,.04)); M.append((((v@g[:3,:3].T+g[:3,3])*s,t),(.2,.2,.2)))
        ims.append(gor.cek(M,*KAM[k],w=480,h=240,yaz=f))
    gor.sayfa(ims,4 if len(ims)>3 else len(ims),D_+'h.jpg')
