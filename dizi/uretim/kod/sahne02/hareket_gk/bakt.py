"""bakt.py : foy / film. python3 bakt.py foy P01,P02.. n cikti.jpg | film cikti.mp4 | kare 1,2,3 cikti.jpg"""
import sys; from sahne import *; from PIL import Image,ImageDraw
GB=[(589,-.35,6.9,0),(661,-.35,6.7,0),(704,-.35,6.05,0),(842,-.35,6.05,0),(856,-.35,5.95,0),(876,-.3,4.8,0),(892,-.3,4.6,0),(986,-.3,4.6,0),(1007,-.3,4.6,0),(1020,-.28,4.0,0),(1082,-.28,4,0),(1118,-.1,1.6,0),(1130,-.1,.2,0),(1136,-.1,-1.2,.36),(1143,-.02,-2.3,0),(1213,-.05,-2.45,0),(1228,-.05,-2.6,0),(1250,-.05,-3.5,0),(1276,-.08,-4.3,0),(1348,-.1,-6.0,0),(1392,-.1,-6.45,0),(1534,-.1,-6.38,0),(1556,-.2,-5.7,-1)]
def goblin(f):
    if f<589: return None
    x,y,z=[np.interp(f,[g[0] for g in GB],[g[i] for g in GB]) for i in(1,2,3)]; rk=(85,120,60)
    if f>1540 or z<-.5: return kutle([((x,y,.14),(x,y+.45,.16)),((x,y+.62,.15),(x,y+.66,.15)),((x-.1,y,.1),(x-.15,y-.6,.1)),((x+.1,y,.1),(x+.15,y-.6,.1))],[.13,.12,.06,.06],rk)
    b=[((x,y,.62+z),(x,y-.12,.95+z)),((x,y-.22,1.2+z),(x,y-.22,1.2+z)),((x-.13,y,.5+z),(x-.28,y+.02,.06+z)),((x+.13,y,.5+z),(x+.28,y+.02,.06+z))]; r=[.13,.12,.06,.06]
    bc=(.12,-3.03,.25) if 1143<f<1213 else None
    if bc: b+=[((x,y-.12,.95),bc),((.117,-3.03,0),(.13,-2.99,.28))]; r+=[.045,.012]
    return kutle(b,r,rk)
def ciz(f,c,D,X,w,h,ss=2,yaz=True):
    i=at(f); V=deri(D[i],X[i],{k:(c['ayk'+k][0][i],c['ayk'+k][1][i]) for k in'LR'}); k=kamera(f); im=Image.fromarray(resim(V,k,w,h,goblin(f),ss)); d=ImageDraw.Draw(im)
    if yaz: d.text((3,2),f"{k[3]['no']} {f}",fill=(0,0,0))
    return im,V
if __name__=='__main__':
    c,D,X=kur(); m=sys.argv[1]
    if m=='foy':
        pl=sys.argv[2].split(','); n=int(sys.argv[3]); w=int(sys.argv[5]) if len(sys.argv)>5 else 240; A=Image.new('RGB',(w*n,w//2*len(pl)))
        for r,p in enumerate(pl):
            k=[q for q in KAM if q['no']==p][0]
            for j,f in enumerate(np.linspace(k['b'],k['s'],n).round().astype(int)): A.paste(ciz(int(f),c,D,X,w,w//2)[0],(j*w,r*w//2))
        A.save(sys.argv[4],quality=88)
    elif m=='yan': # sabit yan kamera: f listesi, cikti
        fs=[int(x) for x in sys.argv[2].split(',')]; n=6; w=320; A=Image.new('RGB',(w*n,w//2*-(-len(fs)//n)))
        for j,f in enumerate(fs):
            i=at(f); V=deri(D[i],X[i],{k:(c['ayk'+k][0][i],c['ayk'+k][1][i]) for k in'LR'}); g=X[i,0]*[1,1,0]+[0,0,.45 if X[i,0,2]<.4 else .7]; o=g+np.array([2.6,.5,.35]); fw=nr(g-o); rr=nr(np.cross(fw,[0,0,1.])); im=Image.fromarray(resim(V,(o,np.stack([rr,np.cross(rr,fw),fw]),30,0),w,w//2,goblin(f))); ImageDraw.Draw(im).text((3,2),str(f),fill=(0,0,0)); A.paste(im,(j%n*w,j//n*w//2))
        A.save(sys.argv[3],quality=88)
    elif m=='kare':
        fs=[int(x) for x in sys.argv[2].split(',')]; n=3; w=640; A=Image.new('RGB',(w*n,w//2*-(-len(fs)//n)))
        for j,f in enumerate(fs): A.paste(ciz(f,c,D,X,w,w//2)[0],(j%n*w,j//n*w//2))
        A.save(sys.argv[3],quality=88)
    elif m=='film':
        import subprocess; w,h=640,320; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-crf','21','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
        for f in range(1,1719): p.stdin.write(ciz(f,c,D,X,w,h)[0].tobytes())
        p.stdin.close();p.wait()
