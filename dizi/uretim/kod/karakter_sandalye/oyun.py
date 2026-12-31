"""chair shot, 340 frames: walk from the cupboard with a stumble (1-118), leaning on the chair back (119-256), sitting down (257-340).
Balance of the stumble and the timing of the sit come from CMU recordings 137_16 and 113_15 (kayit.json); feet are planted by plan and never slide."""
import numpy as np, pickle, importlib, json
import poz, yuz; importlib.reload(yuz)
from yuz import *
FR=np.arange(1,341); GL0=np.array([-.20,-.40,.74]); CUT=257
sys.path[:0]=[S+'/s1/acilis']; from konus import konus; SOZ=json.load(open(S+'/s1/acilis/sozler2.json')); KY=json.load(open(D+'kayit.json'))
OF=.5-234/24.; W=lambda i,e=0:(SOZ['iki'][i][1+e]+OF)*24      # start / end frame of word i
T=Track(); T.set('eyeBlinkLeft',.12).set('eyeBlinkRight',.17).set('Gozbebegi',.35).set('Islak',.9).set('bas_egim',14.).set('browInnerUp',.30)
T.layer('bas_yat',noise(61,19,2.2)).layer('bas_don',noise(62,23,2.6)).layer('bas_egim',noise(63,17,1.8))
konus(T,SOZ['iki'],g=.85,off=OF)
kirp(T,30,.6,.12); kirp(T,58,.2,.12); kirp(T,88,1.,.14); goz_kapali(T,W(4)-4,W(4,1)+6,.20); kirp(T,206,.4,.2); kirp(T,240,1.,.22); kirp(T,286,.8,.18); kirp(T,322,1.,.2)
lr(T,'browDown',36,41,.30,.22); lr(T,'browDown',50,64,.06,.04); T.to('jawOpen',37,41,.10).to('jawOpen',47,54,0.)
T.to('browInnerUp',W(4)-8,W(4)+8,.85); lr(T,'mouthFrown',W(4)-6,W(4)+10,.30,.38); lr(T,'cheekSquint',W(4)-4,W(4)+8,.20,.28); T.to('mouthShrugLower',W(5,1),W(5,1)+8,.22); T.to('mouthShrugLower',W(6)-4,W(6),.0); T.to('browInnerUp',250,268,.45); lr(T,'cheekSquint',246,262,.04,.06)
T.to('bas_egim',26,36,6.).to('bas_egim',38,46,20.).to('bas_egim',52,66,12.).to('bas_egim',96,120,22.).to('bas_egim',W(4)-8,W(4)+14,33.).to('bas_egim',W(6)-8,W(6)+10,16.).to('bas_egim',238,254,26.).to('bas_egim',262,276,16.).to('bas_egim',282,300,21.).to('bas_egim',312,330,25.)
T.to('bas_don',W(4),W(4)+18,-7.).to('bas_don',W(6)-8,W(6)+8,3.)
# breath in before the last line, the breath that catches, the long breath out
T.to('Nefes',114,128,.95).to('Nefes',132,W(5,1),-.25).to('Nefes',202,204.5,.55).to('Nefes',207,213,.25).to('Nefes',231,238,.9).to('Nefes',239,257,-.6).to('Nefes',262,272,.6).to('Nefes',286,300,-.5).to('Nefes',306,318,.4).to('Nefes',322,338,-.2)
for c_,g_ in (('omuz_sol',1.),('omuz_sag',.85)): T.to(c_,114,128,2.8*g_).to(c_,134,160,-.5).to(c_,202,204.5,2.2*g_).to(c_,207,214,.4).to(c_,231,238,3.2*g_).to(c_,239,257,-2.6*g_).to(c_,264,272,1.).to(c_,286,302,-3.*g_)
T.to('mouthFunnel',238,242,.22).to('mouthFunnel',254,260,0.); T.to('jawOpen',237,242,.10).to('jawOpen',255,261,.02); T.to('mouthFunnel',286,290,.20).to('mouthFunnel',300,306,0.); yutkun(T,221.5+14)
for i,(c,a) in enumerate((('browInnerUp',.018),('mouthPressLeft',.02),('mouthPressRight',.024),('jawOpen',.004),('mouthShrugLower',.012),('browDownRight',.016),('bas_don',.4))): T.layer(c,noise(80+i,17+3*(i%5),a,-99,600)); T.layer(c,noise(120+i,6+i%3,a*.35,-99,600))
GZ=[(1,np.array([.7,.3,.6])),(34,np.array([.6,.6,.1])),(56,np.array([.1,.2,.95])),(112,np.array([.0,.2,.95])),(int(W(5)),np.array([.05,-.3,.75])),(int(W(6)),np.array([.02,-.5,.92])),(240,np.array([.05,.15,.6])),(262,np.array([.0,-.4,.7])),(300,np.array([.02,-.5,.92]))]
sac=goz_kacamak(9,1,340)
def gaze(f):
    p=GZ[0][1]
    for a,q in GZ[1:]:
        if f>a: t=ez(min(1,(f-a)/2.2)); p=p+(q-p)*t
    return p
