"""temasolc.py : yere basan ayak/elin basis suresince kaymasi (mm) + temas.json'a uyum (yedek1 ile fark)"""
import numpy as np
a=np.load('hareket.npz');b=np.load('yedek1/hareket.npz'); N=[str(n).replace('mixamorig','') for n in a['kemik']];T=a['kare']; d=np.linalg.norm(a['konum']-b['konum'],axis=-1)*1000
for x,y in((1138,1154),(1155,1166),(1167,1178),(1179,1213),(1337,1446),(1530,1545),(1576,1718)): print('onceki surumden fark mm',x,y,{n:round(float(d[x+20:y+21,N.index(n)].max())) for n in('Hips','Head','LeftLeg','LeftFoot','RightFoot')})
for ad,z in(('onceki',b),('yeni',a)):
    for s in('Left','Right'):
        for par,es in(('ToeBase',.05),('HandMiddle1',.055)):
            X=z['konum'][:,N.index(s+par)]; v=np.r_[0,np.linalg.norm(np.diff(X[:,:2],axis=0),axis=1)]*1000; yer=(X[:,2]<es)&(v<12); e=np.flatnonzero(np.diff(np.r_[0,yer.astype(int),0])); r=[]
            for p,q in zip(e[::2],e[1::2]):
                if q-p<4: continue
                p2,q2=p+1,q-1; r.append((round(float(np.linalg.norm(X[p2:q2,:2]-np.median(X[p2:q2,:2],0),axis=1).max()*1000)),int(T[p2]),int(T[q2-1])))
            r.sort(reverse=True); print(ad,s,par,'basis sayisi',len(r),'en buyuk kaymalar (mm,bas,son)',r[:9])

H_='/tmp/claude-0/s/112814600807/scratchpad/s2/hareket_gk/'; u=np.array([.117,-3.03]); X=a['konum']; r=[]
for f in range(1153,1164):
    k,m=X[f+20,N.index('LeftLeg'),:2],X[f+20,N.index('LeftFoot'),:2]; q=m-k; t_=np.clip(((u-k)@q)/(q@q),0,1); r.append((f,round(float(np.linalg.norm(k+t_*q-u))*1000)))
print('bicak - sol baldir ekseni mm',r)
