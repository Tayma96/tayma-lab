"""sistem_v2.py: sistem sesi 2. tur -> sistem/v2_aday_1-3 (.wav, .m4a 256k), ayrıca _ses (işlenmiş kuru ses) ve _muzik.
Ses zinciri: ham -> 80 Hz altı kesik -> gövde/netlik/hava -> ıslık frenleme -> hafif sıkıştırma -> çok az geniş çift. Perdeye dokunulmaz, yankı konuşmaya verilmez.
Müzik: hepsi kod. Vuruşlar konuşmanın ünlü başlangıcına kilitli (ATLADIN, İKİ, ÜÇ, AÇILDI)."""
import numpy as np,soundfile as sf,subprocess,sys; from scipy import signal as sg
from uret import T,F,egri,hz,cam,yastik,koy,salon,son,SR
from bant import bant,oku1
R=np.random.default_rng(21); dB=lambda v:10**(v/20); bos=lambda d:np.zeros((2,int(d*SR)))
def zarf(x,a=.005,b=.09): # hızlı yükselen, yavaş inen zarf
    e=np.abs(x).astype(float); k=int(.002*SR); m=len(e)//k; q=e[:m*k].reshape(m,k).max(1); y=np.zeros(m); s=0; A,B=np.exp(-.002/a),np.exp(-.002/b)
    for i,v in enumerate(q): s=v+(s-v)*(A if v>s else B); y[i]=s
    return np.interp(np.arange(len(x)),np.arange(m)*k,y)
def raf(f,g,q=.7,tur='ust'): # RBJ raf/çan süzgeci
    A=10**(g/40); w=2*np.pi*f/SR; c=np.cos(w); al=np.sin(w)/(2*q); r=2*A**.5*al
    if tur=='can': b=[1+al*A,-2*c,1-al*A]; a=[1+al/A,-2*c,1-al/A]
    else:
        s=1 if tur=='ust' else -1
        b=[A*((A+1)+s*(A-1)*c+r),-2*s*A*((A-1)+s*(A+1)*c),A*((A+1)+s*(A-1)*c-r)]; a=[(A+1)-s*(A-1)*c+r,2*s*((A-1)-s*(A+1)*c),(A+1)-s*(A-1)*c-r]
    return np.array(b)/a[0],np.array(a)/a[0]
def ses_isle(x,govde,net,hava):
    x=F(x,'high',80); x=sg.lfilter(*raf(190,govde,.8,'can'),x); x=sg.lfilter(*raf(3800,net,.8,'can'),x); x=sg.lfilter(*raf(9500,hava,.7),x)
    e=zarf(x); h=np.percentile(e,97); g=np.maximum(1,e/(h*dB(-12)))**-(1-1/2.2); x=x*g
    s=F(x,'high',5500); es=zarf(s,.001,.03); esik=np.percentile(zarf(x),97)*dB(-9.5); x=x-s*(1-np.minimum(1,(esik/np.maximum(es,1e-9))**.8)) # yalnız en sivri s/ş/ç; 16 kHz'e kadar
    return x/np.abs(x).max()
def genis(x,k=.11): # yanlarda faz dağıtılmış ince gölge; tek kanala inince tamamen silinir, tarak süzgeci yapmaz
    n=int(.012*SR); ir=R.standard_normal(n)*np.hanning(n); ir/=np.sqrt((ir**2).sum()); s=F(sg.fftconvolve(x,ir)[:len(x)],'high',400); return np.stack([x+k*s,x-k*s])
# ---- ödül müziği
def sub(f=49,d=.9): t=T(d); return son(np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t/.018)))/SR)*np.exp(-t/.26)*np.minimum(1,t/.001))
def sap(d=.25): t=T(d); return F(R.standard_normal((2,len(t))),'band',[1500,13000])*(np.exp(-t/.035)+.5*np.exp(-np.abs(t-.014)/.004))*np.minimum(1,(d-t)/.05) # el çırpma/kıvılcım
def pirilti(d=1.3): t=T(d); return F(R.standard_normal((2,len(t))),'high',7000)*np.exp(-t/.33)*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.1)
def parlak(n,d): # geniş testere akoru, vuruşta açık sonra kapanan
    a=yastik(n,d,.004,.5*d,7000); b=yastik(n,d,.004,.5*d,1500); t=T(d); k=np.exp(-t/.22); return a*k+b*(1-k)*.8
def cimbiz(n,d=.3): t=T(d); f=hz(n); return son(sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*(7+5*k)) for k in range(1,8) if f*k<15000))
def yuksel(d,n0,n1): # yükselen süpürme; vuruştan 35 ms önce susar ki vuruş büyük duyulsun
    t=T(d); u=t/d; f=hz(n0+(n1-n0)*u**1.5); ph=2*np.pi*np.cumsum(f)/SR; g=u**2.2*np.minimum(1,np.maximum(0,d-.035-t)/.012); m=int(.03*SR); n=R.standard_normal((2,len(t))); y=np.zeros((2,len(t)))
    for i in range(4): a=F(n,'band',[700*2**i,1400*2**i]); y+=a*np.clip(1-np.abs(u*3.6-i),0,1)
    return (y*.9+.35*(np.sin(ph)+.5*np.sin(2.003*ph)+.3*np.sin(1.498*ph)))*g