st=pickle.load(open(D+'_poz.pkl','rb')); B0={k:v.copy() for k,v in st['R'].items()}; P=poz.Pose(); P.loc=st['loc']; P.R=B0.copy(); r_=poz.rot; X_,Y_,Z_=(1,0,0),(0,1,0),(0,0,1)
eyC={}; eyA={}
for s,n in (('Left','Goz_sol'),('Right','Goz_sag')):
    m=bpy.data.objects[n].data; q=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',q); q=q.reshape(-1,3); eyC[s]=(q[:770].min(0)+q[:770].max(0))/2; a=q[-72:].mean(0)-eyC[s]; eyA[s]=a/np.linalg.norm(a)
FULL=dict(Out=2*np.arcsin(.0107/.029),In=2*np.arcsin(.0100/.029),Up=2*np.arcsin(.0082/.029),Down=2*np.arcsin(.0107/.029)); print('gaze rest',eyA)
lw,lp,lh,la,lt=st['arms']['Left']; rw,rp,rh,ra_,rt=st['arms']['Right']; th0,th1,fx,d0,t1=st['thumb']; ax_l=np.cross(poz.hrest('Left')[0],poz.hrest('Left')[2]); ax_r=np.cross(poz.hrest('Right')[0],poz.hrest('Right')[2])
import io,contextlib
PC=dict(Left=0.,Right=0.); K_=Kk; vI=[poz.I[str(q).replace('mixamorig','')] if str(q).replace('mixamorig','') in poz.I else -1 for q in K_['names']]; kW=np.zeros((len(K_['rest']),len(poz.BN)))
for i,j in enumerate(vI):
    if j>=0: kW[:,j]+=K_['W'][:,i]
sW={}; sV={}
for q in ('Left','Right'): m_=kW[:,[poz.I[q+'Arm'],poz.I[q+'ForeArm'],poz.I[q+'Hand']]].sum(1)>.5; sW[q]=kW[m_]; sV[q]=np.c_[K_['rest'][m_],np.ones(m_.sum())]
sA={q:np.nonzero(poz.W[:,poz.I[q+'ForeArm']]>.5)[0] for q in ('Left','Right')}
GOR=(1,14,30,42,52,68,82,96,112,150,200,236,256,257,268,276,284,292,304,330); GOZ=[]; BAS={}; look=[]; GL=[]; pen=[]
sL=np.nonzero(poz.W[:,[poz.I[k] for k in poz.I if k.startswith('LeftHand') or k=='LeftForeArm']].sum(1)>.5)[0]; sR=np.nonzero(poz.W[:,[poz.I[k] for k in poz.I if k.startswith('RightHand') or k=='RightForeArm']].sum(1)>.5)[0]
lift=lambda f:0.
up=lambda f,a,b:float(ez(np.clip((f-a)/(b-a),0,1)))
fin=[noise(200+i,13+2*i,1.6) for i in range(5)]

def leg(P,s,ank,yaw,pitch=0.):
    """two-bone leg: ankle position, foot yaw (deg)"""
    A,F,N=s+'UpLeg',s+'Leg',s+'Foot'; HH=poz.H; I=poz.I; a,b,c=HH[I[A]],HH[I[F]],HH[I[N]]; S_=P.j(A); l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b); v=ank-S_; d=np.linalg.norm(v); dd=min(d,(l1+l2)*.9985); u=v/d
    pole=r_(Z_,yaw)@np.array([0,-1.,0]); k=(l1*l1-l2*l2+dd*dd)/(2*dd); h=np.sqrt(max(l1*l1-k*k,0)); p=poz.nrm(pole-(pole@u)*u); E=S_+u*k+p*h; ax=np.array([1.,0,0]); ax2=r_(Z_,yaw)@ax
    P.setglobal(A,poz.frame(E-S_,ax2)@poz.frame(b-a,ax).T); P.setglobal(F,poz.frame(S_+u*dd-E,ax2)@poz.frame(c-b,ax).T); P.setglobal(N,r_(Z_,yaw)@r_(X_,pitch)); return d/(l1+l2)
