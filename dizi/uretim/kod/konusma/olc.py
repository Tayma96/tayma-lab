import sys; S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path[:0]=[S+'/s1/acilis',S+'/s2/konusma',S+'/s1/gokturk']
import numpy as np, json
from PIL import Image,ImageDraw
import konus as k1, konus2 as k2; from yuz import Track
W=json.load(open(S+'/s1/acilis/sozler.json'))['dilek']; F=np.arange(int(W[0][1]*24)-6,int(W[-1][2]*24)+10)
I=Image.new('RGB',(1300,640),'white'); dr=ImageDraw.Draw(I); CO=dict(jawOpen='black',mouthPressLeft='red',mouthPucker='blue',mouthFunnel='green',mouthStretchLeft='orange')
X=lambda f:20+(f-F[0])/(F[-1]-F[0])*1260
for r,(n,k) in enumerate((('old',k1),('new',k2))):
    T=Track(); k.konus(T,W,g=.9); J=np.array([T.at('jawOpen',f) for f in F]); d=np.diff(J); big=d[np.abs(d)>.01]; y0=300+r*320
    print(n,'max jaw step per frame',round(float(np.abs(d).max()),3),'total jaw travel',round(float(np.abs(d).sum()),2),'reversals',int((big[1:]*big[:-1]<0).sum()),'peak',round(float(J.max()),2),'press at m',round(max(T.at('mouthPressLeft',f) for f in F),2))
    for w,t0,t1 in W: dr.rectangle((X(t0*24),y0-280,X(t1*24),y0),fill=(238,238,238)); dr.text((X(t0*24)+3,y0-278),w,fill='black')
    for c,co in CO.items(): dr.line([(X(f),y0-T.at(c,f)*480) for f in F],fill=co,width=3 if c=='jawOpen' else 2)
    dr.text((22,y0-292),n+'  '+' '.join(f'{c}={o}' for c,o in CO.items()),fill='black')
I.save('egri.png')
