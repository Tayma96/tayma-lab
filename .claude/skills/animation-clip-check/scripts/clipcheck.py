"""clipcheck.py : where do things pass through each other in an animated Blender scene?
    blender -b scene.blend --python clipcheck.py -- [who=Man,Woman] [against=Curtain,Rod] [skip=Ground] [from=1] [to=200] [step=4] [tol=8] [far=] [pics=4] [out=folder]
who: characters or things that move, by object name, collection, or armature (default: everything with an armature, else everything animated).  against: default all other visible meshes.
Solid things: how deep, in mm.  Cloth, curtains, sheets: how long the line is along which something pokes through, in mm.
What is worst is printed by pair with its frames; pics= renders small close-ups of the worst places so you can judge them."""
import math, os, sys, time
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a) if '--' in sys.argv else {}


def owner(o):
    """pieces of one character count as one: body, clothes, hair"""
    r = o.find_armature() if o.type == 'MESH' else None; r = r or (o.parent if o.parent and o.parent.type in ('ARMATURE', 'EMPTY') and any(c.type == 'MESH' for c in o.parent.children) and o.parent.type == 'ARMATURE' else None); return r.name if r else o.name


def pull(o, dg):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); n = len(me.vertices)
    if n < 3: ev.to_mesh_clear(); return None
    v = np.empty(n * 3); me.vertices.foreach_get('co', v); M = np.array(ev.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); k = len(me.loop_triangles); t = np.empty(k * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); ev.to_mesh_clear(); t = t.reshape(-1, 3); return (v, t[:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else t) if k else None


def closed(t):
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); _, c = np.unique(e, axis=0, return_counts=True); return (c == 1).mean() < .02


class Solid:
    def __init__(s, v, t): s.v, s.t, s.lo, s.hi = v, t, v.min(0), v.max(0); s._b = None
    @property
    def b(s):
        if s._b is None: s._b = BVHTree.FromPolygons(s.v.tolist(), s.t.tolist())
        return s._b


def depth(P, T, n=1500):
    """deepest point of P inside the closed thing T"""
    k = np.flatnonzero(((P.v > T.lo) & (P.v < T.hi)).all(1)); best = (0, None)
    if len(k) > n: k = k[np.linspace(0, len(k) - 1, n).astype(int)]
    for i in k:
        p = Vector(P.v[i]); a, nn, _, d = T.b.find_nearest(p)
        if a is None or d <= best[0] or (p - a).dot(nn) > -.6 * d: continue
        c, o, m = 0, p.copy(), Vector((.531, .273, .802)).normalized()          # inside only when a ray out crosses the skin an odd number of times
        for _ in range(24):
            h = T.b.ray_cast(o, m)
            if h[0] is None: break
            c += 1; o = h[0] + m * 1e-5
        if c % 2: best = (d, P.v[i])
    return best


def cross(P, T):
    """how long the stretch is along which P and the open sheet T cut each other"""
    q = P.b.overlap(T.b)
    if len(q) < 3: return 0, None
    c = T.v[T.t[np.unique([b for _, b in q])]].mean(1); d = c.max(0) - c.min(0); return float(np.linalg.norm(d)), c.mean(0)


def spans(f, step):
    f = sorted(f); out = [[f[0], f[0]]]
    for x in f[1:]:
        if x - out[-1][1] <= step: out[-1][1] = x
        else: out.append([x, x])
    return ', '.join(f'{a}-{b}' if b > a else f'{a}' for a, b in out[:8]) + (' ...' if len(out) > 8 else '')


