import numpy as np,uygula as U
z=dict(np.load('hareket.npz')); rg=np.random.default_rng(3); ph=rg.uniform(0,6.28,(2,5)); fr=rg.uniform(1.6,4.2,(2,5))
zem=lambda x,y:sum(.018*np.sin(fr[0,i]*x+ph[0,i])*np.cos(fr[1,i]*y+ph[1,i]) for i in range(5))+.05*np.sin(y*.5)
d0=U.araziye(z,lambda x,y:0.); print('duz zeminde en buyuk fark mm',round(1000*np.abs(d0['konum']-z['konum']).max(),3),'dortlu',np.abs(np.abs((d0['dortlu']*z['dortlu']).sum(-1))-1).max().round(6))
d=U.araziye(z,zem); X=d['konum'];X0=z['konum'];N=[str(n).replace('mixamorig','') for n in z['kemik']];T=z['kare']; print('zemin araligi',[round(float(f([zem(x,y) for x,y in X0[:,0,:2]])),3) for f in(min,max)])
B=U._q2m(d['dortlu']); 
for s in('Left','Right'):
    a=N.index(s+'Foot');t=N.index(s+'ToeBase'); k=(X0[:,a,2]<.10)&(X0[:,t,2]<.05)
    for nm,j in(('bilek',a),('parmak',t)): e=(X[k,j,2]-zem(X[k,j,0],X[k,j,1])-X0[k,j,2])*1000; print(s,nm,'zemine uzaklik sapmasi mm: ort %.1f p95 %.1f en cok %.1f'%(np.abs(e).mean(),np.percentile(np.abs(e),95),np.abs(e).max()),'yatay kayma farki mm',round(1000*np.abs(X[k,j,:2]-X0[k,j,:2]).max(),1))
    h=N.index(s+'Hand'); k=X0[:,h,2]<.06; e=(X[k,h,2]-zem(X[k,h,0],X[k,h,1])-X0[k,h,2])*1000; print(s,'el sapma mm ort %.1f en cok %.1f'%(np.abs(e).mean(),np.abs(e).max()),{q:round(1000*v.max()) for q,v in d['yetmeyen'].items()})
k=X0[:,0,2]<.2; e=(X[k,0,2]-zem(X[k,0,0],X[k,0,1])-X0[k,0,2])*1000; print('yatan/oturan kalca sapma mm ort %.1f en cok %.1f'%(np.abs(e).mean(),np.abs(e).max()))
np.savez('arazi_dene.npz',**{**z,'dortlu':d['dortlu'].astype(np.float32)}); import akici; akici.olc('hareket.npz'); akici.olc('arazi_dene.npz')