mix=lambda a,b,t:a+(b-a)*t
def slerpR(A,B,t):
    q=Matrix(A.tolist()).to_quaternion().slerp(Matrix(B.tolist()).to_quaternion(),float(t)); return np.array(q.to_matrix())
W0=rw-GL0; FL_=[k for k in B0 if k.startswith('RightHand') and k!='RightHand']; FLl=[k for k in B0 if k.startswith('LeftHand') and k!='LeftHand']; RC=[]; UZ=[]
AZ=poz.H[poz.I['LeftFoot']][2]; HZ=poz.H[poz.I['Hips']].copy(); LL=sum(np.linalg.norm(poz.H[poz.I[a]]-poz.H[poz.I[b]]) for a,b in (('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot')))
# ---- foot plan: (frame it lands, x, y, yaw, frames in the air)
ADIM={'Left':[(-9,1.16,-.89,102,1),(14,.93,-.72,160,12),(40,.84,-.12,196,12),(68,.66,.46,250,12),(94,.24,.66,322,12),(118,.13,.62,366,10),(256,.15,.80,366,9)],
      'Right':[(-9,1.08,-1.14,76,1),(27,1.10,-.45,178,12),(49,1.02,.20,206,7),(81,.50,.82,276,12),(107,-.10,.68,346,12),(246,-.15,.84,346,9)]}
OY=.36; SEAT=st['loc']+HZ+np.array([0,OY,0]); OT={s:P.j(s+'Foot')+np.array([0,OY,0]) for s in ('Left','Right')}
def ayak(s,f):
    """ankle, yaw, pitch of a foot; planted between its steps"""
    if f>=CUT: q=OT[s]; return np.array([q[0],q[1],AZ]),360+(8 if s=='Left' else -14),0.
    L=ADIM[s]; p=L[0]
    for q in L[1:]:
        a=q[0]-q[4]
        if f<a-5: break
        if f<a: u=(f-a+5)/5; pt=20*ez(u); z=.13*np.sin(np.radians(pt)); return np.array([p[1],p[2],AZ+z]),p[3],pt      # heel comes up, the ball stays
        if f<q[0]: u=(f-a)/q[4]; e_=ez(u); z=.13*np.sin(np.radians(20))*(1-e_)+.045*np.sin(np.pi*u); return np.array([p[1]+(q[1]-p[1])*e_,p[2]+(q[2]-p[2])*e_,AZ+z]),p[3]+(q[3]-p[3])*e_,20*(1-e_)-9*np.sin(np.pi*u**2)
        p=q
    return np.array([p[1],p[2],AZ]),p[3],0.
def yuk(f): return np.mean([ayak(s,f)[0][:2] for s in ('Left','Right')],0),np.mean([ayak(s,f)[1] for s in ('Left','Right')])
sig=5.; kk=np.arange(-14,15); kw=np.exp(-(kk/sig)**2/2); kw/=kw.sum()
def govde(f):            # smooth path of the pelvis, a little ahead of the feet
    q=[yuk(min(f+k+2,CUT-1)) for k in kk]; return sum(w*a[0] for w,a in zip(kw,q)),sum(w*a[1] for w,a in zip(kw,q))