AKOR=[(38,[50,57,62,66,69]),(43,[55,59,62,67,71]),(45,[57,61,64,69,73]),(38,[62,66,69,74,76,81])] # I IV V I(yukarıda): her vuruş bir basamak yukarı
def muzik(d,V,tr,bas,kris,davl):
    y=bos(d); b0=.10; H=V # V: konuşmadaki dört vuruş anı
    koy(y,yuksel(.34,62+tr,86+tr),0,.35); koy(y,sub(55,.5),.33,.45*bas); koy(y,pirilti(.8),.33,.10)
    for k,m in enumerate((74,81,86)): koy(y,cam(m+tr,1.4),.33+.05*k,.30*kris,(-.5,.5,0)[k])
    # ilk cümlenin altı: hızlanan parıltı dizisi + yükselen süpürme
    koy(y,yastik(50+tr,H[0]-.35,.3,.05,1100),.35,.16); koy(y,yastik(57+tr,H[0]-.35,1.2,.05,1600),.35,.14); koy(y,yuksel(1.55,50+tr,86+tr),H[0]-1.55,.85)
    dz=[62,69,74,78,81,78,74,69]; n=24; adim=(H[0]-.35)/n
    for i in range(n): koy(y,cimbiz(dz[i%8]+tr+(12 if i>=16 else 0)),.35+i*adim,.10+.22*(i/n)**1.5,(-.6 if i%2 else .6)); 
    for i in range(8): koy(y,sub(60,.3),H[0]-8*adim+i*adim,(.10+.05*i)*davl)
    S=H+[d]
    for j,(h,(kok,ak)) in enumerate(zip(H,AKOR)):
        ara=S[j+1]-h; uz=min(ara+.15,d-h) if j<3 else d-h-.02; B=(1.25,.9,1.0,1.35)[j]
        koy(y,sub(max(41,hz(kok+tr-12)),1.1 if j in(0,3) else .7),h,2.1*B*bas); koy(y,sap(),h,.75*B*davl); koy(y,pirilti(1.3 if j in(0,3) else .7),h,.42*B)
        for q,m in enumerate(ak): koy(y,parlak(m+tr,uz),h,.21*B,(q/(len(ak)-1)*2-1)*.7)
        for q,m in enumerate([ak[1],ak[2],ak[3],ak[4],ak[2]+12,ak[3]+12,ak[4]+12][:(7 if j in(0,3) else 4)]): koy(y,cam(m+12+tr,1.8 if j in(0,3) else 1.0),h+.048*q,.30*kris*B*(.9**q),(-1)**q*.6) # kristal basamaklar
        if j<3: # vuruşlar arası koşan nabız: aralığı eşit böler, sonraki vuruşa taşır
            m=max(4,round(ara/.115)); 
            for i in range(1,m):
                koy(y,cimbiz(ak[i%len(ak)]+12+tr),h+i*ara/m,.20+.10*i/m,(-.55 if i%2 else .55))
                if i%2==0: koy(y,sub(64,.28),h+i*ara/m,.30*davl)
                koy(y,sap(.07),h+i*ara/m,.05*davl*(1.6 if i%2 else 1))
            koy(y,yuksel(min(.55,ara*.7),74+tr,93+tr),S[j+1]-min(.55,ara*.7),.30)
    return salon(y,1.1,.16,11000)[:,:int(d*SR)]
def altta(m,v,H): # ses konuşurken müzik açılır: orta bant en çok, en pes ve en tiz az
    e=zarf(v,.008,.12); k=np.clip(e/.25,0,1); t=np.arange(len(v))/SR; k=k*(1-.75*sum(np.where((t>=h-.004)&(t<h+.25),np.exp(-np.maximum(0,t-h-.07)/.04),0) for h in H)); al=F(m,'low',170); us=F(m,'high',6500); or_=m-al-us; return al*dB(-1.5*k)+or_*dB(-8*k)+us*dB(-4*k)
AY={1:dict(ham='sis4',bol=(3.24,5.85),vur=(3.84,5.17,6.79,8.015),eq=(3.0,1.5,4.0),tr=0,bas=.85,kris=1.25,davl=.9),
    2:dict(ham='sis5',bol=(3.30,5.82),vur=(3.91,5.18,6.80,8.08),eq=(2.5,.8,1.),tr=2,bas=1.,kris=.9,davl=1.35),
    3:dict(ham='sis6',bol=(3.13,5.60),vur=(3.68,4.94,6.68,7.87),eq=(3.0,2.0,4.0),tr=-2,bas=1.3,kris=.9,davl=1.1)}
