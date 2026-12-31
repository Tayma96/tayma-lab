# ciz.py -- BLEND(goz|bozkir) OUTDIR PREFIX first last step w h spp : linear EXR frames, skips finished ones, then packs a tar
import bpy,sys,os,time,json,tarfile,glob
S='/tmp/claude-0/s/112814600807/scratchpad'; G=S+'/s1/gecis/'; sys.path.insert(0,S+'/s1'); import common as c
n,D,P=sys.argv[sys.argv.index('--')+1:][:3]; a,b,st,W,H,N=map(int,sys.argv[sys.argv.index('--')+4:][:6]); bpy.ops.wm.open_mainfile(filepath=G+n+'.blend'); sc=bpy.context.scene; D=G+D; os.makedirs(D,exist_ok=True)
r=sc.render; y=sc.cycles; r.engine='CYCLES'; r.use_persistent_data=True; y.device='GPU' if c.gpu() else 'CPU'; y.denoising_use_gpu=True; y.use_denoising=True; y.denoiser='OPENIMAGEDENOISE'; y.samples=N; y.use_adaptive_sampling=True; y.adaptive_threshold=.02; r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; r.use_border=False; r.film_transparent=n=='bozkir'; r.use_motion_blur=False
if n=='bozkir': y.max_bounces=5; y.transparent_max_bounces=8
i=r.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='ZIP'; K={}
for f in range(a,b+1):
    sc.frame_set(f); K[f]=[list(x) for x in sc.camera.matrix_world]
    if (f-a)%st: continue
    p=f'{D}/{P}_{f:04d}.exr'
    if os.path.exists(p) and '--yeni' not in sys.argv: continue
    t=time.time(); r.filepath=p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('KARE',f,round(time.time()-t,1),flush=True)
json.dump(K,open(f'{G}kam_{n}.json','w')); t=tarfile.open(f'{G}{n}.tar','w'); [t.add(p,os.path.basename(p)) for p in sorted(glob.glob(f'{D}/{P}_????.exr'))]; t.close(); print('CIZ BITTI')
