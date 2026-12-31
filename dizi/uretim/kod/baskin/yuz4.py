"""face acting of the arrest: channels for frames 1..240 (starts exactly from the values of the last approved picture)"""
import json,numpy as np
from yuz import *
from kemik import iz,v3,nrm,rot
def rol(D):
    k0=json.load(open(D+'_k240.json')); b=dict(k0['Kafa']); b.pop('Basis',None); b.update({k:v for k,v in k0['Goz_sol'].items() if k=='Gozbebegi'}); T=Track()
    for c,v in b.items():
        if abs(v)>1e-4 and not c.startswith('eyeLook'): T.set(c,v)
    T.set('Islak',.9)
    A=T.to; L=lambda *a,**k:lr(T,*a,**k)
    # shot 2: fear -> pain hits at 58
    A('eyeWideLeft',30,45,.80); A('eyeWideRight',31,46,.72); A('jawOpen',40,47,.16); A('jawOpen',49,53,.30); A('browInnerUp',40,50,.95); L('mouthStretch',46,52,.45,.34)
    A('eyeWideLeft',57,60,0.); A('eyeWideRight',57.6,61,0.); A('eyeBlinkLeft',58,62,.72); A('eyeBlinkRight',58.5,62.6,.80); L('eyeSquint',58,62,.85,.9,.6); L('browDown',58,62.5,.95,.85,.5); A('browInnerUp',58,63,.55); L('browOuterUp',57,61,0,0); L('cheekSquint',58,62.5,.8,.85,.5); L('noseSneer',59,63,.7,.62,.5); L('mouthStretch',58,63,.85,.7,.4); L('mouthLowerDown',59,63,.45,.52,.4); L('mouthUpperUp',59,63,.35,.42,.4); A('jawOpen',58,60.5,.10); A('jawOpen',62,67,.20)
    # pulled: eyes tear open again, looks for the man behind him
    A('eyeBlinkLeft',72,76,.05); A('eyeBlinkRight',72.6,77,.10); L('eyeSquint',72,77,.35,.42); A('eyeWideLeft',73,78,.6); A('eyeWideRight',73.7,79,.5); A('jawOpen',74,78,.42); L('mouthStretch',74,80,.6,.7); A('browInnerUp',72,78,.9); L('browDown',72,78,.4,.35)
    # impact on the floor 107
    A('eyeBlinkLeft',104,106.5,1.); A('eyeBlinkRight',104,106.5,1.); A('eyeWideLeft',103,106,0.); A('eyeWideRight',103,106,0.); L('eyeSquint',104,107,.9,.95,.2); A('jawOpen',106,108,.18); L('mouthStretch',106,109,.9,.75,.2); L('mouthUpperUp',106,109,.5,.6,.2); L('browDown',105,108,.95,.95,.2); A('eyeBlinkLeft',118,124,.45); A('eyeBlinkRight',118,125,.55)
    # ------------- shot 4, 159-240
    # 159 already in the cramp: eyes half shut, teeth; 166 worst; 172 a breath that does not come (mouth opens, nothing); 181 second cramp; 190 eyes open and search; 198-210 everything lets go
    A('eyeBlinkLeft',150,157,.50); A('eyeBlinkRight',150,157,.60); L('eyeSquint',150,157,.75,.85,0); L('browDown',150,157,.75,.85,0); A('browInnerUp',150,157,.75); L('cheekSquint',150,157,.7,.8,0); L('noseSneer',150,157,.5,.6,0); L('mouthStretch',150,157,.75,.65,0); L('mouthUpperUp',150,157,.35,.45,0); L('mouthLowerDown',150,157,.45,.5,0); A('jawOpen',150,157,.10); A('mouthRollLower',150,157,.0); L('mouthFrown',150,157,.35,.45,0)
    A('eyeBlinkLeft',161,166,.93); A('eyeBlinkRight',161.6,166.6,.97); L('eyeSquint',161,166,1.,1.); L('browDown',161,166,1.,1.); L('mouthStretch',161,166,1.,.88); A('jawOpen',160,165,.05); L('mouthLowerDown',161,166,.62,.70)
    A('eyeBlinkLeft',168.5,173,.02); A('eyeBlinkRight',169.4,174,.06); L('eyeSquint',168,174,.30,.36); A('eyeWideLeft',169,174,.75); A('eyeWideRight',170,175,.62); A('browInnerUp',168,175,1.); L('browDown',168,175,.28,.34); A('jawOpen',168,175,.46); A('mouthFunnel',169,176,.24); L('mouthStretch',168,175,.38,.30); L('mouthUpperUp',168,175,.12,.16); L('mouthLowerDown',168,175,.20,.26); L('noseSneer',168,175,.18,.22)
    A('jawOpen',178,183,.16); L('mouthStretch',178,183,.80,.66); L('browDown',178,183,.72,.8); L('eyeSquint',178,183,.72,.8); A('eyeWideLeft',178,182,0.); A('eyeWideRight',178.6,182.6,0.); A('eyeBlinkLeft',178,183,.42); A('eyeBlinkRight',178.6,184,.52); A('mouthFunnel',178,182,.02); L('mouthLowerDown',178,183,.5,.55)
    A('eyeBlinkLeft',187,191,.06); A('eyeBlinkRight',187.7,192,.10); L('eyeSquint',187,193,.22,.26); A('eyeWideLeft',188,193,.42); A('eyeWideRight',188.6,194,.34); A('jawOpen',187,194,.30); L('mouthStretch',187,195,.26,.22); L('browDown',187,195,.10,.14); A('browInnerUp',186,193,.98); L('cheekSquint',186,195,.15,.2); L('noseSneer',186,194,.05,.05); L('mouthLowerDown',186,195,.18,.2); L('mouthUpperUp',186,194,.05,.07); L('mouthFrown',186,196,.2,.25)
    # letting go, not all at once: brow, then eyes, then jaw
    A('browInnerUp',198,212,.16); L('browDown',198,210,.0,.0); A('eyeWideLeft',200,211,.0); A('eyeWideRight',200.8,212,.0); L('eyeSquint',199,210,.0,.0); A('eyeBlinkLeft',201,216,.17); A('eyeBlinkRight',202,218,.26); L('mouthStretch',200,214,.0,.0); L('mouthFrown',200,216,.06,.10); L('mouthLowerDown',200,214,.05,.10); L('cheekSquint',199,210,0,0); A('jawOpen',201,206,.24); A('jawOpen',207,220,.17); A('mouthLeft',204,220,.0); A('mouthRight',205,222,.16)      # cheek and lips sink toward the floor
    A('Gozbebegi',159,166,.05); A('Gozbebegi',190,198,-.05); A('Gozbebegi',202,222,1.15); A('Islak',160,185,1.35)
    for i,(c,a) in enumerate((('browInnerUp',.03),('mouthStretchLeft',.05),('mouthStretchRight',.05),('jawOpen',.012),('eyeSquintLeft',.05),('eyeSquintRight',.05),('mouthLowerDownLeft',.04),('noseSneerLeft',.04))): T.layer(c,noise(400+i,2.1+.3*(i%3),a,46,200,5))
    return T
