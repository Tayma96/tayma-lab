"""garment.py : a robe, skirt, cloak, or veil that hangs like heavy cloth on an animated character. Blender's cloth, with a run-in, settings that do not flutter, and the shiver taken out.
    blender -b scene.blend --python garment.py -- cloth=Robe body=Body [pin=pin] [from=1] [to=200] [weight=linen|wool|veil] [leadin=34] [collide=Body,Belt] [calm=1.0] save=out.blend
cloth: a mesh that fits the character in the first frame and follows the armature (Armature modifier first).  pin: vertex group that stays with the body (shoulders, belt, cuffs); without one the top 8% is held.
The result is a .pc2 file played back by a Mesh Cache modifier; the cloth and armature modifiers are removed from the garment in the saved copy.
Prints how far the cloth sits in the body, how fast it shivers, and how the hem moves; run it again with other values if they are bad."""
import os, struct, sys, time
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
KIND = {'linen': dict(mass=1.1, st=80, bend=2, g=1.6, cs=.1, sh=.05, damp=12, drag=.8), 'wool': dict(mass=2., st=90, bend=6, g=1.5, cs=.2, sh=.1, damp=16, drag=.6), 'veil': dict(mass=.7, st=40, bend=1.2, g=1.3, cs=.3, sh=.2, damp=10, drag=1.2)}


