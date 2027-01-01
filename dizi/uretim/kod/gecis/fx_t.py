# "Gecis" smoke, threads, letters, burst: millions of tracer particles carried by one flow field, lit by the Kut spark, seen through a lens.
# fx.py [first last [stride]] [q=particle factor] [ayna]   (runs on the Colab card) -> fx/s_%04d.npy  (480x960x4 float16, linear light RGB + density)
import numpy as np, torch, cv2, sys, os, time, glob
import torch.nn.functional as TF
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
G='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/'; W,H=960,480; D=7.
A=[a for a in sys.argv[1:] if a.lstrip('-').isdigit()]; F0,F1=(int(A[0]),int(A[1])) if len(A)>1 else (1,190); ST=int(A[2]) if len(A)>2 else 1
Q=next((float(a[2:]) for a in sys.argv if a.startswith('q=')),1.); OUT=G+('fx/' if Q>=1 else 'fx/k_'); os.makedirs(G+'fx/ayna',exist_ok=True)
# --- course (frames) ---
HB=(47,55); SPARK=70; STILL=(153,160); SUCK=165; BURST=175; END=190
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(11)
# --- flow field: periodic divergence-free noise ---
N=96; dv='cuda'; torch.set_grad_enabled(False)
def vol(seed,s):
    r=np.random.default_rng(seed); p=np.stack([gaussian_filter(r.normal(size=(N,N,N)),s,mode='wrap') for _ in range(3)]); g=lambda a,ax:(np.roll(a,-1,ax)-np.roll(a,1,ax))/2
    v=np.stack([g(p[2],1)-g(p[1],2),g(p[0],2)-g(p[2],0),g(p[1],0)-g(p[0],1)]); v=(v/np.sqrt((v**2).sum(0).mean())).astype(np.float32); v=np.pad(v,((0,0),(0,1),(0,1),(0,1)),mode='wrap'); return torch.tensor(v,device=dv)[None]
VA,VB=vol(1,5.),vol(2,5.)
def tri(V,p):          # p in periods
    q=(p-torch.floor(p))*2-1; return TF.grid_sample(V,q.flip(-1)[None,None,None],mode='bilinear',align_corners=True)[0,:,0,0].T
tt=lambda *a:torch.tensor(a,device=dv,dtype=torch.float32)
def flow(p,t,kind,P,rn):
    # P: 0 rise 1 turb 2 inflow 3 swirl 4 suck 5 shock radius 6 shock power 7 time scale
    ca,sa=np.cos(t*.55),np.sin(t*.55); oy=-t*.16
    k0=(kind==0).float(); k3=(kind==3).float(); h=((p[:,1]+1.45)/1.7).clamp(0,1); h=h*h*(3-2*h)
    amp=P[1]*(k0*(.05+.95*h)+k3*1.1+(1-k0-k3)*.62); f2=k0*.70+k3*.9+(1-k0-k3)*.55; f3=k0*(.10+.42*h)+k3*.7+(1-k0-k3)*.33; f4=k0*(.05+.24*h)+k3*.35+(1-k0-k3)*.10
    n=ca*tri(VA,p*.17+tt(.31,oy*.5,.2))+sa*tri(VB,p*.17+tt(.77,oy*.5,.6)); n+=f2[:,None]*tri(VA,p*.52+tt(.1,oy*1.2,t*.05)); n+=f3[:,None]*tri(VB,p*1.5+tt(.4,oy*2,t*.11)); n+=f4[:,None]*tri(VA,p*3.7+tt(.2,oy*4,t*.2))
    v=n*amp[:,None]*tt(1,1,.8); v[:,1]+=P[0]*k0+.05*(kind==4).float()
    r2=(p*p).sum(1); r=r2.sqrt()+1e-5
    if P[2]>0:
        v-=p*(P[2]/(r+.28)*(r/.16).clamp(max=1)/r)[:,None]; v+=torch.cross(tt(.30,.90,.32).expand_as(p),p,dim=1)*(P[3]/(r2+.18))[:,None]
    if P[4]>0:
        v-=p*(P[4]*(.55+.9*rn))[:,None]; v+=torch.cross(tt(.30,.90,.32).expand_as(p),p,dim=1)*(P[4]*.35)
    v=v*P[7]
    if P[6]>0: e=(r-P[5])/.30; v+=p*(P[6]*torch.exp(-e*e)/r)[:,None]
    return v
