import sys,glob; import numpy as np; from PIL import Image,ImageDraw; from bvh import *
C=sys.argv[2:]; W,H,K=150,190,12; im=Image.new('RGB',(W*K+90,H*2*len(C)),'white'); d=ImageDraw.Draw(im)
for r,c in enumerate(C):
    N,Pa,Of,R,T,ft=load(glob.glob(f'ham/{c}/*.bvh')[0]); R,T=R[1:],T[1:]; G,X=fk(N,Pa,Of,R,T); h=X[:,:,1].max()-X[:,:,1].min(); s=165/max(h,1e-6)
    hip=X[:,N.index('Hips')]; print(c,'sec',round(len(X)*ft,1),'hip y/h min..max',(hip[:,1].min()-X[:,:,1].min())/h,(hip[:,1].max()-X[:,:,1].min())/h)
    for k in range(K):
        f=int((k+.5)*len(X)/K); a=X[f,N.index('LeftUpLeg')]-X[f,N.index('RightUpLeg')]; a=a*[1,0,1]; a/=np.linalg.norm(a); b=np.cross(a,[0,1,0])
        for v,ax in enumerate((a,b)):
            ox,oy=90+W*k+W/2,H*(2*r+v)+H-10
            P2=[(ox+(x-hip[f])@ax*s*(1 if v==0 else 1),oy-(x[1]-X[:,:,1].min())*s) for x in X[f]]
            for j,p in enumerate(Pa):
                if p>=0: d.line([P2[p],P2[j]],fill=(200,40,40) if N[j][0]=='L' and 'Lower' not in N[j] else (40,60,200) if N[j][0]=='R' else (20,20,20),width=3)
        d.text((90+W*k+4,H*2*r+2),f'{f*ft:.1f}s',fill='black')
    d.text((4,H*2*r+80),c,fill='black'); d.line([(0,H*2*r),(W*K+90,H*2*r)],fill='gray')
im.save(sys.argv[1])
