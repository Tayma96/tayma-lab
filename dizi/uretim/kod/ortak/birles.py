"""Merge everything -> sahne.blend, optional stills.  birles.py -- [frame:w:h:spp ...]"""
import bpy, sys, os, math, random; from mathutils import Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; sys.path[:0]=[S+'/s1',S+'/s1/masa']; import common as c, mum
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=24; sc.frame_start=1; sc.frame_end=240
c.append(S+'/s1/oda/oda.blend','ODA'); c.append(S+'/s1/masa/masa.blend','MASA')
G=S+'/s1/gokturk/gokturk.blend'; HERO='--bos' not in sys.argv and os.path.exists(G)
if HERO:
    c.append(G,'GOKTURK'); O=bpy.data.objects
    q=O['Bardak'].constraints.new('COPY_LOCATION'); q.target=O['Bardak_takip']
    s=O['Sandalye Gokturk']; P=[s.matrix_world@v.co for v in s.data.vertices]; P=[v for v in P if .40<v.z<.50]; ym=(min(v.y for v in P)+max(v.y for v in P))/2; print('SANDALYE merkez',ym,'ust',max(v.z for v in P)); s.location.y+=.13-ym
    for f in (1,11,40,72,100,200,240): sc.frame_set(f); bpy.context.view_layer.update(); print('BARDAK',f,[round(x,4) for x in O['Bardak'].evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation])
    sc.frame_set(1)
else:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.03,.8)); bpy.context.object.scale=(.42,.24,.7); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11,location=(0,-.02,1.24)); bpy.context.object.scale=(.8,1,1.15)
c.light(candle=2.9,window=34); bpy.data.objects['Isik Mum'].data.temperature=2200; mum.isik(bpy.data.objects['Isik Mum'])
def key(o,p,f,v): setattr(o,p,v); o.keyframe_insert(p,frame=f)
def fc(o): return [k for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for k in b.fcurves]
# cold light: the eye adapts after the flame dies
w=bpy.data.objects['Isik Pencere'].data; e=w.energy
for f,v in ((1,e),(196,e),(212,e*1.5),(240,e*1.5)): key(w,'energy',f,v)
# thinner smoke, whisky glass free of the cake lid in shot C
nt=bpy.data.materials['Duman'].node_tree.nodes; nt['Math.007'].operation='MULTIPLY'
for q in nt['Math.007'].inputs:
    if not q.is_linked: q.default_value=.42
nt['Translucent BSDF'].inputs['Color'].default_value=(3.2,3.3,3.4,1)
for q in('Kutu Taban','Kutu Kapak'): bpy.data.objects[q].location+=Vector((-.36,.52,-.74))   # cake box on the floor beside the table
# after the flame dies: a little cold bounce from the hall so the face stays readable
l=bpy.data.lights.new('Dolgu','AREA'); l.size=1.2; l.color=(.42,.66,1.); o=bpy.data.objects.new('Dolgu',l); sc.collection.objects.link(o); o.location=(-.7,-1.7,1.75); o.rotation_euler=(Vector((0,-.15,1.25))-o.location).to_track_quat('-Z','Y').to_euler(); o.visible_camera=o.visible_glossy=False
for f,v in ((1,0),(195,0),(210,2.8),(240,2.8)): key(l,'energy',f,v)
# cameras: C still with a breath of handheld, G slow push-in
C=c.cam('C'); g=c.cam('G'); p0=g.location.copy(); fw=g.matrix_basis.to_quaternion()@Vector((0,0,-1)); f0=g.data.dof.focus_distance; random.seed(4)
n=lambda s,f:sum(math.sin(f*a+s*b)*k for a,b,k in ((.043,1.7,.6),(.091,2.9,.3),(.21,4.1,.1)))
for f in range(85,241,3):
    t=(f-85)/155; t=t*t*(3-2*t); hit=max(0,1-(f-220)/14) if f>=220 else 0; s=.0011+.006*hit; r=1+hit*6
    g.location=p0+fw*(.12*t)+Vector((n(1,f*r)*s,0,n(2,f*r)*s)); g.keyframe_insert('location',frame=f); key(g.data.dof,'focus_distance',f,f0-.12*t)
for f,k in ((1,C),(85,g)): m=sc.timeline_markers.new(k.name,frame=f); m.camera=k
# police torches from the entrance door
for i,(x,z,sw) in enumerate(((-1.28,1.45,.0),(-1.02,1.32,2.1))):
    l=bpy.data.lights.new(f'Fener {i}','SPOT'); l.spot_size=math.radians(24); l.spot_blend=.55; l.shadow_soft_size=.018; l.color=(.86,.93,1.); o=bpy.data.objects.new(f'Fener {i}',l); sc.collection.objects.link(o); on=221+i*4
    for f in range(on-1,241): 
        a=max(0,1-(f-on)/9); T=Vector((.0+a*(.9 if i==0 else -.8)+.05*n(sw,f*3),-.05,1.27+a*.35+.05*n(sw+3,f*3))); P=Vector((x+.03*n(sw+5,f*2),-2.45+.03*(f-on)*.6,z+.02*n(sw+7,f*4)))
        o.location=P; o.rotation_euler=(T-P).to_track_quat('-Z','Y').to_euler(); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    for f,v in ((1,0),(on-1,0),(on,150 if i==0 else 115)): key(l,'energy',f,v)
    for k in fc(l):
        for q in k.keyframe_points: q.interpolation='CONSTANT'
c.render(S+'/s1/_m.png',64,36,1); sc.view_settings.exposure=.3
s=sc.cycles; s.samples=96; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.frame_set(1); sc.camera=C
bpy.ops.wm.save_as_mainfile(filepath=S+'/s1/sahne.blend',compress=True)
for a in sys.argv[sys.argv.index('--')+1:]:
    if ':' not in a: continue
    f,W,H,N=map(int,a.split(':')); sc.frame_set(f); sc.camera=C if f<85 else g; c.render(f'{S}/s1/k_{f:03d}.png',W,H,N,exposure=.3)
