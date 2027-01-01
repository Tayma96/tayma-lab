"""adim 5: acting of frames 1-240 after OYUNCULUK.md (runs inside kur.py)"""
import numpy as np, pickle, importlib
import poz, yuz; importlib.reload(yuz)
from yuz import *
FR=np.arange(1,235); GL0=np.array([-.20,-.40,.74])
import json; sys.path[:0]=[S+'/s1/acilis']; from konus import konus; SOZ=json.load(open(S+'/s1/acilis/sozler1.json'))
SHELF=np.array([1.745,-1.13,1.335]); CHEST=np.array([1.42,-1.02,1.17]); CUP=np.array([1.98,-1.20,1.60]); FAR=np.array([1.9,-.95,1.05])
T=Track(); T.set('eyeBlinkLeft',.05).set('eyeBlinkRight',.10).set('Gozbebegi',.35).set('Islak',.40).set('bas_egim',6.).set('bas_don',0.).set('bas_yat',-4.)
sway=lambda f:2.1*np.sin(f/74*6.283+.4)+.9*np.sin(f/43*6.283+2.1); swfb=lambda f:1.5*np.sin(f/88*6.283+1.)+.6*np.sin(f/51*6.283)
T.layer('govde_yan',sway).layer('govde_on',swfb).layer('bas_yat',lambda f:-.7*sway(f-5)).layer('bas_egim',lambda f:-.5*swfb(f-6)).layer('bas_don',lambda f:1.5*np.sin(f/71*6.283+.9))
T2=Track(); konus(T2,SOZ['bir'],g=.90,off=.5)      # speech and song beats run on film time, the rest on the old 156-frame time
lr(T2,'mouthSmile',93,101,.20,.13); lr(T2,'mouthSmile',114,130,0.,0.); lr(T2,'cheekSquint',94,102,.16,.12); lr(T2,'cheekSquint',114,128,0.,0.); T2.to('jawOpen',93,97,.07).to('jawOpen',101,106,.03).to('jawOpen',107,111,.06).to('jawOpen',118,127,0.)
T2.to('Nefes',92,97,-.35).to('Nefes',98,103,-.15).to('Nefes',104,109,-.6).to('Nefes',114,128,.35).to('Nefes',134,215,0.); T2.to('bas_egim',94,102,4.).to('bas_egim',112,130,0.); T2.to('omuz_sol',93,97,1.2).to('omuz_sol',98,103,.2).to('omuz_sol',104,108,1.).to('omuz_sol',112,122,0.); T2.to('omuz_sag',94,98,1.).to('omuz_sag',99,104,.2).to('omuz_sag',105,109,.9).to('omuz_sag',113,123,0.)
T2.to('Nefes',222,224.5,.9).to('Nefes',226,233,0.); T2.to('omuz_sol',222,224.5,3.4).to('omuz_sol',226,232,0.); T2.to('omuz_sag',222.4,225,3.).to('omuz_sag',226.4,232,0.); T2.to('bas_egim',222.6,225,-3.4).to('bas_egim',227,234,1.); T2.to('jawOpen',222,224,.10).to('jawOpen',225,229,0.); T2.to('eyeBlinkLeft',223,225,.7).to('eyeBlinkLeft',228,234,0.); T2.to('eyeBlinkRight',223.4,225.6,.7).to('eyeBlinkRight',228,234,0.)
WP=np.array([(1,1),(16,22),(92,84),(129,96),(216,151),(234,156)],float); wz=lambda f:float(np.interp(f,WP[:,0],WP[:,1]))
kirp(T,16,.7,.20); kirp(T,58,1.,.22); kirp(T,103,.4,.20); kirp(T,137,1.,.24)
T.to('browInnerUp',30,50,.30).to('browInnerUp',84,104,.62); lr(T,'mouthSmile',34,48,.16,.09); lr(T,'mouthSmile',80,96,.0,.0); lr(T,'mouthFrown',96,118,.18,.24); lr(T,'browDown',96,116,.14,.08); T.to('Islak',90,140,1.)
T.to('bas_egim',28,44,1.).to('bas_egim',84,104,20.).to('bas_egim',128,150,25.).to('bas_don',84,104,-7.).to('bas_yat',84,110,5.); T.to('Nefes',118,130,.95).to('Nefes',133,154,-.3); T.to('omuz_sol',118,130,2.6).to('omuz_sol',133,154,-1.4).to('omuz_sag',119,131,2.2).to('omuz_sag',134,155,-1.2); yutkun(T,114)
T.to('govde_on',28,46,4.).to('govde_on',74,96,0.).to('govde_on',130,154,2.5)
br=lambda f:.15*np.sin((f-14)/64*6.283)
T.layer('Nefes',br).layer('omuz_sol',lambda f:1.1*br(f)).layer('omuz_sag',lambda f:1.*br(f-2)); T.layer('bas_don',noise(73,3.1,.10)).layer('bas_egim',noise(74,2.7,.10))
# ---- the face never stands still
for i,(c,a) in enumerate((('browInnerUp',.018),('mouthPressLeft',.02),('mouthPressRight',.024),('mouthSmileLeft',.010),('cheekSquintRight',.014),('jawOpen',.004),('mouthShrugLower',.012),('noseSneerLeft',.010),('browDownRight',.016),('bas_don',.5),('bas_egim',.28),('bas_yat',.30))): T.layer(c,noise(80+i,17+3*(i%5),a,-99,400)); T.layer(c,noise(120+i,6+i%3,a*.35,-99,400))
# ---- gaze: target point per frame, held then jumped (2 frames), both eyes converge on it
GZ=[(1,CUP),(26,np.array([1.95,-1.13,1.46])),(84,np.array([1.80,-1.05,1.36])),(108,np.array([2.05,-.90,1.62])),(138,np.array([1.70,-1.03,1.28]))]
sac=goz_kacamak(5,1,218); sac2=noise(91,1.6,.35,226)
def gaze(f):
    p=GZ[0][1]
    for a,q in GZ[1:]:
        if f>a: t=ez(min(1,(f-a)/(2.2 if a!=213 and a!=206 else 7))); p=p+(q-p)*t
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
BAS={}; look=[]; GL=[]; pen=[]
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
YAW=90.; BASE=np.array([1.13,-1.02]); W0=rw-GL0
FL_=[k for k in B0 if k.startswith('RightHand') and k!='RightHand']; FLl=[k for k in B0 if k.startswith('LeftHand') and k!='LeftHand']; RC=[]
for F_ in FR:
    f=wz(F_); g=lambda c:T.at(c,f)+T2.at(c,F_); RY=r_(Z_,YAW)
    for k in P.R: P.R[k]=np.eye(3)
    for k in FL_+FLl: P.R[k]=B0[k].copy()
    sx,sy=.030*np.sin(F_/74*6.283+.2),.017*np.sin(F_/88*6.283+.8); lean=g('govde_on'); side=g('govde_yan')
    H0=poz.H[poz.I['Hips']]; pel=np.array([BASE[0]+sy+.0035*lean,BASE[1]+sx,H0[2]-.018-.004*abs(np.sin(f/74*6.283))]); P.loc=pel-H0
    P.setglobal('Hips',RY@r_(Y_,-.35*side)@r_(X_,2.+.2*lean)); P.R['Spine']=r_(Y_,.35*side)@r_(X_,1.+.45*lean); P.R['Spine1']=r_(Y_,.3*side)@r_(X_,3.+.35*lean); P.R['Spine2']=r_(X_,3.)
    P.R['LeftShoulder']=r_(Y_,-g('omuz_sol')+2.); re=float(ez(np.clip((f-30)/24,0,1))*(1-ez(np.clip((f-70)/24,0,1)))); P.R['RightShoulder']=r_(Z_,10*re)@r_(Y_,g('omuz_sag')-2.-3*re)
    P.setglobal('Neck',RY@r_(Z_,.4*g('bas_don'))@r_(Y_,.4*g('bas_yat'))@r_(X_,12+.45*g('bas_egim'))); P.setglobal('Head',RY@r_(Z_,g('bas_don'))@r_(Y_,g('bas_yat'))@r_(X_,g('bas_egim')))
    lg=[leg(P,s,np.array([BASE[0]+(.03 if s=='Left' else -.05),BASE[1]+(.13 if s=='Left' else -.12),poz.H[poz.I['LeftFoot']][2]]),YAW+(12 if s=='Left' else -14)) for s in ('Left','Right')]
    # glass: on the shelf, gripped at 52, out at 66-92, then held at the chest
    t1=float(ez(np.clip((f-60)/14,0,1))); t2=float(ez(np.clip((f-68)/28,0,1))); hold=CHEST+np.array([.35*sy,.6*sx,.006*np.sin(f/40)]); gp=SHELF+np.array([0,0,.035])*t1*(1-t2)+(hold-SHELF)*t2
    Rg=r_(Z_,90-26*(1-t2))@r_(X_,-7*t2+2.5*t2*np.sin(f/31)); Rg0=r_(Z_,64.); GL.append((gp.copy(),Rg.copy()))
    gw=gp+Rg@W0; gh=Rg@rh; ga_=Rg@ra_
    ap=float(ez(np.clip((f-26)/26,0,1))); rest_w=np.array([1.30+sy,-1.27+sx,.93]); near=gw+Rg@np.array([-.075,.055,.012])
    if f<52: u=ap; w_=mix(rest_w,near,ez(min(1,u*1.15)))*(1-ez(np.clip((f-46)/6,0,1)))+gw*ez(np.clip((f-46)/6,0,1)); w_=w_+np.array([-.02,0,.05])*np.sin(np.pi*min(1,u*1.15)); hh=poz.nrm(mix(np.array([.35,.05,-1.]),gh,u)); aa=mix(np.array([.8,.5,.2]),ga_,u)
    else: w_,hh,aa=gw,gh,ga_
    aa=poz.nrm(aa-(aa@hh)*hh); pole=mix(np.array([-.5,-.7,-.4]),np.array([-.25,-.75,-1.]),ap)
    with contextlib.redirect_stdout(io.StringIO()): poz.arm(P,'Right',w_,pole,hh,aa,.5)
    RC.append(np.linalg.norm(w_-P.j('RightArm'))/.553); cl=float(ez(np.clip((f-47)/8,0,1)))
    for k in FL_:
        o_=.30 if 'Thumb' in k else .22
        P.R[k]=slerpR(slerpR(np.eye(3),B0[k],1-o_-.45*(1-ap)*0),B0[k],cl) if ap>.3 or cl>0 else slerpR(np.eye(3),B0[k],.7)
    # left hand holds on to the cupboard side, he needs the support
    lw_=np.array([1.225+.8*sy,-.735+.7*sx,.925]); lh_=poz.nrm(np.array([.16,.03,-1.])); la_=np.array([.10,-1.,0.]); la_=poz.nrm(la_-(la_@lh_)*lh_)
    with contextlib.redirect_stdout(io.StringIO()): poz.arm(P,'Left',lw_,np.array([-.8,.35,-.2]),lh_,la_,.4)
    D_h=P.fk(); H_=D_h[poz.I['Head']]; Ri=H_[:3,:3].T; tg=gaze(f); s_=sac(f); dirs={}
    for s in ('Left','Right'):
        c=(H_@np.r_[eyC[s],1])[:3]; d=Ri@(tg-c); d/=np.linalg.norm(d); dirs[s]=r_(Z_,float(s_[0]))@r_(X_,float(s_[1]))@d
    k=bakis_anahtar(dirs,eyA,FULL); q_=np.clip((max(g('eyeBlinkLeft'),g('eyeBlinkRight'))-.35)/.6,0,1)
    for q in k: k[q]*=1-(.65 if 'Down' in q else .3)*q_
    look.append(k)
    for b,m in poz.basis(P).items(): BAS.setdefault(b,[]).append(np.array(m))
    if F_ in (1,40,55,90,150,234): print('F',F_,'leg',np.round(lg,3),'reach',round(RC[-1],2),'eye',(H_@np.r_[eyC['Left'],1])[:3].round(2),'glass',gp.round(3)); np.save(D+f'_v{F_}.npy',P.skin(None,D_h).astype(np.float32))
print('REACH max',max(RC))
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
ms=[o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys]; vals={c:np.array([T.at(c,wz(f))+T2.at(c,f) for f in FR]) for c in T.channels()|T2.channels()}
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
