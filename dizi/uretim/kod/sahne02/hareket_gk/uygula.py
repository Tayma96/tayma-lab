"""uygula.py : hareket.npz -> ayni kemik adli iskelet (mixamorig*).
Blender icinde: import uygula; uygula.uygula(armature, zemin=None)   zemin: f(x,y)->z plan yerel koordinatta (ayaklar ve eller araziye tek tek oturur)
Komut: blender -b MODEL.blend -P uygula.py -- CIKTI.blend
Iskelet orani farkliysa kalca yuksekligi oranla olceklenir; ayak kilidi yalniz ayni oranda tam tutar (A, B, C ayni)."""
import sys,os,numpy as np
try:
    import bpy; from mathutils import Matrix,Quaternion
except ImportError: bpy=None  # araziye() yalniz numpy ister
H=os.path.dirname(os.path.abspath(__file__))+'/'
# --- ARAZI: her ayak (ve yerdeki el, diz, govde) zemine tek tek oturur
def _q2m(q):
    w,x,y,z=np.moveaxis(q,-1,0); return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
def _m2q(M):
    K=np.stack([1+M[...,0,0]+M[...,1,1]+M[...,2,2],1+M[...,0,0]-M[...,1,1]-M[...,2,2],1-M[...,0,0]+M[...,1,1]-M[...,2,2],1-M[...,0,0]-M[...,1,1]+M[...,2,2]],-1); a=K.argmax(-1); d=lambda i,j:M[...,i,j]-M[...,j,i]; t=lambda i,j:M[...,i,j]+M[...,j,i]
    C=np.stack([np.stack([K[...,0],d(2,1),d(0,2),d(1,0)],-1),np.stack([d(2,1),K[...,1],t(0,1),t(0,2)],-1),np.stack([d(0,2),t(0,1),K[...,2],t(1,2)],-1),np.stack([d(1,0),t(0,2),t(1,2),K[...,3]],-1)],-2)
    q=np.take_along_axis(C,a[...,None,None],-2)[...,0,:]; return q/np.linalg.norm(q,axis=-1,keepdims=True)
_n=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def _yum(a,s):
    r=int(4*s+1); w=np.exp(-.5*(np.arange(-r,r+1)/s)**2); w/=w.sum(); b=np.pad(a,[(r,r)]+[(0,0)]*(a.ndim-1),'edge'); return np.apply_along_axis(lambda x:np.convolve(x,w,'valid'),0,b)
def _mat(z_): # z eksenini z_ yapan en kucuk donus
    F=len(z_); v=np.stack([-z_[:,1],z_[:,0],np.zeros(F)],-1); c=z_[:,2]; K=np.zeros((F,3,3)); K[:,0,1]=-v[:,2];K[:,0,2]=v[:,1];K[:,1,0]=v[:,2];K[:,1,2]=-v[:,0];K[:,2,0]=-v[:,1];K[:,2,1]=v[:,0]; return np.eye(3)+K+K@K/(1+c)[:,None,None]
