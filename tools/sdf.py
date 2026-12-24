"""Sculpting with signed distances: smooth-blended shapes -> skinned, coloured, shaded meshes.
Every model in the game is made here from code (see sculpt.py)."""
import numpy as np, struct, json
from skimage import measure
from scipy.ndimage import map_coordinates
import fast_simplification

_rng = np.random.default_rng(7)
_lat = _rng.random((32, 32, 32)).astype(np.float32) * 2 - 1

def noise(p, f=1.0, seed=0.0):
    q = (p * f + seed) % 32
    return map_coordinates(_lat, [q[..., 0].ravel(), q[..., 1].ravel(), q[..., 2].ravel()], order=1, mode='grid-wrap').reshape(p.shape[:-1])

def fbm(p, f=1.0, o=3, seed=0.0):
    s = 0; a = 1; t = 0
    for i in range(o):
        s = s + a * noise(p, f * 2 ** i, seed + i * 5.3); t += a; a *= .5
    return s / t

V = lambda *a: np.array(a, np.float32)

class Prim:
    def __init__(s, fn, lo, hi, col, bone, k, em, gloss, cut, wind):
        s.fn, s.lo, s.hi, s.col, s.bone, s.k, s.em, s.gloss, s.cut, s.wind = fn, np.array(lo), np.array(hi), col, bone, k, em, gloss, cut, wind

def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def rot(rx=0, ry=0, rz=0):
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    return (np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])).astype(np.float32)

