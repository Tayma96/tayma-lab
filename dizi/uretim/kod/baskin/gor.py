"""fast flat-shaded previews for blocking (no Blender): painter's algorithm on reduced meshes"""
import numpy as np; from PIL import Image, ImageDraw; import kemik as k
hs=k.W[:,[i for i,b in enumerate(k.BN) if 'Hand' in b]].sum(1)>.5; cell=np.where(hs,.009,np.where(k.CO[:,2]>1.55,.014,.026)); dom=k.W.argmax(1)
key=np.c_[np.round(k.CO/cell[:,None]).astype(int),dom]; _,rep,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); t=inv[k.TRI]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; LT=np.unique(np.sort(t,1),axis=0,return_index=True)[1]; LT=t[LT]; LV=rep
def govde(P,s=1.): return P.skin(sel=LV)*s,LT
BOX=np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])
def kutu(lo,hi,n=1):
    lo,hi=np.array(lo,float),np.array(hi,float); g=[np.linspace(0,1,2) for _ in 'xyz']; v=np.array([[x,y,z] for x in (0,1) for y in (0,1) for z in (0,1)])*(hi-lo)+lo; return v,BOX
ODA=[(kutu((-2.1,-2.6,-.02),(2.1,2,0)),(.35,.3,.26)),(kutu((-.55,-.95,.71),(.55,-.2,.74)),(.45,.35,.25))]+[(kutu((x-.025,y-.025,0),(x+.025,y+.025,.71)),(.4,.3,.22)) for x in(-.5,.5) for y in(-.9,-.25)]+[(kutu((-2.1,-.48,0),(-1.24,1.29,.42)),(.3,.35,.45)),(kutu((1.62,.7,0),(2.05,1.7,.64)),(.5,.4,.3)),(kutu((1.42,-.13,0),(1.81,.38,.16)),(.5,.4,.3)),(kutu((-.24,-1.55,.41),(.24,-1.12,.45)),(.4,.3,.2)),(kutu((-.24,-1.67,.45),(.24,-1.6,.96)),(.4,.3,.2)),(kutu((-1.7,-2.65,0),(-1.62,-2.55,2.1)),(.8,.8,.8)),(kutu((-.78,-2.65,0),(-.7,-2.55,2.1)),(.8,.8,.8)),(kutu((-1.7,-2.65,2.05),(-.7,-2.55,2.15)),(.8,.8,.8))]
def cek(M,pos,tgt,lens,w=480,h=240,roll=0,yaz=None):
    f=k.nrm(np.array(tgt,float)-pos); r=k.nrm(np.cross(f,[0,0,1])); u=np.cross(r,f)
    if roll: c,s=np.cos(np.radians(roll)),np.sin(np.radians(roll)); r,u=r*c+u*s,u*c-r*s
    fk=lens/36*w; T=[];Zz=[];C=[]
    for (v,t),col in M:
        q=v-np.array(pos,float); z=q@f; X=np.stack([(q@r)/np.maximum(z,.02)*fk+w/2,h/2-(q@u)/np.maximum(z,.02)*fk],1); ok=(z[t]>.03).all(1); t=t[ok]
        if not len(t): continue
        a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; n=np.cross(b-a,c-a); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); sh=.3+.7*np.abs(n@k.nrm(-f+.7*u-.4*r)); T.append(X[t]);Zz.append(z[t].mean(1)+(0.4 if len(v)==8 else 0)*0);C.append(np.array(col)*sh[:,None])
    im=Image.new('RGB',(w,h),(20,22,26)); d=ImageDraw.Draw(im)
    if T:
        T=np.concatenate(T);Zz=np.concatenate(Zz);C=(np.concatenate(C).clip(0,1)**.8*255).astype(int); vis=(T[...,0].max(1)>0)&(T[...,0].min(1)<w)&(T[...,1].max(1)>0)&(T[...,1].min(1)<h)
        for i in np.argsort(-Zz):
            if vis[i]: d.polygon([tuple(p) for p in T[i]],fill=tuple(C[i]))
    if yaz: d.text((4,2),str(yaz),fill=(255,255,0))
    return im
def sayfa(ims,cols,path):
    w,h=ims[0].size; S=Image.new('RGB',(w*cols,h*-(-len(ims)//cols)))
    for i,x in enumerate(ims): S.paste(x,(i%cols*w,i//cols*h))
    S.save(path,quality=85)
