# final assembly in linear light -> video/f_%04d.png.   birlestir.py first last step [out dir] [scale]
import sys,os,json,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/src'); import renk,OpenEXR,sis
G='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/'; W,H=960,480; a_=sys.argv[1:]; F0,F1,ST=map(int,a_[:3]); OUT=a_[3] if len(a_)>3 else G+'video'; os.makedirs(OUT,exist_ok=True)
SPARK,ST0,ST1,SUCK,BURST,WH0,WH1=70,153,160,165,175,182,184
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
CAM=json.load(open(G+'kam_bozkir.json')) if os.path.exists(G+'kam_bozkir.json') else {}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); warm=np.array([1.,.80,.56],np.float32); white=np.array([1.,.965,.90],np.float32)
def exr(p):
    E=OpenEXR.File(p); return [c.pixels for q in E.parts for k,c in q.channels.items() if 'Combined' in k or k in('RGB','RGBA')][0][...,:3].astype(np.float32)
def zoom(f): return 1+.05*sm(30,90,f)+.21*sm(90,152,f)+.06*sm(ST0,BURST,f)-.12*sm(BURST,BURST+9,f)
def ctr(f): z=zoom(f)*240; return 480-.035*np.sin(f*.021+.5)*z,240+.02*np.sin(f*.027)*z
def fx(f):
    p=f'{G}fx/s_{f:04d}.npz'; return np.load(p)['a'].astype(np.float32) if os.path.exists(p) else np.zeros((H,W,3),np.float32)