_cer=lambda a,b:(lambda d,h:np.stack([d,h,np.cross(d,h)],-1))(_n(a),_n(b-(b*_n(a)).sum(-1,keepdims=True)*_n(a)))
def araziye(z,zemin,dz=.06):
    """z: hareket.npz sozlugu. zemin: f(x,y)->z, dizi alir (plan yerel koordinat). Doner: yeni dortlu, kalca, goz_hedef, dunya konumlari.
    Ayak: bilek kendi altindaki zemine cikar, yere yakinken taban egime yatar. El: yere yakinken zemine cikar. Govde: ayaklarin ve yatarken govdenin altindaki zeminle yumusakca kalkar, bacak yetmezse iner. Yatay konum degismez, kayma eklenmez."""
    zz=np.vectorize(zemin,otypes=[float]); N=[str(n).replace('mixamorig','') for n in z['kemik']]; I={n:i for i,n in enumerate(N)}; PA=z['anne']; RR=z['rest'][:,:3,:3].astype(float); RR/=np.linalg.norm(RR,axis=1,keepdims=True); XR=z['rest'][:,:3,3].astype(float); B=_q2m(z['dortlu'].astype(float)); X=z['konum'].astype(float); F=len(X); J=len(N); G=np.zeros((F,J,3,3))
    for j in range(J): G[:,j]=(RR[j] if PA[j]<0 else G[:,PA[j]]@(RR[PA[j]].T@RR[j]))@B[:,j]
    yak=lambda h,a,b:(lambda t:t*t*(3-2*t))(np.clip((b-h)/(b-a),0,1)); tb=float(z['taban_z']); ab={s:XR[I[s+'Foot'],2]+tb for s in('Left','Right')}
    def nor(p): return _n(np.stack([-(zz(p[:,0]+dz,p[:,1])-zz(p[:,0]-dz,p[:,1]))/(2*dz),-(zz(p[:,0],p[:,1]+dz)-zz(p[:,0],p[:,1]-dz))/(2*dz),np.ones(F)],-1))
    hed={}; gz={}
    for s in('Left','Right'):
        a=X[:,I[s+'Foot']]; t=X[:,I[s+'ToeBase']]; R=z['ayakkabi_'+s[0]+'_R'].astype(float); Fk=G[:,I[s+'Foot']]; 
        taban=np.minimum(a[:,2]-ab[s],t[:,2]-(XR[I[s+'ToeBase'],2]+tb)); w=yak(taban,.02,.12); m=.5*(a+t); g=zz(m[:,0],m[:,1]); nn=nor(m); nn=_n(nn*w[:,None]+np.array([0,0,1.])*(1-w)[:,None]); E=_mat(nn); piv=np.c_[m[:,:2],np.zeros(F)]; hed[s]=piv+np.einsum('fab,fb->fa',E,a-piv)+np.c_[np.zeros((F,2)),g]; gz[s]=(E,g,w)
    bas=np.stack([gz['Left'][1],gz['Right'][1]],1); wa=np.stack([gz['Left'][2],gz['Right'][2]],1)+.05; ga=(bas*wa).sum(1)/wa.sum(1)
    gv=[I[n] for n in('Hips','Spine1','Neck','Head')]; hg=X[:,gv,2]; wg=yak(hg,.16,.36); gg=np.stack([zz(X[:,j,0],X[:,j,1]) for j in gv],1); yat=wg[:,0]; gy=(gg*(wg+1e-6)).sum(1)/(wg+1e-6).sum(1); of=_yum(ga*(1-yat)+gy*yat,2.5)
    # yatarken govde egime yatar (kalca cevresinde)
    c0=X[:,0]; iz=_n(np.c_[(X[:,I['Head']]-c0)[:,:2],np.zeros(F)]); uz=np.linalg.norm((X[:,I['Head']]-c0)[:,:2],axis=1); eg=np.where(uz>.25,(gg[:,3]-gg[:,0])/np.maximum(uz,.25),0)*yak(hg[:,3],.3,.75)*yat; eg=_yum(eg,2.5); an=-np.arctan(eg); ax=np.cross(iz,[0,0,1.])*-1
    K=np.zeros((F,3,3)); K[:,0,1]=-ax[:,2];K[:,0,2]=ax[:,1];K[:,1,0]=ax[:,2];K[:,1,2]=-ax[:,0];K[:,2,0]=-ax[:,1];K[:,2,1]=ax[:,0]; T_=np.eye(3)+np.sin(an)[:,None,None]*K+(1-np.cos(an))[:,None,None]*(K@K)
    L={s:(np.linalg.norm(XR[I[s+'Leg']]-XR[I[s+'UpLeg']]),np.linalg.norm(XR[I[s+'Foot']]-XR[I[s+'Leg']])) for s in('Left','Right')}; ind=np.zeros(F)
    for s in('Left','Right'):
        hp=c0+np.einsum('fab,fb->fa',T_,X[:,I[s+'UpLeg']]-c0)+np.c_[np.zeros((F,2)),of]; l=sum(L[s])*.995; v=hed[s]-hp; h=np.hypot(v[:,0],v[:,1]); ok=(h<l)&(v[:,2]<-.1); v0=X[:,I[s+'Foot']]-X[:,I[s+'UpLeg']]; h0=np.hypot(v0[:,0],v0[:,1]); d0=np.where(h0<l,np.maximum(-v0[:,2]-np.sqrt(np.maximum(l*l-h0*h0,0)),0),0); ind=np.maximum(ind,np.where(ok,-v[:,2]-np.sqrt(np.maximum(l*l-h*h,0)),0)-d0-.0005)
    mx=np.max([np.roll(ind,k) for k in range(-3,4)],0); of=of-_yum(np.maximum(mx,0),1.5)
    G2=T_[:,None]@G; X2=c0[:,None]+np.einsum('fab,fjb->fja',T_,X-c0[:,None]); X2[:,:,2]+=of[:,None]; ek={}
    def zincir(a,b,c,hd,Ec,yu=.9995): # iki kemikli IK, dirsek/diz yonu korunur; c kemigi ve altlari Ec ile doner
        A,Bk,C=X2[:,a],X2[:,b],X2[:,c]; l1=np.linalg.norm(Bk-A,axis=1);l2=np.linalg.norm(C-Bk,axis=1); u=hd-A; d=np.linalg.norm(u,axis=1); d_0=np.linalg.norm(C-A,axis=1); da=np.maximum((l1+l2)*yu,d_0); Lm=(l1+l2)*.9995+1e-9; dc=np.where(d>da,da+np.maximum(Lm-da,0)*(1-np.exp(-np.maximum(d-da,0)/np.maximum(Lm-da,1e-6))),np.maximum(d,np.abs(l1-l2)+.01)); un=_n(u); uo=_n(C-A); e=Bk-A; e=e-(e*uo).sum(1,keepdims=True)*uo; v=np.cross(uo,un); c_=(uo*un).sum(1); e=e+np.cross(v,e)+np.cross(v,np.cross(v,e))/(1+c_)[:,None]; e=_n(e-(e*un).sum(1,keepdims=True)*un)
        x=(dc**2+l1**2-l2**2)/(2*dc); k=A+un*x[:,None]+e*np.sqrt(np.maximum(l1**2-x**2,0))[:,None]; y=A+un*dc[:,None]; n0=np.cross(uo,Bk-A); n1=np.cross(un,k-A); kk=np.linalg.norm(n0,axis=1)<1e-5; n0[kk]=n1[kk]
        R1=_cer(k-A,n1)@np.swapaxes(_cer(Bk-A,n0),1,2); R2=_cer(y-k,n1)@np.swapaxes(_cer(C-Bk,n0),1,2); G2[:,a]=R1@G2[:,a]; G2[:,b]=R2@G2[:,b]; alt=[j for j in range(J) if _alt(j,c)]; p0=X2[:,c].copy()
        for j in alt: X2[:,j]=y+np.einsum('fab,fb->fa',Ec,X2[:,j]-p0); G2[:,j]=Ec@G2[:,j]
        X2[:,b]=k; return d-dc
    def _alt(j,c):
        while j>=0:
            if j==c: return True
            j=PA[j]
        return False
    for s in('Left','Right'):
        E,g,w=gz[s]; Tt=np.swapaxes(T_,1,2); ek[s]=zincir(I[s+'UpLeg'],I[s+'Leg'],I[s+'Foot'],hed[s],E@Tt)
        h=X[:,I[s+'Hand']]; wh=yak(np.minimum(h[:,2],X[:,I[s+'HandMiddle1'],2]),.06,.2); gh=zz(h[:,0],h[:,1]); nh=nor(h); nh=_n(nh*wh[:,None]+np.array([0,0,1.])*(1-wh)[:,None]); serb=X2[:,I[s+'Hand']]; yerde=h+np.c_[np.zeros((F,2)),gh]; hh=serb*(1-wh)[:,None]+yerde*wh[:,None]; Eh=_mat(nh); ek[s+'el']=zincir(I[s+'Arm'],I[s+'ForeArm'],I[s+'Hand'],hh,Eh@(np.eye(3)*wh[:,None,None]+Tt*0+np.eye(3)*(1-wh)[:,None,None]),.96)
    Bn=np.zeros_like(B)
    for j in range(J): Bn[:,j]=np.swapaxes(RR[j] [None] if PA[j]<0 else G2[:,PA[j]]@(RR[PA[j]].T@RR[j]),1,2)@G2[:,j]
    q=_m2q(Bn)
    for i in range(1,F): q[i]*=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-1,1)
    gh=z['goz_hedef'].astype(float).copy(); gh[:,2]+=of; return dict(dortlu=q,kalca=np.einsum('ba,fb->fa',RR[0],X2[:,0]-XR[0]),goz_hedef=gh,konum=X2,yetmeyen=ek)
