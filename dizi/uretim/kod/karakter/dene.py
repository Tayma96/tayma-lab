import poz,numpy as np
poz.ONLY=True
for h,s,n,d in ((0,(0,0,0),0,0),(12,(3,3,2),16,8),(13,(5,1,-2),14,8),(14,(5,2,0),20,9),(10,(8,0,-4),13,8),(16,(3,1,-2),15,8)): poz.HIP,poz.SPI,poz.NECK,poz.HEAD=h,s,n,d; print(h,s,n,d); poz.build()
