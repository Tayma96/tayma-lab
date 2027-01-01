# sky, two moons and drifting ground mist for the steppe (linear light). used by birlestir.py
import numpy as np, numba as nb, cv2, OpenEXR, math
from scipy.ndimage import gaussian_filter
G='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/'; W,H=960,480; TANX=.5*36/30; TANY=TANX/2
_h=cv2.imread(G+'ph/sky4k.hdr',-1)[...,::-1].astype(np.float32); HH,HW=_h.shape[:2]
# hide the land of the panorama: rows below the horizon take the horizon colour
_hz=int(HH*.492); _h[_hz:]=cv2.GaussianBlur(np.repeat(_h[_hz-6:_hz],4,0),(0,0),9)[:1]; K=.30/1.262; UU=.6002197265625; GLOW=math.radians(93)
def cam(f,m): return np.array(m,np.float64)
def dirs(M):
    x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2); d=np.stack([x*TANX,y*TANY,-np.ones_like(x)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); return d@M[:3,:3].T
def sky(d):
    a=np.arctan2(d[...,1],d[...,0])-GLOW; u=(UU-a/(2*np.pi))%1; v=.5-np.arcsin(np.clip(d[...,2],-1,1))/np.pi; return cv2.remap(_h,(u*HW-.5).astype(np.float32),(v*HH-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP).clip(0)*K
def _moon(seed,n=512):
    r=np.random.default_rng(seed); y,x=np.mgrid[0:n,0:n]; X=(x+.5)/n*2-1;Y=1-(y+.5)/n*2; R=np.hypot(X,Y); Z=np.sqrt(np.clip(1-R*R,0,1)); h=np.zeros((n,n)); al=np.ones((n,n))*.62
    nz=lambda s:(lambda a:a/a.std())(gaussian_filter(r.normal(size=(n,n)),s)); mar=1/(1+np.exp(-(nz(46)*.9+nz(18)*.35-.25)*4)); al-=.33*mar; al+=.035*nz(5)+.02*nz(2)
    for i in range(420):
        t=r.uniform(0,6.28);q=math.sqrt(r.random())*.98;cx,cy=q*math.cos(t),q*math.sin(t);rad=.012+.10*r.random()**7; cz=math.sqrt(max(.02,1-q*q)); dx=(X-cx);dy=(Y-cy); rr=np.sqrt(((dx*cx+dy*cy)/max(q,.01)/cz)**2+((-dx*cy+dy*cx)/max(q,.01))**2)/rad; h+=rad*(-.55*np.exp(-(rr*1.25)**4)+.35*np.exp(-((rr-1)/.22)**2)); 
        if r.random()<.05: al+=.16*np.exp(-(rr/2.2)**1.2)
    gx=np.gradient(h,axis=1)*n/2; gy=-np.gradient(h,axis=0)*n/2; return X,Y,Z,R,al,gx,gy
def moon(seed,L,tint):
    X,Y,Z,R,al,gx,gy=_moon(seed); N=np.stack([X-gx*.15,Y-gy*.15,Z],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); L=np.array(L,float);L/=np.linalg.norm(L); l=np.clip(N@L,0,1)**.75; a=np.clip((1-R)*256,0,1); return (al*l)[...,None]*np.array(tint)*a[...,None],a
# the sun is just below the horizon near the middle of the picture: both moons are lit from below, from that side
MOONS=[(moon(3,(.55,-.62,.52),(1.,.97,.92)),-15.4,13.4,2.05,2.0),(moon(9,(.42,-.70,.42),(1.,.86,.74)),-7.6,17.0,.80,1.7)]   # picture, azimuth deg from centre (+ right), altitude deg, radius deg, brightness
def moons(img,M):
    F=(W/2)/TANX; R=M[:3,:3].T
    for (rgb,a),az,alt,rad,b in MOONS:
        A=math.radians(90-az);E=math.radians(alt); d=R@np.array([math.cos(E)*math.cos(A),math.cos(E)*math.sin(A),math.sin(E)]); px=W/2+d[0]/-d[2]*F; py=H/2-d[1]/-d[2]*F; r=math.tan(math.radians(rad))*F/-d[2]; s=2*r/512; T=np.array([[s,0,px-256*s-.5],[0,s,py-256*s-.5]]); big=4
        T4=np.array([[s*big,0,(px-256*s)*big],[0,s*big,(py-256*s)*big]]); q=cv2.warpAffine(rgb.astype(np.float32),T4,(W*big,H*big),flags=cv2.INTER_AREA if s*big<1 else cv2.INTER_LINEAR); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA); img+=q*b*(1-np.exp(-img.mean()*0)) if 0 else q*b
    return img
_r=np.random.default_rng(77); V=gaussian_filter(_r.normal(size=(64,64,64)),1.6,mode='wrap').astype(np.float32); V/=V.std()
@nb.njit(fastmath=True,inline='always')
def tr(x,y,z):
    fx=np.floor(x);fy=np.floor(y);fz=np.floor(z);i=int(fx)&63;j=int(fy)&63;k=int(fz)&63;x-=fx;y-=fy;z-=fz;a=(i+1)&63;b=(j+1)&63;c=(k+1)&63
    return ((V[i,j,k]*(1-x)+V[a,j,k]*x)*(1-y)+(V[i,b,k]*(1-x)+V[a,b,k]*x)*y)*(1-z)+((V[i,j,c]*(1-x)+V[a,j,c]*x)*(1-y)+(V[i,b,c]*(1-x)+V[a,b,c]*x)*y)*z
@nb.njit(parallel=True,fastmath=True)
def fog(D,o,dist,t,g):
    # returns optical depth weighted light split: transmittance, glow share
    H_,W_=dist.shape; T=np.ones((H_,W_),np.float32); S=np.zeros((H_,W_),np.float32); n=int(g)
    for y in nb.prange(H_):
        for x in range(W_):
            dm=min(dist[y,x],700.)
            if dm<=0.: continue
            dx,dy,dz=D[y,x,0],D[y,x,1],D[y,x,2]; tr_=1.; s=0.; j=((x*.7548776662+y*.56984029)%1.); r0=0.
            for i in range(n):
                r1=dm*((i+1.)/n)**2.4; r=r0+(r1-r0)*j; px=o[0]+dx*r;py=o[1]+dy*r;pz=o[2]+dz*r; q=1.-min(1.,r/260.)
                a=tr(px*.20+t*.55,py*.20,pz*.55+t*.1)*.5+tr(px*.055+t*.17,py*.055,pz*.22)*.8+tr(px*.62+t*1.1,py*.62,pz*1.5-t*.2)*.28*q
                top=1.35+.9*tr(px*.04+t*.1,py*.04,3.3)+min(5.,r*.010); de=1./(1.+np.exp((pz-top)/(.42+r*.006))); de*=max(0.,.62+.52*a); de=.026*de*min(1.,r/5.)+.0011*np.exp(-max(0.,pz)/45.)
                e=np.exp(-de*(r1-r0)); s+=tr_*(1-e)*(1.+.22*a); tr_*=e; r0=r1
            T[y,x]=tr_; S[y,x]=s
    return T,S
def compose(exr,M,f):
    E=OpenEXR.File(exr); P={k:c.pixels for p in E.parts for k,c in p.channels.items()}; a=[P[k] for k in P if k.endswith('Combined')][0].astype(np.float32); m=[P[k] for k in P if 'Mist' in k][0].astype(np.float32); al=a[...,3:4].clip(0,1)
    d=dirs(M); s=sky(d); el=np.degrees(np.arcsin(np.clip(d[...,2],-1,1)))
    k=(.88-.46*np.clip((el-1)/17,0,1)**.8)[...,None]; s=s*k*np.array([.95,1.0,1.06])          # deeper dawn sky towards the zenith
    bg=moons(s.copy(),M); a0=al[...,0]; mf=np.clip((m-(1-a0))/np.maximum(a0,.02),0,1); dist=np.where(a0>.02,np.maximum(np.sqrt(mf)*400,.3),0).astype(np.float32); q=a0**6+1e-6; bl=cv2.GaussianBlur((dist*q).astype(np.float32),(0,0),1.6)/cv2.GaussianBlur(q.astype(np.float32),(0,0),1.6); dist=np.where((a0<.97)&(a0>.02),np.maximum(bl,.3),dist).astype(np.float32); T1,S1=fog(d,M[:3,3],dist,(f-180)/24.,44)
    d4=cv2.resize(d,(W//4,H//4),interpolation=cv2.INTER_AREA); T2,S2=fog(d4,M[:3,3],np.full((H//4,W//4),4000,np.float32),(f-180)/24.,72); T2,S2=(cv2.GaussianBlur(cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2) for q in(T2,S2))
    g=d@np.array([math.cos(GLOW),math.sin(GLOW),.03]); g=np.clip(g,0,1); amb=np.array([.180,.228,.300]); w=np.array([.66,.44,.27]); fc=amb+w*(g**26)[...,None]*.60+np.array([.27,.22,.18])*(g**6)[...,None]*.36
    return a[...,:3]*T1[...,None]+fc*(S1*a0)[...,None]+(bg*T2[...,None]+fc*S2[...,None])*(1-al),T1
