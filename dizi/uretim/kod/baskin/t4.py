import gor,hareket as hk,numpy as np
from kemik import *
P=hk.goktug(230); V=P.skin(); w=W/W.sum(1,keepdims=True)
print(V.shape,CO.shape,P.j('Head'),P.j('Neck'),P.j('LeftArm'))
k=np.nonzero(w[:,BN.index('mixamorigNeck')]>.45)[0]
Vi=V if len(V)==len(CO) else None
o=k[np.argsort(-Vi[k,2])][:400:40]
for i in o: print(CO[i].round(3),Vi[i].round(3))
q,_=hk.P1(230); print('omuz',q.j('LeftArm'),'el',q.j('LeftHand'),q.erim)
