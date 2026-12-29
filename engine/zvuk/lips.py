# A drawn or invented character speaks: its mouth opens by the speech, like a puppet. No model for it is downloaded: the free ones are taught on faces of real people and the right to use them commercially is not clear.
# Finds the mouth (YuNet for faces, the check of the program for animals and things), and stretches the picture under the lips; the inside of the mouth is dark.
import wave
import numpy as np, cv2
def loud(path, fps, n):                                                            # -> how much the mouth is open in every frame, 0..1
    with wave.open(path) as w: r = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768.
    a = np.diff(a, prepend=0) * .5 + a * .5; k = r / fps; e = np.array([np.sqrt(np.mean(a[int(i * k):int((i + 1) * k)] ** 2)) if int(i * k) < len(a) else 0. for i in range(n)]); top = np.percentile(e[e > 1e-3], 90) if (e > 1e-3).any() else 1.
    e = np.clip((e / top - .2) / .9, 0, 1) ** 1.2; o = np.zeros(n)
    for i in range(n): p = o[i - 1] if i else 0.; o[i] = p + (e[i] - p) * (.8 if e[i] > p else .65)   # opens fast, closes slower
    return o
def soft(P, n, s=5):                                                               # places known in some frames -> a calm path through all of them
    I = sorted(P); A = np.stack([np.interp(np.arange(n), I, [P[i][k] for i in I]) for k in range(len(P[I[0]]))], 1).astype(np.float32); return cv2.GaussianBlur(A, (1, 4 * s + 1), 0, sigmaY=s, borderType=cv2.BORDER_REPLICATE)
