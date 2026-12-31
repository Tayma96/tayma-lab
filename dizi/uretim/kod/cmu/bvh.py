import numpy as np
def rot(ax,d):
    a=np.radians(d); c,s=np.cos(a),np.sin(a); o=np.ones_like(a); z=np.zeros_like(a)
    m={'X':[[o,z,z],[z,c,-s],[z,s,c]],'Y':[[c,z,s],[z,o,z],[-s,z,c]],'Z':[[c,-s,z],[s,c,z],[z,z,o]]}[ax]
    return np.moveaxis(np.array(m),2,0)
def load(p):
    """names, parents, offsets, local rotations [F,J,3,3], root position [F,3] (Y up, inches/scale of the file)"""
    L=open(p,errors='replace').read().split('\n'); N=[];Pa=[];Of=[];Ch=[];st=[]; i=0; end=False
    while not L[i].startswith('MOTION'):
        t=L[i].split(); i+=1
        if not t: continue
        if t[0] in('ROOT','JOINT'): N.append(t[1]);Pa.append(st[-1] if st else -1);cur=len(N)-1;Of.append(None);Ch.append([])
        elif t[0]=='End': N.append(N[st[-1]]+'_uc');Pa.append(st[-1]);cur=len(N)-1;Of.append(None);Ch.append([])
        elif t[0]=='{': st.append(cur)
        elif t[0]=='}': st.pop()
        elif t[0]=='OFFSET': Of[cur]=[float(x) for x in t[1:4]]
        elif t[0]=='CHANNELS': Ch[cur]=t[2:]
    n=int(L[i+1].split()[1]); ft=float(L[i+2].split()[2]); D=np.array([[float(x) for x in l.split()] for l in L[i+3:i+3+n]])
    k=0; R=np.tile(np.eye(3),(len(D),len(N),1,1)); T=np.zeros((len(D),3))
    for j,c in enumerate(Ch):
        for q in c:
            if q.endswith('position'): T[:,'XYZ'.index(q[0])]=D[:,k]
            else: R[:,j]=R[:,j]@rot(q[0],D[:,k])
            k+=1
    return N,Pa,np.array(Of),R,T,ft
def fk(N,Pa,Of,R,T):
    G=np.zeros_like(R); X=np.zeros(R.shape[:2]+(3,))
    for j,p in enumerate(Pa):
        if p<0: G[:,j]=R[:,j]; X[:,j]=T+Of[j]
        else: G[:,j]=G[:,p]@R[:,j]; X[:,j]=X[:,p]+np.einsum('fab,b->fa',G[:,p],Of[j])
    return G,X