s1=KY['137_16']; s2=KY['113_15']; w16=lambda f,c:float(np.interp(f,np.arange(72)+42-29,np.array(s1[c][:72])-np.median(s1[c][:12]))*ez(np.clip((f-20)/10,0,1))*(1-ez(np.clip((f-52)/14,0,1))))
SI=lambda f:(f-CUT)*1.0+4                                  # frame inside recording 113_15 (starts at 1.0 s)
h_=np.array(s2['h']); on_=np.array(s2['on']); h_=(h_-h_[60:].mean())/(h_[:8].mean()-h_[60:].mean()); on_=on_-on_[60:].mean()
CHY=lambda f:(-.07+.22*ez(np.clip((f-237)/19,0,1))) if f<CUT else .13+OY       # chair, y of its origin
SAND=[]; ZP=None; bodyR=lambda y:r_(Z_,y)
for f in FR:
    g=lambda c:T.at(c,f)
    for k in P.R: P.R[k]=np.eye(3)
    for k in FL_+FLl: P.R[k]=B0[k].copy()
    otur=f>=CUT; SAND.append(CHY(f))
    if not otur:
        xy,yw=govde(f); RY=bodyR(yw); st_=ez(np.clip((f-104)/20,0,1)); don=ez(np.clip((f-238)/14,0,1)); lean=5.+.62*w16(f,'on')+11.*st_-8*don+1.6*np.sin(f/61*6.283)+.8*np.sin(f/37*6.283+1); side=.6*w16(f,'yan')+(2.6-1.2*st_)*np.sin(f/47*6.283+.7)
        sl=RY@np.array([.030*np.sin(f/47*6.283+.5),0,0]); fw=RY@np.array([0,-1.,0]); pel=np.r_[xy,HZ[2]-.022-.010*st_]+sl-fw*(.0022*lean); hx=.35*lean
    else:
        yw=360+2.5; RY=bodyR(yw); i=SI(f); h=float(np.interp(i,np.arange(len(h_)),h_)); h=max(h,0.) if i>34 else h; L_=float(np.interp(i,np.arange(len(on_)),on_)); L_=np.clip(L_,-4,60)*.72; ay=(OT['Left']+OT['Right'])/2; top=np.array([ay[0]*.5,ay[1]+.035,HZ[2]-.03])
        e_=1-np.clip(h,0,1); pel=top+(SEAT-top)*np.array([e_,ez(min(1,e_*1.25)),e_]); pel[2]=top[2]*np.clip(h,-.02,1)+SEAT[2]*(1-np.clip(h,-.02,1)); kon=f-(CUT+33); pel[2]-=.010*np.exp(-((kon-2)/3.)**2)      # flesh and wood give a little at contact
        lean=L_+1.2*np.sin(f/58*6.283); side=1.6*np.sin(f/49*6.283+.7); hx=13*e_+.50*lean
    P.loc=pel-HZ; k_=(1-(np.clip(h,0,1) if otur else 1.))
    P.setglobal('Hips',RY@r_(Y_,-.35*side)@r_(X_,hx)); P.R['Spine']=r_(Y_,.4*side)@r_(X_,1+4*k_+.27*lean); P.R['Spine1']=r_(Y_,.4*side)@r_(X_,2+.23*lean); P.R['Spine2']=r_(X_,2-3*k_+.08*lean)
    legs=[]
    for it in range(7):              # the pelvis comes down until both legs reach the floor
        legs=[]
        for s in ('Left','Right'):
            a_,y_,p_=ayak(s,f); legs.append(leg(P,s,a_,y_,p_))
        if max(legs)<=.990: break
        P.loc[2]-=(max(legs)-.988)*LL*1.05
    P.R['LeftShoulder']=r_(Y_,-g('omuz_sol')+2.); P.R['RightShoulder']=r_(Y_,g('omuz_sag')-2.)
    hl_=.25*lean if otur else .3*w16(f,'on')
    P.setglobal('Neck',RY@r_(Z_,.4*g('bas_don'))@r_(Y_,.4*g('bas_yat'))@r_(X_,12+.45*g('bas_egim')+.8*hl_)); P.setglobal('Head',RY@r_(Z_,g('bas_don'))@r_(Y_,g('bas_yat')+.4*side)@r_(X_,g('bas_egim')+hl_))
    # ---- glass in the right hand, held level by a drunk man
    B_=P.j('Spine2'); fl=w16(f,'on')/35.
    if not otur: gp=B_+RY@np.array([-.235-.05*fl,-.27-.03*fl,-.20+.09*fl]); yg=yw-18
    else: up_=np.clip(h,0,1); gp=np.array([-.215,(P.j('RightLeg')[1]+.10),0.]); gp[2]=P.j('RightLeg')[2]*.55+P.j('RightUpLeg')[2]*.45+.115; q0=P.j('RightArm')+np.array([-.10,-.17,-.40]); eg=np.clip(lean/34,0,1); wq=max(up_,.85*eg); gp=mix(gp,q0,wq); gp[0]-=.05*eg; gp[2]=max(gp[2],P.j('RightLeg')[2]+.10 if up_<.5 else 0.); yg=yw-14
    gp=gp+np.array([.004*np.sin(f/9.),.004*np.sin(f/11.+1),0]); ZP=gp if ZP is None or f==CUT else ZP+(gp-ZP)*.45; gp=ZP
    Rg=r_(Z_,yg)@r_(X_,-5-9*fl+2*np.sin(f/31))@r_(Y_,3*np.sin(f/23)); GL.append((gp.copy(),Rg.copy())); gw=gp+Rg@W0; gh=poz.nrm(Rg@rh); ga_=Rg@ra_; ga_=poz.nrm(ga_-(ga_@gh)*gh)
    with contextlib.redirect_stdout(io.StringIO()): poz.arm(P,'Right',gw,RY@np.array([-1. if otur else -.5,.45,-1.]),gh,ga_,.5)
    # ---- left hand: hangs, flies out in the stumble, takes the chair back; on the thigh while sitting down
    Sh=P.j('LeftArm')
    if not otur:
        sw=.10*np.sin((f-14)/27*6.283*.5); fr_=RY@np.array([.10+.24*fl,-.06-sw-.22*fl,-.50+.24*fl]); hd=RY@poz.nrm(np.array([.10+.6*fl,-.15-.3*fl,-1.+.6*fl])); ha=RY@np.array([-.35,-1.,0]); kv=18.
        t_=ez(np.clip((f-98)/14,0,1)); bir=ez(np.clip((f-252)/5,0,1))*0; tut=np.array([.095,CHY(f)+.288+.070,.9636+.050]); w_=mix(Sh+fr_,tut,t_)+np.array([0,.02,.07])*np.sin(np.pi*t_); hd=poz.nrm(mix(hd,poz.nrm(np.array([-.12,-1.,-.42])),t_)); ha=mix(ha,np.array([-1.,.1,.05]),t_); kv=18+(34*ez(np.clip((f-108)/7,0,1))); pole=RY@np.array([.5,.7,-.5])
    else:
        d_=P.j('LeftLeg'); u_=P.j('LeftUpLeg'); th=d_*.66+u_*.34; nl=poz.nrm(np.cross(np.array([1.,0,0]),d_-u_)); nl=nl*(1 if nl[2]>0 or nl[1]<0 else -1); w_=th+np.array([.035,0,0])+nl*.098-poz.nrm(d_-u_)*.02; hd=poz.nrm(poz.nrm(d_-u_)+np.array([-.25,0,0])-nl*.10); ha=np.array([-1.,0,0]); kv=9.; pole=np.array([1.,.5,-.1])
    ha=poz.nrm(ha-(ha@hd)*hd)
    if otur: v_=w_-Sh; l_=np.linalg.norm(v_); w_=Sh+v_*min(1,.515/l_)
    with contextlib.redirect_stdout(io.StringIO()): poz.arm(P,'Left',w_,pole,hd,ha,.4)
    for k in FLl: P.R[k]=np.eye(3)
    for n_,sp in (('Index',1.),('Middle',1.05),('Ring',1.1),('Pinky',1.15)):
        for q,c_ in ((1,1.),(2,1.25),(3,.8)): P.R[f'LeftHand{n_}{q}']=r_(ax_l,kv*sp*c_)
    RC.append((np.linalg.norm(gw-P.j('RightArm'))/.553,np.linalg.norm(w_-Sh)/.553)); UZ.append(max(legs))
    D_h=P.fk(); H_=D_h[poz.I['Head']]; Ri=H_[:3,:3].T; tg=gaze(f); s_=sac(f); dirs={}
    for s in ('Left','Right'):
        c=(H_@np.r_[eyC[s],1])[:3]; d=Ri@(tg-c); d/=np.linalg.norm(d); d=poz.nrm(np.array([np.clip(d[0],-.45,.45),min(d[1],-.5),np.clip(d[2],-.38,.25)])); dirs[s]=r_(Z_,float(s_[0]))@r_(X_,float(s_[1]))@d
    k=bakis_anahtar(dirs,eyA,FULL); q_=np.clip((max(g('eyeBlinkLeft'),g('eyeBlinkRight'))-.35)/.6,0,1)
    for q in k: k[q]*=1-(.65 if 'Down' in q else .3)*q_
    look.append(k)
    for b,m in poz.basis(P).items(): BAS.setdefault(b,[]).append(np.array(m))
    if f in GOR: np.save(D+f'_v{f}.npy',P.skin(None,D_h).astype(np.float32)); GOZ.append((f,P.j('Hips').round(2).tolist(),P.j('Head').round(2).tolist(),round(lean,1),round(max(legs),3),np.round(RC[-1],2).tolist()))