K = 9                                                                              # a mouth = left x, right x and its height in K places between them
def line(im, m, sure=False):                                                                   # the finders know roughly where; the mouth itself is the widest thin dark line there, often bent
    ax, ay, bx, by = m; L = max(8., bx - ax); cx, cy = (ax + bx) / 2, (ay + by) / 2; H, W = im.shape[:2]; flat = (ax, bx) + (cy,) * K; x0, x1, y0, y1 = max(0, int(cx - L)), min(W, int(cx + L)), max(0, int(cy - .45 * L)), min(H, int(cy + .75 * L))
    if x1 - x0 < 8 or y1 - y0 < 8: return flat
    g = cv2.GaussianBlur(cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY), (0, 0), max(.6, .008 * L)); k = max(3, int(.2 * L) | 1); b = cv2.morphologyEx(cv2.copyMakeBorder(g, k, k, 0, 0, cv2.BORDER_REPLICATE), cv2.MORPH_BLACKHAT, np.ones((k, 1), np.uint8))[k:-k].astype(np.float32)
    t = (b > max(10, .2 * np.percentile(b, 99.5))).astype(np.uint8); t = cv2.morphologyEx(cv2.copyMakeBorder(t, 0, 0, k, k, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, np.ones((3, max(3, int(.18 * L) | 1)), np.uint8))[:, k:-k]   # pieces of one line are joined
    n, T, Z, C = cv2.connectedComponentsWithStats(t, connectivity=8); best = 0; j = 0
    for i in range(1, n):
        w, h = Z[i, 2], Z[i, 3]; q = min(w, 1.6 * L) * np.exp(-((C[i, 0] + x0 - cx) / (.6 * L)) ** 2 - ((C[i, 1] + y0 - cy) / (.5 * L)) ** 2) * (h < .75 * w)
        if w > .45 * L and q > best: best, j = q, i
    if not j: return flat
    B = np.where(T == j, b, 0); c = B.sum(0); X = np.nonzero(c)[0]; Y = (B[:, X] * np.arange(y0, y1)[:, None]).sum(0) / c[X]; l, r = X[0] + x0, X[-1] + x0; o = (float(l), float(r)) + tuple(np.interp(np.linspace(l, r, K), X + x0, cv2.GaussianBlur(Y.astype(np.float32)[None], (0, 0), max(.8, .03 * L))[0]).tolist())
    return flat if sure and (abs(np.mean(o[2:]) - cy) > .12 * L or max(ax - l, r - bx) > .28 * L) else o   # the edge of a beard under the lips is a dark line, too: a second mouth opened there
def mouths(fr, folder, look=None, step=4):                                         # -> [n x (2 + K)] or None when nobody has a mouth to be seen
    n, H, W = fr.shape[:3]; P = {}; I = list(range(0, n, step)); d = None
    try:
        from zvuk.oblicej import finder; d = finder(folder); d.setInputSize((W, H))
        for i in I:
            F = d.detect(cv2.cvtColor(fr[i], cv2.COLOR_RGB2BGR))[1]; F = [f for f in F if f[3] > .12 * H] if F is not None else []
            if F: f = max(F, key=lambda f: f[2] * f[3]); a, b = sorted((tuple(f[10:12]), tuple(f[12:14]))); P[i] = line(fr[i], (*a, *b), True)
    except Exception as x: print('  usta: hledac obliceju nejde', repr(x)[:100], flush=True)
    if len(P) >= max(1, len(I) // 3): return calm(P, n)
    if look is None: from zvuk import misto; look = misto.look
    P = {}; J = list(range(0, n, max(step, n // 16)))                              # an animal, a robot, a doll: the check says where the face is, the finder looks at a small picture, where a bear looks like a face
    for i, m in zip(J, look([fr[i] for i in J], ['face', 'muzzle'])):
        a, z = np.asarray(m[0]), np.asarray(m[1]); h, w = a.shape
        if a.max() < .35: continue
        y, x = np.nonzero(a > .5 * a.max()); l, r = np.percentile(x, (3, 97)) * W / w; t, u = np.percentile(y, (3, 97)) * H / h; at = None
        if d is not None:
            try:
                d.setScoreThreshold(.2)
                for s in (320, 240, 160):
                    g = cv2.resize(fr[i], (s, max(32, int(s * H / W)))); d.setInputSize((g.shape[1], g.shape[0])); F = d.detect(cv2.cvtColor(g, cv2.COLOR_RGB2BGR))[1]
                    for f in F if F is not None else []:
                        q = f[:14] * W / s; c = (q[10] + q[12]) / 2, (q[11] + q[13]) / 2
                        if l < c[0] < r and t < c[1] < u + .15 * (u - t) and at is None: e, o = sorted((tuple(q[10:12]), tuple(q[12:14]))); at = (*e, *o)
            finally: d.setScoreThreshold(.7)
        if at is None:
            v = np.nonzero(z > .6 * z.max()) if z.max() > .3 else None; c = ((v[1].mean() + .5) * W / w, (v[0].mean() + .5) * H / h) if v else ((l + r) / 2, t + .78 * (u - t)); at = (c[0] - .25 * (r - l), c[1], c[0] + .25 * (r - l), c[1])
        P[i] = line(fr[i], at)
    return calm(P, n) if len(P) >= max(1, len(J) // 2) else None
def calm(P, n):                                                                    # one bad guess must not move the mouth away: far ones are left out
    I = sorted(P); A = np.array([P[i] for i in I]); m = np.median(A, 0); w = max(8., m[1] - m[0]); good = [i for i, a in zip(I, A) if len(I) < 4 or np.abs(np.median(A[max(0, I.index(i) - 2):I.index(i) + 3], 0) - a).max() < .3 * w]; return soft({i: P[i] for i in good or I}, n, 4)
def open_(im, m, k):                                                               # one picture with the mouth opened by k (0..1)
    if k < .04: return im
    H, W = im.shape[:2]; ax, bx = float(m[0]), float(m[1]); L = max(4., bx - ax); cx, cy = (ax + bx) / 2, float(np.mean(m[2:])); g = .34 * L * k; r = int(1.7 * L) + 2; x0, y0, x1, y1 = max(0, int(cx) - r), max(0, int(cy) - r), min(W, int(cx) + r), min(H, int(cy) + r)
    if x1 - x0 < 8 or y1 - y0 < 8: return im
    X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32)); xs = np.arange(x0, x1); c = np.interp(xs, np.linspace(ax, bx, K), m[2:]).astype(np.float32); p = np.abs((xs - cx) / (L / 2)).astype(np.float32)   # the line of the lips in every column; -1..1 along them
    wide = np.clip(1 - (p / .92) ** 2.4, 0, 1) ** .8; side = np.exp(-np.clip(p - .6, 0, None) ** 2 / .35); dn = g * np.maximum(wide, .45 * side); q = Y - c   # the chin goes down with the lip, its sides less
    low = np.minimum(dn * np.exp(-(np.clip(q - dn, 0, None) / (.62 * L)) ** 2), np.maximum(q, 0)); up = np.minimum(.12 * dn * np.exp(-(np.clip(-q, 0, None) / (.25 * L)) ** 2), np.maximum(-q, 0)); s = np.where(q > 0, -low, up).astype(np.float32)
    B = cv2.remap(im, X, Y + s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); f = max(1., .03 * L)
    hole = np.clip(np.minimum(q / f + .5, (g * wide - q) / f + .5), 0, 1) * (wide > .02); deep = np.array([48, 12, 16], np.float32) + (np.clip(q / max(g, 1) - .35, 0, .65) / .65)[..., None] ** .8 * np.array([130, 52, 58], np.float32)   # dark at the top, the tongue at the bottom
    hole = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), max(.6, .012 * L))[..., None]; o = im.copy(); o[y0:y1, x0:x1] = (B * (1 - hole) + deep * hole).round().clip(0, 255).astype(np.uint8); return o
def speak(fr, wav, fps, folder, look=None, start=0.):                                        # -> frames where the character speaks, or None when it has no mouth to be seen
    M = mouths(fr, folder, look)
    if M is None: return None
    s = round(start * fps); K = loud(wav, fps, s + len(fr))[s:]; return np.stack([open_(f, m, float(k)) for f, m, k in zip(fr, M, K)])
