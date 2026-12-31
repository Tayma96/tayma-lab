# "Gecis" smoke, threads, letters, burst: millions of tracer particles carried by one flow field, lit by the Kut spark, seen through a lens.
# fx.py [first last [stride]] [q=particle factor] [ayna]   -> fx/s_%04d.npy  (480x960x4 float16, linear light RGB + density)
import numpy as np, numba as nb, cv2, sys, os, time
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
G='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/'; W,H=960,480; D=7.
A=[a for a in sys.argv[1:] if a.isdigit()]; F0,F1=(int(A[0]),int(A[1])) if len(A)>1 else (1,190); ST=int(A[2]) if len(A)>2 else 1
Q=next((float(a[2:]) for a in sys.argv if a.startswith('q=')),1.); OUT=G+('fx/' if Q>=1 else 'fx/k_'); os.makedirs(G+'fx/ayna',exist_ok=True)
# --- course (frames) ---
HB=(47,55); SPARK=70; STILL=(153,160); SUCK=165; BURST=175; END=190
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(11)
# --- flow field: periodic divergence-free noise ---
N=96
def vol(seed,s):
    r=np.random.default_rng(seed); p=np.stack([gaussian_filter(r.normal(size=(N,N,N)),s,mode='wrap') for _ in range(3)]); g=lambda a,ax:(np.roll(a,-1,ax)-np.roll(a,1,ax))/2
    v=np.stack([g(p[2],1)-g(p[1],2),g(p[0],2)-g(p[2],0),g(p[1],0)-g(p[0],1)],-1); return (v/np.sqrt((v**2).sum(-1).mean())).astype(np.float32)
VA,VB=vol(1,5.),vol(2,5.)
@nb.njit(fastmath=True,inline='always')
def tri(V,x,y,z):
    x*=N;y*=N;z*=N; fx=np.floor(x);fy=np.floor(y);fz=np.floor(z); i=int(fx)%N;j=int(fy)%N;k=int(fz)%N; x-=fx;y-=fy;z-=fz; a=(i+1)%N;b=(j+1)%N;c=(k+1)%N
    x=x*x*(3-2*x)*.5+x*.5; o0=0.;o1=0.;o2=0.
    for (I,wx) in ((i,1-x),(a,x)):
        for (J,wy) in ((j,1-y),(b,y)):
            w0=wx*wy*(1-z);w1=wx*wy*z; o0+=V[I,J,k,0]*w0+V[I,J,c,0]*w1; o1+=V[I,J,k,1]*w0+V[I,J,c,1]*w1; o2+=V[I,J,k,2]*w0+V[I,J,c,2]*w1
    return o0,o1,o2
@nb.njit(fastmath=True,inline='always')
def flow(x,y,z,t,kind,P,rn):
    # P: 0 rise 1 turb 2 inflow 3 swirl 4 suck 5 shock radius 6 shock power 7 time scale 8 drift
    ca=np.cos(t*.55);sa=np.sin(t*.55); ox=.0;oy=-t*.16
    a=tri(VA,x*.17+.31,y*.17+oy*.5,z*.17+.2); b=tri(VB,x*.17+.77,y*.17+oy*.5,z*.17+.6); c=tri(VA,x*.52+.1,y*.52+oy*1.2,z*.52+t*.05); d=tri(VB,x*1.5+.4,y*1.5+oy*2.,z*1.5+t*.11)
    if kind==0: h=max(0.,min(1.,(y+1.45)/1.9)); h=h*h*(3-2*h); amp=P[1]*(.05+.95*h); f2=.55*h; f3=.22*h
    elif kind==3: amp=P[1]*1.1; f2=.9; f3=.7
    else: amp=P[1]*.62; f2=.55; f3=.35
    u=amp*(ca*a[0]+sa*b[0]+f2*c[0]+f3*d[0]); v=amp*(ca*a[1]+sa*b[1]+f2*c[1]+f3*d[1]); w=amp*(ca*a[2]+sa*b[2]+f2*c[2]+f3*d[2])*.8
    if kind==0: v+=P[0]
    r2=x*x+y*y+z*z; r=np.sqrt(r2)+1e-5
    if P[2]>0:
        g=P[2]/(r+.28)*min(1.,r/.16); u-=x/r*g;v-=y/r*g;w-=z/r*g
        # turn around an inclined axis
        ax,ay,az=.30,.90,.32; s=P[3]/(r2+.18); u+=(ay*z-az*y)*s; v+=(az*x-ax*z)*s; w+=(ax*y-ay*x)*s
    if P[4]>0:
        k=P[4]*(.55+.9*rn); u-=x*k;v-=y*k;w-=z*k; s=P[4]*.35; u+=z*.9*s-y*.32*s; v+=x*.32*s-z*.30*s; w+=y*.30*s-x*.9*s
    ts=P[7]; u*=ts;v*=ts;w*=ts
    if P[6]>0:
        e=(r-P[5])/.30; g=P[6]*np.exp(-e*e); u+=x/r*g;v+=y/r*g;w+=z/r*g
    return u,v,w
