"""Merge everything -> sahne.blend, optional stills.  birles.py -- [frame:w:h:spp ...]"""
import bpy, sys, os, math, random; from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path[:0]=[S+'/s1',S+'/s1/masa']; import common as c, mum
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=24; sc.frame_start=1; sc.frame_end=216
c.append(S+'/s1/oda/oda.blend','ODA'); c.append(S+'/s1/masa/masa.blend','MASA')
G=S+'/s1/acilis/g/gokturk.blend'; HERO='--bos' not in sys.argv and os.path.exists(G)
if HERO:
    c.append(G,'GOKTURK'); O=bpy.data.objects
    q=O['Bardak'].constraints.new('COPY_LOCATION'); q.target=O['Bardak_takip']
    s=O['Sandalye Gokturk']; P=[s.matrix_world@v.co for v in s.data.vertices]; P=[v for v in P if .40<v.z<.50]; ym=(min(v.y for v in P)+max(v.y for v in P))/2; print('SANDALYE merkez',ym,'ust',max(v.z for v in P)); s.location.y+=.13-ym
    for f in (1,100,216): sc.frame_set(f); bpy.context.view_layer.update(); print('BARDAK',f,[round(x,4) for x in O['Bardak'].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation])
    sc.frame_set(1)
else:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.03,.8)); bpy.context.object.scale=(.42,.24,.7); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11,location=(0,-.02,1.24)); bpy.context.object.scale=(.8,1,1.15)
c.light(candle=2.9,window=34); bpy.data.objects['Isik Mum'].data.temperature=2200; mum.isik(bpy.data.objects['Isik Mum'])
def key(o,p,f,v): setattr(o,p,v); o.keyframe_insert(p,frame=f)
def fc(o): return [k for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for k in b.fcurves]
# thinner smoke, whisky glass free of the cake lid in shot C
nt=bpy.data.materials['Duman'].node_tree.nodes; nt['Math.007'].operation='MULTIPLY'
for q in nt['Math.007'].inputs:
    if not q.is_linked: q.default_value=.42
nt['Translucent BSDF'].inputs['Color'].default_value=(3.2,3.3,3.4,1)
for q in('Kutu Taban','Kutu Kapak'): bpy.data.objects[q].location+=Vector((-.36,.52,-.74))   # cake box on the floor beside the table
# the candle keeps burning: from frame 170 on repeat the calm burning of 100 frames earlier; no smoke yet
def _acts():
    for coll in (bpy.data.objects,bpy.data.lights,bpy.data.shape_keys,bpy.data.materials,bpy.data.node_groups):
        for d in coll:
            for h in (d,getattr(d,'node_tree',None)):
                if h and h.animation_data and h.animation_data.action: yield h
ARM={o.name for o in bpy.data.collections['GOKTURK'].all_objects}
for h in list(_acts()):
    if h.name in ARM or h.name=='Bardak_takip' or (isinstance(h,bpy.types.Key) and h.user.name in {o.data.name for o in bpy.data.collections['GOKTURK'].all_objects if o.data}): continue
    n_=0
    for k in fc(h):
        fr=[q.co.x for q in k.keyframe_points]
        if max(fr)<186: continue
        v={f:k.evaluate(f-100) for f in range(170,219)}
        for q in reversed([q for q in k.keyframe_points if q.co.x>=170]): k.keyframe_points.remove(q)
        for f,x in v.items(): k.keyframe_points.insert(f,x)
        n_+=1
    print('MUM',type(h).__name__,h.name,n_)
for o in bpy.data.objects:
    if 'Duman' in o.name or any(m and m.name=='Duman' for m in (o.data.materials if o.type=='MESH' else ())):
        o.animation_data_clear(); o.hide_render=True; print('DUMAN gizli',o.name)
# camera: 3/4 close-up, slow drift closer; the empty chair side stays dark
c.CAMS['B']=((-.60,-1.10,1.13),(.02,-.13,1.185),52,(-.03,-.17,1.265),2.2)
C=c.cam('B'); p0=C.location.copy(); fw=C.matrix_basis.to_quaternion()@Vector((0,0,-1)); f0=C.data.dof.focus_distance
n=lambda s,f:sum(math.sin(f*a+s*b)*k for a,b,k in ((.043,1.7,.6),(.091,2.9,.3),(.21,4.1,.1)))
for f in range(1,218,4):
    u=(f-1)/215; u=u*u*(3-2*u); C.location=p0+fw*(.13*u)+Vector((n(1,f)*.0014,0,n(2,f)*.0014)); C.keyframe_insert('location',frame=f); key(C.data.dof,'focus_distance',f,f0-.13*u)
