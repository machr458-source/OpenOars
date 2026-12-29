# Finds faces of invented people in a freshly computed scene, so the video model can compute them again larger. Detector: YuNet (Shiqi Yu, MIT), 0.2 MB, downloaded once.
import os, hashlib, urllib.request
import numpy as np, cv2
URL = 'https://huggingface.co/opencv/face_detection_yunet/resolve/3cc26e7f1014a5ee5d74a42acee58bafc9d0a310/face_detection_yunet_2023mar.onnx'; SHA = '8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4'; _m = {}
def fetch(url, sha, p):                                                            # downloads a small model once and checks that it is the right one
    good = lambda: os.path.exists(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == sha
    if good(): return
    os.makedirs(os.path.dirname(p), exist_ok=True); d = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'openoars'}), timeout=30).read(50 << 20); open(p + '.part', 'wb').write(d); os.replace(p + '.part', p)
    if not good(): os.remove(p); raise ValueError('damaged download')
def finder(folder):
    if 'd' in _m: return _m['d']
    p = os.path.join(folder, 'yunet_2023mar.onnx'); fetch(URL, SHA, p)
    _m['d'] = cv2.FaceDetectorYN.create('onnx', np.fromfile(p, np.uint8), np.empty(0, np.uint8), (320, 320), .7, .3, 200); return _m['d']   # read from memory: OpenCV cannot open a path with accents on Windows
def tracks(fr, folder, small=16, big=150):                                         # -> faces that stay in the picture: [N x (centre x, centre y, width, height)]; close-ups are left as they are
    d = finder(folder); N, H, W = fr.shape[:3]; d.setInputSize((W, H)); L = []
    for i in range(0, N, 2):
        F = d.detect(cv2.cvtColor(fr[i], cv2.COLOR_RGB2BGR))[1]
        for x, y, w, h in ([f[:4] for f in F] if F is not None else []):
            c = (x + w / 2, y + h / 2, w, h); near = [t for t in L if t[-1][0] < i and i - t[-1][0] <= 8 and abs(t[-1][1][0] - c[0]) < .8 * w and abs(t[-1][1][1] - c[1]) < .8 * h]
            if near: min(near, key=lambda t: abs(t[-1][1][0] - c[0]) + abs(t[-1][1][1] - c[1])).append((i, c))
            else: L.append([(i, c)])
    o = []
    for t in L:
        w = float(np.median([c[2] for _, c in t]))
        if len(t) < .6 * len(range(0, N, 2)) or not small <= w <= big * W / 1344: continue
        A = np.stack([np.interp(np.arange(N), [i for i, _ in t], [c[k] for _, c in t]) for k in range(4)], 1); A = cv2.GaussianBlur(A.astype(np.float32), (1, 9), 0, sigmaY=2.5, borderType=cv2.BORDER_REPLICATE); o.append(A)
    return sorted(o, key=lambda a: -a[:, 2].mean())
def groups(T, W, H, most=3):                                                       # -> [(faces, x and y of the cut-out in every frame, its width, its height)]; neighbours share one cut-out while it is still at least 3 times larger than before
    L = []; top = (W / 3, H / 3)
    def span(G):
        a = np.stack(G); w = float((a[..., 0] + 1.3 * a[..., 2]).max(0).max() - (a[..., 0] - 1.3 * a[..., 2]).min(0).min()) if len(G) > 1 else float(2.6 * a[..., 2].max()); h = float((a[..., 1] + 1.1 * a[..., 3]).max(0).max() - (a[..., 1] - 1.1 * a[..., 3]).min(0).min()) if len(G) > 1 else float(2.2 * a[..., 3].max()); return w, h
    for t in T:
        for G in L:
            w, h = span(G + [t])
            if w <= top[0] and h <= top[1]: G.append(t); break
        else: L.append([t])
    o = []
    for G in L[:most]:
        w, h = span(G); r = W / H; w, h = max(w, h * r, 96), max(h, w / r, 96 / r); w, h = min(W, int(w) // 2 * 2 + 2), min(H, int(h) // 2 * 2 + 2); a = np.stack(G); c = (a[..., :2].max(0) + a[..., :2].min(0)) / 2
        o.append((G, np.stack([(c[:, 0] - w / 2).round().clip(0, W - w), (c[:, 1] - h / 2).round().clip(0, H - h)], 1).astype(int), w, h))
    return o
def back(f, new, G, P, w, h):                                                      # puts the computed faces into the frames, only the faces with a soft edge; colours follow the old picture
    f = f.copy()
    for i in range(len(f)):
        x, y = P[i]; o = f[i, y:y + h, x:x + w].astype(np.float32); n = cv2.resize(new[i], (w, h), interpolation=cv2.INTER_AREA if new[i].shape[1] > w else cv2.INTER_CUBIC).astype(np.float32); m = np.zeros((h, w), np.float32)
        for t in G: cv2.ellipse(m, (int(t[i, 0] - x), int(t[i, 1] - y)), (int(t[i, 2] * .72), int(t[i, 3] * .72)), 0, 0, 360, 1., -1)
        m = cv2.GaussianBlur(m, (0, 0), max(1.5, float(np.mean([t[i, 2] for t in G])) * .12)); k = m > .5
        if k.sum() < 20: continue
        a, b = o[k], n[k]; n = (n - b.mean(0)) * np.clip(a.std(0) / (b.std(0) + 1e-3), .85, 1.2) + a.mean(0); f[i, y:y + h, x:x + w] = (o + (n - o) * m[..., None]).clip(0, 255).round()
    return f