NL=7; CR=[0.,1.5,3.,6.,12.,24.,48.]
GX=tt(0,.16,.42,.72,1.); GC=tt(0,0,0, .24,.030,.004, 1.32,.60,.085, 3.7,2.45,.66, 9.,7.2,4.2).view(5,3)
TX=tt(0,.30,.70,1.,1.01); TC=tt(0,0,0, .035,.36,.40, .40,1.8,1.8, 4.,5.6,5.6, 4.,5.6,5.6).view(5,3)
def ramp(T,X,C):       # colour life. gold: white, yellow, orange, dark red, ash. turquoise: white, cyan, petrol
    i=torch.searchsorted(X,T.contiguous().clamp(0,.9999),right=True).clamp(1,4); w=((T-X[i-1])/(X[i]-X[i-1])).clamp(0,1)[:,None]; return C[i-1]*(1-w)+C[i]*w
PD=60; HH,WW=H+2*PD,W+2*PD
def splat(d,f,P,cam,L,shut,PU,BF):
    X,U,kind,birth,life,free,gold,heat,wt,rn,rt=d; age=(f-birth)/24.; m=(birth<=f)&(age<life)&(wt>0)&((f<BURST)|(kind==3))
    if not m.any(): return
    X,U,kind,free,life,age,gold,heat,wt,rn,rt=(a[m] for a in(X,U,kind,free,life,age,gold,heat,wt,rn,rt)); p=X.clone(); rn2=(rn*7919.)%1
    v=flow(p,f/24.,kind,P,rn)+U*(kind==3).float()[:,None]; p=p+v*((free<=f).float()*(rn2-.5)*shut/24.)[:,None]
    k0=kind==0; pul=torch.zeros_like(rn); y=p[:,1].clone()
    for q in range(2):
        e=(y-PU[q,0])/PU[q,1]; g=torch.exp(-e*e)*k0; p[:,0]-=PU[q,2]*g*2.2*e; p[:,2]+=PU[q,2]*.6*g; pul+=PU[q,3]*g
    tq=((PU[0,0]-y-.10)/.55).clamp(0,1); tq=(tq*tq*(3-2*tq))[:,None]
    zc=D+cam[2]-p[:,2]; sc=240.*D/zc.clamp(min=.5)*cam[3]; px=W/2+(p[:,0]-cam[0])*sc; py=H/2-(p[:,1]-cam[1])*sc; r2=(p*p).sum(1); r=r2.sqrt()
    fade=(age*6).clamp(max=1)*((life-age)/(life*.45)).clamp(max=1); w=wt*fade
    base=torch.where(k0[:,None],tt(.30,.335,.385)*(1-tq)+tt(.020,.200,.225)*tq,tt(.07,.21,.23).expand(len(rn),3)); base=torch.where((kind==4)[:,None],tt(.10,.20,.25),base); base=torch.where((kind==2)[:,None],tt(.085,.030,.012),base)
    gs=(gold&(kind==1))[:,None]; base=torch.where(gs,tt(.30,.17,.055),base)
    hf=((y+1.5)/2.6).clamp(0,1); w=torch.where(k0,w*(1-.45*hf),w); amb=torch.where(k0,L[0]+.40*tq[:,0]*L[4]+1.3*pul,torch.where(kind==4,(.35+.55*(float(f)>30))*L[0]*torch.ones_like(rn),.5*L[0]+torch.zeros_like(rn)))
    li=L[1]/(r2+.012); C=base*amb[:,None]+tt(.62,.345,.105)*li[:,None]+base*(li*.55)[:,None]
    T=torch.zeros_like(rn); T=torch.where(kind==1,heat*torch.exp(-age/(.08+.34*rn*rn))+.12*torch.exp(-age/.9),T)
    a2=age*24; TG=heat*(1-.42*(a2/12).clamp(max=1))*(a2/5).clamp(max=1); TG=torch.where(free<=f,TG*torch.exp(-(f-free)/24./(.10+.45*rn)),TG)*L[5]*(.80+.13*torch.sin(f*(.9+rt*.5)+rt*40)+.10*torch.sin(f*.47+X[:,0]*21+X[:,1]*17)); T=torch.where(kind==2,TG,T); T=torch.where(kind==3,heat*torch.exp(-age/(.07+.30*rn)),T)
    C+=torch.where(gold[:,None],ramp(T,GX,GC),ramp(T,TX,TC)); C*=w[:,None]
    coc=6.2*(p[:,2]-cam[4]).abs()*D/zc.clamp(min=.5)*cam[3]; coc=torch.where(kind==4,coc+15.,coc); cr=tt(*CR); l=(torch.searchsorted(cr,coc.contiguous(),right=True)-1).clamp(0,NL-2); fr=((coc-cr[l])/(cr[l+1]-cr[l])).clamp(0,1); l=l+(((rn*3571.)%1)<fr).long()
    ix=torch.floor(px-.5); iy=torch.floor(py-.5); ax=px-.5-ix; ay=py-.5-iy; ix=ix.long()+PD; iy=iy.long()+PD; o=(ix>=0)&(iy>=0)&(ix<WW-1)&(iy<HH-1)&(zc>.6); C=torch.cat([C,w[:,None]],1)[o]; ix,iy,ax,ay,l=ix[o],iy[o],ax[o],ay[o],l[o]; j=(l*HH+iy)*WW+ix
    for(q,a) in((0,(1-ax)*(1-ay)),(1,ax*(1-ay)),(WW,(1-ax)*ay),(WW+1,ax*ay)): BF.index_add_(0,j+q,C*a[:,None])
