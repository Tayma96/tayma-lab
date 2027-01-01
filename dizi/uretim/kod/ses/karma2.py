"""karma2.py CUELIST OUT [sarkili|ozgun|muziksiz]: builds the mix from a plain cue list.

Cue line:   time | file | place | level | options        (# = comment)
  time     seconds (12.3), or section + picture frame (R58), or section + seconds (R+2.4, R+-0.5)
  file     any sound file, relative to this folder
  place    x,y,z in room metres (Z up) | named place (!yer) | kafa (inside the head, centre) | genis (stereo as it is)
  level    loudest 400 ms of the sound, LUFS (with dongu= : average loudness)
  options  in= out= (s in the file) fi= fo= (fades) wet= (room) lp= hp= (Hz) pan= (-1..1, kafa/genis) dongu= (loop to this length, s)
           hiz= (tape speed) kanal=ses|efekt|ortam|muzik|kalp|ustte (default from the file name)
Control lines:
  !sure 62                         length
  !bolum R 41.125 [first frame]    section start. Move a whole scene by changing this one number
  !yer cam 1.0,1.9,1.4             named place
  !dinleyici t x,y,z               listener (camera) from time t on
  !seviye bus t dB t dB ...        volume curve of a bus
  !bogma t Hz t Hz ...             hearing closes: low-pass of everything except kalp and ustte
  !kis muzik 4 [ortam 2]           duck these buses by dB while there is voice
  @sarkili ... / @ozgun ...        line only for that version"""
import sys,os,re,subprocess
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ.setdefault(k,'1')
import numpy as np, ses_uret as s, pyloudnorm as pyln; from scipy import signal as sg; from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d
SR=s.SR; H=os.path.dirname(os.path.abspath(__file__))+'/'; db=lambda v:10**(np.asarray(v)/20); DOSYA={}
def oku(f):
    if f not in DOSYA:
        r=subprocess.run(['ffmpeg','-v','error','-i',H+f,'-ac','2','-ar',str(SR),'-f','f64le','-'],capture_output=True)
        if r.returncode or not r.stdout: raise SystemExit(f'cannot read {f}: {r.stderr.decode()[:200]}')
        DOSYA[f]=np.frombuffer(r.stdout,'<f8').reshape(-1,2).T.copy()
    return DOSYA[f]
def kw(x): # K weighting
    y=x
    for f in pyln.Meter(SR)._filters.values(): y=f.passband_gain*sg.lfilter(f.b,f.a,y,axis=-1)
    return y
def anlik(x,w=.4):
    """loudest w seconds, LUFS"""
    p=(kw(x)**2).sum(0); n=int(min(w,p.size/SR)*SR); c=np.cumsum(np.r_[0,p]); return -.691+10*np.log10((c[n:]-c[:-n]).max()/n+1e-14)
def egri(p,n): t,v=np.array(p,float).reshape(-1,2).T; return np.interp(np.arange(n)/SR,t,v)
def zaman(z,L):
    if z in L['bolum']: return L['bolum'][z][0]
    m=re.fullmatch(r'([A-Z]+)(\+?)(-?[\d.]+)',z)
    if not m: return float(z)
    t0,f0=L['bolum'][m[1]]; return t0+(float(m[3]) if m[2] else (float(m[3])-f0)/24)
def oku_liste(yol,surum):
    L=dict(cue=[],bolum={},yer={},din=[],sev={},bog=[],kis={},sure=10.); Z=lambda z:zaman(z,L)
    for no,l in enumerate(open(yol),1):
        l=l.split('#')[0].strip()
        if l[:1]=='@':
            v,l=l[1:].split(None,1)
            if v!=surum: continue
        if not l: continue
        try:
            if l[0]=='!':
                k,*a=l[1:].split()
                if k=='sure': L['sure']=Z(a[0])
                elif k=='bolum': L['bolum'][a[0]]=(Z(a[1]),int(a[2]) if len(a)>2 else 1)
                elif k=='yer': L['yer'][a[0]]=tuple(map(float,a[1].split(',')))
                elif k=='dinleyici': L['din'].append((Z(a[0]),tuple(map(float,a[1].split(',')))))
                elif k=='seviye': L['sev'][a[0]]=[(Z(t),float(v)) for t,v in zip(a[1::2],a[2::2])]
                elif k=='bogma': L['bog']=[(Z(t),float(v)) for t,v in zip(a[::2],a[1::2])]
                elif k=='kis': L['kis']={b:float(v) for b,v in zip(a[::2],a[1::2])}
                else: raise ValueError('unknown control '+k)
            else:
                c=[v.strip() for v in l.split('|')]+['']*2; L['cue'].append((Z(c[0]),c[1],c[2],float(c[3]),dict(v.split('=') for v in c[4].split()),no))
        except Exception as e: raise SystemExit(f'{yol} line {no}: {e!r}: {l}')
    return L
