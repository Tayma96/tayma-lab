"""Merge everything -> sahne.blend, optional stills.  birles.py -- [frame:w:h:spp ...]"""
import bpy, sys, os, math, random; from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path[:0]=[S+'/s1',S+'/s1/masa']; import common as c, mum
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=24; sc.frame_start=1; sc.frame_end=340
c.append(S+'/s1/oda/oda.blend','ODA'); c.append(S+'/s1/masa/masa.blend','MASA')
G=S+'/s1/acilis/g2/gokturk.blend'; HERO='--bos' not in sys.argv and os.path.exists(G)
if HERO:
    c.append(G,'GOKTURK'); O=bpy.data.objects
    q=O['Bardak'].constraints.new('COPY_LOCATION'); q.target=O['Bardak_takip']; q=O['Bardak'].constraints.new('COPY_ROTATION'); q.target=O['Bardak_takip']
    s=O['Sandalye Gokturk']; P=[s.matrix_world@v.co for v in s.data.vertices]; P=[v for v in P if .40<v.z<.50]; ym=(min(v.y for v in P)+max(v.y for v in P))/2; print('SANDALYE merkez',ym,'ust',max(v.z for v in P)); s.location.y+=.13-ym
    for f in (1,96,340): sc.frame_set(f); bpy.context.view_layer.update(); print('BARDAK',f,[round(x,4) for x in O['Bardak'].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation])
    sc.frame_set(1)
else:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.03,.8)); bpy.context.object.scale=(.42,.24,.7); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11,location=(0,-.02,1.24)); bpy.context.object.scale=(.8,1,1.15)
c.light(candle=2.9,window=34); bpy.data.objects['Isik Mum'].data.temperature=2200; mum.isik(bpy.data.objects['Isik Mum'])
def key(o,p,f,v): setattr(o,p,v); o.keyframe_insert(p,frame=f)
def fc(o): return [k for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for k in b.fcurves]
for q in ('Bardak Viski','Bardak Damla'): bpy.data.objects[q].hide_render=bpy.data.objects[q].hide_viewport=True      # still an empty glass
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
        v={f:k.evaluate(f-100 if f<270 else f-200) for f in range(170,346)}
        for q in reversed([q for q in k.keyframe_points if q.co.x>=170]): k.keyframe_points.remove(q)
        for f,x in v.items(): k.keyframe_points.insert(f,x)
        n_+=1
    print('MUM',type(h).__name__,h.name,n_)
for o in bpy.data.objects:
    if 'Duman' in o.name or any(m and m.name=='Duman' for m in (o.data.materials if o.type=='MESH' else ())):
        o.animation_data_clear(); o.hide_render=True; print('DUMAN gizli',o.name)
kp=O['Kapi']; kp.animation_data_clear(); kp.rotation_euler=(0,0,1.03)      # open, as in the approved wide shot that follows
# the cupboard on the right wall; the lens stands inside it
import json; E_=json.load(open(S+'/s1/acilis/g2/esya.json')); sn=O['Sandalye Gokturk']; bas_=sn.location.y-.13
for f,y in enumerate(E_['sandalye'],1): sn.location.y=bas_+y; sn.keyframe_insert('location',frame=f)
sys.path[:0]=[S+'/s1/oda']; import kit; kit.koleksiyon('DOLAP')
for m in bpy.data.materials: kit.MATS[m.name]=m
X0,X1,Y0,Y1=1.64,2.085,-1.33,-.70; ym=(Y0+Y1)/2; dx=X1-X0; xm=(X0+X1)/2; W_='Ahsap Koyu'; p=kit.P()
for y in (Y0+.010,Y1-.010): p.box((dx,.020,1.96),(xm,y,1.02),W_,.003)
for z,h in ((.09,.02),(.93,.024),(1.325,.020),(1.68,.020),(1.99,.024)): p.box((dx-.012,Y1-Y0-.04,h),(xm+.004,ym,z),W_,.0025)
p.box((dx-.03,Y1-Y0-.04,.07),(xm+.01,ym,.045),W_,.002).box((.018,Y1-Y0-.046,.80),(X0+.009,ym,.51),W_,.004).box((.006,Y1-Y0-.18,.60),(X0-.001,ym,.51),W_,.003).lathe([(0,-.022),(.012,-.020),(.013,-.012),(.006,-.006),(.006,0)],(X0-.004,Y1-.07,.80),'Pirinc',(0,1.5708,0)).done('Dolap')
d=kit.P().box((.020,.585,1.04),(0,-.2925,0),W_,.004).box((.006,.43,.88),(-.011,-.2925,0),W_,.003).lathe([(0,-.022),(.012,-.020),(.013,-.012),(.006,-.006),(.006,0)],(-.012,-.545,-.10),'Pirinc',(0,1.5708,0)).done('Dolap Kapagi',(X0-.012,Y0+.004,1.46),(0,0,math.radians(-14)))
# what stands on the shelf: two dusty mugs far left/right, out of the hand's way
for n_,src,l,rz in (('Dolap Fincan 1','Fincan 1',(1.80,-.80,1.3355),2.2),('Dolap Fincan 2','Fincan 2',(1.86,-1.25,1.3355),.7),('Dolap Fincan 3','Fincan 1',(1.74,-.90,.943),1.)):
    o=O[src].copy(); o.name=n_; o.location=l; o.rotation_euler=(0,0,rz); kit.COL.objects.link(o)
