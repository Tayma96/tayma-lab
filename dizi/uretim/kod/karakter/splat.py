import numpy as np
from PIL import Image
rng=np.random.default_rng(0)
def nr(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Scene:
    def __init__(s): s.P=[];s.N=[];s.C=[]
    def mesh(s,v,t,col,dens=6e6):
        a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; n=np.cross(b-a,c-a); A=np.linalg.norm(n,axis=1)/2; k=rng.poisson(A*dens); i=np.repeat(np.arange(len(t)),k); r=rng.random((len(i),2)); q=np.sqrt(r[:,:1]); w=np.c_[1-q,q*(1-r[:,1:]),q*r[:,1:]]
        vn=np.zeros_like(v); [np.add.at(vn,t[:,j],n) for j in range(3)]; vn=nr(vn); nn=nr(vn[t[i,0]]*w[:,:1]+vn[t[i,1]]*w[:,1:2]+vn[t[i,2]]*w[:,2:]); s.P.append(a[i]*w[:,:1]+b[i]*w[:,1:2]+c[i]*w[:,2:]); s.N.append(nn); s.C.append(np.broadcast_to(np.array(col,float) if np.ndim(col)==1 else np.asarray(col)[t[i,0]],(len(i),3)))
    def box(s,lo,hi,col):
        lo,hi=map(np.array,(lo,hi)); v=np.array([[x,y,z] for x in (0,1) for y in (0,1) for z in (0,1)])*(hi-lo)+lo; t=np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]); s.mesh(v,t,col,3e6)
    def cyl(s,x,y,z0,z1,r,col):
        a=np.linspace(0,2*np.pi,49)[:-1]; v=np.r_[np.c_[x+r*np.cos(a),y+r*np.sin(a),0*a+z0],np.c_[x+r*np.cos(a),y+r*np.sin(a),0*a+z1],[[x,y,z1]]]; t=[(i,(i+1)%48,48+i) for i in range(48)]+[((i+1)%48,48+(i+1)%48,48+i) for i in range(48)]+[(48+i,48+(i+1)%48,96) for i in range(48)]; s.mesh(v,np.array(t),col,8e6)
    def shot(s,pos,tgt,lens,w=480,h=360):
        P,N,C=map(np.concatenate,(s.P,s.N,s.C)); f=nr(np.array(tgt,float)-pos); r=nr(np.cross(f,[0,0,1])); u=np.cross(r,f); q=P-np.array(pos,float); z=q@f; k=lens/36*w; X=(q@r/z*k+w/2); Y=(h/2-q@u/z*k); ok=(z>.02)&(X>=0)&(X<w)&(Y>=0)&(Y<h); X,Y,z,N,C=X[ok].astype(int),Y[ok].astype(int),z[ok],N[ok],C[ok]
        o=np.argsort(-z); idx=np.full(w*h,-1); idx[(Y*w+X)[o]]=o; im=np.full((w*h,3),.12); g=idx>=0; i=idx[g]; L=nr(np.array([.5,-.5,.7])); vd=-f; d=np.abs(N[i]@vd); sh=.25+.55*np.clip(N[i]@(nr(vd+.6*u-.5*r)),0,1)+.2*d; im[g]=C[i]*sh[:,None]
        return Image.fromarray((np.clip(im,0,1)**.7*255).astype(np.uint8).reshape(h,w,3))
def sheet(ims,cols,path):
    w,h=ims[0].size; S=Image.new('RGB',(w*cols,h*-(-len(ims)//cols)))
    for i,x in enumerate(ims): S.paste(x,(i%cols*w,i//cols*h))
    S.save(path,quality=88)
