"""hair_show.py : shows packed hair in Blender as real strands (Cycles hair curves).
    import hair_show; hair_show.show('hair.npz', color=(.05,.03,.02), start=1); ... build the scene, set the camera ...; hair_show.lod(scene)
The strands are laid anew at every frame by a handler. A handler is not saved in the .blend file, so call show() in the script that renders, each time."""
import os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hairpack
_ALL = []


def material(name, color, rough=.42):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfHairPrincipled'); b.parametrization = 'COLOR'; b.inputs['Roughness'].default_value = rough; b.inputs['Radial Roughness'].default_value = .55
    i = t.nodes.new('ShaderNodeHairInfo'); r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (*[c * .55 for c in color], 1); e[1].color = (*[min(1, c * 1.6) for c in color], 1); t.links.new(i.outputs['Random'], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Color']); t.links.new(b.outputs[0], o.inputs[0]); return m          # no two hairs of quite the same color


def _curves(name, h, mat, thick=1.0):
    c = bpy.data.hair_curves.new(name); c.add_curves([h.K] * h.n); a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', (h.rad * thick * .00009).astype(np.float32).reshape(-1)); c.materials.append(mat); return c


def show(path, color=(.05, .03, .02), start=1, name=None, part=1.0):
    h = hairpack.Hair(path, part); name = name or os.path.basename(path)[:-4]; o = bpy.data.objects.new(name, _curves(name, h, material(name, color), part ** -.85)); bpy.context.scene.collection.objects.link(o); r = dict(o=o, h=h, path=path, start=start)
    def lay(sc, dg=None):
        try: c = r['o'].data; c.points.foreach_set('position', r['h'].at(sc.frame_current_final - r['start']).astype(np.float32).reshape(-1)); c.update_tag()
        except ReferenceError: pass
    r['lay'] = lay; _ALL.append(r); bpy.app.handlers.frame_change_pre.append(lay); lay(bpy.context.scene); bpy.context.scene.cycles_curves.shape = 'RIBBONS'; return o


def _alive(o):
    try: return bool(o.name)
    except ReferenceError: return False


def lod(s, width=None):
    """far from the camera, fewer and thicker strands with the same cover; strands much finer than a pixel only cost memory. Call when the camera stands"""
    f0, cam = s.frame_current, s.camera; width = width or s.render.resolution_x; best = {}; _ALL[:] = [r for r in _ALL if _alive(r['o'])]
    for f in np.linspace(s.frame_start, s.frame_end, 9).astype(int):
        s.frame_set(int(f)); C = np.array(cam.matrix_world.translation); mm = 1000 * cam.data.sensor_width / cam.data.lens / width
        for i, r in enumerate(_ALL): best[i] = min(best.get(i, 1e9), np.linalg.norm(r['h'].at(f - r['start'])[::50].reshape(-1, 3) - C, axis=1).min() * mm)
    for i, r in enumerate(_ALL):
        p = max(.06, min(1, (2.4 / best[i]) ** 1.15))
        if p < .8: r['h'] = hairpack.Hair(r['path'], p); old = r['o'].data; r['o'].data = _curves(old.name + '_far', r['h'], old.materials[0], p ** -.85); bpy.data.hair_curves.remove(old)
        print(f"{r['o'].name}: {best[i]:.2f} mm to a pixel, {r['h'].n} strands")
    s.frame_set(f0); [r['lay'](s) for r in _ALL]
