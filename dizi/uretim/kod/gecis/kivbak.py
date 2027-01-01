import numpy as np,cv2,sys; sys.path.insert(0,'/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/src'); import renk
I=[]
for k in map(int,sys.argv[1:]):
    a=np.fromfile(f'/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/fx/kiv/k_{k:04d}.f16',np.float16).reshape(480,960,4)[::-1].astype(np.float32); v=(renk.view(a)[...,::-1]*255).astype(np.uint8); cv2.putText(v,f'{k} {np.nanmax(a):.1f}',(5,14),0,.4,(0,255,255),1); I.append(v)
while len(I)%2: I.append(I[0]*0)
cv2.imwrite('/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/t2.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]))
