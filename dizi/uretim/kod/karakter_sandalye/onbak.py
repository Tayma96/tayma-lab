import numpy as np,json,sys; from PIL import Image,ImageDraw
D='/tmp/claude-0/s/112814600807/scratchpad/s1/acilis/g2/'; tri=np.load(D+'_rig.npz')['tri']; e=json.load(open(D+'esya.json')); W=300; r=np.random.default_rng(0)
def nr(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def box(lo,hi,n=9000):
    lo,hi=np.array(lo),np.array(hi); s=hi-lo; A=np.array([s[1]*s[2],s[0]*s[2],s[0]*s[1]]); a=r.choice(3,n,p=A/A.sum()); p=lo+s*r.random((n,3)); N=np.zeros((n,3)); d=r.integers(0,2,n); p[np.arange(n),a]=np.where(d,hi[a],lo[a]); N[np.arange(n),a]=d*2-1; return p,N
def shot(L,pos,tgt,lens):
    pos=np.array(pos,float); f=nr(np.array(tgt,float)-pos); R=nr(np.cross(f,[0,0,1])); u=np.cross(R,f); im=np.full((W*W,3),30.); zb=np.full(W*W,1e9)
    for (P,N),c in L:
        q=P-pos; z=q@f; k=lens/36*W; X=(q@R/z*k+W/2).astype(int); Y=(W/2-q@u/z*k).astype(int); sh=.3+.7*np.clip(N@nr(np.array([-.4,-.6,.7])),0,1)
        for dx in (0,1):
            for dy in (0,1):
                x,y=X+dx,Y+dy; g=(z>.1)&(x>=0)&(x<W)&(y>=0)&(y<W); i=y[g]*W+x[g]; o=np.argsort(-z[g]); i=i[o]; zz=z[g][o]; m=zz<zb[i]+.004; im[i[m]]=(np.array(c)*sh[g][o][m,None])*255; zb[i[m]]=np.minimum(zb[i[m]],zz[m])
    return Image.fromarray(im.clip(0,255).astype(np.uint8).reshape(W,W,3))
FF=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else (1,14,30,42,52,68,82,96,112,150,200,236,256,257,268,276,284,292,304,330); out=[]
for f in FF:
    v=np.load(D+f'_v{f}.npy').astype(float); n=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]]); vn=np.zeros_like(v)
    for j in range(3):
        for q in range(3): vn[:,q]+=np.bincount(tri[:,j],n[:,q],len(v))
    y=e['sandalye'][f-1]; g=np.array(e['bardak'][f-1]); K=(.35,.75,.55); c=v[tri].mean(1)
    L=[((np.r_[v,c],np.r_[nr(vn),nr(n)]),(.95,.7,.55)),(box((-.55,-.95,.71),(.55,-.20,.74),30000),(.45,.55,.8)),(box((-.21,y-.237,.41),(.21,y+.234,.45)),K),(box((-.19,y+.274,.45),(.18,y+.302,.964)),K),(box(g-[.036,.036,0],g+[.036,.036,.09],4000),(1,.85,.2))]+[(box((a-.02,b-.02,0),(a+.02,b+.02,.41),1500),K) for a in(-.18,.18) for b in(y-.2,y+.26)]
    a=shot(L,(-1.3,-2.6,1.25),(.4,0,.80),38) if f<100 else shot(L,(-.5,-2.2,1.3),(0,.3,.85),50); b=shot(L,(-2.6,.2,1.1),(.2,.2,.80),38) if f>=100 else shot(L,(.5,.0,4.2),(.5,.02,0),42)
    m=Image.new('RGB',(W,2*W)); m.paste(a,(0,0)); m.paste(b,(0,W)); ImageDraw.Draw(m).text((5,5),str(f),fill='white'); out.append(m)
S=Image.new('RGB',(W*7,2*W*-(-len(out)//7)))
for i,x in enumerate(out): S.paste(x,(i%7*W,i//7*2*W))
S.save(D+'on.jpg',quality=88)
