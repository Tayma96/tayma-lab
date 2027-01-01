"""hairpack.py : simulated hair in little space. Kept are the strands as they lie on the resting head (R0) and, for each frame, only how far some hundreds of guide strands have moved from there;
every strand follows the three guides nearest to it. A whole beard takes about 10 MB instead of 400. Plain numpy, so Blender can read it too.
  pack(path, R0, ii, w, fac, dsp, M, rad)    R0 (N,K,3) m, ii/w (N,3) guides and weights, fac (N) how much of their movement, dsp (F,G,K,3) m seen from the head, M (F,4,4) head to body space, rad (N*K)
  h = Hair(path); h.at(t) -> (N,K,3) at frame t (0-based, may lie between two frames); h.rad; h.n, h.K, h.F"""
import numpy as np
def pack(path, R0, ii, w, fac, dsp, M, rad): np.savez(path, pack=1, R0=R0.astype(np.float32), ii=ii.astype(np.uint16), w=w.astype(np.float32), fac=fac.astype(np.float32), dsp=np.clip(np.round(dsp*1e5), -32767, 32767).astype(np.int16), M=np.asarray(M, np.float64), rad=rad.astype(np.float32), K=R0.shape[1])
class Hair:
    def __init__(s, path, part=1.0):
        d = np.load(path); s.d = {k: d[k] for k in ('R0', 'ii', 'w', 'fac', 'dsp', 'M')}; s.F = len(s.d['dsp']); N, s.K, _ = s.d['R0'].shape; s.rad = d['rad'].reshape(N, s.K)
        if part < 1: q = np.sort(np.random.default_rng(5).choice(N, max(400, int(N*part)), replace=False)); [s.d.__setitem__(k, s.d[k][q]) for k in ('R0', 'ii', 'w', 'fac')]; s.rad = s.rad[q]          # far off fewer strands do
        s.n = len(s.d['R0']); s.wf = (s.d['w']*s.d['fac'][:, None]).astype(np.float32)
    def frame(s, f):
        g = s.d['dsp'][f].astype(np.float32)*1e-5; ii = s.d['ii']; y = s.d['R0'].copy()
        for k in range(ii.shape[1]): y += g[ii[:, k]]*s.wf[:, k, None, None]
        M = s.d['M'][f]; return y@M[:3, :3].T.astype(np.float32)+M[:3, 3].astype(np.float32)
    def at(s, t):
        t = min(max(t, 0), s.F-1); i = int(t); u = t-i; a = s.frame(i); return a if u < 1e-4 else a*(1-u)+s.frame(i+1)*u
