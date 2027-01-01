"""Turkish lip sync, second version. Goal: with the sound off one must SEE that he speaks. Neighbouring sounds blend (dominance curves), the jaw does not shut at every consonant, loudness of the recording drives the opening.
konus(T, [(word,t0,t1)], wav=None, off=0., g=1.)   adds layers to a yuz.Track; words' times in seconds of the same wav"""
import re,wave,numpy as np
# target shape of each sound; second number in W = how strongly the sound insists on the jaw / on the lips
V=dict(a=dict(jawOpen=.66,mouthUpperUp=.20,mouthLowerDown=.38,mouthStretch=.08),e=dict(jawOpen=.46,mouthStretch=.30,mouthSmile=.16,mouthUpperUp=.22,mouthLowerDown=.36),i=dict(jawOpen=.25,mouthStretch=.40,mouthSmile=.22,mouthUpperUp=.20,mouthLowerDown=.36),
 I=dict(jawOpen=.32,mouthStretch=.16,mouthUpperUp=.12,mouthLowerDown=.32),o=dict(jawOpen=.46,mouthFunnel=.62,mouthPucker=.34),O=dict(jawOpen=.38,mouthFunnel=.60,mouthPucker=.48),u=dict(jawOpen=.22,mouthFunnel=.38,mouthPucker=.76),U=dict(jawOpen=.20,mouthFunnel=.34,mouthPucker=.82))
LIP=dict(mouthPress=.50,jawOpen=.0,mouthUpperUp=0.,mouthLowerDown=0.)
C=dict(m=LIP,b=LIP,p=LIP,f=dict(mouthRollLower=.50,jawOpen=.10,mouthUpperUp=.28),v=dict(mouthRollLower=.42,jawOpen=.11,mouthUpperUp=.22),s=dict(jawOpen=.09,mouthStretch=.26,mouthLowerDown=.22,mouthUpperUp=.12),z=dict(jawOpen=.10,mouthStretch=.24,mouthLowerDown=.22,mouthUpperUp=.12),S=dict(jawOpen=.11,mouthFunnel=.58,mouthPucker=.20),
 t=dict(jawOpen=.13),d=dict(jawOpen=.14),n=dict(jawOpen=.17),l=dict(jawOpen=.22),r=dict(jawOpen=.18),g=dict(jawOpen=.22),k=dict(jawOpen=.20),y=dict(jawOpen=.18,mouthStretch=.18),h=dict(jawOpen=.34))
JAW=dict(m=3.,b=3.,p=3.,f=1.5,v=1.5,s=1.2,z=1.2,S=1.2)                    # others .6: the syllables must stay readable, so the jaw dips between vowels but does not shut
M=str.maketrans({'ı':'I','ö':'O','ü':'U','ş':'S','ç':'S','c':'S','j':'S','ğ':''})
LR={'mouthStretch','mouthSmile','mouthPress','mouthUpperUp','mouthLowerDown'}; ALL=sorted({k for d in list(V.values())+list(C.values()) for k in d})
DUR=dict(m=1.1,b=.9,p=.9,s=1.1,z=1.,S=1.2,r=.6,l=.7,n=.8,t=.7,d=.6,k=.8,g=.7,y=.7,h=.6,f=1.,v=.8)
def loud(wav):
    w=wave.open(wav); n=w.getnchannels(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,n).mean(1)/32768; r=w.getframerate(); h=int(r*.01)
    e=np.sqrt(np.add.reduceat(a*a,np.arange(0,len(a),h))/h); k=np.hanning(9); e=np.convolve(e,k/k.sum(),'same'); return e
def sounds(words,env=None):
    out=[]
    for w,a,b in words:
        q=[c for c in w.lower().replace('i̇','i').translate(M) if c in V or c in C]; q=[c for i,c in enumerate(q) if i==0 or c!=q[i-1]]
        L=np.array([2.2 if c in V else DUR[c] for c in q]); last=max([i for i,c in enumerate(q) if c in V],default=0); L[last]*=1.35       # Turkish stress and length fall mostly on the last syllable
        e=np.r_[0,np.cumsum(L)]/L.sum()*(b-a)+a
        for i,c in enumerate(q):
            s=1.
            if c in V: s=1.08 if i==last else .94
            if env is not None and c in V:
                i0,i1=int(e[i]*100),max(int(e[i+1]*100),int(e[i]*100)+1); s*=float(np.clip((env[i0:i1].max()/REF(env,words))**.5,.75,1.2))
            out.append(((e[i]+e[i+1])/2,e[i+1]-e[i],c,s))
    return out
def REF(env,words): return max(1e-4,float(np.percentile(np.concatenate([env[int(a*100):int(b*100)+1] for _,a,b in words]),80)))
def konus(T,words,wav=None,fps=24,off=0.,g=1.,lead=.04):
    P=sounds(words,loud(wav) if wav else None); tc=np.array([p[0] for p in P])-lead+off; du=np.array([p[1] for p in P])
    tab={}; A,Z=tc[0]-du[0],tc[-1]+du[-1]
    def curve(ch):
        jaw=ch=='jawOpen'; v=[]; w=[]
        for _,_,c,s in P:
            d=V.get(c) or C[c]; v.append(d.get(ch,0.)*(s*g if c in V else 1.))
            w.append(1. if c in V else (JAW.get(c,.6) if jaw or c in 'mbp' else (1.3 if ch in d else .12)))       # a sound that does not need the lips leaves them to its neighbours
        return np.array(v),np.array(w)
    K={ch:curve(ch) for ch in ALL}
    def at(ch,f):
        t=f/fps; v,w=K[ch]
        sg=np.clip(du*(.46 if ch!='mouthFunnel' and ch!='mouthPucker' else .70),.022,.16)
        D=w*np.exp(-.5*((t-tc)/sg)**2); rest=.02+1.2/(1+np.exp((t-A)/.030))+1.2/(1+np.exp((Z-t)/.055))     # closes again slower than it opens
        for i in range(len(tc)-1):                                                             # a pause between words relaxes the mouth
            gap=(tc[i+1]-du[i+1]/2)-(tc[i]+du[i]/2)
            if gap>.12 and tc[i]+du[i]/2<t<tc[i+1]-du[i+1]/2: rest+=1.2*np.sin(np.pi*(t-tc[i]-du[i]/2)/gap)**2
        return float((D*v).sum()/(D.sum()+rest))
    for ch in ALL:
        if ch in LR: T.layer(ch+'Left',lambda f,c=ch:at(c,f)); T.layer(ch+'Right',lambda f,c=ch:at(c,f-.35)*.90)
        else: T.layer(ch,lambda f,c=ch:at(c,f))