def main():
    s = bpy.context.scene; step, tol = int(A.get('step', 4)), float(A.get('tol', 8)); fr = range(int(A.get('from', s.frame_start)), int(A.get('to', s.frame_end)) + 1, step); skip = [x for x in A.get('skip', '').split(',') if x]; M = [o for o in s.objects if o.type == 'MESH' and not o.hide_render and not any(k in o.name for k in skip)]; G = {}
    for o in M: G.setdefault(owner(o), []).append(o)
    def sel(names):
        r = set()
        for n in names.split(','):
            if n in bpy.data.collections: r |= {owner(o) for o in bpy.data.collections[n].all_objects if o in M}
            r |= {g for g, L in G.items() if g == n or any(o.name == n for o in L)}
        return r
    anim = lambda o: bool(o.animation_data and (o.animation_data.action or o.animation_data.nla_tracks)) or any(m.type in ('MESH_CACHE', 'MESH_SEQUENCE_CACHE', 'CLOTH') for m in getattr(o, 'modifiers', []))
    who = sel(A['who']) if 'who' in A else ({g for g in G if g in bpy.data.objects and bpy.data.objects[g].type == 'ARMATURE'} or {g for g, L in G.items() if any(anim(o) for o in L)}); ag = sel(A['against']) if 'against' in A else set(G); pairs = sorted({tuple(sorted((a, b))) if a in who and b in who else (a, b) for a in who for b in ag if a != b}); hit, kind, t0 = {}, {}, time.time(); cam = s.camera
    print(f'{len(who)} movers against {len(ag)} things, {len(fr)} frames')
    for f in fr:
        s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); D = {}
        def get(g):
            if g not in D: D[g] = [(o, Solid(*q)) for o in G[g] if (q := pull(o, dg))]
            return D[g]
        for a, b in pairs:
            for oa, x in get(a):
                if 'far' in A and cam and np.linalg.norm(x.v.mean(0) - np.array(cam.matrix_world.translation)) > float(A['far']): continue
                for ob, y in get(b):
                    if (x.lo > y.hi).any() or (y.lo > x.hi).any(): continue
                    for o, z in ((oa, x), (ob, y)):
                        if o.name not in kind: kind[o.name] = closed(z.t)
                    r = []
                    if kind[ob.name]: r.append((*depth(x, y), 'deep in'))
                    if kind[oa.name]: r.append((*depth(y, x), 'deep in'))
                    if not (kind[ob.name] and kind[oa.name]): r.append((*cross(x, y), 'line through'))
                    for d, p, w in r:
                        if p is not None and d * 1000 > tol: hit.setdefault((oa.name, ob.name, w), {})[f] = max(hit.get((oa.name, ob.name, w), {}).get(f, (0, None)), (d * 1000, tuple(p)))
    L = sorted(hit.items(), key=lambda q: -max(v[0] for v in q[1].values())); print(f'{len(L)} pairs touch each other by more than {tol:.0f} mm; {time.time()-t0:.0f} s')
    for (a, b, w), H in L[:40]:
        f = max(H, key=lambda k: H[k][0]); d, p = H[f]; always = len(H) >= .95 * len(fr) and np.ptp([v[0] for v in H.values()]) < 4
        print(f'{d:6.0f} mm {w:12s} {a} / {b}: frames {spans(H, step)}; worst at {f}, place {tuple(round(float(x), 2) for x in p)}' + ('   (the same all the time: probably built so)' if always else ''))
    if int(A.get('pics', 0)) and L: pictures(s, L[:int(A['pics'])], os.path.abspath(A.get('out', 'clipcheck')))
    return L


def pictures(s, L, out):
    os.makedirs(out, exist_ok=True); c = bpy.data.objects.new('_clip', bpy.data.cameras.new('_clip')); s.collection.objects.link(c); old = s.camera; view = old.matrix_world.translation.copy() if old else Vector((3, -4, 2)); s.camera = c; c.data.lens = 50; r = s.render; r.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; r.resolution_x = r.resolution_y = 420; r.resolution_percentage = 100; r.image_settings.file_format = 'JPEG'
    for i, ((a, b, w), H) in enumerate(L):
        f = max(H, key=lambda k: H[k][0]); p = Vector(H[f][1]); s.frame_set(f); v = (old.matrix_world.translation - p) if old else view - p; c.location = p + v.normalized() * .9; c.rotation_euler = (p - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.clip_start = .05; r.filepath = os.path.join(out, f'{i:02d}_{a}_{b}_{f:04d}.jpg'.replace(' ', '_')); bpy.ops.render.render(write_still=True)
    print('pictures ->', out)


if __name__ == '__main__': main()