RC=np.array(RC); print('REACH right/left max',RC.max(0).round(3),'at',RC.argmax(0)+1,'leg max',round(max(UZ),3)); [print('F',*q) for q in GOZ]
json.dump(dict(sandalye=[float(x) for x in SAND],bardak=[g_[0].tolist() for g_ in GL]),open(D+'esya.json','w'))
# ---- write
for b,L in BAS.items():
    L=np.array(L); pb=arm.pose.bones[b]; pb.rotation_mode='QUATERNION'; ani=np.abs(L-L[0]).max()>1e-6; pv=None
    for i,m in enumerate(L if ani else L[:1]):
        l,q,_=Matrix(m.tolist()).decompose()
        if pv is not None and q.dot(pv)<0: q=-q
        pv=q; pb.location=l if b.endswith('Hips') else (0,0,0); pb.rotation_quaternion=q
        if ani:
            pb.keyframe_insert('rotation_quaternion',frame=int(FR[i]))
            if b.endswith('Hips'): pb.keyframe_insert('location',frame=int(FR[i]))
# larynx, pupils
o=bpy.data.objects['Kafa']; me=o.data; q=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',q); q=q.reshape(-1,3); G=lambda z0,s:np.exp(-((q[:,2]-z0)/s)**2)*np.exp(-(q[:,0]/.013)**2)*(q[:,1]<-.02)
k=o.shape_key_add(name='Yutkunma',from_mix=False); d=q.copy(); d[:,1]-=.0030*G(1.553,.009)-.0024*G(1.534,.009); d[:,2]+=.0035*G(1.548,.016); k.data.foreach_set('co',d.astype(np.float32).ravel())
for s,n in (('Left','Goz_sol'),('Right','Goz_sag')):
    o=bpy.data.objects[n]; me=o.data; q=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',q); q=q.reshape(-1,3); r=q[770:]-eyC[s]; a=eyA[s]; ra=r-(r@a)[:,None]*a; R_=np.linalg.norm(ra,axis=1); ro,ri=R_.max(),R_[72:144].min(); w=np.clip((ro-R_)/(ro-ri),0,1.02); d=q.copy(); d[770:]+=ra*(w*.38)[:,None]
    k=o.shape_key_add(name='Gozbebegi',from_mix=False); k.data.foreach_set('co',d.astype(np.float32).ravel())
