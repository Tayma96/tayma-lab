"""soft.py : ropes and hangings that are really simulated, and move with the people who hold them. Plain numpy inside Blender, no cloth modifier.
    blender -b scene.blend --python soft.py -- rope  name=Rope holds=Post,hand.L@Rig,hand.R@Rig [tail=1.2] [sag=.002] [r=.0125] [collide=Body,Robe] save=out.blend
    blender -b scene.blend --python soft.py -- sheet name=Curtain top=EndA,EndB height=2 [full=1.3] [ring=.16] [dx=.05] [collide=Body,Wall] [bend=.05] save=out.blend
holds: what the rope is fastened to, in order: objects, or bone@Armature (the bone's tail); add +x,y,z to shift, as in hand.L@Rig+0,.02,0.  tail: how much hangs free after the last one.
sag: how much longer than the straight line each stretch is; a rope that slides through a hand stays this tight.
top: the two ends of the rail; the rings spread evenly between them, so moving one end draws the curtain.  full: how much more cloth than width.
common: from= to= settle=30 out=folder for the cache (default soft_cache beside the .blend). The result is a mesh with a Mesh Cache modifier (.pc2); it stays when the file is saved."""
import math, os, struct, sys, time
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
G = np.array([0, 0, -9.81])
def nrm(v): return np.sqrt((v * v).sum(-1))