def isle(L,cue):
    t,f,yer,sev,o,no=cue; x=oku(f); x=x[:,int(float(o.get('in',0))*SR):int(float(o['out'])*SR) if 'out' in o else None].copy()
    if 'hiz' in o: x=np.array([np.interp(np.arange(0,x.shape[1]-1,float(o['hiz'])),np.arange(x.shape[1]),c) for c in x])
    if 'dongu' in o:
        n=int(float(o['dongu'])*SR); k=int(.6*SR); q=np.linspace(0,1,k); y=x
        while y.shape[1]<n: y=np.concatenate([y[:,:-k],y[:,-k:]*np.sqrt(1-q)+x[:,:k]*np.sqrt(q),x[:,k:]],1)
        x=y[:,:n].copy()
    if 'hp' in o: x=s.hp(x,float(o['hp']))
    if 'lp' in o: x=s.lp(x,float(o['lp']))
    ramp=lambda a:.5-.5*np.cos(np.pi*np.arange(a)/a); a,b=(max(1,min(int(float(o.get(k,v))*SR),x.shape[1])) for k,v in(('fi',.003),('fo',.01))); x[:,:a]*=ramp(a); x[:,-b:]*=ramp(b)[::-1]
    if yer in('kafa','genis'):
        p=float(o.get('pan',0)); y=(np.array([x.mean(0)]*2) if yer=='kafa' else x)*np.array([[np.cos((p+1)*np.pi/4)],[np.sin((p+1)*np.pi/4)]])*2**.5
    else:
        src=L['yer'][yer] if yer in L['yer'] else tuple(map(float,yer.split(','))); ear=([q for tt,q in sorted(L['din']) if tt<=t+1e-6] or [(.03,-1.32,1.10)])[-1]; s.EARS[str(ear)]=np.array(ear); w=float(o.get('wet',1)); key=(src,ear,w)
        if key not in s.IRS: s.IRS[key]=s.room_ir(src,str(ear),w)
        y=sg.fftconvolve(np.array([x.mean(0)]*2),s.IRS[key],axes=1)
    v=pyln.Meter(SR).integrated_loudness(y.T) if 'dongu' in o else anlik(y)
    bus=o.get('kanal') or ('ses' if f.startswith(('konusma','sarki_')) else 'muzik' if f.startswith('muzik') else 'ortam' if 'yagmur' in f or 'ruzgar' in f else 'kalp' if 'kalp' in f else 'efekt'); return t,y*db(sev-v),bus
def karistir(yol,surum):
    L=oku_liste(yol,surum); n=int(L['sure']*SR); B={}
    for c in L['cue']:
        t,y,b=isle(L,c); i=int(round(t*SR)); j=max(0,-i); i=max(i,0); m=min(y.shape[1]-j,n-i); B.setdefault(b,np.zeros((2,n)))
        if m>0: B[b][:,i:i+m]+=y[:,j:j+m]
        else: print('line',c[5],'lies outside the length')
    if L['kis'] and 'ses' in B:
        e=np.sqrt(gf(B['ses'].mean(0)[::240]**2,8)); a=np.clip((20*np.log10(e+1e-6)+48)/12,0,1); a=gf(maximum_filter1d(a,40),24); a=np.interp(np.arange(n)/240,np.arange(len(a)),a)
        for b,v in L['kis'].items():
            if b in B: B[b]*=db(-v*a)
    for b,p in L['sev'].items():
        if b in B: B[b]*=db(egri(p,n))
    if L['bog']: # moving low-pass: blend of fixed filters
        fc=np.exp(egri([(t,np.log(v)) for t,v in L['bog']],n)); G=np.geomspace(250,20000,9); u=np.interp(np.log(fc),np.log(G),np.arange(9))
        for b in B:
            if b in('kalp','ustte'): continue
            y=np.zeros_like(B[b])
            for i,g in enumerate(G):
                w=np.clip(1-np.abs(u-i),0,1)
                if w.any(): y+=w*(B[b] if i==8 else s.lp(B[b],g,2))
            B[b]=y
    return L,B
tepe=lambda x:20*np.log10(np.abs(sg.resample_poly(x,4,1,axis=1)).max()+1e-12)
def bitir(x):
    x=s.hp(x,24); t,k=.80,.50; a=np.abs(x); x=np.where(a>k,np.sign(x)*(k+(t-k)*np.tanh((a-k)/(t-k))),x); return x*min(1,db(-1.5-tepe(x)))
if __name__=='__main__':
    yol,ad=sys.argv[1:3]; surum=sys.argv[3] if len(sys.argv)>3 else 'sarkili'; L,B=karistir(yol,surum); x=bitir(sum(B.values())); s.save(ad+'.wav',x); subprocess.run(['ffmpeg','-v','error','-y','-i',ad+'.wav','-c:a','aac','-b:a','224k',ad+'.m4a'],check=True)
    np.savez('ham/bus_'+os.path.basename(ad)+'.npz',**{b:v.astype('f4') for b,v in B.items()})
    print('%s (%s): %.1f s, whole %.1f LUFS, true peak %.1f dB, buses %s'%(ad,surum,L['sure'],pyln.Meter(SR).integrated_loudness(x.T),tepe(x),' '.join(sorted(B))))