# small warm lamp under the upper shelf
l=bpy.data.lights.new('Dolap Isigi','AREA'); l.shape='DISK'; l.size=.05; l.energy=2.6; l.use_temperature=True; l.temperature=2900; o=bpy.data.objects.new('Dolap Isigi',l); sc.collection.objects.link(o); o.location=(1.70,-1.02,1.667); o.rotation_euler=(0,math.radians(32),0)
import numpy as np
n=lambda s,f:sum(math.sin(f*a+s*b)*k for a,b,k in ((.043,1.7,.6),(.091,2.9,.3),(.21,4.1,.1)))
# three shots: wide and low past the candle / near, on his face / low from the side, the sit in profile.   name: first, last, position start, end, target start, end, lens, focus point, f-stop
CEK={'A':(1,118,(-1.25,-1.36,.93),(-1.19,-1.30,.93),(.74,-.16,1.10),(.24,.22,1.12),28,None,4.),
     'B':(119,256,(.22,-.98,1.13),(.16,-.72,1.20),(.03,.50,1.445),(.02,.50,1.475),42,None,2.4),
     'C':(257,340,(-1.72,-.18,.80),(-1.66,-.16,.76),(.06,.16,.99),(.04,.20,.88),28,None,3.2)}
ks=O['Gokturk_iskelet']
# the candle's glow on his face while he leans over the chair: soft, from the candle's side, only on him, only in shot B
l=bpy.data.lights.new('Mum Yuz','AREA'); l.shape='DISK'; l.size=.22; l.use_temperature=True; l.temperature=2200; o=bpy.data.objects.new('Mum Yuz',l); sc.collection.objects.link(o); o.location=(.10,-.30,1.12); o.rotation_euler=(Vector((.03,.5,1.55))-o.location).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=True
gk=bpy.data.collections['GOKTURK']; o.light_linking.receiver_collection=gk
for f,e in ((1,0.),(118,0.),(119,3.),(256,3.),(257,0.)): l.energy=e*(1+.0*f); l.keyframe_insert('energy',frame=f)
for f in range(122,256,4): l.energy=3.*(1+.10*n(7,f*2.3)); l.keyframe_insert('energy',frame=f)
for ad,(f0,f1,a0,a1,h0,h1,ln,_,fs) in CEK.items():
    c.CAMS['O2'+ad]=(a0,h0,ln,(0,.4,1.5),fs); C=c.cam('O2'+ad); C.data.dof.use_dof=True; C.rotation_mode='QUATERNION'; pq=None
    for f in range(f0,f1+1,3):
        sc.frame_set(f); u=(f-f0)/(f1-f0); v=u*u*(3-2*u); el=2.2 if ad=='A' else 1.; p=Vector(a0).lerp(Vector(a1),v)+Vector((n(1,f),n(3,f),n(2,f)))*.0016*el; h=Vector(h0).lerp(Vector(h1),v)+Vector((0,0,n(5,f)*.003*el)); q=(h-p).to_track_quat('-Z','Y')
        if pq is not None and q.dot(pq)<0: q=-q
        pq=q; C.location=p; C.rotation_quaternion=q; hd=ks.matrix_world@ks.pose.bones['mixamorigHead'].matrix.translation; key(C.data.dof,'focus_distance',f,((hd-p).dot(q@Vector((0,0,-1))))-.09); C.keyframe_insert('location',frame=f); C.keyframe_insert('rotation_quaternion',frame=f)
    mk=sc.timeline_markers.new(ad,frame=f0); mk.camera=C; print('KAMERA',ad,C.name)
sc.frame_set(1); sc.camera=[m.camera for m in sc.timeline_markers if m.name=='A'][0]; c.render(S+'/s1/acilis/_m2.png',64,32,1); sc.view_settings.exposure=.3
s=sc.cycles; s.samples=96; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=S+'/s1/acilis/sahne2.blend',compress=True)
for a in sys.argv[1:]:
    if ':' not in a: continue
    f,W,H,N=map(int,a.split(':')); sc.frame_set(f); c.render(f'{S}/s1/acilis/e_{f:03d}.png',W,H,N,exposure=.3)
