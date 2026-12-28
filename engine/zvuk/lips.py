# A drawn or invented character speaks: its mouth opens by the speech, like a puppet. No model for it is downloaded: the free ones are taught on faces of real people and the right to use them commercially is not clear.
# Finds the mouth (YuNet for faces, the check of the program for animals and things), and stretches the picture under the lips; the inside of the mouth is dark.
import wave
import numpy as np, cv2
def loud(path, fps, n):                                                            # -> how much the mouth is open in every frame, 0..1
    with wave.open(path) as w: r = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768.
    a = np.diff(a, prepend=0) * .5 + a * .5; k = r / fps; e = np.array([np.sqrt(np.mean(a[int(i * k):int((i + 1) * k)] ** 2)) if int(i * k) < len(a) else 0. for i in range(n)]); top = np.percentile(e[e > 1e-3], 90) if (e > 1e-3).any() else 1.
    e = np.clip((e / top - .12) / .88, 0, 1) ** .7; o = np.zeros(n)
    for i in range(n): p = o[i - 1] if i else 0.; o[i] = p + (e[i] - p) * (.75 if e[i] > p else .5)   # opens fast, closes slower
    return o
def soft(P, n, s=5):                                                               # places known in some frames -> a calm path through all of them
    I = sorted(P); A = np.stack([np.interp(np.arange(n), I, [P[i][k] for i in I]) for k in range(len(P[I[0]]))], 1).astype(np.float32); return cv2.GaussianBlur(A, (1, 4 * s + 1), 0, sigmaY=s, borderType=cv2.BORDER_REPLICATE)
def line(im, m):                                                                   # the finder knows faces of people; on a bear it points at the nose. The mouth is a thin dark line near it
    ax, ay, bx, by = m; L = max(8., bx - ax); cx, cy = (ax + bx) / 2, (ay + by) / 2; H, W = im.shape[:2]; x0, x1, y0, y1 = max(0, int(cx - .45 * L)), min(W, int(cx + .45 * L)), max(0, int(cy - .3 * L)), min(H, int(cy + .75 * L))
    if x1 - x0 < 6 or y1 - y0 < 6: return m
    g = cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY); k = max(3, int(.14 * L) | 1); b = cv2.morphologyEx(cv2.copyMakeBorder(g, k, k, 0, 0, cv2.BORDER_REPLICATE), cv2.MORPH_BLACKHAT, np.ones((k, 1), np.uint8))[k:-k].astype(np.float32)
    r = cv2.GaussianBlur(b.mean(1, keepdims=True), (1, max(3, int(.08 * L) | 1)), 0)[:, 0] * np.exp(-((np.arange(y0, y1) - cy) / (.7 * L)) ** 2); j = int(r.argmax())
    if r[j] < 8: return m
    c = b[max(0, j - k):j + k + 1].max(0); x = np.nonzero(c > .4 * c.max())[0]; a, z = x0 + float(np.percentile(x, 3)), x0 + float(np.percentile(x, 97)); a, z = (a, z) if z - a > .3 * L else (ax, bx); return a, y0 + j, z, y0 + j
def mouths(fr, folder, look=None, step=4):                                         # -> [n x (left x, left y, right x, right y)] of the mouth, or None when nobody has one
    n, H, W = fr.shape[:3]; P = {}
    try:
        from zvuk.oblicej import finder; d = finder(folder); d.setInputSize((W, H))
        for i in range(0, n, step):
            F = d.detect(cv2.cvtColor(fr[i], cv2.COLOR_RGB2BGR))[1]
            if F is not None: f = max(F, key=lambda f: f[2] * f[3]); a, b = sorted((tuple(f[10:12]), tuple(f[12:14]))); P[i] = line(fr[i], (*a, *b))
    except Exception as x: print('  usta: hledac obliceju nejde', repr(x)[:100], flush=True)
    if len(P) >= max(1, n // step // 3): return soft(P, n)
    if look is None: from zvuk import misto; look = misto.look
    P = {}; I = list(range(0, n, max(step, n // 12)))                              # an animal, a robot, a pot: the place that looks the most like a mouth
    for i, m in zip(I, look([fr[i] for i in I], ['mouth of the character', 'face'])):
        a = np.asarray(m[0]) * np.clip(np.asarray(m[1]) * 2, .3, 1); h, w = a.shape
        if a.max() < .25: continue
        y, x = np.nonzero(a > .6 * a.max()); g = a[y, x]; c = (np.average(x, weights=g) + .5) * W / w, (np.average(y, weights=g) + .5) * H / h; s = np.clip(np.sqrt(np.average((x - np.average(x, weights=g)) ** 2, weights=g)) * W / w * 1.6, W * .012, W * .06); P[i] = line(fr[i], (c[0] - s, c[1], c[0] + s, c[1]))
    return soft(P, n, 9) if len(P) >= max(1, len(I) // 2) else None
def open_(im, m, k):                                                               # one picture with the mouth opened by k (0..1)
    if k < .04: return im
    (ax, ay, bx, by), (H, W) = m, im.shape[:2]; c, L = np.array([(ax + bx) / 2, (ay + by) / 2]), max(4., float(np.hypot(bx - ax, by - ay))); u = np.array([bx - ax, by - ay]) / L; v = np.array([-u[1], u[0]]); g = .42 * L * k; r = int(2.4 * L) + 2
    x0, y0, x1, y1 = max(0, int(c[0]) - r), max(0, int(c[1]) - r), min(W, int(c[0]) + r), min(H, int(c[1]) + r)
    if x1 - x0 < 8 or y1 - y0 < 8: return im
    X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32)); p = ((X - c[0]) * u[0] + (Y - c[1]) * u[1]) / (L / 2); q = ((X - c[0]) * v[0] + (Y - c[1]) * v[1])   # along the lips -1..1, and under them
    wide = np.clip(1 - np.abs(p) ** 2.2, 0, 1); wide = np.where(np.abs(p) < 1, wide, 0); side = np.exp(-np.clip(np.abs(p) - .6, 0, None) ** 2 / .5); dn = g * np.maximum(wide, .55 * side)   # the chin goes down with the lip, its sides less
    up = .22 * dn; low = dn; far = np.exp(-(np.clip(q, 0, None) / (1.35 * L)) ** 2); near = np.exp(-(np.clip(-q, 0, None) / (.5 * L)) ** 2)
    s = np.where(q > 0, -np.minimum(low * far, np.maximum(q, 0)), np.minimum(up * near, np.maximum(-q, 0))).astype(np.float32)
    B = cv2.remap(im, X + s * v[0].astype(np.float32), Y + s * v[1].astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    hole = np.clip((np.where(q > 0, low * wide - q, up * wide + q)) / max(1., .045 * L) + .5, 0, 1) * (wide > 0); deep = np.array([58, 16, 18], np.float32) + np.clip(q / max(g, 1), 0, 1)[..., None] * np.array([95, 38, 42], np.float32)   # darker at the top, the tongue at the bottom
    hole = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), max(.6, .02 * L))[..., None]; o = im.copy(); o[y0:y1, x0:x1] = (B * (1 - hole) + deep * hole).round().clip(0, 255).astype(np.uint8); return o
def speak(fr, wav, fps, folder, look=None, start=0.):                                        # -> frames where the character speaks, or None when it has no mouth to be seen
    M = mouths(fr, folder, look)
    if M is None: return None
    s = round(start * fps); K = loud(wav, fps, s + len(fr))[s:]; return np.stack([open_(f, m, float(k)) for f, m, k in zip(fr, M, K)])
