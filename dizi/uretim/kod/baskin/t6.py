import hareket as hk,numpy as np
for f in (104,109,116,124,132,151,165,190,206,222,238):
    P,_=hk.P1(f); print(f,'diz sag',P.j('RightLeg').round(2),'sol',P.j('LeftLeg').round(2),'kalca',P.loc[2].round(2),P.j('RightFoot').round(2))
for f in (57,61,64,67,72,78,82):
    P,_=hk.P1(f); g=hk.goktug(f); print(f,'P1 sol el',P.j('LeftHand').round(2),'sag el',P.j('RightHand').round(2),'| hero boyun',g.j('Neck').round(2),'sag omuz',g.j('RightArm').round(2),'sol omuz',g.j('LeftArm').round(2),'dirsek',g.j('RightForeArm').round(2))
