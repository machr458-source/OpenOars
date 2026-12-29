# Does a character or a thing stay the same in the next shot, do the pictures repeat? Works with the model of the check (misto), only the small face model is downloaded; no names and no faces are stored, only two pictures are compared.
# Measured on an old clip of 60 shots with 60 different ships: the same ship is recognized in 98 % of cases and another one in all of them, when the view is alike.
# People are compared by the face with SFace (Apache-2.0, 38 MB, downloaded once): every face of the picture is compared, so two people in one picture are not mixed up. Measured on 25 drawn pictures of a film with two men (the limit was chosen on the same ones):
# the right man is recognized in 34 of 36 cases where his face is seen, the other one never passes for him (0 of 12). Not sure: a face from the side or in the dark gets few points, a man who only looks alike may pass (.38).
# The small AI was tried too and failed: it said "not the same" to everything.
import os, numpy as np, cv2; from zvuk import misto
THING, PERSON, AGAIN = 1.865, .26, .88                                             # from here it is the same; from here two whole pictures repeat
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
URL = 'https://huggingface.co/opencv/face_recognition_sface/resolve/3d7082438a6e4551e840c9b2bb60b71e8da4b524/face_recognition_sface_2021dec.onnx'; SHA = '0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79'; _f = {}
def reader():
    if 's' not in _f:
        from zvuk.oblicej import fetch; p = os.path.join(os.environ['HF_HOME'], 'oblicej', 'sface_2021dec.onnx'); fetch(URL, SHA, p); _f['s'] = cv2.FaceRecognizerSF.create('onnx', np.fromfile(p, np.uint8), np.empty(0, np.uint8))
    return _f['s']
def faces(im):                                                                     # every face of the picture, largest first -> [(width 0..1, centre x, centre y, what makes it that face)]
    from zvuk.oblicej import finder; d, s = finder(os.path.join(os.environ['HF_HOME'], 'oblicej')), reader(); H, W = im.shape[:2]; o = []
    for q in (1280, 640, 320):
        g = cv2.cvtColor(cv2.resize(im, (q, int(q * H / W))), cv2.COLOR_RGB2BGR); h = g.shape[0]; d.setInputSize((q, h)); r = d.detect(g)[1]
        for t in r if r is not None else []:
            w, x, y = float(t[2]) / q, float(t[0] + t[2] / 2) / q, float(t[1] + t[3] / 2) / h
            if any(abs(x - k[1]) < .6 * k[0] and abs(y - k[2]) < .6 * k[0] * W / H for k in o): continue   # this one is already known from the larger picture
            f = s.feature(s.alignCrop(g, t))[0]; o.append((w, x, y, f / np.linalg.norm(f)))
    return sorted(o, key=lambda k: -k[0])
def person(a, b, what):                                                            # -> how much the described person of the first picture is like the most similar face of the second one; None = a face is missing
    A, B = faces(a), faces(b)
    if not A or not B: return None
    if len(A) > 1: f = face(a, np.asarray(misto.look([a], [what])[0][0])); A = sorted(A, key=lambda k: abs(k[1] - f[0] - f[2] / 2) + abs(k[2] - f[1] - f[3] / 2)) if f else A
    return max(float(A[0][3] @ k[3]) for k in B)
def cut(im, what):                                                                 # -> the thing cut out and where in the cut it is; None = it is not there
    im = np.ascontiguousarray(im); h = np.asarray(misto.look([im], [what])[0][0]); H, W = im.shape[:2]; n = h.shape[0]
    if h.max() < .3: return None
    _, L, S, _ = cv2.connectedComponentsWithStats((h > .45 * h.max()).astype(np.uint8)); i = max(range(1, len(S)), key=lambda i: h[L == i].sum()); x, y, a, b = S[i][:4]
    m = cv2.resize((L == i).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0; s = slice(int(y / n * H), int((y + b) / n * H) + 1), slice(int(x / n * W), int((x + a) / n * W) + 1); return im[s], m[s]
def shape(im):                                                                     # what the eyes of the check see in a picture, as one direction
    import torch; from PIL import Image; misto._m or misto.look([im], ['thing']); M = misto._m['m']; x = misto._m['p'](images=[Image.fromarray(np.ascontiguousarray(im)).resize((352, 352))], return_tensors='pt')['pixel_values']
    with torch.no_grad(): g = M.clip.visual_projection(M.clip.vision_model(x, interpolate_pos_encoding=True).pooler_output)[0].float().numpy()
    return g / np.linalg.norm(g)
def colour(im, m):
    p = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32); p = p[m] if m.sum() > 50 else p.reshape(-1, 3); h = np.histogramdd(p[:, 1:], bins=(16, 16), range=((88, 190), (88, 190)))[0]; return np.sqrt(h / max(h.sum(), 1))
def same(a, b, what):                                                              # two pictures (RGB) -> (is it the same one?, points, limit); None instead of the answer = it was not found in one of them
    if human(what): s = person(np.ascontiguousarray(a), np.ascontiguousarray(b), what); return None if s is None else s >= PERSON, s or 0., PERSON
    A, B, t = cut(a, what), cut(b, what), THING
    if not A or not B: return None, 0., t
    s = float(shape(A[0]) @ shape(B[0]) + (colour(*A) * colour(*B)).sum()); return s >= t, s, t
def repeats(ims):                                                                  # pictures of the shots in a row -> [(shot, which earlier one it repeats)]; the shot right before may be alike, it goes on from it
    G = [shape(x) for x in ims]; o = []
    for i in range(2, len(G)):
        s, j = max((float(G[i] @ G[j]), j) for j in range(i - 1))
        if s > AGAIN: o.append((i, j))
    return o
