# kurgu.py OUT.mp4 SOUND.wav [--parca A,B,..]: joins the finished frames of the opening in order, 960x480, 24 fps; refuses to build if any frame is missing or broken
import sys,os,subprocess
from PIL import Image
S='/tmp/claude-0/s/112814600807/scratchpad/s1/'
WIDE,CLOSE='crop=796:398:8:92,','crop=960:480:0:16,'
P=[('A','acilis/o1',1,234,''),('B','acilis/o2',1,340,''),('G','KORUNAN/video',1,84,WIDE),('Y','acilis/o3',1,216,''),('K','KORUNAN/video',118,240,CLOSE),('R','baskin/video',1,240,''),('T','gecis/video',1,288,'')]
out,snd=sys.argv[1:3]; sec=sys.argv[4].split(',') if '--parca' in sys.argv else [p[0] for p in P]
use=[p for p in P if p[0] in sec]; bad=[]
for k,d,a,b,c in use:
    for f in range(a,b+1):
        p=f'{S}{d}/f_{f:04d}.png'
        try: im=Image.open(p); im.load(); assert im.size==((960,540) if 'KORUNAN' in d else (960,480)),im.size
        except Exception as e: bad.append((k,f,type(e).__name__))
if bad: print('EKSIK',len(bad),{k:[x[1] for x in bad if x[0]==k][:5] for k in sec}); sys.exit(1)
a=[]; fl=''; t0=0; start=0
for p in P:
    if p[0]==use[0][0]: start=t0
    t0+=(p[3]-p[2]+1)/24
n=sum(p[3]-p[2]+1 for p in use)
for i,(k,d,x,y,c) in enumerate(use):
    a+=['-framerate','24','-start_number',str(x),'-t',str((y-x+1)/24),'-i',f'{S}{d}/f_%04d.png']; fl+=f'[{i}:v]trim=end_frame={y-x+1},{c}scale=1920:960:flags=lanczos,setsar=1,format=yuv420p[v{i}];'
fl+=''.join(f'[v{i}]' for i in range(len(use)))+f'concat=n={len(use)}:v=1:a=0[v]'
subprocess.run(['ffmpeg','-v','error','-y',*a,'-ss',str(start),'-t',str(n/24),'-i',snd,'-filter_complex',fl,'-map','[v]','-map',f'{len(use)}:a','-frames:v',str(n),'-c:v','libx264','-crf','16','-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
print('FILM',out,n,'kare',round(n/24,2),'sn')
