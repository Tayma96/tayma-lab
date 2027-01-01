from sahne import *; from scipy.spatial import cKDTree
c,D,X=kur(); F=Q['F'][Q['K']==0]; n=8001; w=WW[:n].argmax(1); nm=np.array(N)[w]
def grup(s): return np.array([any(k in a for k in s) for a in nm])
el_={k:grup([('Left' if k=='L' else 'Right')+'Hand']) for k in'LR'}; fo={k:grup([('Left' if k=='L' else 'Right')+'ForeArm']) for k in'LR'}; bas=grup(['Head','Neck'])&~grup(['zz']); gov=grup(['Hips','Spine']); bac={k:grup([('Left' if k=='L' else 'Right')+q for q in('UpLeg','Leg')]) for k in'LR'}; bac={k:np.array([a in(('Left' if k=='L' else 'Right')+'UpLeg',('Left' if k=='L' else 'Right')+'Leg') for a in nm]) for k in'LR'}
cift=[('el L-bas',el_['L'],bas),('el R-bas',el_['R'],bas),('el L-govde',el_['L'],gov),('el R-govde',el_['R'],gov),('onkol L-govde',fo['L'],gov),('onkol R-govde',fo['R'],gov),('onkol L-bas',fo['L'],bas),('onkol R-bas',fo['R'],bas),('el L-el R',el_['L'],el_['R']),('bacak L-R',bac['L'],bac['R']),('el L-bacak',el_['L'],bac['L']|bac['R']),('el R-bacak',el_['R'],bac['L']|bac['R'])]; R={a[0]:[] for a in cift}
for q in range(0,NF,3):
    V=deri(D[q],X[q])[:n]; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); vn=np.zeros((n,3)); [np.add.at(vn,F[:,k],fn) for k in range(3)]; vn=nr(vn)
    for a,g,h in cift:
        A=V[g];B=V[h]; 
        if np.linalg.norm(A.mean(0)-B.mean(0))>.9: continue
        t=cKDTree(B); d,i=t.query(A,distance_upper_bound=.05); ok=d<.05
        if not ok.any(): continue
        dp=((A[ok]-B[i[ok]])*vn[h][i[ok]]).sum(1); ok2=dp<-.006
        if ok2.sum()>3: R[a].append((int(T[q]),round(-1000*dp.min())))
for a,r in R.items():
    if r:
        g=np.split(np.arange(len(r)),np.flatnonzero(np.diff([x[0] for x in r])>4)+1); print(a,[(r[x[0]][0],r[x[-1]][0],max(r[j][1] for j in x)) for x in g])