class Model:
    def __init__(s, k=.04):
        s.p = []; s.k = k; s.bones = []; s.disp = None; s.paint = None; s.mirror_names = True
    # skeleton: name, parent, position
    def bone(s, name, parent, pos): s.bones.append((name, parent, tuple(float(x) for x in pos)))
    def bi(s, n): return [b[0] for b in s.bones].index(n) if n is not None and s.bones else 0
    def _add(s, fn, lo, hi, col, bone, k, em=0, gloss=.2, cut=False, wind=0):
        s.p.append(Prim(fn, lo, hi, hexc(col), bone, s.k if k is None else k, em, gloss, cut, wind)); return s
    def cone(s, a, b, ra, rb, col, bone=None, k=None, **kw):
        a, b = V(*a), V(*b); ba = b - a; L2 = float(ba @ ba) + 1e-9
        def f(p):
            h = np.clip(((p - a) @ ba) / L2, 0, 1)
            return np.linalg.norm(p - a - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)
        R = max(ra, rb); return s._add(f, np.minimum(a, b) - R, np.maximum(a, b) + R, col, bone, k, **kw)
    def ell(s, c, r, col, bone=None, k=None, R=None, **kw):
        c, r = V(*c), V(*r); R = np.eye(3, dtype=np.float32) if R is None else R
        def f(p):
            q = (p - c) @ R; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1) + 1e-6
            return k0 * (k0 - 1) / k1
        e = float(max(r)); return s._add(f, c - e, c + e, col, bone, k, **kw)
    def box(s, c, h, col, bone=None, k=None, R=None, r=.02, **kw):
        c, h = V(*c), V(*h) - r; R = np.eye(3, dtype=np.float32) if R is None else R
        def f(p):
            q = np.abs((p - c) @ R) - h
            return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
        e = float(np.linalg.norm(h) + r); return s._add(f, c - e, c + e, col, bone, k, **kw)
    def cyl(s, x, z, y0, y1, r0, r1, col, bone=None, k=None, **kw): # upright, flat at both ends
        def f(p):
            h = np.clip((p[..., 1] - y0) / (y1 - y0), 0, 1); d = np.hypot(p[..., 0] - x, p[..., 2] - z) - (r0 + (r1 - r0) * h); e = np.abs(p[..., 1] - (y0 + y1) / 2) - (y1 - y0) / 2
            return np.minimum(np.maximum(d, e), 0) + np.hypot(np.maximum(d, 0), np.maximum(e, 0))
        R = max(r0, r1); return s._add(f, V(x - R, y0, z - R), V(x + R, y1, z + R), col, bone, k, **kw)
    def tube(s, pts, rads, col, bone=None, k=None, **kw):
        for i in range(len(pts) - 1): s.cone(pts[i], pts[i + 1], rads[i], rads[i + 1], col, bone, k, **kw)
        return s
    # many-segment tube as ONE shape, for roots and branches
    def curve(s, pts, rads, col, bone=None, k=None, **kw):
        P = np.array(pts, np.float32); Rr = np.array(rads, np.float32)
        def f(p):
            d = None
            for i in range(len(P) - 1):
                ba = P[i + 1] - P[i]; h = np.clip(((p - P[i]) @ ba) / (float(ba @ ba) + 1e-9), 0, 1)
                e = np.linalg.norm(p - P[i] - h[..., None] * ba, axis=-1) - (Rr[i] + (Rr[i + 1] - Rr[i]) * h)
                d = e if d is None else np.minimum(d, e)
            return d
        m = Rr.max(); return s._add(f, P.min(0) - m, P.max(0) + m, col, bone, k, **kw)

    def dist(s, P):
        d = np.full(P.shape[:-1], 9., np.float32)
        for q in s.p:
            e = q.fn(P)
            if q.cut: h = np.clip(.5 - .5 * (d + e) / q.k, 0, 1); d = d * (1 - h) - e * h + q.k * h * (1 - h)
            else: h = np.clip(.5 + .5 * (d - e) / q.k, 0, 1); d = d * (1 - h) + e * h - q.k * h * (1 - h)
        return d

    def build(s, step, tris, ground=False, ao=(.03, .08, .18, .4), smooth_normals=True):
        pos = [q for q in s.p if not q.cut]
        lo = np.min([q.lo for q in pos], 0) - step * 4 - .06; hi = np.max([q.hi for q in pos], 0) + step * 4 + .06
        if ground: lo[1] = max(lo[1], -.6)
        n = np.ceil((hi - lo) / step).astype(int) + 1
        ax = [(lo[i] + np.arange(n[i]) * step).astype(np.float32) for i in range(3)]
        D = np.full(n, 9., np.float32)
        for q in s.p:
            m = q.k + step * 3 + .08
            i0 = np.clip(((q.lo - m - lo) / step).astype(int), 0, n - 1); i1 = np.clip(((q.hi + m - lo) / step).astype(int) + 2, 1, n)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(i0[i], i1[i]) for i in range(3))
            P = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1)
            e = q.fn(P); d = D[sl]
            if q.cut: h = np.clip(.5 - .5 * (d + e) / q.k, 0, 1); D[sl] = d * (1 - h) - e * h + q.k * h * (1 - h)
            else: h = np.clip(.5 + .5 * (d - e) / q.k, 0, 1); D[sl] = d * (1 - h) + e * h - q.k * h * (1 - h)
        if s.disp is not None:
            near = np.abs(D) < .3; I = np.argwhere(near); P = (lo + I * step).astype(np.float32); D[near] += s.disp(P)
        v, f, _, _ = measure.marching_cubes(D, 0, spacing=(step,) * 3); v = (v + lo).astype(np.float32); f = f[:, ::-1]
        if len(f) > tris: v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=tris, agg=4)
        v = np.asarray(v, np.float32); f = np.asarray(f, np.int64)
        def samp(P):
            q = ((P - lo) / step).T; return map_coordinates(D, q, order=1, mode='nearest')
        e = step * 1.2
        N = np.stack([samp(v + e * np.eye(3)[i]) - samp(v - e * np.eye(3)[i]) for i in range(3)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        if (np.einsum('ij,ij->i', fn, N[f[:, 0]]) < 0).mean() > .5: f = f[:, ::-1]
        occ = np.zeros(len(v))
        dirs = [N] + [(N + .8 * d) / np.linalg.norm(N + .8 * d, axis=1, keepdims=True) for d in np.concatenate([np.eye(3), -np.eye(3)])]
        for dr in dirs:
            for a in ao: occ += np.clip((a - samp(v + dr * a)) / a, 0, 1) * (1 if a < .2 else .8)
        occ = np.clip(1 - occ / (len(dirs) * len(ao)) * 1.75, .08, 1)
        ds = np.stack([q.fn(v) for q in pos], 1)
        w = np.exp(-(ds - ds.min(1, keepdims=True)) / getattr(s, 'soft', .008)); w /= w.sum(1, keepdims=True)
        col = w @ np.array([q.col for q in pos]); em = w @ np.array([q.em for q in pos]); gl = w @ np.array([q.gloss for q in pos]); wi = w @ np.array([q.wind for q in pos], float)
        if s.paint is not None: col, em, gl = s.paint(v, N, col, em, gl, occ)
        out = dict(v=v, n=N, f=f, c=np.clip(col, 0, 1), ao=occ, em=np.clip(em, 0, 1), gl=np.clip(gl, 0, 1), wi=np.clip(wi, 0, 1))
        if s.bones:
            nb = len(s.bones); bd = np.full((len(v), nb), 9.)
            for j, q in enumerate(pos): b = s.bi(q.bone); bd[:, b] = np.minimum(bd[:, b], ds[:, j])
            W = np.exp(-(bd - bd.min(1, keepdims=True)) / .028); idx = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, idx, 1); ww /= ww.sum(1, keepdims=True)
            out['si'] = idx; out['sw'] = ww
        return out

def pack(path, models):
    """models: {name: (built, bones)} -> one file: json header + binary"""
    head = {}; blob = bytearray()
    def put(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(a.tobytes()); return o
    for name, (m, bones) in models.items():
        nv = len(m['v']); c = m['v'].min(0); e = float((m['v'].max(0) - c).max()) or 1
        h = dict(nv=nv, ni=int(m['f'].size), off=[float(x) for x in c], scale=e / 65535)
        h['p'] = put(np.c_[np.round((m['v'] - c) / e * 65535), np.zeros(nv)].astype('<u2'))
        h['n'] = put(np.c_[np.round(m['n'] * 127), np.zeros(nv)].astype('i1'))
        h['c'] = put(np.round(np.c_[m['c'], m['ao']] * 255).astype('u1'))
        h['x'] = put(np.round(np.c_[m['em'], m['gl'], m['wi'], np.zeros(nv)] * 255).astype('u1'))
        h['i'] = put(m['f'].astype('<u2' if nv < 65536 else '<u4'))
        if 'si' in m:
            h['si'] = put(m['si'].astype('u1')); sw = np.round(m['sw'] * 255); sw[:, 0] += 255 - sw.sum(1); h['sw'] = put(sw.astype('u1'))
            h['bones'] = [[b[0], [x[0] for x in bones].index(b[1]) if b[1] else -1, *b[2]] for b in bones]
        head[name] = h; print(f'{name:12s} {nv:6d} verts {m["f"].shape[0]:6d} tris')
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<I', len(j)) + j + bytes(blob)); print(path, (len(j) + len(blob)) // 1024, 'KB')
