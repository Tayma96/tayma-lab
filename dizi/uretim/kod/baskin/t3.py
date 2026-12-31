from hareket import *; import gor
for f in (107,170,230):
    P=goktug(f); v=P.skin(); dm=W.argmax(1); print(f,'G',{b.replace('mixamorig',''):round(float(v[dm==i][:,2].min()),3) for i,b in enumerate(BN) if (dm==i).any() and v[dm==i][:,2].min()<.03},P.erim)
    Q_,g=P1(f); v=Q_.skin(); print('  P1',{b.replace('mixamorig',''):round(float(v[dm==i][:,2].min()),3) for i,b in enumerate(BN) if (dm==i).any() and v[dm==i][:,2].min()<.03},Q_.erim); print('  neck',P.j('Neck'),(P.zincir('Neck')@v3(.052,-.012,1.565,1))[:3],'P1 L hand',Q_.j('LeftHand'),Q_.j('LeftHandMiddle3'),'shoulder',Q_.j('LeftArm'),'head',Q_.j('Head'))
for f in (30,58,75): 
    P=goktug(f); print(f,P.erim, 'P1',P1(f)[0].erim)
    if f<44: print('P2',P2(f)[0].erim,'P3',P3(f)[0].erim)
