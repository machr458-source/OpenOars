# Does a character or a thing stay the same in the next shot, do the pictures repeat? Works with the model of the check (misto), nothing more is downloaded; no names and no faces are stored, only two pictures are compared.
# Measured on an old clip of 60 shots with 60 different ships: the same ship is recognized in 98 % of cases and another one in all of them, when the view is alike; people (small exam, 28 pairs) are cut out around the face, so the view may be near or far.
# The small AI was tried too and failed: it said "not the same" to everything. A beard that disappears is NOT recognized for sure, the limit of people is narrow.
import os, numpy as np, cv2; from zvuk import misto
THING, PERSON, AGAIN = 1.865, 1.61, .88                                            # from here it is the same; from here two whole pictures repeat
PEOPLE = ('man', 'woman', 'viking', 'boy', 'girl', 'men', 'women', 'person')
def human(what): return any(w in PEOPLE for w in what.lower().replace(',', ' ').split())
def face(im, h):                                                                   # the face that stands where the described person lights up the most -> (x, y, width, height) 0..1, None = no face
    from zvuk.oblicej import finder; d = finder(os.path.join(os.environ['HF_HOME'], 'oblicej')); H, W = im.shape[:2]; n = h.shape[1]; best = None
    for q in (1280, 640, 320):
        g = cv2.resize(im, (q, int(q * H / W))); d.setInputSize((g.shape[1], g.shape[0])); r = d.detect(cv2.cvtColor(g, cv2.COLOR_RGB2BGR))[1]
        for t in r if r is not None else []:
            x, y, a, b = [float(z) / (q if j % 2 == 0 else g.shape[0]) for j, z in enumerate(t[:4])]; c = h[:, int(np.clip((x - .3 * a) * n, 0, n - 1)):int(np.clip((x + 1.3 * a) * n, 1, n)) + 1].sum()
            if best is None or c > best[0] * 1.05: best = (c, x, y, a, b)
    return best and best[1:]
def cut(im, what):                                                                 # -> the thing cut out and where in the cut it is; None = it is not there
    im = np.ascontiguousarray(im); h = np.asarray(misto.look([im], [what])[0][0]); H, W = im.shape[:2]; n = h.shape[0]
    if h.max() < .3: return None
    if human(what):
        f = face(im, h)
        if not f: return None
        x, y, a, b = f; x0, x1, y0, y1 = [int(np.clip(v, 0, 1) * s) for v, s in ((x - .5 * a, W), (x + 1.5 * a, W), (y - .5 * b, H), (y + 2.1 * b, H))]; k = im[y0:y1, x0:x1]; return k, np.broadcast_to(abs(np.linspace(-1, 1, k.shape[1])) < .55, k.shape[:2])
    _, L, S, _ = cv2.connectedComponentsWithStats((h > .45 * h.max()).astype(np.uint8)); i = max(range(1, len(S)), key=lambda i: h[L == i].sum()); x, y, a, b = S[i][:4]
    m = cv2.resize((L == i).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0; s = slice(int(y / n * H), int((y + b) / n * H) + 1), slice(int(x / n * W), int((x + a) / n * W) + 1); return im[s], m[s]
def shape(im):                                                                     # what the eyes of the check see in a picture, as one direction
    import torch; from PIL import Image; misto._m or misto.look([im], ['thing']); M = misto._m['m']; x = misto._m['p'](images=[Image.fromarray(np.ascontiguousarray(im)).resize((352, 352))], return_tensors='pt')['pixel_values']
    with torch.no_grad(): g = M.clip.visual_projection(M.clip.vision_model(x, interpolate_pos_encoding=True).pooler_output)[0].float().numpy()
    return g / np.linalg.norm(g)
def colour(im, m):
    p = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32); p = p[m] if m.sum() > 50 else p.reshape(-1, 3); h = np.histogramdd(p[:, 1:], bins=(16, 16), range=((88, 190), (88, 190)))[0]; return np.sqrt(h / max(h.sum(), 1))
def same(a, b, what):                                                              # two pictures (RGB) -> (is it the same one?, points, limit); None instead of the answer = it was not found in one of them
    A, B = cut(a, what), cut(b, what); t = PERSON if human(what) else THING
    if not A or not B: return None, 0., t
    s = float(shape(A[0]) @ shape(B[0]) + (colour(*A) * colour(*B)).sum()); return s >= t, s, t
def repeats(ims):                                                                  # pictures of the shots in a row -> [(shot, which earlier one it repeats)]; the shot right before may be alike, it goes on from it
    G = [shape(x) for x in ims]; o = []
    for i in range(2, len(G)):
        s, j = max((float(G[i] @ G[j]), j) for j in range(i - 1))
        if s > AGAIN: o.append((i, j))
    return o
