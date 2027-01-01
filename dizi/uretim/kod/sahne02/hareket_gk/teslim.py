"""teslim.py : hareket.npz, temas.json (v2), gk_noktalar.json"""
from sahne import *
c,D,X=kur(); q,hl=yerel(D,X); O={}
for K,s in(('L','Left'),('R','Right')):
    j=IX[s+'Foot']; Ds,Ps=c['ayk'+K]; Gf=D[:,j]@RR[j]; Gs=Ds@RR[j]; O['ayakkabi_'+K+'_R']=np.swapaxes(Gf,1,2)@Gs; O['ayakkabi_'+K+'_t']=np.einsum('fba,fb->fa',Gf,Ps-X[:,j])
gz=np.zeros((NF,3)); g=sorted(GZ_ for GZ_ in GOZ_H); rn=np.random.default_rng(7); son=None; kay=np.zeros(3); nx=0
for i,f in enumerate(T):
    h=np.array([a for a in g if a[0]<=f][-1][1]); 
    if i>=nx: d=np.linalg.norm(h-c['goz'][i]); kay=rn.normal(0,1,3)*np.radians(.7)*min(d,6); nx=i+rn.integers(12,40)
    gz[i]=h+kay
for i in range(NF-1,1,-1): gz[i]=.5*gz[i]+.5*gz[i-1]  # 2 karelik sicrama
np.savez_compressed(H+'hareket.npz',kare=T,kemik=np.array(['mixamorig'+n for n in N]),dortlu=q.astype(np.float32),kalca=hl.astype(np.float32),konum=X.astype(np.float32),goz_hedef=gz.astype(np.float32),goz_noktasi=c['goz'].astype(np.float32),nefes=c['nefes'].astype(np.float32),kalca_boyu=XR[0,2],rest=Q['rest'],anne=PA,taban_z=-ZS,**{k:v.astype(np.float32) for k,v in O.items()})
at_=lambda f:f-F0; r=lambda v:[round(float(a),3) for a in v]
# temas
tj=json.load(open(H+'temas.json')); ol={o['ad']:o for o in tj['olaylar']}
LL=IX['LeftLeg'];LF=IX['LeftFoot']
tj['surum']='v2 (gercek harekette olculdu)'; b=ol['bicak_paca']
b['gk_sol_baldir']={str(f):{'diz':r(X[at_(f),LL]),'bilek':r(X[at_(f),LF])} for f in range(1138,1172,2)}
b['gk']='Sol bacak (+X tarafta), yuzukoyun; diz one cekiliyor. Baldir yaricapi 0.045, paca kumasi yaklasik 0.09.'
dist=[]
for f in range(1153,1167):
    k,a=X[at_(f),LL],X[at_(f),LF]; p=np.array([.117,-3.03,0]); u=a-k; t=np.clip(((p[:2]-k[:2])@u[:2])/(u[:2]@u[:2]),0,1); dist.append((f,round(float(np.hypot(*(k+t*u-p)[:2])),3),round(float(t),2)))
b['bicak_baldir_ekseni_uzakligi_m (kare, uzaklik, 0 diz..1 bilek)']=dist
import zlib
def kutu(K,f0,f1):
    P=[]; 
    for f in range(f0,f1+1,4):
        V=deri(D[at_(f)],X[at_(f)],{k:(c['ayk'+k][0][at_(f)],c['ayk'+k][1][at_(f)]) for k in'LR'}); m=VA&(V0[:,0]*(1 if K=='L' else -1)>0); P.append(V[m])
    P=np.concatenate(P); return [r(P.min(0)),r(P.max(0))]
ol['goblin_inis']['gk_ayak_kutulari_1143_1213']={'sol':kutu('L',1143,1180),'sag':kutu('R',1143,1180)}; ol['goblin_inis']['not']='Goblin ayagi bu kutulara basmaz. Eller bicagin sapinda.'
g_=ol['goblin_dibine_gelir']; g_.pop('gk_ayaklar_1337den_sonra',None); g_['gk_ayakkabi_kutulari_1337_1530']={'sol(-X)':kutu('L',1337,1530),'sag(+X)':kutu('R',1337,1530)}
g_['gk_ayakkabi_kutulari_1545_1658']={'sol(-X)':kutu('L',1545,1658),'sag(+X)':kutu('R',1545,1658)}
ol['goblin_bakis']={'ad':'goblin_bakis','not':'Gk goz noktasi kare kare: gk_noktalar.json (goz, gogus, kalca, eller, ayaklar; her kare)'}
tj['olaylar']=list(ol.values()); pass  # temas.json v2 dondu: goblin ona bagli, degistirilmez
json.dump({'birim':'metre, plan yerel','kareler':{str(int(f)):{'goz':r(c['goz'][i]),'gogus':r(X[i,IX['Spine2']]),'kalca':r(X[i,0]),'elL':r(X[i,IX['LeftHand']]),'elR':r(X[i,IX['RightHand']]),'ayakL':r(X[i,LF]),'ayakR':r(X[i,IX['RightFoot']]),'dizL':r(X[i,LL]),'dizR':r(X[i,IX['RightLeg']])} for i,f in enumerate(T)}},open(H+'gk_noktalar.json','w'))
json.dump({'not':'Model 1,56 m (plan 1,50). Denenmis kamera kaydirmalari; kameralar.json degistirilmedi.','dz_m':KDZ,'P24_hedef':KT0['P24'],'P06':'kamera yerinde kalir (plandaki yukselis yapilmaz; yukselince 348-354 arasi kadraj bos kaliyor)','P02':'ilk %60 yavas, sonra hizli yay','P24_P26_goz':'gercek goz noktasi gk_noktalar.json'},open(H+'kamera_oneri.json','w'),ensure_ascii=False,indent=1)
print(json.dumps({k:ol[k] for k in('bicak_paca','goblin_inis','goblin_dibine_gelir')},ensure_ascii=False)[:2600])
