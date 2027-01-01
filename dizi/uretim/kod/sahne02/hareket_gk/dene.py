
from sahne import *
c,D,X=kur(it=False); q,h=yerel(D,X); d=2*np.degrees(np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(-1)),0,1)))
J=[N.index(a) for a in('RightArm','RightForeArm','RightHand')]
e=D; f=lambda a,b:[int(d[a+20-1:b+20,j].max()) for j in J]
print('SON',sum(f(50,64)),f(50,64),sum(f(106,118)),f(106,118),round(float(X[77,J[1],2]),2),os.environ['MID'])
