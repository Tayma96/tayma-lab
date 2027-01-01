"""ciz.py -- BLEND OUTDIR first last step W H SPP BLUR : renders an opening shot with the scene kept in memory; skips finished frames"""
import bpy,sys,os,time
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); import common as c
A=sys.argv[sys.argv.index('--')+1:]; bl,out=A[:2]; a,b,st,W,H,N,mb=map(int,A[2:9])
bpy.ops.wm.open_mainfile(filepath=f'{S}/s1/acilis/{bl}'); sc=bpy.context.scene; r=sc.render; y=sc.cycles
r.engine='CYCLES'; r.use_persistent_data=True; y.device='GPU' if c.gpu() else 'CPU'; y.denoising_use_gpu=y.device=='GPU'; y.use_denoising=True; y.samples=N; y.use_adaptive_sampling=True; y.adaptive_threshold=.03
r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; r.use_border=False; r.use_motion_blur=bool(mb); r.image_settings.file_format='PNG'; D=f'{S}/s1/acilis/{out}'; os.makedirs(D,exist_ok=True)
if bl=='sahne3.blend':      # below or behind the frame in the close-up
    for n in ('Esofman','Coraplar','Sandalye Camasir','Havlu','Sandalye Bos'):
        o=bpy.data.objects.get(n)
        if o: o.hide_render=o.hide_viewport=True
for f in range(a,b+1,st):
    p=f'{D}/f_{f:04d}.png'
    if os.path.exists(p): continue
    if sc.timeline_markers: sc.camera=[m.camera for m in sorted(sc.timeline_markers,key=lambda m:m.frame) if m.frame<=f][-1]
    t=time.time(); sc.frame_set(f); t1=time.time(); r.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('KARE',f,round(t1-t,1),round(time.time()-t1,1),flush=True)
print('CIZIM BITTI',flush=True)
