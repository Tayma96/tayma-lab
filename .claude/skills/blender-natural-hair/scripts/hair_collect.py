"""hair_collect.py : reads an animated character out of Blender for the hair simulation.
    blender -b scene.blend --python hair_collect.py -- body=Body bone=head scalp=scalp [beard=beard] [collide=Shirt,Collar] [from=1] [to=200] out=hair_in.npz
scalp and beard are vertex groups on the body that say where hair grows (weight = how densely). auto=1 makes both by landmarks when they are missing; look at them before trusting them.
Everything is in world space, meters. The character should face -Y in its rest pose, z up."""
import os, sys
import bpy
import numpy as np


def world(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get('co', v); M = np.array(ev.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); ev.to_mesh_clear(); return v, t.reshape(-1, 3)


def weights(o, g):
    w = np.zeros(len(o.data.vertices)); i = o.vertex_groups[g].index
    for v in o.data.vertices:
        for q in v.groups:
            if q.group == i: w[v.index] = q.weight
    return w


def rest(o):
    """the body as it is modeled, shape keys included, before any pose"""
    v = np.empty(len(o.data.vertices) * 3); ks = o.data.shape_keys
    if ks: m = o.shape_key_add(name='_mix', from_mix=True); m.data.foreach_get('co', v); o.shape_key_remove(m)
    else: o.data.vertices.foreach_get('co', v)
    M = np.array(o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def auto(o, V, hw, lips=None):
    """scalp: above a line from the forehead over the ears to the nape. beard: jaw, chin and upper lip. From the size of the head alone, so only a start: check it in a picture, better paint it"""
    H = V[hw > .6]; top = H[:, 2].max(); L = H[H[:, 2] > top - .235]; y0, y1 = L[:, 1].min(), L[:, 1].max(); mid = np.median(L[:, 0]); chin = top - .225; fr = (V[:, 1] - y0) / (y1 - y0); zz = (V[:, 2] - chin) / (top - chin)
    line = np.interp(fr, [0, .12, .30, .52, .62, 1.0], [.86, .84, .72, .55, .38, .16]); scalp = (hw > .3) & (zz > line)
    a = np.degrees(np.arctan2(np.abs(V[:, 0] - mid), (y0 + y1) / 2 - V[:, 1]))          # 0 = straight ahead, 90 = over the ear
    up, low = np.interp(a, [0, 14, 26, 38, 60, 78, 86], [.285, .27, .20, .17, .20, .36, .46]), np.interp(a, [0, 40, 65, 86], [-.05, -.03, .04, .16]); beard = (hw > .3) & (zz < up) & (zz > low) & (a < 86) & (fr < .62)
    if lips is not None: beard &= ~lips
    return scalp * 1.0, beard * 1.0


if __name__ == '__main__':
    A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a); s = bpy.context.scene; o = bpy.data.objects[A['body']]; rig = o.find_armature(); b = rig.data.bones[A.get('bone', 'head')]; f0, f1 = int(A.get('from', s.frame_start)), int(A.get('to', s.frame_end))
    n0 = len(o.data.vertices); R = rest(o); K = {b.name} | {c.name for c in b.children_recursive}; gi = {g.index for g in o.vertex_groups if g.name in K}; hw = np.array([sum(q.weight for q in v.groups if q.group in gi) for v in o.data.vertices]); W = {}; same = None
    for k in ('scalp', 'beard'):
        g = A.get(k, k)
        if g in o.vertex_groups: W[k] = weights(o, g)
    if A.get('auto') == '1':
        lips = weights(o, 'lips') > 0 if 'lips' in o.vertex_groups else None; a_, b_ = auto(o, R, hw, lips); W.setdefault('scalp', a_); W['beard'] = W.get('beard', b_)
    if not W: raise SystemExit('no vertex group for scalp or beard; paint them or pass auto=1')
    me = o.data; me.calc_loop_triangles(); T0 = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T0); T0 = T0.reshape(-1, 3); off = [(m, m.show_viewport) for m in o.modifiers if m.type != 'ARMATURE']; [setattr(m, 'show_viewport', False) for m, _ in off]          # subdivision and masks would change the numbering
    shown = np.unique(T0); C = [bpy.data.objects[c] for c in A.get('collide', '').split(',') if c]; VB, MB, NB = [], [], []; pick = None; hb = rig.pose.bones[b.name]; rb = np.array(rig.matrix_world @ b.matrix_local)
    for f in range(f0, f1 + 1):
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); v, t = world(o, dg); parts = [(v, t, 0)] + [(*world(c, dg), 1) for c in C]; M = np.array(rig.matrix_world @ rig.evaluated_get(dg).pose.bones[b.name].matrix) @ np.linalg.inv(rb); P = np.concatenate([p[0] for p in parts]); off_ = np.cumsum([0] + [len(p[0]) for p in parts]); F = np.concatenate([p[1] + k for p, k in zip(parts, off_)])
        nn = np.zeros_like(P); a = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(nn, F[:, k], a) for k in range(3)]; nn /= np.maximum(1e-12, np.linalg.norm(nn, axis=1, keepdims=True))
        if pick is None: hc = (R[hw > .6].mean(0)) @ M[:3, :3].T + M[:3, 3]; used = np.zeros(len(P), bool); used[F.reshape(-1)] = True; cloth = np.concatenate([np.full(len(p[0]), p[2]) for p in parts]); pick = np.flatnonzero(used & (np.linalg.norm(P - hc, axis=1) < float(A.get('near', .5))))
        VB.append(P[pick].astype(np.float32)); NB.append(nn[pick].astype(np.float32)); MB.append(M)
    [setattr(m, 'show_viewport', q) for m, q in off]
    np.savez_compressed(A['out'], V=np.array(VB), N=np.array(NB), M=np.array(MB), cloth=cloth[pick], rest=R, tri=T0, fps=s.render.fps, start=f0, **{'w_' + k: v for k, v in W.items()}); print(f"{o.name}: {len(MB)} frames, {len(pick)} points to lie on,", ', '.join(f'{k}: {int((v>0).sum())} points' for k, v in W.items()), '->', A['out'])
