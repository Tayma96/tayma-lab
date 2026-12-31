import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/src'); import renk
# bako.py out cols first step [i0 i1]
A=np.load('/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/fx/onizle.npy'); o,c,f0,st=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); r=range(len(A)) if len(sys.argv)<6 else range(int(sys.argv[5]),int(sys.argv[6])); I=[]
for i in r:
    a=A[i].astype(np.float32)[...,:3]; b=a.copy()
    for g,k in((1.5,.10),(5,.07),(14,.05),(40,.03)): b+=k*cv2.GaussianBlur(a,(0,0),g)
    v=(renk.view(b)[...,::-1]*255).astype(np.uint8); v=v.copy(); cv2.putText(v,str(f0+i*st),(5,14),0,.45,(0,255,255),1); I.append(v)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
