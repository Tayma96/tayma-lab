"""anim.py -- first last step w h spp : renders sahne.blend into s1/video/f_%04d.png, skips finished frames"""
import bpy, sys, os, time
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); import common as c
bpy.ops.wm.open_mainfile(filepath=S+'/s1/sahne.blend'); sc=bpy.context.scene; a,b,st,W,H,N=map(int,sys.argv[sys.argv.index('--')+1:][:6])
D=S+'/s1/video'; os.makedirs(D,exist_ok=True); r=sc.render; r.use_persistent_data=True; y=sc.cycles; C,G=(bpy.data.objects['Kamera '+k] for k in 'CG')
y.device='GPU' if c.gpu() else 'CPU'; y.denoising_use_gpu=y.device=='GPU'; y.samples=N; r.resolution_x=W; r.resolution_y=H; y.max_bounces=6; y.transparent_max_bounces=16
for f in range(a,b+1,st):
    p=f'{D}/f_{f:04d}.png'
    if os.path.exists(p): continue
    t=time.time(); r.use_motion_blur=f>=216 or 186<=f<=198; sc.camera=C if f<85 else G; sc.frame_set(f); t1=time.time(); r.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('KARE',f,'hazirlik',round(t1-t,1),'cizim',round(time.time()-t1,1),flush=True)
print('ANIM BITTI',flush=True)