def slide(a,f):      # the real smoke starts exactly where its mirror image stood in the pupil, unsharp, then drifts to the middle
    d=132*(1-sm(35,64,f)); k=7*(1-sm(28,40,f)); a=cv2.warpAffine(a,np.float32([[1,0,d],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT) if d>.01 else a; return cv2.GaussianBlur(a,(0,0),k) if k>.3 else a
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
        p=f'{G}fx/goz/g_{f:04d}.exr'; x=sm(26,44,f); 
        if os.path.exists(p): o+=exr(p)*(1-x)
        if f>=28: o+=slide(fx(f),f)*x
    elif f<=WH1+2:
        a=slide(fx(f),f)*(1+.9*sm(88,112,f)*(1-sm(BURST-2,BURST,f))); dn=cv2.GaussianBlur(a.mean(2),(0,0),1.6); k=kiv(f); a=a+(k*(.34-.20*sm(84,104,f)) if f<BURST else [.5,.65,.8,.8,.8][min(f-BURST,4)]*(1-np.exp(-np.maximum(k-.6,0)*.055)))
        hb=sum(.011*np.exp(-((f-c)/2.2)**2) for c in(50,58))
        if hb>1e-4: M=np.float32([[1+hb,0,-hb*480],[0,1+hb,-hb*240]]); a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0)
        if 146<=f<BURST:       # everything that has reached the core melts into one soft light instead of a flat disc of focus
            k_=sm(146,158,f); q=np.minimum(cv2.GaussianBlur(np.minimum(a,3.),(0,0),9),1.2); m=blob(cx,cy,24)**.6; m=np.clip(m*1.25,0,1)*k_; a=a*(1-m*.97)+q*m*.10+warm*k_*(blob(cx,cy,5.5)*3.2+blob(cx,cy,12)*.55+blob(cx,cy,30)*.07)*(1-.35*sm(ST0,ST1,f))
            a=a+np.array([.35,.75,.85],np.float32)*blob(cx-60,cy+20,230)*.0045*sm(SUCK-4,SUCK+4,f)
        if f>=SPARK:       # the spark itself: a point with a small uneven glow
            s=sm(SPARK,SPARK+5,f)*(.30+.70*sm(80,140,f))*(1-.70*sm(ST0,ST1+2,f))*(1+.16*np.sin(f*1.9)+.10*np.sin(f*3.3+1)); s=s if f<SUCK else s+2.6*sm(SUCK+1,BURST-1,f)
            a=a+warm*(blob(cx,cy,1.25)*30*s+blob(cx,cy,4.)*1.3*s+blob(cx,cy,10)*.22*s+blob(cx,cy,26)*.05*s)
            # shafts: only the light of the core travels, and the smoke in front of it takes light away -> uneven dark lanes, no smeared sparks
            src=blob(cx,cy,26 if f<BURST else 60+30*(f-BURST))[...,0]*np.exp(-dn/(np.percentile(dn,99.5)+1e-4)*2.6); an=np.arctan2(yy-cy,xx-cx); src=src*(.55+.45*np.sin(an*3+1.3+f*.01)*np.sin(an*7+.4-f*.013)); r=rays(np.repeat(src[...,None],3,2).astype(np.float32),cx,cy,1.5,6); w_=.30*sm(96,150,f)*(1-.6*sm(ST0,ST1,f)) if f<BURST else [.14,.20,.30,.45,.8,1.4,2,2.6,2.6,2.6,2.6,2.6][min(f-BURST,11)]
            a=a+np.array([1.,.64,.28],np.float32)*r*w_
        if f>=BURST:
            t=f-BURST; R=cv2.magnitude(xx-cx,yy-cy); rs=2.7*240*zoom(f)*(1-np.exp(-(t+.5)/24/.20)); d=15*np.exp(-t/7)*np.exp(-((R-rs)/26)**2)*(1+.25*np.sin(np.arctan2(yy-cy,xx-cx)*5+1)); a=cv2.remap(a,(xx-(xx-cx)/np.maximum(R,1)*d).astype(np.float32),(yy-(yy-cy)/np.maximum(R,1)*d).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
            fl=[1.6,1.8,1.3,1.3,1.9,3.6,8.,18,24,24,24,24][min(t,11)]; a=a+warm*(blob(cx,cy,9+6*t)*fl*5+np.array([1.,.8,.55],np.float32)*blob(cx,cy,60+34*t)*fl*.28*(1+max(0,t-4)))+white*(24*max(0,(t-4.4)/2.6)**2.4 if t<7 else 24)
        o+=a
    if f>WH1:
        t=f-WH1; M=np.array(CAM[str(f)]); b,T=sis.compose(f'{G}fx/boz/b_{f:04d}.exr',M,f); b=b.astype(np.float32); lit=1+4.5*np.exp(-t/5.); gx,gy=480-14,240+34
        b=b*(1+(lit-1)*np.array([1.,.88,.70],np.float32)); b+=kiv(f)*.42*min(1,t/10)
        veil=20*np.exp(-t/1.25)+2.6*np.exp(-t/7.5); core=9*np.exp(-t/8.5); tint=white*np.exp(-t/7.)+np.array([1.,.86,.64],np.float32)*(1-np.exp(-t/7.)); b=b+rays(b,gx,gy,.9)*.55*np.exp(-t/11.); b=b+tint*veil*(.45+.55*blob(gx,gy,330))*1.15+np.array([1.,.78,.50],np.float32)*(blob(gx,gy,200)*core+blob(gx,gy,70)*core*.8); o=b.astype(np.float32)
    # lens: soft glow over several sizes, halation of the film base (red-orange), a little fall-off to the corners
    hi=np.minimum(o,40); g=np.zeros_like(o)
    for s_,k in((2.2,.055),(7,.040),(22,.028),(64,.020)): g+=k*cv2.GaussianBlur(hi,(0,0),s_)
    ha=np.maximum(hi.max(2)-1.6,0); ha=np.minimum(ha,10); ha=cv2.GaussianBlur(ha,(0,0),5)*.030+cv2.GaussianBlur(ha,(0,0),15)*.016; o=o*.93+g; o=o+ha[...,None]*np.array([1.,.32,.08],np.float32)*(1-np.clip(o,0,1))     # halation laid over like Screen, not Add
    v=((xx-480)/480)**2*.62+((yy-240)/240)**2*.38; o*=(1-.20*v**1.4)[...,None]
    # grain before the view transform, new on every frame, coarser in the dark; one part common to all colours, one part per colour
    r=np.random.default_rng(1000+f); n=cv2.GaussianBlur(r.normal(size=(H,W,3)).astype(np.float32),(0,0),.62); m=cv2.GaussianBlur(r.normal(size=(H,W)).astype(np.float32),(0,0),.62)[...,None]; n=(.35*n+.95*m)*2.1; l=np.maximum(o,0).mean(2,keepdims=True); o=o+n*(.0011+.030*l/(1+1.6*l)**1.5)
    p=renk.view(np.maximum(o,0))+r.uniform(-.5,.5,(H,W,3))/255; return (np.clip(p,0,1)[...,::-1]*255+.5).astype(np.uint8)
if __name__=='__main__':
    from multiprocessing import Pool
    def job(f): cv2.imwrite(f'{OUT}/f_{f:04d}.png',frame(f))
    with Pool(3) as P_: P_.map(job,range(F0,F1+1,ST),chunksize=4)
    print('BIRLESTI',F0,F1)