class Body:
    """any mesh, animated or still, as a solid thing. Each point near it gets the bit of surface next to it, and that bit moves along with the body"""
    def __init__(s, o, F, reach=.10): s.o, s.reach, s.f, s.V, s.at, s.F = o, reach, None, {}, None, F
    def verts(s, f):
        if f not in s.V:
            bpy.context.scene.frame_set(f); ev = s.o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); M = np.array(ev.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
            if not hasattr(s, 'T'): me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); s.T = t.reshape(-1, 3)[:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else t.reshape(-1, 3)
            ev.to_mesh_clear(); s.V[f] = v; [s.V.pop(k) for k in list(s.V) if k < f - 1]
        return s.V[f]
    def look(s, x, f, u):
        a, b = s.verts(f), s.verts(min(f + 1, s.F)); v = a * (1 - u) + b * u; tree = BVHTree.FromPolygons(v.tolist(), s.T.tolist()); k = np.flatnonzero(((x > v.min(0) - s.reach) & (x < v.max(0) + s.reach)).all(1)); I, J, W = [], [], []
        for i in k:
            p, n, j, d = tree.find_nearest(Vector(x[i]), s.reach)
            if p is None: continue
            A, B, C = v[s.T[j]]; e, g, h = B - A, C - A, np.array(p) - A; ee, eg, gg, he, hg = e @ e, e @ g, g @ g, h @ e, h @ g; q = ee * gg - eg * eg; w1, w2 = ((gg * he - eg * hg) / q, (ee * hg - eg * he) / q) if q > 1e-16 else (1 / 3, 1 / 3); I.append(i); J.append(j); W.append((1 - w1 - w2, w1, w2))
        s.at = (np.array(I, int), s.T[np.array(J, int)] if J else np.zeros((0, 3), int), np.array(W).reshape(-1, 3)); s.a, s.b = a, b
    def push(s, x, u, m):
        i, t, w = s.at
        if not len(i): return i, np.zeros(0), np.zeros((0, 3))
        P, Q = s.a[t], s.b[t]; R = P * (1 - u) + Q * u; c = (R * w[..., None]).sum(1); n = np.cross(R[:, 1] - R[:, 0], R[:, 2] - R[:, 0]); n /= np.maximum(nrm(n), 1e-12)[:, None]; d = x[i] - c; h = (d * n).sum(1); near = nrm(d - n * h[:, None]) < .06; pen = np.where(near & (h < m) & (h > -s.reach), m - h, 0); x[i] += n * pen[:, None]; return i, pen, ((Q - P) * w[..., None]).sum(1)


class Sim:
    """a grid of points nu x nv (a rope: nu x 1), du and dv apart, position-based dynamics in many small steps. pins: functions (frame, u) -> (flat indexes, places)"""
    def __init__(s, X, du, dv=1, fps=24, shear=.012, bend=.05, sub=20, it=2, drag=1., visc=.06, thick=.01, mu=.35, ground=None, self_gap=0):
        s.nu, s.nv = X.shape[:2]; s.x = X.astype(float).copy(); s.v = np.zeros_like(s.x); s.du, s.dv, s.sub, s.it, s.dt = du, dv, sub, it, 1 / fps / sub; s.drag, s.visc, s.thick, s.mu, s.ground, s.gap = drag, visc, thick, mu, ground, self_gap; s.pins, s.col, s.teth = [], [], []; s.w = np.ones((s.nu, s.nv)); s.scale = None; s.fps = fps; s.at = [0, (shear / s.dt) ** 2, (bend / s.dt) ** 2]
    def _edge(s, a, b, wa, wb, rest, al):
        d = b - a; L = nrm(d); w = wa + wb; k = np.where(w > 0, (L - rest) / (np.maximum(L, 1e-9) * (w + al + 1e-9)), 0)[..., None] * d; a += k * wa[..., None]; b -= k * wb[..., None]
    def solve(s):
        x, w, nu, nv = s.x, s.w, s.nu, s.nv; a0, a1, a2 = s.at; sc = np.ones(nu - 1) if s.scale is None else s.scale
        for p in (0, 1):
            s._edge(x[p:nu-1:2], x[p+1:nu:2], w[p:nu-1:2], w[p+1:nu:2], (s.du * sc)[p:nu-1:2, None], a0)
            if nv > 1: s._edge(x[:, p:nv-1:2], x[:, p+1:nv:2], w[:, p:nv-1:2], w[:, p+1:nv:2], s.dv, a0)
        if nv > 1:
            D = math.hypot(s.du, s.dv)
            for p in (0, 1): s._edge(x[p:nu-1:2, :-1], x[p+1:nu:2, 1:], w[p:nu-1:2, :-1], w[p+1:nu:2, 1:], D, a1); s._edge(x[p:nu-1:2, 1:], x[p+1:nu:2, :-1], w[p:nu-1:2, 1:], w[p+1:nu:2, :-1], D, a1)
        for p in range(4):
            n = len(x[p:nu-2:4])
            if n: s._edge(x[p:nu-2:4], x[p+2:nu:4][:n], w[p:nu-2:4], w[p+2:nu:4][:n], (s.du * (sc[:-1] + sc[1:]))[p:nu-2:4, None], a2)
            n = x[:, p:nv-2:4].shape[1] if nv > 2 else 0
            if n: s._edge(x[:, p:nv-2:4], x[:, p+2:nv:4][:, :n], w[:, p:nv-2:4], w[:, p+2:nv:4][:, :n], 2 * s.dv, a2)
        for ref, dist, sel in s.teth: d = x - x[ref]; L = nrm(d); q = (L > dist) & sel & (w > 0); x[q] -= (d * (1 - dist / np.maximum(L, 1e-9))[..., None])[q]          # never farther from what holds it than there is cloth between
    def apart(s):
        """folds keep off each other"""
        h = s.gap; p = s.x.reshape(-1, 3); c = np.floor(p / h).astype(np.int64); c -= c.min(0) - 1; dim = c.max(0) + 3; key = (c[:, 0] * dim[1] + c[:, 1]) * dim[2] + c[:, 2]; o = np.argsort(key, kind='stable'); ks = key[o]; w = s.w.reshape(-1); iu, iv = np.divmod(np.arange(len(p)), s.nv); dx = np.zeros_like(p); cn = np.zeros(len(p))
        for a, b, d in [(0, 0, 0), (0, 0, 1), (0, 1, -1), (0, 1, 0), (0, 1, 1)] + [(1, b, d) for b in (-1, 0, 1) for d in (-1, 0, 1)]:
            k2 = ks + (a * dim[1] + b) * dim[2] + d; lo = np.searchsorted(ks, k2, 'left'); hi = np.searchsorted(ks, k2, 'right')
            for m in range(int((hi - lo).max())):
                j = lo + m; ok = j < hi
                if (a, b, d) == (0, 0, 0): ok &= j > np.arange(len(j))
                I, J = o[ok], o[j[ok]]; f = (np.abs(iu[I] - iu[J]) + np.abs(iv[I] - iv[J])) > 2; I, J = I[f], J[f]; q = p[J] - p[I]; L = nrm(q); z = L < h; I, J, q, L = I[z], J[z], q[z], L[z]; g = q / np.maximum(L, 1e-6)[:, None] * ((h - L) * .5)[:, None]; np.add.at(dx, I, -g); np.add.at(dx, J, g); np.add.at(cn, I, 1); np.add.at(cn, J, 1)
        s.x += ((dx / np.maximum(cn, 1)[:, None]) * (w > 0)[:, None]).reshape(s.x.shape)
    def step(s, f, u0, u1, damp=0):
        dt = s.dt; prev = s.x.copy(); v = s.v; v += G * dt; v *= math.exp(-(s.drag + damp) * dt); a = v.copy(); a[1:-1] = (v[:-2] + v[2:] + v[1:-1]) / 3
        if s.nv > 1: b = a.copy(); b[:, 1:-1] = (a[:, :-2] + a[:, 2:] + a[:, 1:-1]) / 3; a = b
        v += (a - v) * s.visc; s.x = prev + v * dt; s.w[:] = 1; X = s.x.reshape(-1, 3); P = [p(f, u1) for p in s.pins]
        for on, to in P: X[on] = to; s.w.reshape(-1)[on] = 0
        for _ in range(s.it): s.solve()
        X = s.x.reshape(-1, 3); Q = prev.reshape(-1, 3)
        for c in s.col:
            i, pen, vel = c.push(X, u1, s.thick); q = pen > 0
            if q.any(): i, pen, vel = i[q], pen[q], vel[q]; mv = X[i] - Q[i] - vel * (u1 - u0); X[i] -= mv * np.minimum(1, s.mu * pen / np.maximum(nrm(mv), 1e-9))[:, None] * .9
        if s.ground is not None:
            i = np.flatnonzero(X[:, 2] < s.ground + s.thick)
            if len(i): pen = s.ground + s.thick - X[i, 2]; X[i, 2] = s.ground + s.thick; mv = X[i, :2] - Q[i, :2]; X[i, :2] -= mv * np.minimum(1, (.55 * pen + 2e-5) / np.maximum(nrm(mv), 1e-9))[:, None]
        for on, to in P: X[on] = to
        s.v = (s.x - prev) / dt; L = nrm(s.v); big = L > 14; s.v[big] *= (14 / L[big])[:, None]
    def run(s, f0, f1, settle=30):
        t, n = time.time(), s.sub; out = np.empty((f1 - f0 + 1, s.nu * s.nv, 3), np.float32)
        def frame(f, go, damp):
            for i in range(n):
                if i % max(1, n // 2) == 0: [c.look(s.x.reshape(-1, 3), f, i / n if go else 0) for c in s.col]
                if s.gap and i % 5 == 0: s.apart()
                s.step(f, i / n if go else 0, (i + 1) / n if go else 0, damp)
        for _ in range(settle): frame(f0, False, 3.5)
        out[0] = s.x.reshape(-1, 3)
        for f in range(f0, f1): frame(f, True, 0); out[f - f0 + 1] = s.x.reshape(-1, 3)
        d = nrm(np.diff(out, axis=0)) * s.fps; k = np.unravel_index(d.argmax(), d.shape); print(f'SOFT {s.nu}x{s.nv} points, {len(out)}+{settle} frames, {time.time()-t:.0f} s; fastest point {d.max():.1f} m/s at frame {f0+k[0]}'); assert np.isfinite(out).all(); return out


# ---------------------------------------------------------------- places, meshes, caches
def place(txt):
    """'Empty', 'hand.L@Rig', either with +x,y,z -> function giving the place at the current frame"""
    off = Vector((0, 0, 0))
    if '+' in txt and txt not in bpy.data.objects: txt, o = txt.rsplit('+', 1); off = Vector([float(q) for q in o.split(',')])
    if '@' in txt: b, a = txt.split('@'); a = bpy.data.objects[a]; return lambda: a.matrix_world @ a.pose.bones[b].tail + off
    o = bpy.data.objects[txt]; return lambda: o.matrix_world.translation + off
def track(L, f0, f1):
    s = bpy.context.scene; out = np.zeros((f1 - f0 + 2, len(L), 3))
    for f in range(f0, f1 + 1): s.frame_set(f); bpy.context.view_layer.update(); out[f - f0] = [tuple(p()) for p in L]
    out[-1] = out[-2]; return out
def names(t):
    """holds are separated by commas, and so are the parts of a shift: hand.L@Rig+0,.02,0"""
    out, q = [], t.split(',')
    while q:
        a = q.pop(0)
        if '+' in a and a not in bpy.data.objects: a += ',' + q.pop(0) + ',' + q.pop(0)
        out.append(a)
    return out
def cached(name, V, faces, f0, out, uv=None, smooth=True):
    os.makedirs(out, exist_ok=True); p = os.path.join(out, name + '.pc2'); V = np.ascontiguousarray(V, '<f4')
    with open(p, 'wb') as h: h.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, V.shape[1], 0., 1., V.shape[0])); h.write(V.tobytes())
    me = bpy.data.meshes.new(name); me.from_pydata(V[0].tolist(), [], faces); me.polygons.foreach_set('use_smooth', [smooth] * len(faces))
    if uv is not None: l = me.uv_layers.new(name='UVMap'); ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', ix); l.data.foreach_set('uv', uv[ix].astype(np.float32).ravel())
    old = bpy.data.objects.get(name); mats = []
    if old and old.type == 'MESH': mats = list(old.data.materials); bpy.data.objects.remove(old)
    [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('cache', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = p; m.frame_start = f0; m.play_mode = 'SCENE'; return o
def quads(nu, nv, wrap=False): return [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu - 1) for j in range(nv if wrap else nv - 1)]
def tube(P, r, seg=8):
    F, n = P.shape[:2]; t = np.linspace(0, n - 1, 2 * n - 1); i = np.clip(t.astype(int), 0, n - 2); u = (t - i)[None, :, None]; g = lambda k: P[:, np.clip(i + k, 0, n - 1)]; a, b, c, d = g(-1), g(0), g(1), g(2); Q = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3); T = np.gradient(Q, axis=1); T /= np.maximum(nrm(T), 1e-9)[..., None]; N = np.zeros_like(Q); v = np.cross(T[:, 0], [.1, .2, 1.]); N[:, 0] = v / np.maximum(nrm(v), 1e-9)[:, None]
    for j in range(1, Q.shape[1]): v = N[:, j-1] - T[:, j] * (N[:, j-1] * T[:, j]).sum(-1, keepdims=True); N[:, j] = v / np.maximum(nrm(v), 1e-9)[:, None]
    B = np.cross(T, N); a = np.arange(seg) * 2 * np.pi / seg; return (Q[:, :, None] + r * (np.cos(a)[None, None, :, None] * N[:, :, None] + np.sin(a)[None, None, :, None] * B[:, :, None])).reshape(F, -1, 3), Q.shape[1]
