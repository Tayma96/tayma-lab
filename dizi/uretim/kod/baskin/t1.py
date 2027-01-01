from kemik import *; import gor,time
t=time.time(); P=coz(v3(0,0,.80),yon((0,-.25,1),(0,-1,0)),yon((0,-.45,1),(0,-1,0)),yon((0,-.2,1),(0,-1,0)))
g=gor.govde(P); print(len(gor.LV),len(gor.LT)); im=[gor.cek([(g,(.8,.6,.5))]+gor.ODA,(.15,1.25,1.42),(-.75,-2.6,1.1),30),gor.cek([(g,(.8,.6,.5))]+gor.ODA,(3,0,1.1),(0,0,.9),50)]; gor.sayfa(im,2,'s0.jpg'); print(time.time()-t)
