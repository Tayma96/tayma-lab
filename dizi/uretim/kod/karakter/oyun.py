"""adim 5: acting of frames 1-240 after OYUNCULUK.md (runs inside kur.py)"""
import numpy as np, pickle, importlib
import poz, yuz; importlib.reload(yuz)
from yuz import *
FR=np.arange(1,217); FL=np.array([.02,-.50,.925]); CH=np.array([0,-1.35,.92]); PHONE=np.array([-.30,-.60,.75]); UP=np.array([.05,-1.6,1.75])
import json; sys.path[:0]=[S+'/s1/acilis']; from konus import konus; WORDS=json.load(open(S+'/s1/acilis/sozler.json'))
T=Track(); T.set('eyeBlinkLeft',.17).set('eyeBlinkRight',.22).set('Gozbebegi',.25).set('Islak',.45).set('bas_egim',14.).set('bas_don',-2.).set('bas_yat',5.)
sway=lambda f:1.5*np.sin(f/80*6.283+.4)+.7*np.sin(f/47*6.283+2.1); swfb=lambda f:.8*np.sin(f/97*6.283+1.)+.4*np.sin(f/53*6.283)
T.layer('govde_yan',sway).layer('govde_on',swfb).layer('bas_yat',lambda f:1.1*sway(f-5)).layer('bas_egim',lambda f:1.2*swfb(f-6)).layer('bas_don',lambda f:1.5*np.sin(f/71*6.283+.9))
# 1-30 the long sigh, he sinks; 32-62 "Otuz", 66-84 bitter laugh
T.to('Nefes',1,9,1.1).to('Nefes',11,30,-.35).to('omuz_sol',2,9,3.2).to('omuz_sag',3,10,2.8).to('omuz_sol',11,31,-1.4).to('omuz_sag',12,33,-1.1).to('govde_on',11,32,1.6)
T.to('jawOpen',10,14,.07).to('mouthFunnel',11,16,.10).to('jawOpen',27,31,.01).to('mouthFunnel',26,31,.0); T.to('browInnerUp',14,30,.22); kirp(T,25,1.,.18)
konus(T,WORDS['otuz'],g=.95)
lr(T,'mouthSmile',63,70,.36,.20); lr(T,'cheekSquint',64,71,.24,.15); T.to('jawOpen',66,69,.07).to('jawOpen',72,76,.02); T.to('browInnerUp',64,72,.42); T.to('Nefes',66,69,-.2).to('Nefes',70,72,.15).to('Nefes',73,76,-.2).to('Nefes',80,94,.45)
for f,a in ((67,1.6),(71,1.3),(75,.9)): T.to('omuz_sol',f-1.5,f,a).to('omuz_sag',f-1.3,f+.3,a).to('omuz_sol',f+.3,f+2,-.8).to('omuz_sag',f+.4,f+2.2,-.7)
T.to('bas_yat',62,74,8.).to('bas_egim',62,70,10.).to('bas_don',84,92,-9.).to('bas_egim',84,92,18.)      # looks at the phone
lr(T,'mouthSmile',82,100,.02,.0,3); lr(T,'cheekSquint',82,98,.0,.0); lr(T,'mouthFrown',88,104,.20,.27); lr(T,'browDown',90,100,.14,.08); T.to('mouthShrugLower',92,103,.20); kirp(T,97,.6,.16); kirp(T,109,.2,.14)
T.to('bas_don',103,113,-1.).to('bas_egim',103,114,13.).to('bas_yat',104,116,4.); T.to('Islak',90,130,1.); T.to('Gozbebegi',100,125,.6)
# 118-172 the wish, ashamed of asking
T.to('browInnerUp',108,122,.72); lr(T,'browDown',110,122,.22,.14); yutkun(T,112); konus(T,WORDS['dilek'],g=.70)
T.to('bas_egim',118,140,9.); T.to('omuz_sol',116,128,2.).to('omuz_sag',117,130,1.5); lr(T,'eyeSquint',128,150,.22,.28)
# 172-192 silence, the chin trembles; "Ne olur"
lr(T,'mouthPress',173,179,.36,.28); lr(T,'mouthPress',186,190,.04,.03); T.to('mouthShrugLower',172,180,.42).to('mouthShrugLower',188,193,.14); T.layer('mouthShrugLower',noise(61,2.1,.07,170,196)).layer('jawOpen',noise(62,2.3,.007,170,196))
kirp(T,178,.72,.17); T.to('browInnerUp',178,190,.92); lr(T,'browOuterUp',180,192,.10,.06); T.to('bas_egim',180,194,6.).to('bas_yat',180,196,7.); T.to('Nefes',182,190,.7).to('Nefes',191,212,-.2); konus(T,WORDS['neolur'],g=.55)
lr(T,'mouthFrown',196,208,.34,.42); kirp(T,212,1.,.14); T.to('bas_egim',206,216,13.)
br=lambda f:.16*np.sin((f-14)/70*6.283)
T.layer('Nefes',br).layer('omuz_sol',lambda f:1.2*br(f)).layer('omuz_sag',lambda f:1.*br(f-2)); T.layer('bas_don',noise(73,3.1,.10)).layer('bas_egim',noise(74,2.7,.10))
# ---- the face never stands still
for i,(c,a) in enumerate((('browInnerUp',.018),('mouthPressLeft',.02),('mouthPressRight',.024),('mouthSmileLeft',.010),('cheekSquintRight',.014),('jawOpen',.004),('mouthShrugLower',.012),('noseSneerLeft',.010),('browDownRight',.016),('bas_don',.35),('bas_egim',.28),('bas_yat',.30))): T.layer(c,noise(80+i,17+3*(i%5),a,-99,400)); T.layer(c,noise(120+i,6+i%3,a*.35,-99,400))
# ---- gaze: target point per frame, held then jumped (2 frames), both eyes converge on it
GZ=[(1,FL+[0,0,-.03]),(20,np.array([.02,-.55,.80])),(33,FL),(60,np.array([-.05,-.9,.80])),(84,PHONE),(101,FL),(150,np.array([.02,-.52,1.02])),(178,UP),(203,FL)]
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
for PROBE,f in [(True,f) for f in FR[::6]]+[(False,f) for f in FR]:
    if not PROBE and f==1: BAS={}; look=[]; GL=[]; pen=[]
    g=lambda c:T.at(c,f)
    for k in ('Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder'): P.R[k]=B0[k]
    P.R['Spine']=r_(Y_,.6*g('govde_yan'))@r_(X_,.6*g('govde_on'))@B0['Spine']; P.R['Spine1']=r_(Y_,.4*g('govde_yan'))@r_(X_,.4*g('govde_on'))@B0['Spine1']
    P.R['LeftShoulder']=r_(Y_,-g('omuz_sol'))@B0['LeftShoulder']; P.R['RightShoulder']=r_(Y_,g('omuz_sag'))@B0['RightShoulder']
    P.setglobal('Neck',r_(Z_,.4*(g('bas_don')+3))@r_(Y_,2+.4*(g('bas_yat')-3.5))@r_(X_,17+.45*(g('bas_egim')-7))); P.setglobal('Head',r_(Z_,g('bas_don'))@r_(Y_,g('bas_yat'))@r_(X_,g('bas_egim')))
    # hands stay where they are in the room, the arms follow the body
    let=0.; tw=0.; wl=lw+np.array([.012,.018,.020])*let+np.array([-.055,.085,.060])*tw
    hl=lh+np.array([0,0,.10])*let+np.array([.10,.10,.25])*tw; al=la-hl/np.linalg.norm(hl)*(la@hl)/np.linalg.norm(hl); GL.append(np.array([-.20,-.40,.7403+lift(f)])); wr=rw+[0,0,lift(f)]
    rub=np.interp(f,[38,42,47,52,58],[0,1,.15,.85,0]); x=th0+(th1-th0)*rub; P.R['RightHandThumb1']=r_(fx,x[0])@r_(d0,x[1])@r_(t1,x[2]); P.R['RightHandThumb2']=r_(fx,x[3]); P.R['RightHandThumb3']=r_(fx,x[4])
    with contextlib.redirect_stdout(io.StringIO()):
        for S_,wv,pp,hh,aa,tt in (('Left',wl,lp,hl/np.linalg.norm(hl),al/np.linalg.norm(al),lt),('Right',wr,rp,rh,ra_,rt)):
            pz=PC[S_]
            while True:                      # the elbow gives way upward before the forearm could enter the table
                poz.arm(P,S_,wv,pp+np.array([0,0,pz]),hh,aa,tt); 
                if not PROBE: break
                D_=P.fk(); v=P.skin(sA[S_],D_); v=np.r_[v,(np.einsum('vb,bij->vij',sW[S_],D_)@sV[S_][...,None])[:,:3,0]-[0,0,.0034]]; m_=np.where((v[:,1]<-.195)&(np.abs(v[:,0])<.55),v[:,2]-.7405,1).min()
                if m_>=0 or pz>1.9: break
                pz+=.05
            PC[S_]=pz
    for i,n in enumerate(('Thumb','Index','Middle','Ring','Pinky')):      # only ever lift off the table, never press into it
        a=-abs(fin[i](f))*(1+.6*br(f))-9*let*(1+.15*i)+16*tw
        if n!='Thumb': P.R[f'LeftHand{n}1']=r_(ax_l,a)@B0[f'LeftHand{n}1']; P.R[f'LeftHand{n}2']=r_(ax_l,.5*a if a<0 else 1.2*a)@B0[f'LeftHand{n}2']
    if f>=80:
        P.R['RightHandIndex1']=r_(ax_r,-abs(noise(300,31,.5)(f)))@B0['RightHandIndex1']
    D_h=P.fk(); H_=D_h[poz.I['Head']]; Ri=H_[:3,:3].T; tg=gaze(f); s_=sac(f) if f<219 else sac(219)*0+np.array([sac2(f),0]); dirs={}
    for s in ('Left','Right'):
        c=(H_@np.r_[eyC[s],1])[:3]; d=Ri@(tg-c); d/=np.linalg.norm(d); dirs[s]=r_(Z_,float(s_[0]))@r_(X_,float(s_[1]))@d
    k=bakis_anahtar(dirs,eyA,FULL); cl=np.clip((max(T.at('eyeBlinkLeft',f),T.at('eyeBlinkRight',f))-.35)/.6,0,1)
    for q in k: k[q]*=1-(.65 if 'Down' in q else .3)*cl          # under closed lids the eyes drift back up
    look.append(k)
    vl,vr=P.skin(sL,D_h),P.skin(sR,D_h); gc=GL[-1]; tab=lambda v:float(np.where((v[:,1]<-.2)&(np.abs(v[:,0])<.55),v[:,2]-.74,1).min())
    pen.append((tab(vl),tab(vr),float(np.where((vr[:,2]>gc[2])&(vr[:,2]<gc[2]+.09),np.hypot(vr[:,0]+.2,vr[:,1]+.4)-.038,1).min())))
    for b,m in poz.basis(P).items(): BAS.setdefault(b,[]).append(np.array(m))
pen=np.array(pen)*1000; print('elbow pole',PC); print('PEN mm min over frames: left/table %.2f right/table %.2f right/glass %.2f'%tuple(pen.min(0)),'frames',pen.argmin(0)+1)
# ---- write
for b,L in BAS.items():
    L=np.array(L); pb=arm.pose.bones[b]; pb.rotation_mode='QUATERNION'; ani=np.abs(L-L[0]).max()>1e-6; pv=None
    for i,m in enumerate(L if ani else L[:1]):
        l,q,_=Matrix(m.tolist()).decompose()
        if pv is not None and q.dot(pv)<0: q=-q
        pv=q; pb.location=l if b.endswith('Hips') else (0,0,0); pb.rotation_quaternion=q
        if ani: pb.keyframe_insert('rotation_quaternion',frame=int(FR[i]))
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
for f,p in zip(FR,GL):
    if f<=12: e.location=p; e.keyframe_insert('location',frame=int(f))
np.savez(D+'_oyun.npz',**{c:v for c,v in vals.items()})
print('OYUN',len(vals),'channels')
