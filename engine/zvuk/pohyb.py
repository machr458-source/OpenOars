# Follows one place of a video: how the marked rectangle moves, turns and grows. Used by the repair, so that the new picture stays on the thing it belongs to.
import numpy as np, cv2
def _gray(f, s): return cv2.cvtColor(cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else f, cv2.COLOR_RGB2GRAY)
def _h(m): return np.vstack([m, [0, 0, 1]])
def _box(M, b): x, y, w, h = b; return cv2.transform(np.float32([[[x, y], [x + w, y], [x + w, y + h], [x, y + h]]]), M[:2].astype(np.float32))[0]
def _step(a, b, poly):                                                             # movement between two pictures inside the place; None = cannot be told (cut, water, plain sky)
    m = np.zeros_like(a); cv2.fillConvexPoly(m, np.int32(poly.round()), 255); p = cv2.goodFeaturesToTrack(a, 300, .01, 4, mask=m)
    if p is None or len(p) < 12: return None
    k = dict(winSize=(21, 21), maxLevel=4); q, s, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, **k); r, z, _ = cv2.calcOpticalFlowPyrLK(b, a, q, None, **k)
    g = (s.ravel() > 0) & (z.ravel() > 0) & (np.abs(r - p).reshape(-1, 2).max(1) < .7); p, q = p.reshape(-1, 2)[g], q.reshape(-1, 2)[g]
    if len(p) < 12 or g.mean() < .35: return None
    M, i = cv2.estimateAffinePartial2D(p, q, method=cv2.RANSAC, ransacReprojThreshold=1.2, maxIters=1000, confidence=.995)
    if M is None or i.mean() < .5 or not .8 < np.hypot(M[0, 0], M[1, 0]) < 1.25: return None
    return _h(M)