# clear salt water: mirrors the flame, bends what lies under it, throws no black shadow
SU=bpy.data.materials.new('Gozyasi Suyu'); SU.use_nodes=True; w_=SU.node_tree; w_.nodes.clear(); N_=w_.nodes.new; o_=N_('ShaderNodeOutputMaterial'); g_=N_('ShaderNodeBsdfGlass'); g_.inputs['IOR'].default_value=1.336; g_.inputs['Roughness'].default_value=.0
tr_=N_('ShaderNodeBsdfTransparent'); lp=N_('ShaderNodeLightPath'); mx=N_('ShaderNodeMixShader'); gl=N_('ShaderNodeBsdfAnisotropic'); gl.inputs['Roughness'].default_value=.12; fr_=N_('ShaderNodeFresnel'); fr_.inputs['IOR'].default_value=1.5; m2=N_('ShaderNodeMixShader')
w_.links.new(fr_.outputs[0],m2.inputs[0]); w_.links.new(g_.outputs[0],m2.inputs[1]); w_.links.new(gl.outputs[0],m2.inputs[2]); w_.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); w_.links.new(m2.outputs[0],mx.inputs[1]); w_.links.new(tr_.outputs[0],mx.inputs[2]); w_.links.new(mx.outputs[0],o_.inputs[0])
# the tear: one shape per frame, blended linearly so that motion blur works
import numpy as np
Z=np.load(S+'/s1/acilis/yas.npz'); YP=Z['P']; nf,nr,nc,_=YP.shape; id_=np.arange(nr*nc).reshape(nr,nc); qd=np.stack([id_[:-1,:-1],id_[1:,:-1],id_[1:,1:],id_[:-1,1:]],-1).reshape(-1,4)
ym=bpy.data.meshes.new('Damla'); ym.from_pydata(YP[0].reshape(-1,3).tolist(),[],qd.tolist()); ym.shade_smooth(); yo=bpy.data.objects.new('Damla',ym); sc.collection.objects.link(yo); ym.materials.append(SU); yo.shape_key_add(name='B')
for i,f in enumerate(Z['fr']):
    q=yo.shape_key_add(name=f'd{f}',from_mix=False); q.data.foreach_set('co',YP[i].ravel()); f=int(f)
    for g_,v in ((f-1,0.),(f,1.),(f+1,0.)): q.value=v; q.keyframe_insert('value',frame=g_)
for q in fc(ym.shape_keys):
    for w in q.keyframe_points: w.interpolation='LINEAR'
yo.hide_render=True; yo.keyframe_insert('hide_render',frame=1); yo.hide_render=False; yo.keyframe_insert('hide_render',frame=151)
# eye light: a tall soft strip that only the tear and the wet eyes can see, the skin stays as lit by the candle
def goz_isigi(ad,names,d,dist,sx,sy,W,col):
    cl=bpy.data.collections.new(ad+' alici')
    for q in names: cl.objects.link(bpy.data.objects[q])
    l=bpy.data.lights.new(ad,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=W; l.color=col; o=bpy.data.objects.new(ad,l); sc.collection.objects.link(o)
    d=Vector(d).normalized(); o.location=Vector((-.036,-.16,1.235))+d*dist; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.light_linking.receiver_collection=cl; return o
goz_isigi('Damla Isigi',['Damla'],(-.70,-.70,.22),1.2,.14,.8,14.,(1.,.90,.78))
e_=goz_isigi('Goz Isigi',['Goz_sol','Goz_sag','Gozyasi_sol','Gozyasi_sag'],(-.30,-.92,.30),1.3,.30,.22,5.,(1.,.80,.58)); e_.visible_diffuse=False
yt=bpy.data.materials['ToneTear'].node_tree; print('TEARMAT',[(n.type,[(i.name,round(i.default_value,3)) for i in n.inputs if i.type=='VALUE' and i.default_value][:8]) for n in yt.nodes])
c.render(S+'/s1/acilis/_m.png',64,32,1); sc.view_settings.exposure=.3
s=sc.cycles; s.samples=96; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.frame_set(1); sc.camera=C
bpy.ops.wm.save_as_mainfile(filepath=S+'/s1/acilis/sahne3.blend',compress=True)
for a in sys.argv[sys.argv.index('--')+1:]:
    if ':' not in a: continue
    f,W,H,N=map(int,a.split(':')); sc.frame_set(f); c.render(f'{S}/s1/acilis/k_{f:03d}.png',W,H,N,exposure=.3)
