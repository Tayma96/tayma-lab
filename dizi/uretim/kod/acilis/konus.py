"""Turkish lip sync: words with times (seconds) -> ARKit mouth channels on a yuz.Track"""
import re
V=dict(a=dict(jawOpen=.30,mouthFunnel=.04),e=dict(jawOpen=.19,mouthStretch=.14,mouthSmile=.05),i=dict(jawOpen=.10,mouthStretch=.20,mouthSmile=.08),
 I=dict(jawOpen=.12,mouthStretch=.08),o=dict(jawOpen=.20,mouthFunnel=.42,mouthPucker=.30),O=dict(jawOpen=.15,mouthFunnel=.36,mouthPucker=.40),
 u=dict(jawOpen=.08,mouthFunnel=.22,mouthPucker=.58),U=dict(jawOpen=.07,mouthFunnel=.18,mouthPucker=.62))
C=dict(m=dict(mouthClose=.06,mouthPress=.34,jawOpen=.0),b=dict(mouthPress=.36,jawOpen=.0),p=dict(mouthPress=.40,jawOpen=.0),f=dict(mouthRollLower=.30,jawOpen=.05),v=dict(mouthRollLower=.24,jawOpen=.05),
 s=dict(jawOpen=.035,mouthStretch=.12),z=dict(jawOpen=.035,mouthStretch=.10),S=dict(jawOpen=.05,mouthFunnel=.34),t=dict(jawOpen=.05),d=dict(jawOpen=.055),n=dict(jawOpen=.07),l=dict(jawOpen=.09),r=dict(jawOpen=.08),
 g=dict(jawOpen=.10),k=dict(jawOpen=.09),y=dict(jawOpen=.08,mouthStretch=.10),h=dict(jawOpen=.13))
M=str.maketrans({'ı':'I','ö':'O','ü':'U','ş':'S','ç':'S','c':'S','j':'S','ğ':''})
LR={'mouthStretch','mouthSmile','mouthPress'}; ALL=sorted({k for d in list(V.values())+list(C.values()) for k in d})
def konus(T,words,fps=24,off=0.,g=1.,lead=.045):
    """words=[(text,t0,t1)]; g loudness 0..1.3; vowels get the time, consonants are short; mouth leads the sound a little"""
    key=[]
    for w,a,b in words:
        q=[c for c in w.lower().replace('i̇','i').translate(M) if c in V or c in C]; q=[c for i,c in enumerate(q) if i==0 or c!=q[i-1]]
        L=[2.6 if c in V else 1. for c in q]; t=a; s=(b-a)/sum(L)
        for c,l in zip(q,L): key.append((t+l*s*.5,c)); t+=l*s
        key.append((b+.10,None))
    p=None
    for t,c in key:
        f=(t-lead+off)*fps; d=V.get(c) or C.get(c) or {}; f0=(p if p is not None and f-p<7 else f-4)
        for ch in ALL:
            v=d.get(ch,0.)*(g if c in V else 1.)
            if ch in LR: T.to(ch+'Left',f0,f,v); T.to(ch+'Right',f0,f+.3,v*.86)
            else: T.to(ch,f0,f,v)
        p=f