def lerp(T, ids, f0): return lambda f, u: (ids, T[f - f0] * (1 - u) + T[f - f0 + 1] * u)


def rope(name, holds, f0, f1, out, tail=1.2, sag=.002, r=.0125, h=.05, collide=(), ground=0., settle=40):
    T = track([place(q) for q in holds], f0, f1); span = nrm(np.diff(T, axis=1)); K = len(holds) - 1; cnt = [max(2, round(span[:, i].mean() / h)) for i in range(K)]; at = np.cumsum([0] + cnt).astype(int); nt = max(0, round(tail / h)); n = at[-1] + 1 + nt; X = np.zeros((n, 1, 3))
    for i in range(K): X[at[i]:at[i+1] + 1, 0] = np.linspace(T[0, i], T[0, i+1], cnt[i] + 1)
    e = T[0, -1]
    for j in range(nt): z = e[2] - (j + 1) * h; lo = (ground if ground is not None else -1e9) + r; X[at[-1] + 1 + j, 0] = [e[0] + max(0, lo - z), e[1], max(lo, z)]
    S = Sim(X, h, fps=bpy.context.scene.render.fps, bend=.012, sub=40, it=5, drag=.9, visc=.10, thick=r + .002, mu=.45, ground=ground); S.col = [Body(bpy.data.objects[c], f1) for c in collide]; S.pins = [lerp(T, at, f0)]; sc = np.ones((len(T), n - 1))
    for i in range(K): sc[:, at[i]:at[i+1]] = (span[:, i] * (1 + sag) / cnt[i] / h)[:, None]
    st, I = S.step, np.arange(n)
    def step(f, u0, u1, damp=0):
        S.scale = sc[f - f0] * (1 - u1) + sc[f - f0 + 1] * u1; q = np.concatenate([[0], np.cumsum(S.scale * h)]); S.teth = [((np.full((n, 1), k), np.zeros((n, 1), int)), np.abs(q - q[k])[:, None] * 1.001, ((I >= at[i]) & (I <= at[i+1]))[:, None]) for i in range(K) for k in (at[i], at[i+1])]; st(f, u0, u1, damp)
    S.step = step; P = S.run(f0, f1, settle).reshape(f1 - f0 + 1, n, 3); V, m = tube(P, r); return cached(name, V, quads(m, 8, True), f0, out), P