def egri(act,slot,yol,n,T,V,grup):
    from bpy_extras import anim_utils
    bag=anim_utils.action_ensure_channelbag_for_slot(act,slot)
    for i in range(n):
        fc=bag.fcurves.ensure(yol,index=i,group_name=grup); fc.keyframe_points.clear(); fc.keyframe_points.add(len(T)); co=np.empty(2*len(T)); co[::2]=T; co[1::2]=V[:,i]; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[1]*len(T)); fc.update()
def eylem(o,ad):
    a=bpy.data.actions.new(ad); s=a.slots.new('OBJECT',o.name); ad_=o.animation_data_create(); ad_.action=a; ad_.action_slot=s; return a,s
def uygula(r,zemin=None,npz=H+'hareket.npz'):
    z=np.load(npz); T=z['kare'].astype(float); hz=float(z['kalca_boyu']); b0=r.data.bones['mixamorigHips']; k=b0.head_local.z/hz; kal=z['kalca']*k
    z={n:z[n] for n in z.files}
    if zemin: y=araziye(z,zemin); z.update({n:y[n] for n in('dortlu','goz_hedef','konum')}); kal=y['kalca']*k
    a,s=eylem(r,'GK_sahne02'); eksik=[]
    for j,n in enumerate(z['kemik']):
        n=str(n); pb=r.pose.bones.get(n)
        if pb is None: eksik.append(n); continue
        pb.rotation_mode='QUATERNION'; egri(a,s,f'pose.bones["{n}"].rotation_quaternion',4,T,z['dortlu'][:,j],n)
        if j==0: egri(a,s,f'pose.bones["{n}"].location',3,T,kal,n)
    def bos(ad,bicim='PLAIN_AXES'):
        e=bpy.data.objects.get(ad) or bpy.data.objects.new(ad,None); e.empty_display_size=.05; e.empty_display_type=bicim
        if not e.users_collection: bpy.context.scene.collection.objects.link(e)
        return e
    e=bos('GK_goz_hedef','SPHERE'); a,s=eylem(e,'GK_goz_hedef'); egri(a,s,'location',3,T,z['goz_hedef'],'goz')
    for K,nm in(('L','Left'),('R','Right')): # ayakkabi: ayak kemigine gore; ayakkabi nesnesi buna baglanir (koca ayakkabi topuktan ayrilir)
        e=bos('GK_ayakkabi_'+K); e.parent=r; e.parent_type='BONE'; e.parent_bone=f'mixamorig{nm}Foot'; e.rotation_mode='QUATERNION'; L=r.data.bones[e.parent_bone].length; a,s=eylem(e,'GK_ayakkabi_'+K); t=z[f'ayakkabi_{K}_t'].copy(); t[:,1]-=L; egri(a,s,'location',3,T,t,'a'); q=np.array([Matrix(m).to_quaternion() for m in z[f'ayakkabi_{K}_R']]); 
        for i in range(1,len(q)): q[i]*=-1 if q[i]@q[i-1]<0 else 1
        egri(a,s,'rotation_quaternion',4,T,q,'a')
    sc=bpy.context.scene; sc.render.fps=24; sc.frame_start=1; sc.frame_end=1718
    if eksik: print('EKSIK KEMIK',eksik)
    return z
def denetle(r,z,kareler=(1,90,181,390,780,960,1080,1104,1155,1260,1330,1540,1640)):
    e=0
    for f in kareler:
        bpy.context.scene.frame_set(f); i=f-int(z['kare'][0])
        for j,n in enumerate(z['kemik']): e=max(e,(r.matrix_world@r.pose.bones[str(n)].head-__import__('mathutils').Vector(z['konum'][i,j])).length)
    print('en buyuk eklem farki mm',round(e*1000,2)); return e
if __name__=='__main__':
    r=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'mixamorigHips' in o.data.bones][0]; z=uygula(r); denetle(r,z); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
