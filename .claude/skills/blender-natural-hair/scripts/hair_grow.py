"""hair_grow.py in=hair_in.npz part=scalp|beard out=hair.npz [style=short|long|beard_full|beard_short|<file.json>] [any style value, e.g. length=60 clump=.7] : combs, simulates and thickens the hair. Plain Python with numpy and scipy.
Guide strands have weight and some stiffness, hang as the head moves and lie on skin and cloth; many fine strands follow them, gathered in locks. That is what makes hair look like hair instead of a stiff brush."""
import json, sys, time
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from hairpack import pack
#        length mm at the front, side, back; combed back_, down, outward by how much; parted: 1 = parted in the middle; lift: how far it stands off at the root; stiff: 1 keeps its combed shape, 0 hangs freely
STYLE = {'short': dict(count=30000, guides=900, front=45, side=30, back=32, vary=.25, back_=1.0, down=.35, outward=.0, parted=0, lift=.35, stiff=1.0, body=.010, lock=26, clump=.60, frizz=1.5, wave=1.6, radius=.09),
         'long': dict(count=32000, guides=1100, front=330, side=320, back=300, vary=.10, back_=.55, down=1.0, outward=.0, parted=1, lift=.12, stiff=.12, body=.014, lock=30, clump=.70, frizz=2.0, wave=5.0, radius=.09),
         'beard_full': dict(mustache=15, count=35000, guides=800, front=95, side=45, back=45, vary=.22, back_=-.05, down=1.0, outward=.0, parted=0, lift=.45, stiff=.8, body=.006, lock=30, clump=.72, frizz=1.8, wave=2.2, radius=.12),
         'beard_short': dict(mustache=8, count=30000, guides=700, front=16, side=11, back=10, vary=.30, back_=-.02, down=1.0, outward=.0, parted=0, lift=.55, stiff=1.3, body=.003, lock=18, clump=.35, frizz=.8, wave=.5, radius=.11)}
U = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Surface:
    """skin and cloth as a smooth surface: distance from the nearest points and their normals"""
    def __init__(s, d): s.V, s.N, s.gap = d['V'].astype(float), d['N'].astype(float), np.where(d['cloth'] > 0, .004, 0.); s.F = len(s.V)
    def at(s, f, u): a, b = min(f, s.F - 1), min(f + 1, s.F - 1); s.v = s.V[a] * (1 - u) + s.V[b] * u; s.n = U(s.N[a] * (1 - u) + s.N[b] * u); s.vel = s.V[b] - s.V[a]; s.t = cKDTree(s.v)
    def push(s, x, prev, du, g):
        d, i = s.t.query(x, 6, distance_upper_bound=.07, workers=2); ok = np.isfinite(d); i = np.where(ok, i, 0); w = np.where(ok, 1 / (d ** 2 + .007 ** 2) ** 2, 0); q = w.sum(1); k = np.flatnonzero(q > 0); i, w = i[k], w[k] / q[k, None]; n = U((s.n[i] * w[..., None]).sum(1)); sd = (((x[k][:, None] - s.v[i]) * s.n[i]).sum(-1) * w).sum(1)
        pen = np.where(sd > -.05, g[k] + (s.gap[i] * w).sum(1) - sd, 0); q = pen > 0; k, n, pen, i, w = k[q], n[q], pen[q], i[q], w[q]; x[k] += n * np.minimum(pen, .012)[:, None]
        if prev is not None: mv = x[k] - prev[k] - (s.vel[i] * w[..., None]).sum(1) * du; mv -= n * (mv * n).sum(1, keepdims=True); l = np.linalg.norm(mv, axis=1); x[k] -= mv * np.minimum(1, (.35 * pen + 2e-5) / np.maximum(l, 1e-9))[:, None]          # and it rubs