@nb.njit(parallel=True,fastmath=True)
def step(X,U,kind,birth,free,rn,f,dt_f,P):
    for i in nb.prange(X.shape[0]):
        if birth[i]>f+dt_f or kind[i]<0: continue
        if free[i]>f: continue
        h=dt_f if birth[i]<=f else (f+dt_f-birth[i]); h/=24.
        x,y,z=X[i,0],X[i,1],X[i,2]; u,v,w=flow(x,y,z,f/24.,kind[i],P,rn[i])
        if kind[i]==3:
            q=np.exp(-h*4.6); U[i,0]*=q;U[i,1]*=q;U[i,2]*=q; u+=U[i,0];v+=U[i,1];w+=U[i,2]
        X[i,0]=x+u*h;X[i,1]=y+v*h;X[i,2]=z+w*h
NL=7; CR=np.array([0.,1.5,3.,6.,12.,24.,48.],np.float32)
@nb.njit(fastmath=True,inline='always')
def ramp(T,gold):
    # colour life. gold: white, yellow, orange, dark red, ash. turquoise: white, cyan, petrol
    if gold:
        if T>.72: s=(T-.72)/.28; return (3.6+5.*s,2.45+4.6*s,.78+3.3*s)
        if T>.42: s=(T-.42)/.30; return (1.25+2.35*s,.52+1.93*s,.075+.70*s)
        if T>.16: s=(T-.16)/.26; return (.22+1.03*s,.030+.49*s,.006+.069*s)
        s=max(0.,T/.16); return (.22*s,.030*s,.006*s)
    if T>.70: s=(T-.70)/.30; return (.42+3.6*s,1.9+3.6*s,1.85+3.7*s)
    if T>.30: s=(T-.30)/.40; return (.035+.385*s,.40+1.5*s,.43+1.42*s)
    s=max(0.,T/.30); return (.035*s,.40*s,.43*s)
