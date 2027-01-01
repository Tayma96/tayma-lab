"""akici.py [npz] : eklem basina donus hizi/ivmesi. Carpma pencereleri ayri sayilir."""
import sys,numpy as np
CARP=[(54,64),(1094,1116),(1152,1164),(1246,1266),(1533,1541)]
def olc(p):
    z=np.load(p); q=z['dortlu'].astype(float); T=z['kare']; N=[str(n).replace('mixamorig','') for n in z['kemik']]; gov=[j for j,n in enumerate(N) if not any(a in n for a in('Index','Middle','Ring','Pinky','Thumb','Toe','End','Top'))]
    a,b=q[:-1],q[1:]; con=a*[1,-1,-1,-1]; w=con[...,0:1]*b[...,1:]+b[...,0:1]*con[...,1:]+np.cross(con[...,1:],b[...,1:]); s=(con*b*[1,-1,-1,-1]).sum(-1); v=2*w*np.sign(s)[...,None]*57.3  # derece/kare vektor
    iv=np.linalg.norm(np.diff(v,axis=0),axis=-1); hz=np.linalg.norm(v,axis=-1); t=T[1:-1]; c=np.zeros(len(t),bool)
    for x,y in CARP: c|=(t>=x)&(t<=y)
    print(p,'| carpma disi ivme: ort %.2f p99 %.1f; >15 d/k2 olan eklem-kare %d; hiz>30 d/k: %d; duran kare(butun govde <.05): %d'%(iv[~c][:,gov].mean(),np.percentile(iv[~c][:,gov],99),(iv[~c][:,gov]>15).sum(),(hz[:-1][~c][:,gov]>30).sum(),(hz[:,gov].max(1)<.05).sum()))
    r=[(iv[i,j],int(t[i]),N[j]) for i in range(len(t)) for j in gov if iv[i,j]>15 and not c[i]]; r.sort(reverse=True); g={}
    for x,f,n in r:
        k=(n,f//8); g.setdefault(k,(round(x),f,n))
    print('  ',list(g.values())[:40]); r=[(round(iv[i,j]),int(t[i]),N[j]) for i in range(len(t)) for j in gov if iv[i,j]>35 and c[i]]; r.sort(reverse=True); print('   carpmada >35:',r[:14])
if __name__=='__main__': [olc(p) for p in sys.argv[1:]]