def disc(r):
    n=int(np.ceil(r))+1; y,x=np.mgrid[-n:n+1,-n:n+1]; d=np.hypot(x,y); k=np.clip(r+.5-d,0,1)*(1+.35*np.clip(d/r,0,1)**3); return (k/k.sum()).astype(np.float32)
DK=[None]+[disc(r) for r in CR[1:]]
# --- particles ---
part=[]
def add(n,**k):
    d=dict(X=np.zeros((n,3)),U=np.zeros((n,3)),kind=np.zeros(n),birth=np.zeros(n),life=np.ones(n)*9,free=np.full(n,-999.),gold=np.zeros(n),heat=np.zeros(n),wt=np.ones(n),rn=rng.random(n)); d.update(k); part.append(d); return d
# candle smoke: thin hollow tube, so it folds into sheets like real smoke
n=int(3.6e6*Q); b=rng.uniform(-190,94,n); th=rng.random(n)*2*np.pi; an=.35+.1*np.sin(b*.05); wob=.018*np.sin(b*.11)+.012*np.sin(b*.043+1)
X=np.stack([.03+wob+np.cos(th)*.026*np.cos(an)-np.sin(th)*.006*np.sin(an),np.full(n,-1.42),np.sin(th)*.010+np.cos(th)*.012],1)+rng.normal(size=(n,3))*.0008
m=rng.random(n)<.42; X[m,0]+=rng.normal(size=m.sum())*.045; X[m,2]+=rng.normal(size=m.sum())*.045; q=rng.integers(0,3,n); X[:,0]+=(q-1)*.013*np.sin(b*.07+q); X[:,2]+=(q-1)*.016*np.cos(b*.07+q)
den=.62+.38*np.sin(b*.21+1.1*np.sin(b*.047))*np.sin(b*.083+2)
add(n,X=X,birth=b,life=rng.uniform(5.5,8.5,n),wt=np.full(n,.50/Q)*den*np.clip((94-b)/14,0,1))
# old air of the room: faint haze that only shows where light falls on it
n=int(1.1e6*Q); X=rng.uniform((-2.7,-1.5,-1.5),(2.7,1.5,1.3),(n,3)); q=tri(VA,torch.tensor(X*.36,dtype=torch.float32,device=dv)).cpu().numpy(); add(n,X=X,kind=np.full(n,4),birth=np.full(n,-20.),life=np.full(n,9.),wt=(np.clip(q[:,0]*.7+q[:,1]*.4+.25,0,2.2)**1.6)*8./Q)
# silk threads: heads that spiral into the spark and leave fine ribbons behind
NT=46; heads=[]
for j in range(NT):
    fb=78+ (j/NT)**.80*60+rng.uniform(-2,2); L_=rng.uniform(34,50)*(1-.22*j/NT); up=1 if j%2 else -1; y0=up*rng.uniform(.35,1.15); r0=rng.uniform(.50,1.25)*(1.65 if j%4==1 else 1)*(1 if j<38 else .55); r1=rng.uniform(.03,.16) 
    ax=np.array([.30,.90,.32])+rng.normal(size=3)*np.array([.15,.08,.15]); ax/=np.linalg.norm(ax); e1=np.cross(ax,[0,0,1]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1); ph=rng.random()*6.28; turns=rng.uniform(1.15,2.0); hh=up*rng.uniform(.05,.85); wo=rng.uniform(0,6,6)
    def path(f,fb=fb,L_=L_,y0=y0,r0=r0,r1=r1,ax=ax,e1=e1,e2=e2,ph=ph,turns=turns,hh=hh,wo=wo):
        s=np.clip((f-fb)/L_,0,1); g=s**1.15; r=r0*(1-g)**1.05+r1; a=ph+2*np.pi*turns*g*(1+.55*g); q=r[:,None]*(np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2)+ax*(hh*(1-g)**1.4)[:,None]
        q+=.05*(1-s)[:,None]*np.stack([np.sin(f*.21+wo[0])+.5*np.sin(f*.47+wo[1]),np.sin(f*.19+wo[2])+.5*np.sin(f*.41+wo[3]),np.sin(f*.23+wo[4])],1)
        k=np.clip(s/.30,0,1); k=(k*k*(3-2*k))[:,None]; col=np.stack([.03+.05*np.sin(f*.08+wo[1]),y0+(f-fb)*.012*up,.04*np.sin(f*.1)],1); return col*(1-k)+q*k
    heads.append((fb,L_,path)); n=int(95000*Q); b=fb+rng.random(n)**.93*L_; p=path(b); d=path(b+.4)-p; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    tw=b*.13+wo[5]; n1=np.cross(d,np.stack([np.cos(tw),np.sin(tw),.4*np.ones(n)],1)); n1/=np.linalg.norm(n1,axis=1)[:,None]+1e-6; wd=rng.uniform(.014,.034) if j%3 else rng.uniform(.06,.13); ns=rng.integers(9,22); o=rng.integers(0,ns,n)/(ns-1)*2-1; o=o+.022*rng.normal(size=n)+.14*np.sin(b*.35+o*5)
    s=(b-fb)/L_; gd=(j%2==0); add(n,X=p+n1*(o*wd*(1.15-.8*s))[:,None]+rng.normal(size=(n,3))*.0012,birth=b,kind=np.ones(n),life=rng.uniform(.9,2.6,n),gold=np.full(n,gd),heat=rng.uniform(.25,.95,n)**1.7*np.clip(s*5,.15,1),wt=np.full(n,.30/Q)*np.clip(s*9,0,1))
