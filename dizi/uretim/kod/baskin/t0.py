import numpy as np, splat; from kemik import *
sc=splat.Scene(); 
P=coz(v3(0,0,.80),yon((0,-.25,1),(0,-1,0)),yon((0,-.45,1),(0,-1,0)),yon((0,-.2,1),(0,-1,0)),
 kol=dict(Left=dict(w=v3(.1,-.62,1.2),pole=v3(.6,.2,-1),hd=v3(0,-1,.2),ha=v3(-.8,0,1)),Right=dict(w=v3(-.08,-.35,1.2),pole=v3(-.8,.1,-1),hd=v3(.1,-1,0),ha=v3(.4,0,1))),
 bacak=dict(Left=dict(w=v3(.12,-.42,.1),pole=v3(.1,-1,0),toe=v3(.1,-1,0),up=v3(0,0,1)),Right=dict(w=v3(-.12,.42,.16),pole=v3(-.1,-1,0),toe=v3(0,-.8,-.6),up=v3(0,-.6,.8))))
parmak(P,'Left',(40,60,40),(10,20,20,20)); parmak(P,'Right',(60,70,40),(20,30,20,20)); print(P.erim)
sc.mesh(P.skin(),TRI,(.8,.6,.5),1.5e6)
sc.box((-1,-1,-.02),(1,1,0),(.3,.3,.35))
import time; t=time.time(); P.skin(); print('skin',time.time()-t); splat.sheet([sc.shot((0,-3,1.1),(0,0,.9),50),sc.shot((3,0,1.1),(0,0,.9),50),sc.shot((-1.5,-2.2,1.5),(0,0,.9),50),sc.shot((-.5,-1.1,1.4),(0,-.4,1.2),50)],4,D_+'s0.jpg')