@nb.njit(parallel=True,fastmath=True)
def splat(X,U,kind,birth,life,free,gold,heat,wt,rn,f,P,cam,L,B,shut,PU):
    nt=B.shape[0]; n=X.shape[0]; B[:]=0
    for th in nb.prange(nt):
        for i in range(th*n//nt,(th+1)*n//nt):
            k=kind[i]
            if k<0 or birth[i]>f: continue
            age=(f-birth[i])/24.
            if age>life[i]: continue
            x,y,z=X[i,0],X[i,1],X[i,2]
            if shut>0 and free[i]<=f:
                u,v,w=flow(x,y,z,f/24.,k,P,rn[i]); 
                if k==3: u+=U[i,0];v+=U[i,1];w+=U[i,2]
                s=((rn[i]*7919.)%1.-.5)*shut/24.; x+=u*s;y+=v*s;z+=w*s
            pul=0.; tq=1.
            if k==0:      # heartbeat: lub-dub, a soft kick of the thread that runs upwards; behind it the grey turns turquoise
                for q in range(2):
                    e=(y-PU[q,0])/PU[q,1]; g=np.exp(-e*e); x+=PU[q,2]*g*(-2.2*e); z+=PU[q,2]*.6*g; pul+=PU[q,3]*g
                tq=max(0.,min(1.,(PU[0,0]-y-.10)/.55)); tq=tq*tq*(3-2*tq)
            zc=D+cam[2]-z
            if zc<.6: continue
            sc=240.*D/zc*cam[3]; px=480.+(x-cam[0])*sc; py=240.-(y-cam[1])*sc
            r2=x*x+y*y+z*z
            fade=min(1.,age*6.)*min(1.,(life[i]-age)/(life[i]*.45)); T=0.
            if k==0:
                rr=.30*(1-tq)+.022*tq; gg=.335*(1-tq)+.215*tq; bb=.385*(1-tq)+.235*tq
                h=max(0.,min(1.,(y+1.5)/2.6)); w_=wt[i]*fade*(1.-.55*h); amb=L[0]; self=(.45*tq*L[4]+1.6*pul)
            else:
                rr=.10;gg=.20;bb=.21; w_=wt[i]*fade; amb=L[0]*.5; self=0.
                if k==1: T=heat[i]*np.exp(-age/(.10+.42*rn[i]*rn[i]))+.13*np.exp(-age/.9)
                elif k==2:
                    a2=age*24.; q=min(1.,a2/5.); T=heat[i]*(1.-.45*min(1.,a2/12.))*q
                    if free[i]<=f: T*=np.exp(-(f-free[i])/24./(.10+.45*rn[i]))
                    T*=L[5]
                elif k==3: T=heat[i]*np.exp(-age/(.08+.35*rn[i]))
            li=L[1]/(r2+.012); R=rr*(amb+self)+rr*li*2.3*1.; GG=gg*(amb+self)+gg*li*1.15; BB=bb*(amb+self)+bb*li*.42
            if k==0: R+=.42*li*.55; GG+=.42*li*.33; BB+=.42*li*.10
            if T>0:
                e=ramp(min(1.,T),gold[i]); R+=e[0];GG+=e[1];BB+=e[2]
            R*=w_;GG*=w_;BB*=w_
            c=6.2*abs(z-cam[4])*240.*D/zc/240.*cam[3]   # circle of confusion, px radius
            l=0
            while l<NL-1 and c>CR[l+1]: l+=1
            fr=(c-CR[l])/(CR[l+1]-CR[l]) if l<NL-1 else 0.; fr=min(1.,max(0.,fr))
            ix=int(np.floor(px-.5));iy=int(np.floor(py-.5)); 
            if ix<-60 or iy<-60 or ix>=W+59 or iy>=H+59: continue
            ax=px-.5-ix;ay=py-.5-iy; ix+=60;iy+=60
            for (jy,wy) in ((iy,1-ay),(iy+1,ay)):
                for (jx,wx) in ((ix,1-ax),(ix+1,ax)):
                    m=wx*wy
                    for (q,v) in ((l,m*(1-fr)),(min(l+1,NL-1),m*fr)):
                        B[th,q,jy,jx,0]+=R*v;B[th,q,jy,jx,1]+=GG*v;B[th,q,jy,jx,2]+=BB*v;B[th,q,jy,jx,3]+=w_*v
def disc(r):
    n=int(np.ceil(r))+1; y,x=np.mgrid[-n:n+1,-n:n+1]; d=np.hypot(x,y); k=np.clip(r+.5-d,0,1)*(1+.35*np.clip(d/r,0,1)**3); return (k/k.sum()).astype(np.float32)
DK=[None]+[disc(r) for r in CR[1:]]
# --- particles ---
part=[]
def add(n,**k):
    d=dict(X=np.zeros((n,3)),U=np.zeros((n,3)),kind=np.zeros(n),birth=np.zeros(n),life=np.ones(n)*9,free=np.full(n,-999.),gold=np.zeros(n),heat=np.zeros(n),wt=np.ones(n),rn=rng.random(n)); d.update(k); part.append(d); return d
# candle smoke: thin hollow tube, so it folds into sheets like real smoke
n=int(3.6e6*Q); b=rng.uniform(-190,112,n); th=rng.random(n)*2*np.pi; an=.35+.1*np.sin(b*.05); wob=.018*np.sin(b*.11)+.012*np.sin(b*.043+1)
X=np.stack([.03+wob+np.cos(th)*.021*np.cos(an)-np.sin(th)*.006*np.sin(an),np.full(n,-1.42),np.sin(th)*.010+np.cos(th)*.012],1)+rng.normal(size=(n,3))*.0011
den=.62+.38*np.sin(b*.21+1.1*np.sin(b*.047))*np.sin(b*.083+2)
add(n,X=X,birth=b,life=rng.uniform(5.5,8.5,n),wt=np.full(n,1/Q)*den)
# silk threads: heads that spiral into the spark and leave fine ribbons behind
NT=17; heads=[]
for j in range(NT):
    fb=80+ (j/NT)**.85*54+rng.uniform(-2,2); L_=rng.uniform(34,50)*(1-.22*j/NT); up=1 if j%2 else -1; y0=up*rng.uniform(.35,1.15); r0=rng.uniform(.75,1.45); r1=rng.uniform(.03,.16) 
    ax=np.array([.30,.90,.32])+rng.normal(size=3)*np.array([.34,.16,.34]); ax/=np.linalg.norm(ax); e1=np.cross(ax,[0,0,1]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1); ph=rng.random()*6.28; turns=rng.uniform(1.15,2.0); hh=up*rng.uniform(.15,.75); wo=rng.uniform(0,6,6)
    def path(f,fb=fb,L_=L_,y0=y0,r0=r0,r1=r1,ax=ax,e1=e1,e2=e2,ph=ph,turns=turns,hh=hh,wo=wo):
        s=np.clip((f-fb)/L_,0,1); g=s**1.15; r=r0*(1-g)**1.05+r1; a=ph+2*np.pi*turns*g*(1+.55*g); q=r[:,None]*(np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2)+ax*(hh*(1-g)**1.4)[:,None]
        q+=.05*(1-s)[:,None]*np.stack([np.sin(f*.21+wo[0])+.5*np.sin(f*.47+wo[1]),np.sin(f*.19+wo[2])+.5*np.sin(f*.41+wo[3]),np.sin(f*.23+wo[4])],1)
        k=np.clip(s/.30,0,1); k=(k*k*(3-2*k))[:,None]; col=np.stack([.03+.05*np.sin(f*.08+wo[1]),y0+(f-fb)*.012*up,.04*np.sin(f*.1)],1); return col*(1-k)+q*k
    heads.append((fb,L_,path)); n=int(150000*Q); b=fb+rng.random(n)**.93*L_; p=path(b); d=path(b+.4)-p; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    tw=b*.13+wo[5]; n1=np.cross(d,np.stack([np.cos(tw),np.sin(tw),.4*np.ones(n)],1)); n1/=np.linalg.norm(n1,axis=1)[:,None]+1e-6; wd=rng.uniform(.016,.040); ns=rng.integers(5,9); o=rng.integers(0,ns,n)/(ns-1)*2-1; o=o+.10*rng.normal(size=n)+.14*np.sin(b*.35+o*5)
    s=(b-fb)/L_; gd=(j%5 not in(1,3)); add(n,X=p+n1*(o*wd*(1.15-.8*s))[:,None]+rng.normal(size=(n,3))*.0022,birth=b,kind=np.ones(n),life=rng.uniform(.9,2.2,n),gold=np.full(n,gd),heat=rng.uniform(.35,1.,n)**1.4*np.clip(s*5,.15,1),wt=np.full(n,.40/Q)*np.clip(s*9,0,1))
# letters: Old Turkic, glyph outlines from Noto Sans Old Turkic. words: Kut, Tuerk, Tengri, Koek (read from right to left)
FT=ImageFont.truetype(G+'font/f.ttf',420)
def glyph(ch,n):
    im=Image.new('L',(700,700)); dr=ImageDraw.Draw(im); bb=dr.textbbox((0,0),ch,font=FT); dr.text((350-(bb[0]+bb[2])/2,350-(bb[1]+bb[3])/2),ch,font=FT,fill=255); a=np.asarray(im)>127; ys,xs=np.nonzero(a); q=rng.integers(0,len(ys),n); hgt=max(bb[3]-bb[1],1)
    e=cv2.distanceTransform(a.astype(np.uint8),cv2.DIST_L2,5); return (xs[q]+rng.random(n)-350)/hgt,-(ys[q]+rng.random(n)-350)/hgt,e[ys[q],xs[q]]/e.max()
QUT=[0x10C34,0x10C06,0x10C43]; LET=[0x10C45,0x10C07,0x10C3C,0x10C1C,0x10C2D,0x10C03,0x10C1A,0x10C07,0x10C0B,0x10C23,0x10C34,0x10C43,0x10C36,0x10C1E,0x10C10,0x10C0F]
glist=[]
for i,ch in enumerate(LET):
    a=rng.uniform(0,6.28) if i>5 else [2.7,.35,3.7,5.7,1.2,4.6][i]; r=rng.uniform(.55,1.35); z=rng.uniform(-.65,.55); glist.append((ch,(np.cos(a)*r*1.18,np.sin(a)*r*.62,z),rng.uniform(.17,.30),99+i*2.9+rng.uniform(-1.5,1.5),rng.uniform(13,19),rng.uniform(-.55,.55),rng.uniform(-.22,.22),i%4!=2))
for i,ch in enumerate(QUT): glist.append((ch,(.60-.60*i,-.50+.05*abs(i-1)*1.2,.10),.34,134+i*3.,26-i*2,-.18+.18*i,0,True))
gc=[]
for (ch,p,sz,fa,hold,yaw,rol,gd) in glist:
    n=int(52000*Q); x,y,e=glyph(chr(ch),n); nx=np.sin(x*9+fa)*np.cos(y*7+fa*2)*.5+.5; on=fa+7*(.55*(1-(x+.6))+.45*nx)+rng.random(n)*3; X=np.stack([x*np.cos(rol)-y*np.sin(rol),x*np.sin(rol)+y*np.cos(rol),rng.normal(size=n)*.012],1)*sz; X=np.stack([X[:,0]*np.cos(yaw)+X[:,2]*np.sin(yaw),X[:,1],-X[:,0]*np.sin(yaw)+X[:,2]*np.cos(yaw)],1)+p
    fr=on+hold+rng.random(n)**.6*9+4*nx; m0=sum(len(q['kind']) for q in part); gc.append((m0,m0+n,np.array(p,float))); add(n,X=X+rng.normal(size=(n,3))*.0016,birth=on,kind=np.full(n,2),life=(fr-on)/24+rng.uniform(.5,1.3,n),free=fr,gold=np.full(n,gd),heat=np.clip(.40+.42*e**.8+.22*nx+rng.normal(size=n)*.10,.2,1),wt=np.full(n,.21/Q))
# burst: torn smoke, lobed, never a perfect ball
n=int(1.7e6*Q); d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; lob=np.zeros(n)
for q in range(26):
    c=rng.normal(size=3);c/=np.linalg.norm(c); lob+=rng.uniform(.4,1.)*np.exp((d@c-1)*rng.uniform(9,70))
sp=(.35+1.5*np.clip(lob,0,1.6))*(rng.random(n)**.45)*7.4
add(n,X=d*.012*rng.random((n,1)),U=d*sp[:,None],birth=BURST+rng.random(n)*2.2,kind=np.full(n,3),life=rng.uniform(.6,1.3,n),gold=rng.random(n)<.60,heat=rng.uniform(.45,1.,n),wt=np.full(n,.30/Q))
n=int(5e5*Q); a=rng.random(n)*2*np.pi; ri=1+.05*np.sin(3*a+1)+.035*np.sin(7*a+2)+.02*np.sin(17*a)+rng.normal(size=n)*.010-.10*rng.random(n)**3; e1=np.array([.93,.20,-.31]);e1/=np.linalg.norm(e1);e2=np.cross([-.28,.80,.53],e1);e2/=np.linalg.norm(e2)
add(n,X=np.zeros((n,3)),U=(np.cos(a)*ri)[:,None]*e1*12.6+(np.sin(a)*ri)[:,None]*e2*12.6,birth=np.full(n,BURST+.4),kind=np.full(n,3),life=rng.uniform(.5,1.,n),gold=rng.random(n)<.35,heat=rng.uniform(.5,1.,n)*(.6+.4*np.sin(a*5+3*np.sin(a*2))),wt=np.full(n,.34/Q))
C={k:np.concatenate([p[k] for p in part]).astype({'kind':np.int8,'gold':np.bool_}.get(k,np.float32)) for k in part[0]}; n=len(C['kind']); perm=None; print('PARCACIK',n,flush=True)
X,U,kind,birth,life,free,gold,heat,wt,rn=(C[k] for k in('X','U','kind','birth','life','free','gold','heat','wt','rn'))
def P(f):
    p=np.zeros(9,np.float32); ts=1-.955*sm(STILL[0],STILL[1],f); ts=ts if f<SUCK else ts+.6*sm(SUCK,SUCK+3,f); pre=sm(SPARK+6,SPARK+34,f)
    p[0]=.40*(1-.75*pre); p[1]=.150+.05*pre; p[2]=.32*pre*(1+.5*sm(110,150,f)); p[3]=.52*pre; p[7]=ts
    if SUCK<=f<BURST: p[4]=58*((f-SUCK+.5)/(BURST-SUCK))**2.1
    if f>=BURST: tb=(f-BURST)/24.; p[2]=p[3]=0; p[1]=.55; p[7]=1; p[5]=2.7*(1-np.exp(-tb/.20)); p[6]=9.5*np.exp(-tb/.16)
    return p
def light(f):
    s=sm(SPARK,SPARK+4,f)*(.35+.65*sm(SPARK+6,SPARK+40,f)); fl=1+.10*np.sin(f*1.9)+.07*np.sin(f*3.3+1); s*=fl*(1+1.3*sm(118,150,f))*(1-.72*sm(STILL[0],STILL[1]+2,f)); 
    if f>=SUCK: s+=2.2*sm(SUCK,BURST-1,f)
    k=.055*s
    if f>=BURST: k=.9+2.8*sm(BURST,BURST+5,f)
    return np.array([.95*(1-.30*sm(100,150,f)),k,s,0,.55+.45*sm(50,72,f),1-.55*sm(STILL[0],STILL[1],f)*(f<BURST)],np.float32)
def cam(f):
    zo=1+.10*sm(30,150,f)+.04*sm(STILL[0],BURST,f); return np.array([.035*np.sin(f*.021+.5),.02*np.sin(f*.027),0,zo,.02+.05*np.sin(f*.03)],np.float32)
def pulse(f):
    o=np.zeros((2,4),np.float32)
    for q in(0,1): t=(f-HB[q])/24.; y=-1.35+4.3*t; o[q]=(y if t>-.2 else -9,.105 if q==0 else .085,(.115,.075)[q]*sm(-1.3,-.9,y)*(1-.5*sm(.3,1.4,y)),(2.6,1.5)[q])
    return o
if __name__=='__main__':
    B=np.zeros((4,NL,H+120,W+120,4),np.float32); t0=time.time()
    for f in range(-190,F1+1):
        if f>=F0 and (f-F0)%ST==0:
            splat(X,U,kind,birth,life,free,gold,heat,wt,rn,float(f),P(f),cam(f),light(f),B,.55,pulse(f)); S=B.sum(0); o=S[0].copy()
            for l in range(1,NL): o+=cv2.filter2D(S[l],-1,DK[l],borderType=cv2.BORDER_CONSTANT)
            o=cv2.GaussianBlur(o,(0,0),.62)[60:-60,60:-60]
            np.save(f'{OUT}s_{f:04d}.npy',np.minimum(o*.0085,6e4).astype(np.float16)); 
            if f%20==0: print(f,round(time.time()-t0,1),flush=True)
        ss=2 if f<BURST and f<SUCK else 4
        for q in range(ss):
            g=f+q/ss; pp=P(g); step(X,U,kind,birth,free,rn,g,1/ss,pp)
            for (a,b,c) in gc:      # letters drift as a whole while they hold
                if birth[a:b].min()<g and g<SUCK:
                    v=np.array(flow(c[0],c[1],c[2],g/24.,1,pp,.5))*.35/24/ss; c+=v; h=free[a:b]>g; X[a:b][h]+=v.astype(np.float32)
                elif g>=SUCK: free[a:b]=np.minimum(free[a:b],g+rng.random(b-a)*3)
    print('FX BITTI',round(time.time()-t0,1))