# letters: Old Turkic, glyph outlines from Noto Sans Old Turkic. words: Kut, Tuerk, Tengri, Koek (read from right to left)
FT=ImageFont.truetype(G+'font/f.ttf',420)
def glyph(ch,n):
    im=Image.new('L',(700,700)); dr=ImageDraw.Draw(im); bb=dr.textbbox((0,0),ch,font=FT); dr.text((350-(bb[0]+bb[2])/2,350-(bb[1]+bb[3])/2),ch,font=FT,fill=255); a=np.asarray(im)>127; ys,xs=np.nonzero(a); hgt=max(bb[3]-bb[1],1)
    e=cv2.distanceTransform(a.astype(np.uint8),cv2.DIST_L2,5); w=(e[ys,xs]/e.max())**1.5+.05; q=rng.choice(len(ys),n,p=w/w.sum()); return (xs[q]+rng.random(n)-350)/hgt,-(ys[q]+rng.random(n)-350)/hgt,e[ys[q],xs[q]]/e.max()
QUT=[0x10C34,0x10C06,0x10C43]; LET=[0x10C45,0x10C07,0x10C3C,0x10C1C,0x10C2D,0x10C03,0x10C1A,0x10C0B,0x10C23,0x10C36,0x10C1E,0x10C10]
glist=[]
for i,ch in enumerate(LET):
    PX=[(-.95,.24),(.82,.40),(-.88,-.40),(1.08,-.20),(.22,.56),(-.40,-.56),(-.60,.56),(1.34,.26),(-1.36,-.10),(.74,.58),(-1.16,.50),(1.28,-.46)][i]; z=rng.uniform(-.40,.35); glist.append((ch,(PX[0],PX[1],z),rng.uniform(.19,.32),99+i*3.3+rng.uniform(-1.5,1.5),rng.uniform(13,19),rng.uniform(-.55,.55),rng.uniform(-.22,.22),i%4!=2))
