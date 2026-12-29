# From one photo into another without a cut: the camera goes to an opening in the first photo (a door, a window, a gate) and through it into the second one.
# The opening is found by the check; behind it the second photo stands far away, so while the opening grows, more and more of it is seen. The pictures made here are the points of the way, the model draws the movement between them.
import json, os, numpy as np, cv2
WAYS = ['open door', 'glass door', 'doorway', 'window', 'gate', 'tunnel entrance']
def opening(im, look=None):                                                        # -> (x0, y0, x1, y1) of the best opening, or None
    if look is None: from zvuk import misto; look = misto.look
    H, W = im.shape[:2]; best = None
    for w, m in zip(WAYS, look([im], WAYS)[0]):
        a = cv2.resize(np.asarray(m, np.float32), (W, H)); top = float(a.max())
        if top < .5: continue
        n, T, Z, C = cv2.connectedComponentsWithStats((a > .5 * top).astype(np.uint8))
        for i in range(1, n):
            x, y, w_, h_, s = Z[i]
            if s < .012 * W * H or h_ < .15 * H or w_ < .05 * W or s > .6 * W * H: continue
            q = top * (s / (w_ * h_)) * (s / (W * H)) ** .25 * (1 - .5 * abs((x + w_ / 2) / W - .5))
            if best is None or q > best[0]: best = (q, (x, y, x + w_, y + h_), w)
    if best is None: return None
    x0, y0, x1, y1 = best[1]; g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); px, py = int(.12 * (x1 - x0)), int(.12 * (y1 - y0)); X0, Y0, X1, Y1 = max(0, x0 - px), max(0, y0 - py), min(W, x1 + px), min(H, y1 + py); c = g[Y0:Y1, X0:X1]; t, b = cv2.threshold(c, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    col, row = np.nonzero((b > 0).mean(0) > .35)[0], np.nonzero((b > 0).mean(1) > .35)[0]   # it is usually lighter outside than the wall around: the edges by the light
    if len(col) and len(row) and (col[-1] - col[0]) * (row[-1] - row[0]) > .45 * (x1 - x0) * (y1 - y0): x0, x1, y0, y1 = X0 + col[0], X0 + col[-1] + 1, Y0 + row[0], Y0 + row[-1] + 1
    return int(x0), int(y0), int(x1), int(y1 - .06 * (y1 - y0))                    # things in front of the door usually cover its lower edge
def fit(im, W, H):
    s = max(W / im.shape[1], H / im.shape[0]); a = cv2.resize(im, (max(W, round(im.shape[1] * s)), max(H, round(im.shape[0] * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); y, x = (a.shape[0] - H) // 2, (a.shape[1] - W) // 2; return a[y:y + H, x:x + W]
def at(A, B, box, t, big=None, seen=False):                                                              # the picture on the way, t = 0 (the first photo) .. 1 (the second photo)
    H, W = A.shape[:2]
    if t <= 0: return A
    if t >= 1: return B
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; Z = 1.15 * max(W / (x1 - x0), H / (y1 - y0), 2 * max(cx, W - cx) / W, 1); u = t * t * (3 - 2 * t); z = Z ** u
    k = u; ox, oy = cx + (W / 2 - cx) * k, cy + (H / 2 - cy) * k; M = np.float32([[z, 0, ox - z * cx], [0, z, oy - z * cy]])   # the middle of the opening moves to the middle of the picture
    ox, oy = min(ox, z * cx), min(oy, z * cy); ox, oy = max(ox, W - z * (W - cx)), max(oy, H - z * (H - cy)); M[0, 2], M[1, 2] = ox - z * cx, oy - z * cy   # never past the edge of the photo
    b = A if big is None or big.shape[1] <= W else big; q = b.shape[1] / W; N = M.copy(); N[:, :2] /= q; near = cv2.warpAffine(cv2.GaussianBlur(b, (0, 0), .5 * q / z) if q / z > 1.2 else b, N, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)   # out of the big photo, so it stays sharp when the camera comes near
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR), (0, 0), 1.2 + .8 * z)[..., None]
    w = z * max((x1 - x0) / W, (y1 - y0) / H) * 1.02; s = 1. if seen else min(1., max(.62 + .38 * u, w)); f = cv2.resize(B, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h_, w_ = f.shape[:2]; far = cv2.copyMakeBorder(f, H, H, W, W, cv2.BORDER_REFLECT_101) if min(h_, w_) > 2 else f
    X, Y = W + w_ / 2 - ox, H + h_ / 2 - oy; X, Y = int(np.clip(X, 0, far.shape[1] - W)), int(np.clip(Y, 0, far.shape[0] - H)); far = far[Y:Y + H, X:X + W]
    m = m * (t > .3 or seen); return (near * (1 - m) + far * m).round().clip(0, 255).astype(np.uint8)   # never half of both: a ghost would be drawn into the video; the model opens the door between two points by itself
def glass(A, box):                                                                 # only the panes of a window: the light wall beside the frame does not belong to it
    x0, y0, x1, y1 = box; g = cv2.cvtColor(A[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY); b = cv2.morphologyEx(cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1], cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); n, _, S, _ = cv2.connectedComponentsWithStats((b > 0).astype(np.uint8)); w = x1 - x0
    q = np.array([S[i] for i in range(1, n) if S[i][4] > .03 * b.size and not ((S[i][0] < 4 or S[i][0] + S[i][2] > w - 4) and S[i][2] < .22 * w)])
    return (x0 + int(q[:, 0].min()), y0 + int(q[:, 1].min()), x0 + int((q[:, 0] + q[:, 2]).max()), y0 + int((q[:, 1] + q[:, 3]).max())) if len(q) else box
def view(A, B, box, s=.55):                                                        # the second place is seen in the open window of the first one from the very beginning, so nothing appears there suddenly on the way
    H, W = A.shape[:2]; x0, y0, x1, y1 = box; f = cv2.resize(fit(B, W, H), None, fx=s, fy=s, interpolation=cv2.INTER_AREA); f = cv2.copyMakeBorder(f, H, H, W, W, cv2.BORDER_REFLECT_101); X, Y = W + int(s * W / 2) - (x0 + x1) // 2, H + int(s * H / 2) - (y0 + y1) // 2
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; return (A * (1 - m) + f[Y:Y + H, X:X + W] * m).round().clip(0, 255).astype(np.uint8)
def put(im, sp, cx, cy, w):                                                        # a cut out thing (RGBA) laid into a picture, w = its width in points
    k = w / sp.shape[1]; q = cv2.resize(sp, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); h_, w_ = q.shape[:2]; x, y = int(cx - w_ / 2), int(cy - h_ / 2); X, Y, X1, Y1 = max(0, x), max(0, y), min(im.shape[1], x + w_), min(im.shape[0], y + h_)
    if X1 <= X or Y1 <= Y: return im
    q = q[Y - y:Y1 - y, X - x:X1 - x].astype(np.float32); a = q[..., 3:] / 255; o = im.copy(); o[Y:Y1, X:X1] = (o[Y:Y1, X:X1] * (1 - a) + q[..., :3] * a).round().clip(0, 255); return o
def ready(fly, im, t):                                                             # something flies ahead of the camera: fly = dict(png, path=[[t, x, y, width], ...] in parts of the picture)
    P = np.array(fly['path'], np.float32); H, W = im.shape[:2]; x, y, w = [np.interp(t, P[:, 0], P[:, i]) for i in (1, 2, 3)]; sp = cv2.cvtColor(cv2.imread(fly['png'], cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); return put(im, sp, x * W, y * H, w * W)
def points(a, b, box, parts, keep, size):                                          # -> {part: [(picture, frame, strength)]}: what the parts of the video have to go through; box in parts of the picture
    from PIL import Image; W, H = size; big = np.asarray(a.convert('RGB')); A = fit(big, W, H); big = fit(big, 2 * W, 2 * H) if big.shape[1] >= 1.5 * W else None; B = fit(np.asarray(b.convert('RGB')), W, H); e = json.loads(os.environ.get('OO_WAY') or '{}'); box = e.get('box') or box; x = [int(v * s) for v, s in zip(box, (W, H, W, H))]; all_ = sum(parts) - keep * (len(parts) - 1) - 1; o = {}; at0 = 0
    for i, n in enumerate(parts):
        K = [k for k in range(32, n - 16, 32)] + [n - 1]; P = [(at(A, B, x, t, big, bool(e)), t, k) for k in K for t in [(at0 + k) / all_]]; o[i] = [(Image.fromarray(ready(e['fly'], y, t) if e.get('fly') else y), k, 1.0) for y, t, k in P]; at0 += n - keep
    return o