# where he looks (world), held and jumped
KAMERA4=v3(1.75,-.56,.135)
def bakis(f):
    if f<=44: return iz((1,v3(-1.0,-2.55,1.35)),(8,v3(-1.1,-1.9,1.3)),(20,v3(-.95,-.8,1.45)),(44,v3(-.75,.1,1.6)))(f)
    if f<=100: return iz((45,v3(.62,-1.6,1.4)),(56,v3(.7,-1.5,1.4)),(60,v3(.3,-1.2,.9)),(71,v3(.3,-1.0,.7)),(75,v3(.9,-1.2,1.35)),(84,v3(1.2,-1.,1.1)),(100,v3(1.5,-.8,0)))(f)
    if f<=158: return v3(2.4,-.6,.2)
    G=[(159,v3(2.2,-.9,.0)),(173,v3(1.9,-.30,.60)),(181,v3(2.2,-.75,.05)),(189,v3(1.75,-.95,.45)),(192.5,v3(1.8,-.20,.55)),(196,v3(1.72,-.60,.30)),(202,v3(2.3,-.62,.17))]; p=G[0][1]
    for a,q in G[1:]:
        if f>a: t=min(1,(f-a)/(1.8 if a<200 else 12)); t=t*t*(3-2*t); p=p+(q-p)*t
    return p