def sheet(name, top, height, f0, f1, out, full=1.3, ring=.16, dx=.05, collide=(), ground=0., bend=.05, settle=40, self_gap=.02):
    T = track([place(q) for q in top], f0, f1); wide = nrm(T[:, 1] - T[:, 0]).max(); nr = max(2, round(wide / ring)); per = max(2, round(wide * full / nr / dx)); nu = nr * per + 1; du = wide * full / (nu - 1); nv = round(height / dx) + 1; dv = height / (nv - 1); t = np.arange(nr + 1) / nr; R = T[:, None, 0] + (T[:, None, 1] - T[:, None, 0]) * t[None, :, None]
    a, b = T[0]; d = (b - a) / max(1e-6, nrm(b - a)); side = np.cross(d, [0, 0, 1.]); k = np.arange(nu) / per; step = nrm(b - a) / nr; amp = .5 * math.sqrt(max(0, (per * du) ** 2 - step ** 2)); X = np.zeros((nu, nv, 3)); X[:] = (a + (b - a) * (np.arange(nu) / (nu - 1))[:, None] + side * (np.sin(k * np.pi) * amp)[:, None])[:, None]; X[..., 2] -= np.arange(nv)[None] * dv; X[..., 2] = np.maximum(X[..., 2], (ground if ground is not None else -1e9) + .01)
    S = Sim(X, du, dv, fps=bpy.context.scene.render.fps, bend=bend, sub=24, it=2, drag=1.6, visc=.10, ground=ground, self_gap=min(self_gap, .7 * min(du, dv))); S.col = [Body(bpy.data.objects[c], f1) for c in collide]; ids = np.arange(nr + 1) * per * nv; S.pins = [lerp(R, ids, f0)]; ref = np.arange(nu)[:, None].repeat(nv, 1); rg = np.round(ref / per).astype(int) * per; S.teth = [((rg, np.zeros_like(rg)), np.hypot((ref - rg) * du, np.arange(nv)[None] * dv) * 1.004, np.ones((nu, nv), bool))]; P = S.run(f0, f1, settle); uv = np.stack(np.meshgrid(np.arange(nu) * du, height - np.arange(nv) * dv, indexing='ij'), -1).reshape(-1, 2); return cached(name, P, quads(nu, nv), f0, out, uv), P


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; C = a[0] if a else ''; A = dict(q.split('=', 1) for q in a[1:]); s = bpy.context.scene; f0, f1 = int(A.get('from', s.frame_start)), int(A.get('to', s.frame_end)); out = A.get('out') or bpy.path.abspath('//soft_cache'); col = [c for c in A.get('collide', '').split(',') if c]; num = lambda *k: {q: float(A[q]) for q in k if q in A}; gr = None if A.get('ground') == 'none' else float(A.get('ground', 0)); st = int(A.get('settle', 40))
    if C == 'rope': rope(A['name'], names(A['holds']), f0, f1, os.path.abspath(out), collide=col, ground=gr, settle=st, **num('tail', 'sag', 'r'))
    elif C == 'sheet': sheet(A['name'], names(A['top']), float(A['height']), f0, f1, os.path.abspath(out), collide=col, ground=gr, settle=st, **num('full', 'ring', 'dx', 'bend'))
    else: raise SystemExit(__doc__)
    if 'save' in A: s.frame_set(f0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A['save'])); print('saved', A['save'])
