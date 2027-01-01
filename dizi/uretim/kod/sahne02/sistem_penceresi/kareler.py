"""kareler.py KLASOR CIKTI(.mp4|klasör) [fon.png] : saydam arayüz karelerine buzlu cam, parıltı, renk saçılması ve çevreye vuran ışık ekler"""
import sys,os,glob,subprocess,numpy as np; from PIL import Image,ImageFilter; from concurrent.futures import ProcessPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); W,H=1920,1080
def bl(a,r,k=4): # hızlı bulanıklık: küçült, Gauss, büyüt
    h,w=a.shape[:2]; a=np.ascontiguousarray(a,dtype='f4')
    try:
        import cv2; cv2.setNumThreads(1)
        m=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA),(0,0),r/k),(w,h),interpolation=cv2.INTER_LINEAR); return m.reshape(h,w,-1)
    except ImportError:
        from scipy.ndimage import gaussian_filter as G
        return np.stack([np.asarray(Image.fromarray(G(np.asarray(Image.fromarray(a[...,i]).resize((w//k,h//k),Image.BOX)),r/k)).resize((w,h),Image.BILINEAR)) for i in range(a.shape[2])],-1)
FON=None
def fon(p):
    global FON
    if FON is None:
        i=Image.open(p).convert('RGB').resize((2112,1188),Image.LANCZOS); FON=(np.asarray(i).astype('f4')/255)**2.2
    return FON
def kare(f,p,i,n,c):
    u=np.asarray(Image.open(f).convert('RGBA')).astype('f4')/255; al=u[...,3:]; ui=u[...,:3]**2.2
    F=fon(p); z=i/max(1,n); ox,oy=int(96+70*(z-.5)),int(54+8*np.sin(i*.05)); b=F[oy:oy+H,ox:ox+W]; cam=np.clip((al-.55)*4,0,1); cam=np.clip(bl(cam,3,1),0,1)
    par=ui*al; lum=par.max(2,keepdims=True); hot=(par*np.clip((lum-.10)/.5,0,1)).astype('f4'); g1,g2,g3=bl(hot,7,2),bl(hot,26),bl(hot,120,8)
    buz=bl(np.roll(b,(10,-14),(0,1)),16)*.9; arka=b*(1-cam)+buz*cam; lumf=.35+1.0*b.max(2,keepdims=True)**.5
    arka=arka+g3*lumf*.9*np.array([.75,.95,1.1],'f4')                                  # ışık ormana ve sise vurur
    o=arka*(1-al)+ui*al*1.06; o=o+g1*.55+g2*.75+g3*.30
    o[...,0]=np.roll(o[...,0],-1,1); o[...,2]=np.roll(o[...,2],1,1); R=np.random.default_rng(i); yy,xx=np.mgrid[0:H,0:W]; v=1-.35*(((xx-W/2)/W)**2+((yy-H/2)/H)**2)*1.6
    o=o*v[...,None]; o=np.where(o>.7,.7+.3*(1-np.exp(-(o-.7)/.3)),o); o=np.clip(o,0,1)**(1/2.2)+R.normal(0,.006,(H,W,1)); Image.fromarray((np.clip(o,0,1)*255).astype('u1')).save(c,compress_level=1)
if __name__=='__main__':
    k,c=sys.argv[1:3]; p=sys.argv[3] if len(sys.argv)>3 else D+'/d/fon.png'; L=sorted(glob.glob(k+'/f_*.png')) if os.path.isdir(k) else [k]; t=c[:-4]+'_k' if c.endswith('.mp4') else None
    if t: os.makedirs(t,exist_ok=True)
    with ProcessPoolExecutor(4) as e: r=[e.submit(kare,f,p,i,len(L),f'{t}/f_{i+1:04d}.png' if t else c) for i,f in enumerate(L)]; [x.result() for x in r]
    if t: subprocess.run(['ffmpeg','-y','-v','error','-framerate','24','-i',t+'/f_%04d.png','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',c],check=True)
