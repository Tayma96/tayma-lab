from hareket import *; import gor
P=goktug(170); g=gor.govde(P); D=P.zincir('Head'); print('head up',D[:3,2],'front',-D[:3,1],'eye',(D@np.r_[.034,-.112,1.692,1])[:3],(D@np.r_[-.034,-.112,1.692,1])[:3]); v=P.skin(); print('minz',v[:,2].min(), 'head min',v[W[:,I['Head']]>.8][:,2].min(),'chest min',v[W[:,I['Spine2']]>.6][:,2].min(),'hips',v[W[:,I['Hips']]>.6][:,2].min())
F=(1.13,-.62,.1); M=[(g,(.5,.75,.5))]; gor.sayfa([gor.cek(M,(.9,-.3,2.6),(.9,-.2,0),40),gor.cek(M,(1.8,-.2,.12),F,42),gor.cek(M,(1.75,-.70,.12),F,42),gor.cek(M,(1.72,-.98,.12),F,42)],4,'h.jpg')
