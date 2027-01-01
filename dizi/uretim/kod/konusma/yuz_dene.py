"""yuz_dene.py -- old|new first last step SIZE SPP : the wish line on the face alone, speech channels replaced by one of the two tools"""
import bpy,sys,os,json,math
import numpy as np; from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path[:0]=[S+'/s1',S+'/s1/acilis',S+'/s1/acilis/g',S+'/s2/konusma']; import common as c, konus, konus2; from yuz import Track
A=sys.argv[sys.argv.index('--')+1:]; kind=A[0]; a,b,st,W,N=map(int,A[1:6])
bpy.ops.wm.open_mainfile(filepath=S+'/s1/acilis/g/gokturk.blend'); sc=bpy.context.scene; W0=json.load(open(S+'/s1/acilis/sozler.json'))['dilek']
T=Track(); (konus if kind=='old' else konus2).konus(T,W0,g=.9); ch=sorted(T.channels()); nk=0
for k in bpy.data.shape_keys:
    act=k.animation_data and k.animation_data.action
    for n in ch:
        kb=k.key_blocks.get(n)
        if not kb: continue
        if act:
            for l in act.layers:
                for s in l.strips:
                    for g in s.channelbags:
                        for fc in [f for f in g.fcurves if f.data_path==f'key_blocks["{n}"].value']: g.fcurves.remove(fc)
        for f in range(108,182): kb.value=max(0,T.at(n,f)); kb.keyframe_insert('value',frame=f)
        nk+=1
print('kanal',nk,'eksik',[n for n in ch if not any(k.key_blocks.get(n) for k in bpy.data.shape_keys)])
sc.frame_set(140); dg=bpy.context.evaluated_depsgraph_get()
def mid(n):
    e=bpy.data.objects[n].evaluated_get(dg); m=e.to_mesh(); q=np.array([e.matrix_world@v.co for v in m.vertices]); return Vector(q.mean(0))
E=(mid('Goz_sag')+mid('Goz_sol'))/2; D=mid('Disler'); K=mid('Kafa'); H=(E+D)/2; fw=(H-K); fw.z=0; fw.normalize(); sd=Vector((-fw.y,fw.x,0)); print('goz',E,'dis',D,'yon',fw)
aim=H; cam=bpy.data.objects.new('K',bpy.data.cameras.new('K')); sc.collection.objects.link(cam); cam.location=aim+fw*.95+sd*.22+Vector((0,0,-.03)); cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=90; sc.camera=cam
for loc,e,sz in (((-.9,-1.1,.5),16,.5),((1.,-.7,.2),5,.6),((.5,.9,.7),14,.4)):
    l=bpy.data.lights.new('L','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('L',l); sc.collection.objects.link(o); o.location=H-fw*loc[1]+sd*loc[0]+Vector((0,0,loc[2])); o.rotation_euler=(aim-o.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.03,.035,.045,1)
r=sc.render; y=sc.cycles; r.engine='CYCLES'; y.device='GPU' if c.gpu() else 'CPU'; r.use_persistent_data=True; y.samples=N; y.use_denoising=True; r.resolution_x=r.resolution_y=W; r.resolution_percentage=100; r.use_border=False; r.use_motion_blur=False; sc.view_settings.view_transform='AgX'; r.image_settings.file_format='JPEG'
for f in range(a,b+1,st): sc.frame_set(f); r.filepath=f'{S}/s2/konusma/{kind}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
print('BITTI')
