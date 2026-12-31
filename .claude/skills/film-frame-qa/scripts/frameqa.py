"""frameqa.py : looks through rendered frames or a video for faults a viewer would notice, and lays frames out so they can be looked at.
    python frameqa.py faults  <folder|video> ..               missing or broken frames, black dropouts, flicker, jumps
    python frameqa.py sheet   <folder|video> [n=24] [cols=6] [w=320] out=sheet.jpg         evenly spaced frames
    python frameqa.py strip   <folder|video> from=80 to=100 [box=.4,.2,.7,.6] [every=1] [w=260] out=strip.jpg          every frame of one spot, side by side
    python frameqa.py compare <old> <new> [n=6] out=diff.jpg         where two versions differ most: old, new, and the difference
box: left, top, right, bottom as fractions of the picture."""
import glob, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageChops, ImageDraw


class Frames:
    """a folder of numbered pictures, or a video, by frame number"""
    def __init__(s, p):
        s.p = p; s.name = os.path.basename(os.path.normpath(p)); s.video = os.path.isfile(p)
        if s.video:
            q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=width,height,nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(','); s.w, s.h, n = map(int, q[:3]); s.nums = list(range(1, n + 1))
        else:
            F = [f for f in glob.glob(p + '/*') if re.search(r'\d+\.(jpe?g|png)$', f, re.I) and not os.path.basename(f).startswith('_')]; s.f = {int(re.search(r'(\d+)\.\w+$', f)[1]): f for f in F}; s.nums = sorted(s.f)
            if not s.nums: raise SystemExit(f'no numbered pictures in {p}')
            s.w, s.h = Image.open(s.f[s.nums[0]]).size
    def stream(s, w):
        """every frame, small, in order"""
        h = round(s.h * w / s.w / 2) * 2
        if s.video:
            q = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', s.p, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            for n in s.nums:
                b = q.stdout.read(w * h * 3)
                if len(b) < w * h * 3: break
                yield n, np.frombuffer(b, np.uint8).reshape(h, w, 3)
        else:
            def one(n):
                try: im = Image.open(s.f[n]); im.draft('RGB', (w, h)); return n, np.asarray(im.convert('RGB').resize((w, h), Image.BOX))
                except Exception as e: return n, None
            with ThreadPoolExecutor(6) as ex: yield from ex.map(one, s.nums)
    def get(s, n):
        if not s.video: return Image.open(s.f[n]).convert('RGB')
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', s.p, '-vf', f'select=eq(n\\,{n-1})', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; return Image.frombytes('RGB', (s.w, s.h), b)


def faults(p):
    F = Frames(p); say = []; W = 480
    if not F.video:
        st = np.diff(F.nums); step = int(np.median(st)) if len(st) else 1; gap = [f'{a+step}..{b-step}' for a, b in zip(F.nums, F.nums[1:]) if b - a > step]
        if gap: say.append('frames missing: ' + ', '.join(gap[:10]))
        z = np.array([os.path.getsize(F.f[n]) for n in F.nums]); m = np.array([np.median(z[max(0, i - 5):i + 6]) for i in range(len(z))]); bad = [F.nums[i] for i in np.flatnonzero(z < .6 * m)]
        if bad: say.append(f'suspiciously small files (black or broken?): {bad[:12]}')
    N, S, broken = [], [], []
    for n, a in F.stream(W): (N.append(n), S.append(a)) if a is not None else broken.append(n)
    if broken: say.append(f'cannot be opened: {broken[:12]}')
    S = np.array(S); hi = S.max(3); h, w = hi.shape[1:]; k = 12; H, V = h // k, w // k
    # a patch that is bright, turns black from one frame to the next, and is not simply something dark moving past
    for way, (a, b) in (('turns black', (hi[:-1], hi[1:])), ('comes back from black', (hi[1:], hi[:-1]))):
        m = (a > 55) & (b < 12); c = m[:, :H * k, :V * k].reshape(len(m), H, k, V, k).sum((2, 4)); top = c.reshape(len(m), -1).max(1)
        for i in np.flatnonzero(top > .30 * k * k):
            near = np.concatenate([top[max(0, i - 3):i], top[i + 1:i + 4]])
            if top[i] > 2.2 * max(1, near.max() if len(near) else 0): y, x = np.unravel_index(c[i].argmax(), c[i].shape); say.append(f'frame {N[i+1]}: a patch {way} near ({(x+.5)/V:.2f}, {(y+.5)/H:.2f})')
    if len(S) > 4:
        q = S[:, :H * k, :V * k].mean(3).reshape(len(S), H, k, V, k).mean((2, 4)); z = q[1:-1] - (q[:-2] + q[2:]) / 2; alt = np.minimum(np.abs(z[:-1]), np.abs(z[1:])) * (np.sign(z[:-1]) != np.sign(z[1:])); run = 6; held = np.array([alt[i:i + run].min(0) for i in range(max(1, len(alt) - run + 1))])          # it has to go up and down for some frames; a striped sleeve going by does so only once or twice
        f_, y, x = np.unravel_index(held.argmax(), held.shape)
        if held.max() > 3: say.append(f'flicker (brightness up and down, frame after frame) near ({(x+.5)/V:.2f}, {(y+.5)/H:.2f}) from frame {N[f_+1]}: by at least {held.max():.1f} of 255')
        d = np.abs(np.diff(q, axis=0)).mean((1, 2)); med = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); j = [N[i + 1] for i in np.flatnonzero((d > 5 * med + 2.5))]
        if j: say.append(f'the picture jumps (a cut, or something that pops) at {j[:12]}')
        same = [N[i + 1] for i in np.flatnonzero(np.abs(np.diff(S.astype(np.int16), axis=0)).max((1, 2, 3)) == 0)] if len(S) < 1500 else []
        if same: say.append(f'the same picture twice: {same[:12]}')
    print(f'{F.name}: {len(N)} frames, {F.w}x{F.h}'); print('\n'.join('  ' + x for x in say[:40]) if say else '  nothing found'); return say


