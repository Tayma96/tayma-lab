from sahne import *; from scipy.spatial import cKDTree
F=Q['F'][Q['K']==0]; n=8001; w=WW[:n].argmax(1); nm=np.array(N)[w]
def grup(s): return np.array([any(k in a for k in s) for a in nm])
el_={k:grup([('Left' if k=='L' else 'Right')+'Hand']) for k in'LR'}; fo={k:grup([('Left' if k=='L' else 'Right')+'ForeArm']) for k in'LR'}; bas=grup(['Head','Neck'])&~grup(['zz']); gov=grup(['Hips','Spine']); bac={k:grup([('Left' if k=='L' else 'Right')+q for q in('UpLeg','Leg')]) for k in'LR'}; bac={k:np.array([a in(('Left' if k=='L' else 'Right')+'UpLeg',('Left' if k=='L' else 'Right')+'Leg') for a in nm]) for k in'LR'}

from scipy.ndimage import maximum_filter1d
IT={k:np.zeros((NF,3)) for k in'LR'}; np.savez(H+'it.npz',**IT)
for tur in range(5):
    c,D,X=kur(); top={k:np.zeros((NF,3)) for k in'LR'}; say=0
    for q in range(0,NF,2):
        V=deri(D[q],X[q])[:n]; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); vn=np.zeros((n,3)); [np.add.at(vn,F[:,k],fn) for k in range(3)]; vn=nr(vn); h=bas|gov|bac['L']|bac['R']; t=cKDTree(V[h]); B=V[h]; Bn=vn[h]
        for k in'LR':
            g=el_[k]; A=V[g]; d,i=t.query(A,distance_upper_bound=.07); ok=d<.07
            if not ok.any(): continue
            dp=((A[ok]-B[i[ok]])*Bn[i[ok]]).sum(1); bad=dp<.004
            if bad.sum()<3: continue
            j=np.argsort(dp)[:max(3,int(bad.sum()*.3))]; yn=nr(Bn[i[ok]][j].mean(0)); der=max(0,.006-np.sort(dp)[2]); say=max(say,der); top[k][q]=yn*der*.9
    print('tur',tur,'en derin mm',round(1000*say),{k:int((np.linalg.norm(top[k],axis=1)>.008).sum()) for k in'LR'})
    for k in'LR':
        t_=top[k]; t_[1:-1:2]=(t_[:-2:2]+t_[2::2])/2; IT[k]+=yum(t_,1.3)*1.15; b_=np.linalg.norm(IT[k],axis=1,keepdims=True); IT[k]*=np.minimum(1,.09/np.maximum(b_,1e-6))
    np.savez(H+'it.npz',**IT)
