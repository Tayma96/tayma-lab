# do planted feet slide? speed of a foot joint (mm/frame) while its height is near its lowest
import hareket as hk,numpy as np
for ad,(fn,sc) in hk.OYUNCU.items():
    for a,b in ((1,44),(45,100),(101,158),(159,240)):
        if ad=='P3' and a>44: continue
        for s in('Left','Right'):
            q=np.array([fn(f)[0].j(s+'ToeBase')*sc for f in range(a,b+1)]); z=q[:,2]; v=np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1)*1000; pl=(z[1:]<z.min()+.006)&(z[:-1]<z.min()+.006); print(ad,a,s,'planted',pl.sum(),'median',round(float(np.median(v[pl])),1) if pl.any() else '-','p90',round(float(np.percentile(v[pl],90)),1) if pl.any() else '-','at',(np.nonzero(pl&(v>8))[0]+a).tolist()[:14])
