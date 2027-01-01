# the balbal: a weathered Turkic standing stone. loft + carved relief + erosion -> tas.npz (v,f,uv)
import numpy as np, cv2; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import gaussian_filter, zoom
G='/tmp/claude-0/s/112814600807/scratchpad/s1/gecis/'; rng=np.random.default_rng(5)
NU,NV=900,1300; Hh=2.75     # around, up ; v=0 ground -.25 m
def nz(n,s,ay=1):
    a=np.random.default_rng(n).normal(size=(NV//4,NU//4)); a=gaussian_filter(a,(s/4*ay,s/4),mode=('nearest','wrap')); a=zoom(a/a.std(),4,order=1,mode='nearest'); return a[:NV,:NU]
v=np.linspace(0,1,NV); u=np.linspace(0,2*np.pi,NU,endpoint=False)   # u=0: front
z=v*(Hh+.25)-.25
def curve(x,p): x0,y0=zip(*p); return gaussian_filter(np.interp(x,x0,y0),14)
wx=curve(z,[(-.25,.37),(.3,.36),(1.0,.37),(1.55,.385),(1.86,.33),(1.98,.225),(2.06,.215),(2.2,.25),(2.42,.262),(2.60,.240),(2.70,.185),(2.75,.06)]); wy=curve(z,[(-.25,.21),(.5,.20),(1.4,.215),(1.85,.19),(2.0,.165),(2.2,.185),(2.45,.19),(2.62,.172),(2.70,.13),(2.75,.04)])
# relief painting: front face, x = metres (-.4..+.4), y = height
S=1000; R=np.zeros((int(3.0*S),int(.9*S)),np.float32); P=lambda x,h:(int((x+.45)*S),int((2.75-h)*S))
def ad(m): R[:]=R+m
def line(pts,w,d): 
    m=np.zeros_like(R); cv2.polylines(m,[np.array([P(*p) for p in pts],np.int32)],False,1.,int(w*S),cv2.LINE_AA); ad(cv2.GaussianBlur(m,(0,0),w*S*.30)*d)
def blob(x,h,a,b,d,rot=0): m=np.zeros_like(R); cv2.ellipse(m,P(x,h),(int(a*S),int(b*S)),rot,0,360,1.,-1,cv2.LINE_AA); ad(cv2.GaussianBlur(m,(0,0),min(a,b)*S*.34)*d)
arc=lambda x,h,r,ry,a0,a1:[(x+r*np.cos(a),h+ry*np.sin(a)) for a in np.linspace(np.radians(a0),np.radians(a1),24)]
for s in(-1,1):
    line([(0.012*s,2.455),(.05*s,2.478),(.115*s,2.470),(.165*s,2.425)],.030,.017); blob(.083*s,2.405,.046,.026,-.012); blob(.083*s,2.400,.033,.017,.011); line(arc(.083*s,2.400,.040,.021,0,360),.007,-.006)
    line([(0.006*s,2.225),(.05*s,2.236),(.10*s,2.215),(.135*s,2.232),(.15*s,2.25)],.022,.012); blob(.215*s,2.36,.022,.05,.014); line([(.185*s,2.44),(.182*s,2.29),(.12*s,2.12),(0,2.075)],.013,-.010)
    line([(.335*s,1.75),(.345*s,1.42),(.27*s,1.22),(.10*s,1.20)],.085,.020); line([(.275*s,1.72),(.285*s,1.46),(.22*s,1.30),(.08*s,1.28)],.012,-.012); line([(.30*s,1.17),(.10*s,1.125)],.012,-.010)
    for k in range(4): line([(.115*s,1.235-.021*k),(.035*s,1.238-.019*k)],.008,-.007)
line([(0,2.475),(0,2.30)],.032,.019); blob(0,2.285,.036,.020,.013); line([(-.055,2.178),(.055,2.178)],.009,-.010); blob(0,2.12,.05,.03,.008)
line([(-.055,1.355),(.055,1.355)],.012,.010); blob(0,1.30,.052,.055,.016); line([(-.05,1.365),(.05,1.365)],.008,-.010)
line([(-.36,1.02),(.36,1.00)],.050,.010); line([(-.36,1.05),(.36,1.03)],.008,-.009); line([(-.36,.985),(.36,.968)],.008,-.009)
for x in(-.2,-.08,.08,.2): blob(x,1.012,.018,.016,.007)
# inscription in columns, read from the top, first column on the right: Koek / Tuerk / Tengri / Kut
FT=ImageFont.truetype(G+'font/f.ttf',86)
for c,word in enumerate([(0x10C1C,0x10C07,0x10C1C),(0x10C45,0x10C07,0x10C3C,0x10C1C),(0x10C45,0x10C2D,0x10C3C,0x10C03),(0x10C34,0x10C06,0x10C43)]):
    for k,ch in enumerate(word):
        im=Image.new('L',(R.shape[1],R.shape[0])); ImageDraw.Draw(im).text(P(.215-.135*c,.86-.105*k),chr(ch),font=FT,fill=255,anchor='mm'); ad(-cv2.GaussianBlur(np.asarray(im,np.float32)/255,(0,0),2.2)*.011)
U_,V_=np.meshgrid(u,v); zz=np.repeat(z[:,None],NU,1); e=2/2.7; cx,cy=np.sin(U_),np.cos(U_); X=np.sign(cx)*np.abs(cx)**e*wx[:,None]; Y=np.sign(cy)*np.abs(cy)**e*wy[:,None]     # +Y = front
front=np.clip(cy*2.2-.25,0,1); px=np.clip((X+.45)*S,0,R.shape[1]-1).astype(np.float32); py=np.clip((2.75-zz)*S,0,R.shape[0]-1).astype(np.float32); rel=cv2.remap(R,px,py,cv2.INTER_LINEAR)
wear=np.clip(.80+.30*nz(3,60),.28,1.1); d=rel*front*wear*1.6
d+=.010*nz(11,120)*np.clip((2.72-zz)*4,0,1)+.0065*nz(12,42)+.0030*nz(13,16)+.0014*nz(14,6); bed=nz(15,90,.12); d-=.006*np.clip(np.abs(bed)*-1+.10,0,1)*8*np.clip(nz(16,80),0,1)
pit=nz(17,5); d-=.0045*np.clip(pit-1.5,0,2)*np.clip(nz(18,60)+.4,0,1.5)
for q in range(5):
    m=np.zeros((NV,NU),np.float32); pts=[(rng.uniform(0,NU),rng.uniform(.15,.8)*NV)]; a=rng.uniform(-.5,.5)+np.pi/2
    for k in range(70): a+=rng.normal()*.28; a=a*.96+np.pi/2*.04; pts.append((pts[-1][0]+np.cos(a)*7,pts[-1][1]+np.sin(a)*8))
    cv2.polylines(m,[np.array(pts,np.int32)],False,1.,3,cv2.LINE_AA); d-=.010*cv2.GaussianBlur(m,(0,0),1.6)
def chip(a,h,rad,dep): dx=(X-np.sin(a)*.33); dy=(Y-np.cos(a)*.18); dd=np.sqrt(dx**2+dy**2+(zz-h)**2)+.02*nz(31,30); return -dep*np.clip(1-dd/rad,0,1)**.6
d+=chip(1.35,1.92,.20,.055)+chip(-1.2,.55,.17,.035)+chip(-1.7,2.50,.10,.018)
N=np.stack([np.sign(cx)*np.abs(cx)**(2-e)/np.maximum(wx[:,None],.05),np.sign(cy)*np.abs(cy)**(2-e)/np.maximum(wy[:,None],.05),np.zeros_like(X)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); N[...,2]=np.clip((v[:,None]-.955)*60,0,6); N/=np.linalg.norm(N,axis=-1,keepdims=True)
V=np.stack([X,Y,zz],-1)+N*d[...,None]; V[...,0]+=.035*np.sin(zz*1.3); V=V.reshape(-1,3); i=np.arange(NU*NV).reshape(NV,NU); a=i[:-1]; b=np.roll(i,-1,1)[:-1]; c=np.roll(i,-1,1)[1:]; dd=i[1:]; F=np.stack([a,dd,c,b],-1).reshape(-1,4)
top=len(V); V=np.vstack([V,V[i[-1]].mean(0)+[0,0,.003]]); 
np.savez(G+'tas.npz',v=V.astype(np.float32),f=F.astype(np.int32),cap=np.array([[i[-1][(k+1)%NU],i[-1][k],top] for k in range(NU)],np.int32),cav=np.append((gaussian_filter(d,6,mode=('nearest','wrap'))-d).ravel(),0).astype(np.float32)); print(V.min(0),V.max(0))