def roots(d, part, n, rg):
    V, T, w = d['rest'], d['tri'], d['w_' + part]; T = T[w[T].min(1) > 0]; a, b, c = (V[T[:, k]] for k in range(3)); nn = np.cross(b - a, c - a); area = np.linalg.norm(nn, axis=1); p = area * w[T].mean(1); k = rg.choice(len(T), n, p=p / p.sum()); u = rg.random((n, 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; X = a[k] + (b[k] - a[k]) * u[:, :1] + (c[k] - a[k]) * u[:, 1:]; N = U(nn[k]); N = U(N[cKDTree(X).query(X, 24)[1]].mean(1))
    e = cKDTree(V[w > 0]); rim = V[np.unique(T[w[T].min(1) > 0])]; return X, N


def main(A):
    t0 = time.time(); d = dict(np.load(A['in'])); part = A.get('part', 'scalp'); st = A.get('style', 'short' if part == 'scalp' else 'beard_full'); P = dict(STYLE.get(st) or {**STYLE['short'], **json.load(open(st))}); P.setdefault('mustache', 0); P.update({k: float(v) for k, v in A.items() if k in P}); rg = np.random.default_rng(int(A.get('seed', 7))); K = int(A.get('points', 9 if max(P['front'], P['back']) < 150 else 16)); s = np.linspace(0, 1, K); NC, NG = int(P['count']), int(P['guides'])
    X, N = roots(d, part, NC, rg); S = Surface(d); M = d['M']; F = len(M); lo, hi = X.min(0), X.max(0); mid = (lo[0] + hi[0]) / 2; fr = (X[:, 1] - lo[1]) / (hi[1] - lo[1]); sg = np.where(X[:, 0] > mid, 1, -1)
    L = np.interp(fr, [0, .5, 1], [P['front'], P['side'], P['back']]) * (1 + P['vary'] * (rg.random(NC) - .7)) / 1000
    lipz = 0
    if part == 'beard' and P['mustache']:          # the upper lip: short and brushed to the sides, or it hangs over the mouth like a curtain
        c = (np.abs(X[:, 0] - mid) < .008) & (fr < .3); z = np.sort(X[c, 2]); g = np.diff(z); k = int(g.argmax()) if len(g) else 0; lipz = (z[k] + z[k + 1]) / 2 if len(g) and g[k] > .006 else np.percentile(X[c, 2], 72); must = (X[:, 2] > lipz) & (np.abs(X[:, 0] - mid) < .032) & (fr < .35); L = np.where(must, np.minimum(L, P['mustache'] / 1000 * rg.uniform(.6, 1, NC)), L)
    if part == 'scalp' and P['parted']: D = np.stack([sg * .9 * np.clip(1 - fr * 1.2, .15, 1), np.full(NC, P['back_']), np.full(NC, -P['down'])], 1)          # parted in the middle, falling to both sides
    else: D = np.stack([sg * P['outward'], np.full(NC, P['back_']), np.full(NC, -P['down'])], 1)
    if lipz: D[must] = np.stack([sg * (.35 + 25 * np.abs(X[:, 0] - mid)), np.full(NC, .1), np.full(NC, -.75)], 1)[must]
    D = U(U(D) + rg.normal(0, .08, (NC, 3))); G = rg.choice(NC, NG, replace=False); inv = lambda q, f=0: (q - M[f][:3, 3]) @ M[f][:3, :3]; out_ = lambda q, m: q @ m[:3, :3].T + m[:3, 3]
    tall = rg.random(NC); gap = lambda ix: .0006 + tall[ix][:, None] * P['body'] * np.sin(np.pi * np.clip(.10 + .85 * s, 0, 1))[None]          # hair lies in layers, so it has body
    # comb: walk from the root along the skin
    seg = L[G] / (K - 1); S.at(0, 0); x = np.empty((NG, K, 3)); x[:, 0] = X[G]; dr = U(D[G] - N[G] * (D[G] * N[G]).sum(1, keepdims=True) * .9 + P['lift'] * N[G]); gg = gap(G)
    for k in range(1, K): x[:, k] = x[:, k - 1] + dr * seg[:, None]; y = out_(x[:, k], M[0]); [S.push(y, None, 0, gg[:, k]) for _ in range(3)]; x[:, k] = inv(y); fall = np.clip((k * seg - .06) / .06, 0, 1)[:, None]; dr = U(U(x[:, k] - x[:, k - 1]) * .55 + (D[G] * (1 - fall) + np.array([0, .04, -1.]) * 1.6 * fall) * .45)          # past the first hand's breadth hair simply falls; x[:, k] = x[:, k - 1] + U(x[:, k] - x[:, k - 1]) * seg[:, None]
    rest = x; stiff = np.interp(s, [0, .15, .35, 1], [1, .5, .14, .035]) * P['stiff']; stiff[:2] = 1; stiff = np.minimum(stiff, 1); SUB = int(A.get('sub', 4)); dt = 1 / float(d['fps']) / SUB; Mt = lambda f, u: M[min(f, F - 1)] * (1 - u) + M[min(f + 1, F - 1)] * u
    def step(x, v, f, u):
        m, m0 = Mt(f, u), Mt(f, max(0, u - 1 / SUB)); tg = out_(rest, m); vh = (tg - out_(rest, m0)) / dt; S.at(f, u); prev = x; x = x + v * dt + np.array([0, 0, -9.81]) * dt * dt; x = x + (tg - x) * (stiff * np.where(stiff >= 1, 1, .5))[None, :, None]; x[:, :2] = tg[:, :2]
        for _ in range(2):
            for k in range(2, K): x[:, k] = x[:, k - 1] + U(x[:, k] - x[:, k - 1]) * seg[:, None]
            y = x[:, 2:].reshape(-1, 3); S.push(y, prev[:, 2:].reshape(-1, 3), 1 / SUB, gg[:, 2:].reshape(-1)); x[:, 2:] = y.reshape(NG, K - 2, 3)
        r = ((x - prev) / dt - vh) * .25; l = np.linalg.norm(r, axis=-1, keepdims=True); return x, vh + r * np.minimum(1, .6 / np.maximum(l, 1e-9))          # air and the other hairs brake it: it follows the head and settles
    x = out_(rest, M[0]); v = np.zeros_like(x)
    for _ in range(70): x, v = step(x, v, 0, 0)
    H = np.empty((F, NG, K, 3))
    for f in range(F):
        H[f] = inv(x, f)
        for j in range(SUB): x, v = step(x, v, f, (j + 1) / SUB)
    H = gaussian_filter1d(H, 1.3, axis=0, mode='nearest'); base = H[0]; shake = np.linalg.norm(np.diff(H, 2, axis=0), axis=-1) * 1000 if F > 2 else np.zeros(1)
    # the fine strands between the guides, in locks that taper to a point
    key = np.c_[X, sg * .5 * P['parted'] * (np.abs(X[:, 0] - mid) > .002)]; dd, ii = cKDTree(key[G]).query(key, 3); w = 1 / (dd + .0015) ** 2; w /= w.sum(1, keepdims=True); LG = L[G]; long = np.clip(L / np.maximum((LG[ii] * w).sum(1), 1e-6), .4, 1.6); rel = base - base[:, :1]; Z = X[:, None] + (rel[ii] * w[..., None, None]).sum(1) * long[:, None, None]
    Lk = rg.choice(NC, max(8, int(NC / P['lock'])), replace=False); dl, o = cKDTree(key[Lk]).query(key); own = Lk[o]; near = dl < .014; cl = P['clump'] * s ** 1.2; tgt = Z[own] + (Z[:, :1] - Z[own][:, :1]) * (1 - .85 * s[None, :, None]); Z = Z + (tgt - Z) * cl[None, :, None] * near[:, None, None]
    wig = lambda n: (lambda pr, ph: sum(pr[:, i][:, None] * np.sin(s[None, :, None] * (3 + 4 * i) + ph[:, i][:, None]) / (1 + i) for i in range(2)))(rg.normal(0, 1, (n, 2, 3)), rg.uniform(0, 6.28, (n, 2, 1))); fz, wv = wig(NC), wig(len(Lk))[o]; Z = Z + (fz - fz[:, :1]) * P['frizz'] / 1000 * s[None, :, None] + (wv - wv[:, :1]) * P['wave'] / 1000 * s[None, :, None]
    S.at(0, 0); y = out_(Z[:, 1:].reshape(-1, 3), M[0]); g = gap(np.arange(NC))[:, 1:].reshape(-1) * .5; [S.push(y, None, 0, g) for _ in range(3)]; Z[:, 1:] = inv(y).reshape(NC, K - 1, 3)
    pack(A['out'], Z, ii, w, long, H - base[None], M, np.tile(np.interp(s, [0, .5, 1], [1, .9, .35]) * P['radius'] / .09, NC)); print(f"{part} ({st}): {NC} strands of {K} points, {F} frames, lengths {1000*np.percentile(L,5):.0f} to {1000*np.percentile(L,95):.0f} mm; the tips move up to {1000*np.linalg.norm((H-base)[:,:,-1],axis=-1).max():.0f} mm against the head, shake {shake.mean():.2f} mm on average ({np.percentile(shake,99.9):.2f} at 99.9%); {time.time()-t0:.0f} s -> {A['out']}")


if __name__ == '__main__': main(dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a))
