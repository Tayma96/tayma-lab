"""ciz.py -- OUTDIR first-last-step[,first-last-step...] W H SPP : renders baskin.blend, picture number = shot frame"""
import bpy,sys,os,time
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path.insert(0,S+'/s1'); import common as c
A=sys.argv[sys.argv.index('--')+1:]; out,lst,W,H,Nn=A[0],A[1],*map(int,A[2:5]); bl=A[5] if len(A)>5 else 'baskin.blend'
bpy.ops.wm.open_mainfile(filepath=S+'/s1/baskin/'+bl); sc=bpy.context.scene; r=sc.render; y=sc.cycles; r.engine='CYCLES'; r.use_persistent_data=W<900; y.device='GPU' if c.gpu() else 'CPU'; y.denoising_use_gpu=y.device=='GPU'; y.samples=Nn; r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; r.use_border=False; y.use_denoising=True; y.max_bounces=6; y.transparent_max_bounces=20; y.use_adaptive_sampling=True; y.adaptive_threshold=.03; r.motion_blur_shutter=.5; r.image_settings.file_format='PNG'
def yas(tavan=.30):      # the tear showed black spots: Fresnel turned into a full mirror of the dark room on faces seen from behind.  Use the view angle alone, capped
    m=bpy.data.materials['Gozyasi Su']; t=m.node_tree; N={n.bl_idname:n for n in t.nodes}; mx=N['ShaderNodeMixShader']; lw=t.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.35; mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.045; mr.inputs['To Max'].default_value=tavan
    t.links.new(lw.outputs['Facing'],mr.inputs['Value']); t.links.new(mr.outputs[0],mx.inputs[0]); N['ShaderNodeBsdfTransparent'].inputs[0].default_value=(.97,.965,.96,1)
yas()
if os.environ.get('KIRP'): r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,os.environ['KIRP'].split(','))
D=S+'/s1/baskin/'+out; os.makedirs(D,exist_ok=True); mk=sorted(sc.timeline_markers,key=lambda m:m.frame); hizli=W>=900
KIM={'Kazak':(1,44),'Kazak_A':(45,100),'Kazak_B':(101,158),'Kazak_4':(159,240),'P3':(1,44),'P2':(1,130),'P2b':(159,240),'Kiymik':(1,44),'Toz Kapi':(1,60),'Toz Yer':(101,240),'Cam':(101,240),'Viski Damla':(101,240),'Kelepce':(110,240),'Gozyasi Damla':(159,240)}; durum={}
def sahnele(f):          # objects a shot never shows are switched off completely: much less to update per frame
    for o in bpy.data.objects:
        n=o.name; v=None
        if n in ('Kazak','Kazak_A','Kazak_B','Kazak_4','Toz Kapi','Toz Yer','Gozyasi Damla'): a,b=KIM[n]; v=a<=f<=b
        elif n.startswith('P3_') or n in('Fener P3','Isin P3'): v=f<=44
        elif n.startswith('P2_') and o.type=='MESH': v=not 131<=f<=158
        elif n.startswith('Kiymik'): v=f<=44
        elif n.startswith(('Cam ','Viski Damla')): v=f>=101
        elif n.startswith('Kelepce'): v=f>=110
        elif o.type=='CURVES' and n=='Sakal': v=f>=45
        if v is not None and durum.get(n)!=v: o.hide_viewport=not v; durum[n]=v
for t in lst.split(','):
    q=[int(x) for x in t.split('-')]; a,b,st=(q+[q[0]])[:2]+[q[2] if len(q)>2 else 1] if len(q)>1 else (q[0],q[0],1)
    for f in range(a,b+1,st):
        p=f'{D}/f_{f:04d}.png'
        if hizli and os.path.exists(p): continue
        sf=f+240; sahnele(f); sc.camera=[m.camera for m in mk if m.frame<=sf][-1]; r.use_motion_blur=hizli and f<=158; t0=time.time(); sc.frame_set(sf); r.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('KARE',f,round(time.time()-t0,1),flush=True)
print('CIZIM BITTI',flush=True)
