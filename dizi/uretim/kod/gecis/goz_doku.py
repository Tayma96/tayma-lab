# iris texture (brown) in polar space, strands painted back to front -> goz_iris.png (colour), goz_iris_h.png (height)
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, map_coordinates
rng=np.random.default_rng(7); W,H=6144,1024   # theta, r (0 = r .30 of iris radius, 1 = edge)
col=np.zeros((H,W,3),np.float32); hg=np.zeros((H,W),np.float32)
def nz(n,sx,sy,seed):
    r=np.random.default_rng(seed); a=r.normal(size=(H//8,W//8)).astype(np.float32)
    a=cv2.GaussianBlur(np.hstack([a,a,a]),(0,0),sigmaX=sx/8,sigmaY=sy/8)[:,W//8:2*W//8]; a/=a.std(); return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
r=np.linspace(0,1,H)[:,None]; base=np.array([.105,.047,.018],np.float32)
m=nz(1,120,200,1); col[:]=base*(1+.35*m[...,None]*.5); hg+=.1*m
N=3400
bund=gaussian_filter1d(rng.normal(size=W),55,mode='wrap'); bund=np.clip(1+.42*bund/bund.std(),.45,1.9)
env=lambda u:np.clip(np.minimum(u/.22,(1-u)/.42),0,1)**.8
for layer in range(4):
    for i in range(N//4):
        th=rng.random()*W; r0=rng.uniform(.0,.10) if rng.random()<.62 else rng.uniform(.22,.42); r1=rng.uniform(.62,1.02)
        if rng.random()<.25: r1=rng.uniform(.28,.42)
        n=40; rr=np.linspace(r0,r1,n); w=np.cumsum(rng.normal(size=n)); w=gaussian_filter1d(w,4)*rng.uniform(2,9)+np.sin(rr*rng.uniform(5,14)+rng.random()*6)*rng.uniform(3,20); w-=w[0]
        tx=th+w; pts=np.stack([tx,rr*H],1); t=rng.uniform(3,11)*(1.15-.18*layer); tone=rng.beta(2,2.6)
        c=np.array([.17,.074,.024])*(1-tone)+np.array([.56,.29,.105])*tone; c=c*(.50+.14*layer)*bund[int(th)%W]
        for off in (-W,0,W):
            p=(pts+[off,0]); 
            if p[:,0].max()<-40 or p[:,0].min()>W+40: continue
            q=(p*16).astype(np.int32).reshape(-1,1,2)
            for k in range(0,n-3,3):
                e=float(env((k+1.5)/n)); u=q[k:k+4]; ry=int(np.clip(p[k,1],0,H-1)); g=col[ry,int(p[k,0])%W]; tt=max(1,int(t*(.35+.65*e)))
                cv2.polylines(col,[u+np.array([int(t*9),0])],False,tuple(float(x*(1-.55*e)) for x in g),tt+1,cv2.LINE_AA,4)
                cv2.polylines(col,[u],False,tuple(float(y*(1-e)+x*e) for x,y in zip(c,g)),tt,cv2.LINE_AA,4)
                cv2.polylines(hg,[u],False,float(hg[ry,int(p[k,0])%W]*(1-e)+e*(.3+.16*layer+.12*tone)),tt,cv2.LINE_AA,4)
                if tt>3: cv2.polylines(col,[u-np.array([int(t*4),0])],False,tuple(float(y*(1-e)+min(1,x*1.25)*e) for x,y in zip(c,g)),max(1,tt//3),cv2.LINE_AA,4)
# crypts: dark lozenges around the collarette
mask=np.zeros((H,W),np.float32)
for i in range(70):
    th=rng.random()*W; rc=rng.uniform(.20,.55); a=rng.uniform(18,58); b=rng.uniform(26,85); an=np.linspace(0,2*np.pi,24)
    p=np.stack([th+np.sin(an)*a*(1+.25*rng.normal(size=24)),rc*H+np.sign(np.cos(an))*np.abs(np.cos(an))**1.3*b],1); p=gaussian_filter1d(p,1.0,axis=0,mode='wrap')
    for off in(-W,0,W): cv2.fillPoly(mask,[(p+[off,0]).astype(np.int32).reshape(-1,1,2)],1.)
mask=cv2.GaussianBlur(mask,(0,0),4); fine=nz(2,5,60,5); col*=(1-.68*mask*(1+.2*fine))[...,None]; hg-=.35*mask
# collarette zigzag (raised lighter ring)
zz=.30+.030*gaussian_filter1d(rng.normal(size=W),22,mode='wrap')*8+.03*gaussian_filter1d(rng.normal(size=W),130,mode='wrap')*16; d=(r-zz[None])/.022; ring=np.exp(-d*d); col+=ring[...,None]*np.array([.17,.095,.036])*(.55+.45*np.clip(nz(3,10,14,8),-1,1.5))[...,None]; hg+=.45*ring
# pupillary zone redder and darker, furrows, limbus
col*=(1-.38*np.exp(-(r/.14)**2))[...,None]; col[...,1]*=(1-.12*np.exp(-(r/.22)**2)); 
for q in range(5):
    rc=.55+.085*q; L=gaussian_filter1d(rng.normal(size=W),260,mode='wrap'); L/=L.std(); f=np.exp(-((r-rc-.012*L[None])/.009)**2)*np.clip(L[None]*.7+.35,0,1); col*=(1-.38*f)[...,None]; hg-=.25*f
col*=(1+.30*nz(4,260,300,11)[...,None]*.6)
lim=np.clip((r-.70-.022*nz(6,90,60,31))/.27,0,1); lim=lim*lim*(3-2*lim); col=col*(1-.93*lim[...,None])+np.array([.012,.008,.007])*lim[...,None]*.6
ruff=np.exp(-(r/.028)**2); col*=(1-.85*ruff)[...,None]
col*=1+.10*nz(5,3,9,21)[...,None]; col=np.clip(col,0.002,1)
# polar -> square, tone_eye xy in [-.52,.52], iris edge .4743
n=2048; y,x=np.mgrid[0:n,0:n]; X=(x+.5)/n*1.04-.52; Y=.52-(y+.5)/n*1.04; R=np.hypot(X,Y)/.4743; T=(np.arctan2(Y,X)/(2*np.pi)%1)*W; v=np.clip((R-.30)/.70,0,1)*(H-1)
pad=lambda a:np.concatenate([a,a[:,:8]],1)
s=lambda a:cv2.remap(pad(a),T.astype(np.float32),v.astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
for a in range(3): col[...,a]=cv2.GaussianBlur(col[...,a],(0,0),sigmaX=2.6,sigmaY=7)
o=s(col)*np.array([1.,.86,.74],np.float32); h=s(cv2.GaussianBlur(hg,(0,0),1.5)); h=(h-h.min())/(h.max()-h.min())
sr=np.where(o<.0031308,o*12.92,1.055*np.power(np.maximum(o,1e-6),1/2.4)-.055)
P='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/'
cv2.imwrite(P+'goz_iris.png',(np.clip(sr[...,::-1],0,1)*255).astype(np.uint8)); cv2.imwrite(P+'goz_iris_h.png',(h*65535).astype(np.uint16)); cv2.imwrite(P+'t_iris.jpg',cv2.resize((np.clip(sr[...,::-1]*1.3,0,1)*255).astype(np.uint8),(900,900),interpolation=cv2.INTER_AREA))
