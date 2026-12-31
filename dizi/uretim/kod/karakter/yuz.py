"""Goktürk's face and body acting tools.  A Track holds named channels; every beat is one call with its own frames, so each can be re-timed alone.
    T=Track(); T.to('jawOpen',f0,f1,.2); kirp(T,97,agir=1); dilek(T,128,172) ... ; T.bake(1,240)
Channels = ARKit key names, 'X' + L/R helpers via lr(), plus: Gozbebegi (pupil -1 small..1 wide), Islak (tear film 0..1), Yutkunma (larynx), Nefes (chest),
govde_yan, govde_on, bas_egim (pitch, + = down), bas_don (yaw), bas_yat (roll), omuz_sol, omuz_sag (degrees), bilek_* (metres)."""
import numpy as np
ez=lambda t:t*t*(3-2*t)
class Track:
    def __init__(s): s.c={}; s.add={}; s.base={}
    def to(s,ch,f0,f1,v,p=1.): s.c.setdefault(ch,[]).append((f0,f1,v,p)); return s
    def set(s,ch,v): s.base[ch]=v; return s
    def layer(s,ch,fn): s.add.setdefault(ch,[]).append(fn); return s
    def at(s,ch,f):
        v=s.base.get(ch,0.)
        for f0,f1,w,p in sorted(s.c.get(ch,[]),key=lambda q:q[0]):
            if f<=f0: break
            t=min(1.,(f-f0)/max(f1-f0,1e-6)); v=v+(w-v)*ez(t)**p if t<1 else w
        return v+sum(g(f) for g in s.add.get(ch,[]))
    def channels(s): return set(s.c)|set(s.add)|set(s.base)
def lr(T,ch,f0,f1,l,r,lag=1.5): T.to(ch+'Left',f0,f1,l); T.to(ch+'Right',f0+lag,f1+lag*1.3,r)          # never both sides on the same frame
def noise(seed,per,amp,f0=-99,f1=999,fade=6):
    r=np.random.default_rng(seed); k=r.normal(0,1,int(1400/per)+8)
    def fn(f):
        x=(f+100)/per; i=int(np.floor(x)); t=ez(x-i); w=np.clip((f-f0)/fade,0,1)*np.clip((f1-f)/fade,0,1); return float(amp*w*(k[i]*(1-t)+k[i+1]*t))
    return fn
def kirp(T,f,agir=0.,taban=.16,l=1.,r=1.):
    """blink, closed at frame f. agir 0 = quick, 1 = slow and heavy; the right lid is a little late and slower"""
    c,o=2+2.5*agir,3.5+6*agir
    for s,a,g in (('Left',l,0.),('Right',r,.6+.9*agir)): T.to('eyeBlink'+s,f-c+g,f+g,a); T.to('eyeBlink'+s,f+g+.4+1.6*agir,f+g+o,T_open(T,s,taban))
def T_open(T,s,t): return t+(.02 if s=='Right' else 0.)
def goz_kapali(T,f0,f1=None,taban=.14,sure=6):
    """eyes close at f0 (and open again at f1); lids tremble while closed"""
    for s,g in (('Left',0.),('Right',1.4)):
        T.to('eyeBlink'+s,f0+g,f0+sure+g,1.0); e=f1 or 999
        T.layer('eyeBlink'+s,lambda f,n=noise(31 if g else 32,2.2,.022,f0+sure+3,e-1),m=noise(33 if g else 34,9,.018,f0+sure+3,e-1):-abs(n(f)+m(f))); T.layer('eyeSquint'+s,noise(35 if g else 36,3.1,.05,f0+sure,e))
        if f1: T.to('eyeBlink'+s,f1+g,f1+5.5+g*1.4,taban)
def dilek(T,f0,f1,g=1.):
    T.to('browInnerUp',f0-2,f0+9,.82*g); lr(T,'browDown',f0,f0+10,.26*g,.16*g,2); lr(T,'cheekSquint',f0+1,f0+9,.16*g,.24*g); lr(T,'mouthPress',f0+4,f0+11,.42*g,.32*g); T.to('mouthShrugLower',f0+9,f0+20,.20*g); lr(T,'mouthFrown',f0+7,f0+18,.14*g,.20*g)
    T.to('browInnerUp',f1,f1+8,.30*g); lr(T,'browDown',f1,f1+7,.02,.0); lr(T,'cheekSquint',f1,f1+6,.03,.02); lr(T,'mouthPress',f1,f1+4,.05,.03); T.to('mouthShrugLower',f1-2,f1+5,.03); lr(T,'mouthFrown',f1,f1+6,.05,.04)
def nefes(T,f0,f1,g=1.):
    T.to('Nefes',f0,f1,1.25*g,.8); T.to('omuz_sol',f0+1,f1,3.6*g); T.to('omuz_sag',f0+3,f1+1,3.0*g); lr(T,'noseSneer',f0+1,f0+7,.16*g,.11*g); T.to('jawOpen',f0+3,f1-3,.085*g); T.to('mouthFunnel',f0+3,f1-2,.10*g)