def _settle(R, g, T, b):                                                          # small correction against the picture the place was marked in: the big shapes have to sit on top of each other
    k = min(1., 220 / max(b[2:])); D = np.diag([1 / k, 1 / k, 1.]); w, h = max(16, int(b[2] * k)), max(16, int(b[3] * k)); A = np.float64([[1, 0, b[0]], [0, 1, b[1]], [0, 0, 1]])
    cut = lambda f, t: cv2.GaussianBlur(cv2.warpAffine(f, (t @ A @ D)[:2], (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), (0, 0), 2); r = cut(R, np.eye(3)); C = A @ D
    m = np.full_like(r, 255); H, W = g.shape; inside = cv2.warpAffine(np.full((H, W), 255, np.uint8), (T @ C)[:2], (w, h), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP); m[cv2.erode(inside, np.ones((9, 9), np.uint8)) == 0] = 0
    if m.mean() < 90: return T                                                     # mostly out of the picture
    for _ in range(3):
        c = cut(g, T); p = cv2.goodFeaturesToTrack(r, 150, .02, 6, mask=m)
        if p is None or len(p) < 10: return T
        o = dict(winSize=(31, 31), maxLevel=2); q, s, _e = cv2.calcOpticalFlowPyrLK(r, c, p, None, **o); z, u, _e = cv2.calcOpticalFlowPyrLK(c, r, q, None, **o); v = (s.ravel() > 0) & (u.ravel() > 0) & (np.abs(z - p).reshape(-1, 2).max(1) < 1.); p, q = p.reshape(-1, 2)[v], q.reshape(-1, 2)[v]
        if len(p) < 10 or v.mean() < .4: return T
        M, i = cv2.estimateAffinePartial2D(p, q, method=cv2.RANSAC, ransacReprojThreshold=2.5, maxIters=1000, confidence=.995)
        if M is None or i.mean() < .5 or not .85 < np.hypot(M[0, 0], M[1, 0]) < 1.18 or np.abs(cv2.transform(np.float32([[[0, 0], [w, 0], [w, h], [0, h]]]), M)[0] - np.float32([[0, 0], [w, 0], [w, h], [0, h]])).max() > .3 * max(w, h): return T
        T = T @ C @ _h(M) @ np.linalg.inv(C)
        if np.abs(M - np.float64([[1, 0, 0], [0, 1, 0]])).max() < .15: break
    return T
def follow(frames, ref, box):
    """frames: iterator of RGB pictures, ref: number of the picture the rectangle was marked in -> list of 3x3 matrices (place in ref -> place in picture n), numbers of cuts"""
    G = []; s = 1.
    for f in frames:
        if not G: s = min(1., 720 / max(f.shape[:2]))
        G.append(_gray(f, s))
    n = len(G); ref = min(max(0, ref), n - 1); b = [c * s for c in box]; S = np.diag([s, s, 1.]); T = [None] * n; T[ref] = np.eye(3); cuts = set()
    for d in (1, -1):
        i = ref; key = ref                                                         # measured against an older picture as long as it works, so small errors do not add up
        while 0 <= i + d < n:
            j = i + d; M = _step(G[key], G[j], _box(T[key], b)) if key != i else None
            if M is None: key = i; M = _step(G[i], G[j], _box(T[i], b))
            if M is None:
                x, y = [cv2.resize(v, (48, 48), interpolation=cv2.INTER_AREA).astype(np.float32) for v in (G[i], G[j])]; far = np.abs(x - y).mean(); X_, Y_ = x - x.mean(), y - y.mean()
                if far > 22 or far > 5 and (X_ * Y_).mean() < .5 * max(X_.std() * Y_.std(), 1): cuts.add(max(i, j)); break   # two following pictures have hardly anything in common = another scene
                M = np.eye(3)
            T[j] = _settle(G[ref], G[j], M @ T[key], b); i = j
            if abs(i - key) >= 4: key = i
    lo = next((i for i in range(n) if T[i] is not None), 0); hi = next((i for i in range(n - 1, -1, -1) if T[i] is not None), n - 1); K = np.array(T[lo:hi + 1])
    if len(K) > 4: w = np.array([1, 4, 6, 4, 1]) / 16; P = np.pad(K, ((2, 2), (0, 0), (0, 0)), 'reflect', reflect_type='odd'); K = sum(c * P[k:k + len(K)] for k, c in enumerate(w)); K = np.array([k @ np.linalg.inv(K[ref - lo]) for k in K])
    Z = np.linalg.inv(S); T = [Z @ k @ S for k in K]; return [T[0]] * lo + T + [T[-1]] * (n - 1 - hi), lo, hi
def moved(T, box): c = [_box(t, box) for t in T]; return max(float(np.abs(x - y).max()) for x in c for y in (c[0], c[-1], c[len(c) // 2]))
def cut_out(f, t, box): x, y, w, h = box; return cv2.warpAffine(f, (t @ np.float64([[1, 0, x], [0, 1, y], [0, 0, 1]]))[:2], (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def put_back(f, new, mask, t, box):                                                # f is changed in place; mask 0..1, float32
    x, y, w, h = box; H, W = f.shape[:2]; m = t @ np.float64([[1, 0, x], [0, 1, y], [0, 0, 1]]); c = _box(t, box); x0, y0 = np.floor(c.min(0)).astype(int) - 1; x1, y1 = np.ceil(c.max(0)).astype(int) + 2; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    m = np.float64([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]]) @ m; z = cv2.warpAffine(new, m[:2], (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); a = cv2.warpAffine(mask, m[:2], (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)[..., None]
    r = f[y0:y1, x0:x1]; r[:] = (r + (z - r) * a).round().clip(0, 255).astype(np.uint8); return int(x0), int(y0), a[..., 0]
class Seat:                                                                        # bends the edge of the new picture so that lines and shapes meet the untouched surroundings; the middle stays as computed
    def __init__(s, w, h):
        s.k = min(1., 256 / max(w, h)); s.n = (max(32, int(w * s.k)), max(32, int(h * s.k))); s.wh = (w, h); s.d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.last = None
        x, y = [np.minimum(np.arange(q), q - 1 - np.arange(q)) / (.42 * q) for q in s.n]; e = 1 - np.minimum(y[:, None], x[None]).clip(0, 1); s.e = (e * e * (3 - 2 * e)).astype(np.float32); s.g = np.stack(np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)))
    def __call__(s, new, old):
        a, b = [cv2.GaussianBlur(cv2.cvtColor(cv2.resize(v, s.n, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY), (0, 0), 1.5) for v in (old, new)]; f, r = s.d.calc(a, b, None), s.d.calc(b, a, None); W, H = s.n; g = np.stack(np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)))
        q = cv2.remap(r, g[0] + f[..., 0], g[1] + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); lim = .16 * min(W, H); c = np.exp(-np.square(np.hypot(*np.moveaxis(f + q, -1, 0)) / 2)) * (np.hypot(f[..., 0], f[..., 1]) < lim) + 1e-3   # trusted only where both directions agree
        sg = .035 * max(W, H); c = c.astype(np.float32); m = cv2.GaussianBlur(c, (0, 0), sg); f = cv2.GaussianBlur(f * c[..., None], (0, 0), sg) / m[..., None] * np.minimum(1, m * 2.5)[..., None] * s.e[..., None]
        s.last = f if s.last is None else .5 * s.last + .5 * f; f = cv2.resize(s.last, s.wh, interpolation=cv2.INTER_LINEAR); return cv2.remap(new, s.g[0] + f[..., 0] * s.wh[0] / W, s.g[1] + f[..., 1] * s.wh[1] / H, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
_dis = []
def middle(a, b):                                                                  # the picture between two pictures. ffmpeg's minterpolate mixes them: in motion every second picture had only 58-78 % of the sharpness and the movement looked blurred; this one keeps 95 %
    if not _dis: _dis.append(cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM))
    g, h = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.cvtColor(b, cv2.COLOR_RGB2GRAY); f, r = _dis[0].calc(g, h, None), _dis[0].calc(h, g, None); H, W = g.shape; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    at = lambda x, v, k=1., i=cv2.INTER_LINEAR: cv2.remap(x, X + k * v[..., 0], Y + k * v[..., 1], i, borderMode=cv2.BORDER_REPLICATE); A, B = at(a, r, .5, cv2.INTER_CUBIC), at(b, f, .5, cv2.INTER_CUBIC)
    same = cv2.GaussianBlur(cv2.absdiff(A, B).max(2).astype(np.float32), (0, 0), 2) < 4; w = cv2.GaussianBlur((np.abs(f + at(r, f)).sum(2) < np.abs(r + at(f, r)).sum(2)).astype(np.float32), (0, 0), 3) > .5   # where both agree their mean, elsewhere the one whose movement fits there and back
    w = cv2.GaussianBlur(np.where(same, .5, w).astype(np.float32), (0, 0), 1.2)[..., None]; return (A * (1 - w) + B * w).clip(0, 255).astype(np.uint8)
def doubled(f):                                                                    # pictures one after another with a computed one between every two; the last one twice, so the length stays. Scene cuts get no mixture
    for a, b in zip(f, f[1:]): a = np.ascontiguousarray(a); b = np.ascontiguousarray(b); yield a; yield a if np.abs(a[::8, ::8].astype(np.int16) - b[::8, ::8]).mean() > 45 else middle(a, b)
    yield f[-1]; yield f[-1]