def ince(x,h): # kaba vuruş anını ünlünün gerçek patlamasına çeker (±45 ms)
    e=sg.filtfilt(*sg.butter(1,35,fs=SR),np.abs(F(x,'band',[400,2500]))); i=int(h*SR); w=int(.045*SR); return (i-w+np.argmax(np.diff(e[i-w:i+w])))/SR
def ffm(*a): return subprocess.run(['ffmpeg','-hide_banner','-y',*a],capture_output=True,text=True).stderr
def kur(no):
    c=AY[no]; x=oku1(f'ham/{c["ham"]}.mp3'); v=ses_isle(x,*c['eq']); V=[ince(x,h) for h in c['vur']]
    # cümleler: baştaki/aradaki ölü havayı at; cümle içi hiç kesilmez
    e=zarf(x,.001,.02); ac=e>np.abs(x).max()*dB(-38); K=[0,*[int(b*SR) for b in c['bol']],len(x)]; P=[]; 
    for a,b in zip(K,K[1:]): i=np.flatnonzero(ac[a:b]); P.append((max(0,a+i[0]-int(.03*SR)),min(len(x),a+i[-1]+int(.07*SR))))
    yer=[.36]; 
    for (a,b) in P[:-1]: yer.append(yer[-1]+(b-a)/SR+.05)
    son_=yer[-1]+(P[-1][1]-P[-1][0])/SR; d=min(10.,son_+1.25); kuru=np.zeros(int(d*SR)); H=[]
    for (a,b),y0 in zip(P,yer):
        p=v[a:b].copy(); n=240; p[:n]*=np.linspace(0,1,n); p[-4*n:]*=np.linspace(1,0,4*n); i=int(y0*SR); kuru[i:i+len(p)]+=p*dB(-2.5 if y0<1 else 0); H+=[h-a/SR+y0 for h in V if a<=h*SR<b]
    M=muzik(d,H,c['tr'],c['bas'],c['kris'],c['davl']); M=altta(M,kuru,H); S=genis(kuru)
    ko=zarf(kuru,.005,.05)>.08; H=[float(h) for h in H]; rb=lambda z:np.sqrt((F(z,'band',[300,5000])[...,ko]**2).mean()); S/=rb(S); M*=dB(-7.5)/rb(M) # konuşurken müzik 300-5000 Hz'te 7,5 dB geride
    y=S+M
    for _ in range(3): # yumuşak tepe frenleme + -14 LUFS
        sf.write('/tmp/claude-0/v2.wav',(y*.1).T,SR,subtype='FLOAT'); L=float(ffm('-i','/tmp/claude-0/v2.wav','-af','ebur128','-f','null','-').split('I:')[-1].split('LUFS')[0])+20; y*=dB(-14-L)
        pk=sg.resample_poly(y,4,1,axis=1); pk=np.abs(pk).max(0).reshape(-1,4).max(1)[:y.shape[1]]; T0=dB(-2.2); g=np.minimum(1,T0/np.maximum(pk,1e-9)); w=int(.004*SR); from scipy.ndimage import minimum_filter1d,uniform_filter1d; g=uniform_filter1d(minimum_filter1d(g,2*w+1),w); y*=g
    y[:,-int(.7*SR):]*=np.linspace(1,0,int(.7*SR))**1.5; A=f'sistem/v2_aday_{no}'
    sf.write(A+'.wav',y.T,SR,subtype='PCM_24'); sf.write(A+'_ses.wav',(genis(kuru)*.7).T,SR,subtype='PCM_24'); ffm('-i',A+'.wav','-c:a','aac','-b:a','256k','-ar','48000',A+'.m4a')
    r=ffm('-i',A+'.m4a','-af','ebur128=peak=true','-f','null','-').split('Summary')[-1]; al=lambda k:r.split(k)[-1].split()[0]
    hb,hu,hw=bant(x); sb,su,sw=bant(kuru); print(f'ADAY {no} süre {d:.2f} | {al("I:")} LUFS, tepe {al("Peak:")} dBTP | frenleme en çok {20*np.log10(g.min()):.1f} dB | vuruşlar',[round(h,2) for h in H],'| cümleler',[round(t,2) for t in yer])
    print('  ham  ',[float(q) for q in hb],'>8k',float(hu),hw); print('  işli ',[float(q) for q in sb],'>8k',float(su),sw)
    print('  müzik/ses 300-5k konuşurken dB',round(float(20*np.log10(rb(M)/rb(S))),1),'| tek kanala inince ses kaybı dB',round(float(10*np.log10((S.mean(0)**2).sum()/(S**2).mean(0).sum())),2))
if __name__=='__main__':
    for n in ([int(a) for a in sys.argv[1:]] or (1,2,3)): kur(n)
