# final assembly in linear light -> video/f_%04d.png.   birlestir.py first last step [out dir] [scale]
import sys,os,json,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/src'); import renk,OpenEXR,sis
G='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/'; W,H=960,480; a_=sys.argv[1:]; F0,F1,ST=map(int,a_[:3]); OUT=a_[3] if len(a_)>3 else G+'video'; os.makedirs(OUT,exist_ok=True)
SPARK,ST0,ST1,SUCK,BURST,WH0,WH1=70,153,160,165,175,182,184
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
CAM=json.load(open(G+'kam.json')) if os.path.exists(G+'kam.json') else {}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); warm=np.array([1.,.80,.56],np.float32); white=np.array([1.,.965,.90],np.float32)
def exr(p):
    E=OpenEXR.File(p); return [c.pixels for q in E.parts for k,c in q.channels.items() if 'Combined' in k or k in('RGB','RGBA')][0][...,:3].astype(np.float32)
def zoom(f): return 1+.05*sm(30,90,f)+.21*sm(90,152,f)+.06*sm(ST0,BURST,f)-.12*sm(BURST,BURST+9,f)
def ctr(f): z=zoom(f)*240; return 480-.035*np.sin(f*.021+.5)*z,240+.02*np.sin(f*.027)*z
def fx(f):
    p=f'{G}fx/s_{f:04d}.npz'; return np.load(p)['a'].astype(np.float32) if os.path.exists(p) else np.zeros((H,W,3),np.float32)
def kiv(f):
    p=f'{G}fx/kiv/k_{f:04d}.f16'; return np.nan_to_num(np.fromfile(p,np.float16).reshape(H,W,4)[::-1,:,:3].astype(np.float32),posinf=60) if os.path.exists(p) else np.zeros((H,W,3),np.float32)
def rays(a,cx,cy,L,n=5):       # light shafts: the picture smeared away from the source, so smoke cuts them up unevenly
    b=cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA); s=1.; 
    for i in range(n): s_=1+L/2**i*.5; M=np.float32([[s_,0,(1-s_)*cx/2],[0,s_,(1-s_)*cy/2]]); b=.5*b+.5*cv2.warpAffine(b,M,(W//2,H//2),flags=cv2.INTER_LINEAR)
    return cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
def blob(cx,cy,s): return np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*s*s))[...,None]
def frame(f):
    o=np.zeros((H,W,3),np.float32); cx,cy=ctr(f)
    if f<=44:
        p=f'{G}fx/goz/g_{f:04d}.exr'; x=sm(30,42,f); 
        if os.path.exists(p): o+=exr(p)*(1-x)
        if f>=30: o+=fx(f)*x
    elif f<=WH1+2:
        a=fx(f); k=kiv(f)*(.34 if f<BURST else .55); a=a+k
        hb=sum(.011*np.exp(-((f-c)/2.2)**2) for c in(50,58))
        if hb>1e-4: M=np.float32([[1+hb,0,-hb*480],[0,1+hb,-hb*240]]); a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0)
        if f>=SPARK:       # the spark itself: a point with a small uneven glow
            s=sm(SPARK,SPARK+5,f)*(.30+.70*sm(80,140,f))*(1-.70*sm(ST0,ST1+2,f))*(1+.16*np.sin(f*1.9)+.10*np.sin(f*3.3+1)); s=s if f<SUCK else s+2.6*sm(SUCK+1,BURST-1,f)
            a=a+warm*(blob(cx,cy,1.25)*30*s+blob(cx,cy,4.)*1.3*s+blob(cx,cy,22)*.045*s)
            r=rays(a,cx,cy,.85); a=a*(1-.10*sm(90,150,f))+r*(.22*sm(90,150,f)+(.55 if f>=BURST else 0))
        if f>=BURST:
            t=f-BURST; R=cv2.magnitude(xx-cx,yy-cy); rs=2.7*240*zoom(f)*(1-np.exp(-(t+.5)/24/.20)); d=15*np.exp(-t/7)*np.exp(-((R-rs)/26)**2)*(1+.25*np.sin(np.arctan2(yy-cy,xx-cx)*5+1)); a=cv2.remap(a,(xx-(xx-cx)/np.maximum(R,1)*d).astype(np.float32),(yy-(yy-cy)/np.maximum(R,1)*d).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
            fl=[1.6,2.2,1.4,1.5,2.6,5.,10.,18,24,24,24,24][min(t,11)]; a=a+warm*(blob(cx,cy,9+7*t)*fl*5+blob(cx,cy,60+34*t)*fl*.55)+white*(24*max(0,(t-4)/3)**2.2 if t<7 else 24)
        o+=a
    if f>WH1:
        t=f-WH1; M=np.array(CAM[str(f)]); b,T=sis.compose(f'{G}fx/boz/b_{f:04d}.exr',M,f); b=b.astype(np.float32); lit=1+4.5*np.exp(-t/5.); gx,gy=480-14,240+34
        b=b*(1+(lit-1)*np.array([1.,.88,.70],np.float32)); b+=kiv(f)*.42*min(1,t/10)
        veil=24*np.exp(-t/3.6); core=9*np.exp(-t/8.5); b=b+white*veil+warm*(blob(gx,gy,190)*core+blob(gx,gy,70)*core*.8); o=b.astype(np.float32)
    # lens: soft glow over several sizes, halation of the film base (red-orange), a little fall-off to the corners
    hi=np.minimum(o,40); g=np.zeros_like(o)
    for s_,k in((2.2,.055),(7,.040),(22,.028),(64,.020)): g+=k*cv2.GaussianBlur(hi,(0,0),s_)
    ha=np.maximum(hi.max(2)-1.6,0); ha=np.minimum(ha,10); ha=cv2.GaussianBlur(ha,(0,0),5)*.030+cv2.GaussianBlur(ha,(0,0),15)*.016; o=o*.93+g+ha[...,None]*np.array([1.,.32,.08],np.float32)
    v=((xx-480)/480)**2*.62+((yy-240)/240)**2*.38; o*=(1-.20*v**1.4)[...,None]
    p=renk.view(np.maximum(o,0)); r=np.random.default_rng(1000+f); n=cv2.GaussianBlur(r.normal(size=(H,W,3)).astype(np.float32),(0,0),.62); m=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),.62)[...,None]; l=p.mean(2,keepdims=True); amp=.0125*(1-l)**.7*(.55+1.6*np.sqrt(np.clip(l,0,.25)))+.0022; p=np.clip(p+(.35*n+.95*m)*1.75*amp,0,1); return (p[...,::-1]*255+.5).astype(np.uint8)
if __name__=='__main__':
    for f in range(F0,F1+1,ST): cv2.imwrite(f'{OUT}/f_{f:04d}.png',frame(f))
    print('BIRLESTI',F0,F1)