for i,ch in enumerate(QUT): glist.append((ch,(.66-.66*i,-.50+.10*abs(i-1),.10),.36,134+i*3.,60,-.18+.18*i,0,True))
gc=[]
for (ch,p,sz,fa,hold,yaw,rol,gd) in glist:
    n=int(52000*Q); x,y,e=glyph(chr(ch),n); nx=np.clip(.5+.30*np.sin(x*9+fa)*np.cos(y*7+fa*2)+.28*np.sin(x*23+y*17+fa*3)*np.sin(y*29-x*11+fa),0,1); on=fa+7*(.55*(1-(x+.6))+.45*nx)+rng.random(n)*3; X=np.stack([x*np.cos(rol)-y*np.sin(rol),x*np.sin(rol)+y*np.cos(rol),rng.normal(size=n)*.012],1)*sz; X=np.stack([X[:,0]*np.cos(yaw)+X[:,2]*np.sin(yaw),X[:,1],-X[:,0]*np.sin(yaw)+X[:,2]*np.cos(yaw)],1)+p
    fr=on+hold+rng.random(n)**.6*9+4*nx; el=rng.random(n)<.30; fr=np.where(el,on+2+rng.random(n)*hold,fr); m0=sum(len(q['kind']) for q in part); gc.append((m0,m0+n,np.array(p,float),.05 if sz>.35 else .42)); add(n,X=X+rng.normal(size=(n,3))*.0016,birth=on,kind=np.full(n,2),life=(fr-on)/24+rng.uniform(.5,1.3,n),free=fr,gold=np.full(n,gd),heat=np.clip(.10+.34*e**1.3+.95*np.clip(nx-.34,0,1)+rng.normal(size=n)*.09,.05,.92),wt=np.where(nx<.30,.35,1.)*(.34 if sz<.36 else .42)/Q)
# burst: torn smoke, lobed and combed into filaments, never a perfect ball
n=int(2.6e6*Q); NF=1500; fd=rng.normal(size=(NF,3)); fw=rng.pareto(1.6,NF)+.25; fw/=fw.sum(); fi=rng.choice(NF,n,p=fw); d=rng.normal(size=(n,3)); q=rng.random(n)<.70; d[q]=fd[fi[q]]/np.linalg.norm(fd[fi[q]],axis=1)[:,None]+rng.normal(size=(q.sum(),3))*(.004+.030*rng.random(q.sum())**3)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]; lob=np.zeros(n)
for z_ in range(26):
    c=rng.normal(size=3);c/=np.linalg.norm(c); lob+=rng.uniform(.4,1.)*np.exp((d@c-1)*rng.uniform(9,70))
