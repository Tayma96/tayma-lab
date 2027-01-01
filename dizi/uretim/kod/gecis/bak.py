import sys,glob,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/src'); import renk
# bak.py out cols scale files.npy...
o,c,s=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); I=[]
for f in sys.argv[4:]:
    a=np.load(f).astype(np.float32)[...,:3]; b=a.copy()
    for g,k in((3,.10),(9,.07),(28,.05),(80,.03)): b+=k*cv2.GaussianBlur(a,(0,0),g)
    v=(renk.view(b)[...,::-1]*255).astype(np.uint8); v=cv2.resize(v,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); cv2.putText(v,f[-8:-4],(5,14),0,.45,(0,255,255),1); I.append(v)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