def ufle(T,f0,f1,g=1.):
    T.to('mouthPucker',f0-2,f0+2,.88*g); T.to('mouthShrugLower',f0-2,f0+2,.42*g); T.to('mouthShrugLower',f1-1,f1+5,.03); lr(T,'mouthPress',f0-2,f0+1.5,.30*g,.24*g); lr(T,'mouthPress',f1-1,f1+6,0.,0.); T.to('mouthFunnel',f0-1,f0+2,.06*g); T.to('jawOpen',f0-2,f0+1,.012*g); T.to('cheekPuff',f0-1,f0+2.5,.50*g); T.to('mouthLeft',f0,f0+3,.09*g); T.layer('cheekPuff',noise(41,2.,.05,f0+1,f1)); lr(T,'eyeSquint',f0-1,f0+3,.16*g,.24*g); lr(T,'noseSneer',f0-1,f0+2,.02,.0)
    for c,v in (('mouthPucker',.05),('mouthFunnel',.03),('cheekPuff',0.),('mouthLeft',0.),('jawOpen',.03)): T.to(c,f1-1,f1+7,v)
    lr(T,'eyeSquint',f1,f1+7,.03,.05); T.to('Nefes',f0+.5,f1+1,-.35); T.to('omuz_sol',f0+1,f1+3,-.6); T.to('omuz_sag',f0+1.5,f1+4,-.4)
def korku(T,f,g=1.):
    """f = first frame anything moves: eyes, +2 brows and mouth, +3 head and shoulders"""
    for s,l,v in (('Left',0,.95),('Right',.7,.84)): T.to('eyeBlink'+s,f+l,f+2+l,0.); T.to('eyeWide'+s,f+l,f+3.2+l,v*g); T.layer('eyeWide'+s,noise(51 if l else 52,1.7,.035,f+5))
    T.to('browInnerUp',f+1.8,f+5,.80*g); lr(T,'browOuterUp',f+2,f+5.5,.62*g,.44*g,.8); T.to('jawOpen',f+2,f+6,.27*g); T.to('jawOpen',f+7,f+12,.20*g); lr(T,'mouthStretch',f+2.5,f+7,.38*g,.26*g); lr(T,'mouthLowerDown',f+3,f+7,.18*g,.26*g); lr(T,'mouthSmile',f+1,f+3,0,0); T.layer('jawOpen',noise(53,1.9,.012,f+6)); lr(T,'noseSneer',f+2,f+5,.12,.18)
    T.to('omuz_sol',f+2.6,f+6,5.5*g); T.to('omuz_sag',f+3.2,f+6.5,4.6*g); T.to('bas_egim',f+2.8,f+6.5,-1.); T.to('govde_on',f+3,f+7,-3.3*g); T.to('Nefes',f+2,f+6,1.1*g)
def yutkun(T,f):
    T.to('Yutkunma',f-4,f+1,1.); T.to('Yutkunma',f+2,f+9,0.); lr(T,'mouthPress',f-6,f-1,.34,.26); lr(T,'mouthPress',f+3,f+10,.06,.10); T.to('jawForward',f-4,f,.10); T.to('jawForward',f+2,f+8,0.); T.to('mouthShrugLower',f-4,f,.14); T.to('mouthShrugLower',f+3,f+9,.04)
def goz_kacamak(seed,f0,f1,amp=1.1):
    """small saccades: jumps every .5-2 s, held in between (degrees yaw, pitch)"""
    r=np.random.default_rng(seed); t=[f0]; 
    while t[-1]<f1: t.append(t[-1]+r.uniform(12,42))
    v=r.normal(0,1,(len(t),2))*[amp,amp*.6]
    def fn(f):
        i=int(np.searchsorted(t,f,side='right'))-1; return np.zeros(2) if i<0 else (v[max(i-1,0)]+(v[i]-v[max(i-1,0)])*min(1,(f-t[i])/1.4))
    return fn
def look_value(a,full):       # shape keys move points on a straight line: key value that gives the angle a (radians)
    a=min(a,full*.98); return float(np.sin(a)/(np.sin(a)+np.sin(full-a)))
def bakis_anahtar(dirs,rest,full):
    """dirs = {'Left':unit vector in head space,'Right':..} -> ARKit eyeLook values"""
    o={}
    for s in ('Left','Right'):
        d,b=dirs[s],rest[s]; yaw=np.arctan2(d[0],-d[1])-np.arctan2(b[0],-b[1]); pit=np.arcsin(d[2])-np.arcsin(b[2]); out=yaw if s=='Left' else -yaw
        for n,a in (('Out',out),('In',-out),('Up',pit),('Down',-pit)): o[f'eyeLook{n}{s}']=look_value(a,full[n]) if a>0 else 0.
    return o
def yaz(meshes,vals,frames):
    """key every channel on every mesh that has a shape key of that name"""
    for o in meshes:
        sk=o.data.shape_keys
        if not sk: continue
        for ch,v in vals.items():
            k=sk.key_blocks.get(ch)
            if k is None or np.ptp(v)<1e-5 and abs(v[0])<1e-5: continue
            k.slider_min=-1.; k.slider_max=2.
            if ch.startswith('eyeLookDown') and not o.name.startswith('Goz'): v=v*.62      # lids follow the eye down, but leave the iris visible
            for f,x in zip(frames,v): k.value=float(x); k.keyframe_insert('value',frame=int(f))