ms=[o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys]; vals={c:np.array([T.at(c,f) for f in FR]) for c in T.channels()}
for c in vals:
    if c not in ('Gozbebegi','Nefes','Yutkunma') and c[:4] not in ('bas_','govd','omuz'): vals[c]=np.clip(vals[c],0,1)
for c in look[0]: vals[c]=np.array([l[c] for l in look])
yaz(ms,vals,FR)
for n in ('Gozyasi_sol','Gozyasi_sag'):       # the tear film gets thicker
    o=bpy.data.objects[n]; md=o.modifiers.new('Islak','DISPLACE'); md.mid_level=0; md.show_viewport=False
    for f,x in zip(FR,vals['Islak']): md.strength=float(.00042*(x-.25)); md.keyframe_insert('strength',frame=int(f))
e=bpy.data.objects.new('Bardak_takip',None); bpy.context.scene.collection.objects.link(e); e.empty_display_size=.04
e.rotation_mode='QUATERNION'; pq=None
for f,(p,R_) in zip(FR,GL):
    q=Matrix((R_@r_(Z_,-90.)).tolist()).to_quaternion()
    if pq is not None and q.dot(pq)<0: q=-q
    pq=q; e.location=p; e.rotation_quaternion=q; e.keyframe_insert('location',frame=int(f)); e.keyframe_insert('rotation_quaternion',frame=int(f))
np.savez(D+'_oyun.npz',**{c:v for c,v in vals.items()})
print('OYUN',len(vals),'channels')