def lay(T, cols, out):
    w, h = T[0][1].size; S = Image.new('RGB', (cols * w, -(-len(T) // cols) * h)); d = ImageDraw.Draw(S)
    for i, (t, im) in enumerate(T): S.paste(im, (i % cols * w, i // cols * h)); d.text((i % cols * w + 4, i // cols * h + 3), str(t), fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); S.save(out, quality=90); print(out, S.size)


def main():
    C = sys.argv[1] if len(sys.argv) > 1 else ''; A = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a and not os.path.exists(a)); P = [a for a in sys.argv[2:] if '=' not in a or os.path.exists(a)]
    if C not in ('faults', 'sheet', 'strip', 'compare') or not P: raise SystemExit(__doc__)
    if C == 'faults': raise SystemExit(1 if [f for p in P for f in faults(p)] else 0)
    F = Frames(P[0]); out = A.get('out', f'{C}.jpg'); fit = lambda im, w: im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS); b = [float(x) for x in A.get('box', '0,0,1,1').split(',')]; cut = lambda im: im.crop((round(b[0] * im.width), round(b[1] * im.height), round(b[2] * im.width), round(b[3] * im.height)))
    if C == 'sheet': n = min(int(A.get('n', 24)), len(F.nums)); N = [F.nums[i] for i in np.linspace(0, len(F.nums) - 1, n).round().astype(int)]; lay([(i, fit(cut(F.get(i)), int(A.get('w', 320)))) for i in N], int(A.get('cols', 6)), out)
    if C == 'strip': N = [i for i in F.nums if int(A['from']) <= i <= int(A['to'])][::int(A.get('every', 1))]; lay([(i, fit(cut(F.get(i)), int(A.get('w', 260)))) for i in N], int(A.get('cols', 7)), out)
    if C == 'compare':
        E = Frames(P[1]); a, e = dict(F.stream(240)), dict(E.stream(240)); both = [i for i in a if i in e]; d = {i: float(np.abs(a[i].astype(int) - e[i]).reshape(-1, 3).max(1).__ge__(24).mean()) for i in both}; print(f'{len(both)} frames in both; changed area on average {100*np.mean(list(d.values())):.2f}%'); L = []
        for i in sorted(d, key=d.get, reverse=True):
            if all(abs(i - j) > max(4, len(both) // 20) for j in L): L.append(i)
            if len(L) == int(A.get('n', 6)): break
        T = []
        for i in sorted(L): x, y = fit(cut(F.get(i)), 420), fit(cut(E.get(i)), 420); y = y.resize(x.size); T += [(f'{i} old', x), (f'{i} new, {100*d[i]:.1f}% changed', y), (f'{i} difference', ImageChops.difference(x, y).point(lambda v: min(255, v * 3)))]
        lay(T, 3, out)


if __name__ == '__main__': main()
