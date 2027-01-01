"""Shared by all departments: cameras, light, render. import sys; sys.path.insert(0, S+'/s1'); import common"""
import bpy, os, time
from mathutils import Vector
S = '/tmp/claude-0/s/112814600807/scratchpad'
FLAME = (.02, -.50, .925)
# id: (camera, target, lens, focus point, fstop)
CAMS = dict(
 A=((-.10,-.98,.955),(.045,-.50,.905),100,(.02,-.50,.915),2.8),
 B=((-.62,-1.12,1.10),(.0,-.15,1.10),45,(-.03,-.12,1.24),2.8),
 C=((-1.05,-2.95,1.38),(-.02,.2,1.02),35,(0,-.1,1.15),4.0),
 D=((.35,-.9,1.35),(-1.2,1.9,1.05),40,(-1.2,1.9,1.1),4.0),
 E=((.42,.62,1.42),(-.06,-1.35,.86),40,(-.1,-.6,.95),2.8),
 F=((-.27,-.42,1.13),(-.30,-.60,.745),70,(-.30,-.60,.75),4.0),
 G=((.03,-1.38,1.12),(0,-.10,1.115),34,(0,-.17,1.277),2.2),
 H=((1.15,-.42,1.10),(0,-.36,1.10),50,(.0,-.13,1.2),2.8),
 I=((.55,1.35,1.55),(-.75,-2.6,1.10),30,(-1.1,-2.5,1.2),4.0),
 J=((-.75,-1.05,.10),(-.25,-.55,.16),50,(-.25,-.55,.10),2.8),
 K=((-.55,-1.15,.09),(-.15,-.45,.13),75,(-.18,-.5,.13),2.8))
def cam(i):
    p, t, lens, f, n = CAMS[i]; sc = bpy.context.scene; o = bpy.data.objects.get('Kamera ' + i)
    if o is None: o = bpy.data.objects.new('Kamera ' + i, bpy.data.cameras.new('Kamera ' + i)); sc.collection.objects.link(o)
    o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); d = o.data; d.lens = lens; d.sensor_width = 36; d.clip_start = .01
    d.dof.use_dof = True; d.dof.focus_distance = (Vector(f) - Vector(p)).length; d.dof.aperture_fstop = n; sc.camera = o; return o
def light(candle=2.2, window=9., world=.004):
    """the scene's real light: one candle, cold window"""
    sc = bpy.context.scene
    for n in ('Isik Mum', 'Isik Pencere'):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    l = bpy.data.lights.new('Isik Mum', 'POINT'); l.energy = candle; l.shadow_soft_size = .009; l.use_temperature = True; l.temperature = 1900; o = bpy.data.objects.new('Isik Mum', l); o.location = (FLAME[0], FLAME[1], FLAME[2] + .004); sc.collection.objects.link(o)
    l = bpy.data.lights.new('Isik Pencere', 'AREA'); l.shape = 'RECTANGLE'; l.size = 1.05; l.size_y = 1.15; l.energy = window; l.color = (.30, .58, 1.); o = bpy.data.objects.new('Isik Pencere', l); o.location = (.95, 1.93, 1.5); o.rotation_euler = (-1.5708, 0, 0); o.visible_camera = False; sc.collection.objects.link(o)
    w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.35, .55, 1., 1); b.inputs[1].default_value = world
def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try: p.compute_device_type = t
        except TypeError: continue
        p.refresh_devices(); g = [d for d in p.devices if d.type == t]
        if g:
            for d in p.devices: d.use = d.type == t
            print('CIZIM BIRIMI', t, g[0].name); return True
    p.compute_device_type = 'NONE'; return False
def render(path, w=640, h=360, spp=24, border=None, exposure=0.):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU' if gpu() else 'CPU'; c.denoising_use_gpu = c.device == 'GPU'; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 8; c.transparent_max_bounces = 24; c.transmission_bounces = 8; c.sample_clamp_indirect = 4; c.caustics_refractive = False; c.caustics_reflective = False
    r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; r.film_transparent = False; r.filepath = os.path.abspath(path); r.image_settings.file_format = 'PNG'; r.use_border = bool(border); r.use_crop_to_border = bool(border)
    if border: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure
    t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', path, round(time.time() - t, 1), 's')
def append(blend, collection):
    with bpy.data.libraries.load(blend) as (a, b): b.collections = [collection]
    bpy.context.scene.collection.children.link(b.collections[0]); return b.collections[0]