def co(o, f):
    bpy.context.scene.frame_set(f); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); M = np.array(ev.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = [tuple(p.vertices) for p in me.polygons]; ev.to_mesh_clear(); return v, t


def main():
    A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a); s = bpy.context.scene; o = bpy.data.objects[A['cloth']]; body = bpy.data.objects[A['body']]; f0, f1 = int(A.get('from', s.frame_start)), int(A.get('to', s.frame_end)); K = dict(KIND[A.get('weight', 'linen')]); K.update({k: float(A[k]) for k in K if k in A}); t0 = time.time(); fps = s.render.fps
    if A.get('pin', 'pin') not in o.vertex_groups:
        g = o.vertex_groups.new(name='pin'); z = np.array([v.co.z for v in o.data.vertices]); top = z.max() - .08 * np.ptp(z); [g.add([int(i)], 1, 'REPLACE') for i in np.flatnonzero(z > top)]; print(f'no pin group: the top {(z > top).sum()} points are held')
    pin = A.get('pin', 'pin'); L = int(A.get('leadin', 34)); rigs = {m.object for q in (o, body) for m in q.modifiers if m.type == 'ARMATURE' and m.object}; movers = list(rigs) + [q for q in (o, body) if q.animation_data]
    for q in (o, body):
        for m in q.modifiers:
            if m.type == 'ARMATURE' and m.object and q.parent != m.object and (np.linalg.norm(np.ptp([tuple(m.object.matrix_world.translation) for f in np.linspace(f0, f1, 9).astype(int) if s.frame_set(int(f)) is None], axis=0)) > .02): print(f'WARNING {q.name} is not parented to {m.object.name}, whose object itself moves: the mesh stays behind and its joints bend wrongly. Parent it first (Object, keep transform).')
    # run-in: the whole animation moves later by L frames, and before its first frame the pose is held, so the cloth has settled and nothing flares when the shot begins
    NLA = []
    for q in movers:
        ad = q.animation_data
        if not ad: continue
        if ad.action: act = ad.action; slot = ad.action_slot; ad.action = None; tr = ad.nla_tracks.new(); st = tr.strips.new('runin', max(1, int(act.frame_range[0])), act); st.action_slot = slot; st.extrapolation = 'HOLD'; NLA.append((ad, tr, act, slot))
        for tr in ad.nla_tracks:
            for st in sorted(tr.strips, key=lambda x: -x.frame_start): st.frame_end += L; st.frame_start += L
    F = f1 - f0 + 1; s.frame_start, s.frame_end = f0, f1 + L; cols = [bpy.data.objects[c] for c in A.get('collide', body.name).split(',')]
    for c in cols:
        if not any(m.type == 'COLLISION' for m in c.modifiers): c.modifiers.new('col', 'COLLISION')
        c.collision.thickness_outer = .007; c.collision.thickness_inner = .03; c.collision.cloth_friction = 1.5
    # the cloth is simulated in a frame that travels with the person: the drag of the air then calms its swing about the body instead of holding it back while the body walks away
    C = np.array([co(body, f)[0].mean(0) for f in range(f0, f1 + L + 1)]); w = np.exp(-.5 * (np.arange(-6, 7) / 2.) ** 2); w /= w.sum(); C = np.stack([np.convolve(np.pad(C[:, i], 6, 'edge'), w, 'valid') for i in range(3)], 1); C[:, 2] = C[0, 2]; C -= C[0]; e = bpy.data.objects.new('_travel', None); s.collection.objects.link(e)
    for f in range(len(C)): e.location = -C[f]; e.keyframe_insert('location', frame=f0 + f)
    def up(q): return up(q.parent) if q.parent else q
    for q in {up(q) for q in [o, body] + movers + cols}: q.parent = e
    m = o.modifiers.new('cloth', 'CLOTH'); q = m.settings; k = K['drag'] * K['mass'] / .1; [K.__setitem__(a, K[a] / k) for a in ('mass', 'st', 'bend', 'damp')]; q.quality = int(A.get('quality', 10)); q.mass = K['mass']; q.tension_stiffness = K['st']; q.compression_stiffness = K['st'] * K['cs']; q.shear_stiffness = K['st'] * K['sh']; q.bending_stiffness = K['bend']; q.tension_damping = q.compression_damping = K['damp']; q.shear_damping = 8 / k; q.bending_damping = 1.5 / k; q.air_damping = 10; q.vertex_group_mass = pin; q.pin_stiffness = 1 / k; q.effector_weights.gravity = K['g']; assert q.vertex_group_mass == pin
    c = m.collision_settings; c.distance_min = .008; c.collision_quality = 4; c.use_self_collision = A.get('selfhit') == '1'; c.self_distance_min = .006; m.point_cache.frame_start = f0; m.point_cache.frame_end = f1 + L; V = []
    for f in range(f0, f1 + L + 1):
        v, _ = co(o, f)
        if f >= f0 + L: V.append(v + C[f - f0])
    V = np.array(V)          # Blender's air drag is weak and capped, so weight and stiffness were scaled down together against it (k)
    shake = np.linalg.norm(V[2:] - 2 * V[1:-1] + V[:-2], axis=2)
    sg = float(A.get('calm', 1.))
    if sg > 0: k = int(3 * sg) + 1; w = np.exp(-.5 * (np.arange(-k, k + 1) / sg) ** 2); w /= w.sum(); P = np.concatenate([np.repeat(V[:1], k, 0), V, np.repeat(V[-1:], k, 0)]); V = sum(a * P[i:i + F] for i, a in enumerate(w))          # the slow swing stays, the quick shiver goes
    gap, worst = .006, []
    for i in range(F):          # the calming can leave a point a little inside the body: lay it back on the skin
        b, t = co(body, f0 + L + i); b = b + C[L + i]; T = BVHTree.FromPolygons(b.tolist(), t); d = np.zeros(len(b))
        for j in np.flatnonzero(((V[i] > b.min(0) - .02) & (V[i] < b.max(0) + .02)).all(1)):
            p, n, _, r = T.find_nearest(Vector(V[i, j]), .06)
            if p is None: continue
            h = (Vector(V[i, j]) - p).dot(n)
            if h < gap: worst.append(-h); V[i, j] += np.array(n) * (gap - h)
    after = np.linalg.norm(V[2:] - 2 * V[1:-1] + V[:-2], axis=2); low = V[0, :, 2] < V[0, :, 2].min() + .03; sp = np.linalg.norm(np.diff(V[:, low], axis=0), axis=2) * fps; w = np.array(worst or [0])
    print(f'GARMENT {o.name}: {F} frames, {V.shape[1]} points, {time.time()-t0:.0f} s | in the body before the last touch: {(w > .003).sum()/V.shape[0]/V.shape[1]*100:.2f}% of points by more than 3 mm, deepest {1000*max(0, w.max()):.0f} mm | shiver {1000*np.percentile(shake, 99):.1f} -> {1000*np.percentile(after, 99):.1f} mm (99%) | hem speed {np.median(sp):.2f} m/s, at most {sp.max():.2f}, lowest point {V[..., 2].min():.3f} m')
    if sp.max() > 4: k = np.unravel_index(sp.argmax(), sp.shape)[0]; print(f'  the hem whips at frame {f0+k}: does the character jump or turn too fast there?')
    if sp[:2].max() > max(.25, 2.5 * np.median(sp)): print('  the hem is still swinging as the shot begins: a longer leadin')
    out = os.path.abspath(A.get('out') or bpy.path.abspath('//soft_cache')); os.makedirs(out, exist_ok=True); p = os.path.join(out, o.name + '.pc2'); V = np.ascontiguousarray(V, '<f4')
    with open(p, 'wb') as h: h.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, V.shape[1], 0., 1., F)); h.write(V.tobytes())
    if 'save' in A:
        bpy.ops.wm.open_mainfile(filepath=bpy.data.filepath); s = bpy.context.scene; o = bpy.data.objects[A['cloth']]; n = len(o.data.vertices)
        for m in list(o.modifiers):
            if m.type in ('ARMATURE', 'CLOTH', 'MESH_CACHE'): o.modifiers.remove(m)
        o.parent = None; o.matrix_world.identity(); assert n == V.shape[1], 'a modifier before the cloth changes the number of points (subdivision?): put it after'; m = o.modifiers.new('cache', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = p; m.frame_start = f0; o.modifiers.move(len(o.modifiers) - 1, 0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A['save'])); print('saved', A['save'])


if __name__ == '__main__': main()
