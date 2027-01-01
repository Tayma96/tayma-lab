"""sahne.py : P01-P30 Genc Gokturk beden oyunculugu. Cikti: kur() -> c,D,X"""
from motor import *
P=[];SP=[];HD=[];OM=[];NE=[];GZ=[]; EH={'L':[],'R':[]}; PR={'L':[],'R':[]}; DR={'L':[],'R':[]}; DZ={'L':[],'R':[]}
def pel(f,x,y,z,*o): P.append((f,(x,y,z),o))
def sp(*a): [SP.append((f,(b,s,t))) for f,b,s,t in a]
def hd(*a): [HD.append((k[0],k[1:])) for k in a]
def om(*a): [OM.append((k[0],k[1:])) for k in a]  # solkal,sagkal,sol one,sag one
def ell(K,*a):
    for k in a: EH[K].append((k[0],k[1],k[2],k[3] if len(k)>3 else None,k[4] if len(k)>4 else None))
def prm(K,*a): [PR[K].append((k[0],k[1:])) for k in a]
def drs(K,*a): [DR[K].append((k[0],k[1:])) for k in a]
def diz(K,*a): [DZ[K].append((k[0],k[1:])) for k in a]
def goz(*a): [GZ.append((k[0],k[1:])) for k in a]
exec(open(H+'oyun.py').read())
def kur(it=True):
    c={}; 
    if it and os.path.exists(H+'it.npz'):
        z=np.load(H+'it.npz'); c['itL'],c['itR']=z['L'],z['R']
    c.update({}); c['pel']=ip([(f,p) for f,p,o in P]); c['Dpel']=iq([(f,don(o) ) for f,p,o in P]); c['sp']=ip(SP); c['ekpel']=np.zeros((NF,3)); c['Dkafa']=iq([(f,don(o)) for f,o in HD])
    bindirme(c); 
    s1,h1,p1=can(); g=ip(CAN)[:,None]; c['sp']=c['sp']+s1*.55*g; c['pel']=c['pel']+p1*g*[1,1,.3]; c['Dkafa']=c['Dkafa']@Ro.from_rotvec(h1*.4*g,degrees=True).as_matrix(); n=nefes(NE); c['nefes']=n; c['sp'][:,0]-=n; c['Dpel']=c['Dpel']@Ro.from_euler('ZXY',c['ekpel'],degrees=True).as_matrix()
    o=ip(OM); c['omuzL']=np.stack([o[:,0]+n*1.3,o[:,2]],1); c['omuzR']=np.stack([o[:,1]+np.roll(n,1)*1.1,o[:,3]],1)
    for (b,e,gen,hz) in TITRE: # titreme: bas, son, derece, Hz
        w=sm((T-b)/4)*sm((e-T)/4); t=T/24*2*np.pi*hz; c['sp']+=np.stack([np.sin(t),.6*np.sin(t*1.31+1),.5*np.sin(t*.83)],1)*(gen*w)[:,None]; c['Dkafa']=c['Dkafa']@Ro.from_rotvec(np.stack([np.sin(t*1.1+2),np.sin(t*.9),np.sin(t*1.37)],1)*(gen*.8*w)[:,None],degrees=True).as_matrix()
    for K in'LR':
        c['ay'+K],c['ayk'+K]=ayak(AY[K].k,K,KAY[K]); c['el'+K]=el(EH[K],K); c['parmak'+K]=ip(PR[K]); c['dirsek'+K]=nr(ip(DR[K])); c['diz'+K]=nr(ip(DZ[K]))
        # ayakkabi yere girmesin: bilek kalkar
        (Pa,Da,pt),(Ds,Ps)=c['ay'+K],c['ayk'+K]; sg=1 if K=='L' else -1; mm=VA&(V0[:,0]*sg>0); vv=VL[IX[('Left' if sg>0 else 'Right')+'Foot'],mm][::3]; z=np.einsum('fab,vb->fva',Ds@RR[IX[('Left' if sg>0 else 'Right')+'Foot']],vv)[:,:,2].min(1)+Ps[:,2]; up=np.maximum(0,-z+.001); Pa[:,2]+=up; Ps[:,2]+=up
    # kalca yetisme: bacak uzunlugunu asan karelerde kalca yumusakca iner
    for _ in range(3):
        nd=np.zeros(NF)
        for K,s in(('L','Left'),('R','Right')):
            hp=c['pel']+np.einsum('fab,b->fa',c['Dpel'],XR[IX[s+'UpLeg']]-XR[0]); v=c['ay'+K][0]-hp; l=(L1['B'+K]+L2['B'+K])*.996; h=np.hypot(v[:,0],v[:,1]); ok=(h<l)&(v[:,2]<-.1); nd=np.maximum(nd,np.where(ok,-v[:,2]-np.sqrt(np.maximum(l*l-h*h,0)),0))
        nd=np.maximum(nd,0)*(1-sm((T-1096)/3)*sm((1114-T)/3)); from scipy.ndimage import maximum_filter1d
        c['pel'][:,2]-=yum(maximum_filter1d(nd,5),1.6)
    D,X=hesapla(c); return c,D,X