fs=np.where(q,rng.uniform(.45,1.35,NF)[fi],.75); sp=(.35+1.5*np.clip(lob,0,1.6))*(rng.random(n)**.55)*8.2*fs; fg=np.where(q,(rng.random(NF)<.60)[fi],rng.random(n)<.6)
add(n,X=d*.012*rng.random((n,1)),U=d*sp[:,None],birth=BURST+rng.random(n)*2.2,kind=np.full(n,3),life=rng.uniform(.6,1.3,n),gold=fg,heat=rng.uniform(.45,1.,n),wt=np.where(q,.26,.12)/Q)
n=int(1.6e6*Q); a=rng.random(n)*2*np.pi; ri=1+.05*np.sin(3*a+1)+.035*np.sin(7*a+2)+.008*np.sin(17*a)+rng.normal(size=n)*.010-.10*rng.random(n)**3; e1=np.array([.93,.20,-.31]);e1/=np.linalg.norm(e1);e2=np.cross([-.28,.80,.53],e1);e2/=np.linalg.norm(e2)
add(n,X=np.zeros((n,3)),U=(np.cos(a)*ri)[:,None]*e1*12.6+(np.sin(a)*ri)[:,None]*e2*12.6,birth=np.full(n,BURST+.4),kind=np.full(n,3),life=rng.uniform(.5,1.,n),gold=rng.random(n)<.35,heat=rng.uniform(.5,1.,n)*(.6+.4*np.sin(a*5+3*np.sin(a*2))),wt=np.full(n,.42/Q))
C={k:np.concatenate([p[k] for p in part]).astype({'kind':np.int8,'gold':np.bool_}.get(k,np.float32)) for k in part[0]}; n=len(C['kind']); C['rt']=(np.floor(C['birth'])*.37%1).astype(np.float32); gid=np.full(n,-1); print('PARCACIK',n,flush=True)
KS=('X','U','kind','birth','life','free','gold','heat','wt','rn','rt'); d=[torch.tensor(C[k],device=dv) for k in KS]; CH=3000000
def P(f):
    p=np.zeros(9,np.float32); ts=1-.955*sm(STILL[0],STILL[1],f); ts=ts if f<SUCK else ts+.6*sm(SUCK,SUCK+3,f); pre=sm(SPARK+6,SPARK+34,f)
    p[0]=.40*(1-.75*pre); p[1]=.150+.05*pre; p[2]=.32*pre*(1+.5*sm(110,150,f)); p[3]=.52*pre; p[7]=ts
    if SUCK<=f<BURST: p[4]=58*((f-SUCK+.5)/(BURST-SUCK))**2.1
    if f>=BURST: tb=(f-BURST)/24.; p[2]=p[3]=0; p[1]=.55; p[7]=1; p[5]=2.7*(1-np.exp(-tb/.20)); p[6]=9.5*np.exp(-tb/.16)
    return p
def light(f):
    s=sm(SPARK,SPARK+4,f)*(.35+.65*sm(SPARK+6,SPARK+40,f)); fl=1+.10*np.sin(f*1.9)+.07*np.sin(f*3.3+1); s*=fl*(1+1.3*sm(118,150,f))*(1-.72*sm(STILL[0],STILL[1]+2,f)); 
    if f>=SUCK: s=s*(1-.86*sm(SUCK+2,BURST-2,f))
    k=.055*s
    if f>=BURST: k=.9+2.8*sm(BURST,BURST+5,f)
    return np.array([.95*(1-.30*sm(100,150,f)),k,s,0,.55+.45*sm(50,72,f),1-.30*sm(STILL[0],STILL[1],f)*(f<BURST)],np.float32)
