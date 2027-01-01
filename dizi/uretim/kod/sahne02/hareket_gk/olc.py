from sahne import *
c,D,X=kur()
i=lambda f:at(f)
print('goz konumu (plan basi/ortasi/sonu):')
for k in KAM:
    if k['no'] not in('P24','P25','P26','P28','P29','P20') or k['no'] in('P12','P14','P15','P18','P27','P30','P21','P05','P17'): continue
    fs=[k['b'],(k['b']+k['s'])//2,k['s']]; print(k['no'],[tuple(c['goz'][i(f)].round(2).tolist()) for f in fs],'kam hedef',k['t0'],k['t1'],'kam',k['c0'],k['c1'])
print('uzama >5mm:'); 
for K,u in c['uzama'].items():
    b=np.flatnonzero(np.abs(u)>.005); 
    if len(b): g=np.split(b,np.flatnonzero(np.diff(b)>1)+1); print(' ',K,[(int(T[a[0]]),int(T[a[-1]]),int(1000*np.abs(u[a]).max())) for a in g])
print('kafa-gogus acisi >75:',[(int(T[j]),int(c['boyun_aci'][j])) for j in np.flatnonzero(c['boyun_aci']>75)[::4]])
for K in'LR': b=np.flatnonzero(np.abs(c['bukum'+K])>100); print('bilek bukum>100',K,[(int(T[a[0]]),int(T[a[-1]]),int(c['bukum'+K][a][np.abs(c['bukum'+K][a]).argmax()])) for a in np.split(b,np.flatnonzero(np.diff(b)>1)+1) if len(a)])
# ayak kaymasi: taban yerde iken (sole z<8mm iki kare) ball+heel yatay hareket
VB={}
for K,s in(('L',1),('R',-1)):
    j=IX[('Left' if s>0 else 'Right')+'Foot']; m=VA&(V0[:,0]*s>0); Ds,Ps=c['ayk'+K]; v=np.einsum('fab,vb->fva',Ds@RR[j],VL[j,m])+Ps[:,None]; mn_=v[:,:,2].min(1); kl=[]
    lo=v[:,:,2]<.012; both=lo[1:]&lo[:-1]; dx=np.linalg.norm(np.diff(v[:,:,:2],axis=0),axis=2); sl=np.where(both.sum(1)>3,(np.where(both,dx,0).sum(1)/np.maximum(both.sum(1),1)),0)*1000
    b=np.flatnonzero(sl>4); print('ayakkabi kayma mm/kare >4',K,[(int(T[a[0]+1]),int(T[a[-1]+1]),round(float(sl[a].sum()))) for a in np.split(b,np.flatnonzero(np.diff(b)>1)+1) if len(a)]); b=np.flatnonzero(mn_<-.012); print('ayakkabi yere giris mm',K,[(int(T[a[0]]),int(T[a[-1]]),int(1000*mn_[a].min())) for a in np.split(b,np.flatnonzero(np.diff(b)>1)+1) if len(a)])
# beden yere giris, el hizlari
Z=np.array([[ (v:=deri(D[q],X[q],{k:(c['ayk'+k][0][q],c['ayk'+k][1][q]) for k in'LR'}))[~VA][:,2].min(), v[KIV==0][:,2].min()] for q in range(0,NF,2)]) if (KIV:=np.array([0 if n else 1 for n in (np.arange(len(V0))<8001)])) is not None else 0
t2=T[::2]; 
for nm,a,lim in(('hepsi',Z[:,0],-.02),('ciplak beden',Z[:,1],-.012)):
    b=np.flatnonzero(a<lim); print('yere giris',nm,[(int(t2[q[0]]),int(t2[q[-1]]),int(1000*a[q].min())) for q in np.split(b,np.flatnonzero(np.diff(b)>1)+1) if len(q)])

def kim(lo,hi):
    q=range(lo,hi,2); best=min(q,key=lambda z:Z[z//2,0]); v=deri(D[best],X[best],{k:(c['ayk'+k][0][best],c['ayk'+k][1][best]) for k in'LR'}); v[VA]=1; r=[]
    for j in range(J):
        m=(WW.argmax(1)==j)&~VA
        if m.any() and v[m,2].min()<-.02: r.append((N[j],int(1000*v[m,2].min()),'ten' if (m&(KIV==0)&(v[:,2]<-.012)).any() else 'kumas'))
    return int(T[best]),sorted(r,key=lambda x:x[1])[:5]
b=np.flatnonzero(Z[:,0]<-.03); [print('   derin',kim(int(q[0])*2,int(q[-1])*2+1)) for q in np.split(b,np.flatnonzero(np.diff(b)>1)+1) if len(q)]
b=np.flatnonzero(Z[:,0]>.03); print('havada >3cm',[(int(t2[q[0]]),int(t2[q[-1]])) for q in np.split(b,np.flatnonzero(np.diff(b)>1)+1) if len(q)])
for n in('LeftHand','RightHand','Head','Hips'):
    v=np.linalg.norm(np.diff(X[:,IX[n]],axis=0),axis=1)*24; ac=np.linalg.norm(np.diff(X[:,IX[n]],2,axis=0),axis=1)*576; o=np.argsort(-v)[:200]; pk=[]; 
    for q in o:
        if all(abs(q-p)>6 for p in pk): pk.append(q)
    print(n,'hizli anlar m/s',[(int(T[p]),round(float(v[p]),1)) for p in pk[:10]],'ivme tepe',int(T[ac.argmax()]),round(ac.max()))