def cam(f):
    zo=1+.05*sm(30,90,f)+.21*sm(90,152,f)+.06*sm(STILL[0],BURST,f)-.12*sm(BURST,BURST+9,f); return np.array([.035*np.sin(f*.021+.5),.02*np.sin(f*.027),0,zo,.02+.05*np.sin(f*.03)],np.float32)
def pulse(f):
    o=np.zeros((2,4),np.float32)
    for q in(0,1): t=(f-HB[q])/24.; y=-1.35+4.3*t; o[q]=(y if t>-.2 else -9,.19 if q==0 else .15,(.075,.05)[q]*sm(-1.3,-.9,y)*(1-.5*sm(.3,1.4,y)),(2.6,1.5)[q])
    return o
if __name__=='__main__':
    if 'onizle' not in sys.argv: [os.remove(p) for p in glob.glob(OUT+'s_*.np*')]
    t0=time.time(); X,U,kind,birth,life,free,gold,heat,wt,rn,rt=d; n=len(rn); PV=[]; prev='onizle' in sys.argv
    for f in range(-190,F1+1):
        if f>=F0 and (f-F0)%ST==0:
            B=torch.zeros((NL*HH*WW,4),device=dv)
            for a in range(0,n,CH): splat([q[a:a+CH] for q in d],float(f),P(f),cam(f),light(f),.55,pulse(f),B)
            S=B.view(NL,HH,WW,4).cpu().numpy(); o=S[0].copy()
            for l in range(1,NL): o+=cv2.filter2D(S[l],-1,DK[l],borderType=cv2.BORDER_CONSTANT)
            o=cv2.GaussianBlur(o,(0,0),.62)[PD:-PD,PD:-PD]; o=np.minimum(o*.0085,6e4)
            if prev: PV.append(cv2.resize(o,(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float16))
            else:
                if f<=44: cv2.imwrite(f'{G}fx/ayna/a_{f:04d}.png',(np.clip(np.sqrt(cv2.resize(o,(W//2,H//2),interpolation=cv2.INTER_AREA)[:,60:300,2::-1]),0,1)*65535).astype(np.uint16))
                if f>=28: np.savez_compressed(f'{OUT}s_{f:04d}.npz',a=o[...,:3].astype(np.float16))
            if f%20==0: print(f,round(time.time()-t0,1),flush=True)
        ss=1 if f<20 else 2 if f<SUCK else 4
        for q in range(ss):
            g=f+q/ss; pp=P(g); dt=1/ss
            for a in range(0,n,CH):
                b=slice(a,a+CH); m=(birth[b]<=g+dt)&(free[b]<=g)&((g-birth[b])/24<life[b]); i=m.nonzero()[:,0]+a
                if not len(i): continue
                h=((g+dt-birth[i]).clamp(max=dt)/24)[:,None]; v=flow(X[i],g/24.,kind[i],pp,rn[i]); e=(kind[i]==3); 
                if e.any(): u=U[i]*torch.exp(-h*4.6); U[i]=u; v=v+u*e[:,None]
                X[i]+=v*h
            for (a,b,c,kd) in gc:      # letters are carried as a whole while they hold
                if g<SUCK: v=flow(torch.tensor(c[None],dtype=torch.float32,device=dv),g/24.,torch.ones(1,device=dv),pp,tt(.5))[0]*kd/24/ss; c+=v.cpu().numpy(); X[a:b]+=v*(free[a:b]>g)[:,None]
                else: free[a:b]=torch.minimum(free[a:b],g+rn[a:b]*3)
    if prev: np.save(G+'fx/onizle.npy',np.stack(PV))
    if not prev:
        import tarfile; t=tarfile.open(G+'fx.tar','w'); [t.add(p,os.path.relpath(p,G+'fx')) for p in sorted(glob.glob(G+'fx/s_*.npz')+glob.glob(G+'fx/ayna/a_*.png'))]; t.close()
    print('FX BITTI',round(time.time()-t0,1))
