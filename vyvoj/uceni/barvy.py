# Second course of the check, on top of what it already learnt (kontrola.py). Three new things, proposed by the author of the project:
#   1. right thing, wrong colour: a photo with a red car is asked "blue car" and the whole map has to stay dark; the colour is measured in the marked box, so nobody has to write it
#   2. a false alarm costs twice as much as a thing that was missed
#   3. the last two blocks of the part that reads words learn too (very slowly), until now only the eyes did
#   4. a thing nobody marked is not "surely not there": only what a person refused is a wrong answer, of the rest the check just keeps its old opinion
#   5. misleading background: a piece of the photo beside the thing (sea without the boat), and moved, closer and blurred views, as in a video
#   6. a try is kept only when mereni.py says it is surely better: photo by photo with its range, on ten halves, and no group (small things, dark photos, one kind of thing...) got surely worse
# Not used: Dice loss, the photos have boxes, not shapes, and it would teach the check to light up in rectangles.
#   python barvy.py [hours=3] [photos=150000]      data=folder data_kontrola with the exam (or env OO_DATA). Can be stopped at any time, next time it goes on. The result is engine/kontrola_barvy.safetensors, nothing uses it by itself.
import os, sys, json, time, random, copy, threading, queue
A_ = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); sys.argv = sys.argv[:1]
if 'data' in A_: os.environ['OO_DATA'] = A_['data']
import numpy as np, kontrola as K, mereni
from zvuk import misto, slovnik
K.TMP = os.environ.get('OO_DATA') or K.TMP; OUT = os.path.join(K.ENG, 'kontrola_barvy.safetensors'); STATE = os.path.join(K.TMP, 'stav_barvy.pt'); FALSE = 2.; WORDS = 10, 11
class Judge(K.Judge):
    def __init__(s): super().__init__(); s.raw_text = copy.deepcopy(s.M.clip.text_model).float().requires_grad_(False); s.C = None; s.T = None
    def read(s, words, T):                                                         # words -> what they mean, by the given copy of the part that reads
        q = s.P.tokenizer(words, return_tensors='pt', truncation=True, padding=True); return s.M.clip.text_projection(T(input_ids=q['input_ids'].to(s.dev), attention_mask=q['attention_mask'].to(s.dev)).pooler_output)
    def word(s, w):
        if s.C is None: return super().word(w)
        if w not in s.C:
            with s.t.no_grad(): s.C[w] = s.read([w], s.T)
        return s.C[w]
def tints(i, o):                                                                   # -> [(thing, its boxes, its colour, colours it surely does not have)]
    R = []
    for w, B in o.items():
        if w in K.COMMON or 'human' in w or len(B) > 3 or any(c in w for c in misto.COLOURS): continue
        S = []
        for x0, y0, x1, y1 in B:
            if (x1 - x0) * (y1 - y0) < .02: S = []; break
            m = np.zeros((352, 352), bool); m[int(y0 * 352):int(y1 * 352) + 1, int(x0 * 352):int(x1 * 352) + 1] = True; a, b = .2 * (x1 - x0), .2 * (y1 - y0); n = np.zeros_like(m); n[int((y0 + b) * 352):int((y1 - b) * 352) + 1, int((x0 + a) * 352):int((x1 - a) * 352) + 1] = True; u, v = .15 * (x1 - x0) + .02, .15 * (y1 - y0) + .02; k = np.zeros_like(m); k[int(max(0, y0 - v) * 352):int((y1 + v) * 352) + 1, int(max(0, x0 - u) * 352):int((x1 + u) * 352) + 1] = True; S.append((misto.shares(i, n), misto.shares(i, m), misto.shares(i, k & ~m)))
        if not S or len({int(np.argmax(a)) for a, _, _ in S}) > 1 or min(max(a) for a, _, _ in S) < .6 or max(e[int(np.argmax(a))] for a, _, e in S) > .4: continue   # the same colour around it: that may be the wall seen through, not the thing
        no = [c for k, c in enumerate(misto.COLOURS) if max(max(a[k], b[k]) for a, b, _ in S) < .04]
        if no: R.append((w, B, misto.COLOURS[int(np.argmax(S[0][0]))], no))
    return R
def tried(J, R, D, V, B=16):                                                       # how sure it is of the right and of a wrong colour of the same thing -> [photos, 2]
    r = random.Random(3); Q = [(x[0], '%s %s' % (c, w), '%s %s' % (r.choice(no), w)) for x in R for w, _, c, no in tints(x[0], x[1])[:1]]; v = []
    with J.t.no_grad():
        for a in range(0, len(Q), B): G = Q[a:a + B]; h = J.see([x[0] for x in G]); v += J.ask2(h, [i for i in range(len(G)) for _ in (0, 1)], [w for x in G for w in x[1:]], D, V).sigmoid().flatten(1).max(1).values.cpu().numpy().reshape(-1, 2).tolist()
    return np.array(v).reshape(-1, 2)
def marks(v, s=0.): h = 1 / (1 + (.6 / .4) * np.exp(-s)); return 100 * float((v[:, 0] >= h).mean()), 100 * float((v[:, 1] >= h).mean()), 100 * float((v[:, 0] > v[:, 1]).mean()), len(v)   # exam of colours -> right colour found, wrong colour let through, the right one is surer than the wrong one (all %)
def colours(J, R, D, V, s=0.): return marks(tried(J, R, D, V), s)
def beside(im, o, r):                                                              # the largest piece of the photo without any of the marked things of one kind; Open Images marks all of a kind it marks at all -> (picture, {}, [thing]) or None
    W = [w for w in o if w not in K.COMMON and 'human' not in w]
    if not W: return None
    w = r.choice(W); x0, y0, x1, y1 = [f(b[i] for b in o[w]) for i, f in enumerate((min, min, max, max))]; P = [(0, 0, x0, 1), (x1, 0, 1, 1), (0, 0, 1, y0), (0, y1, 1, 1)]; p = max(P, key=lambda p: (p[2] - p[0]) * (p[3] - p[1]))
    if min(p[2] - p[0], p[3] - p[1]) < .4: return None
    import cv2; a, b, c, d = [int(q * 352) for q in p]; return cv2.resize(im[b:d, a:c], (352, 352), interpolation=cv2.INTER_LINEAR), {}, [w]
def harder(R, r):                                                                  # some photos as another moment of a video, some pieces of background on top
    O = []
    for im, o, no in R:
        q = r.random()
        if q < .12 and (b := beside(im, o, r)): O.append(b)
        if q > .8:
            how = r.choice(('moved', 'closer', 'blurred')); j, _ = mereni.view(im, [], how); N = {w: [[max(0, b[0]), max(0, b[1]), min(1, b[2]), min(1, b[3])] for b in mereni.view(im, B, how)[1]] for w, B in o.items()} if how != 'blurred' else o; seen = {w: [b for b in B if b[2] - b[0] > .03 and b[3] - b[1] > .03] for w, B in N.items()}; im, o = j, {w: B for w, B in seen.items() if len(B) == len(o[w])}   # a kind that was partly cut off is not asked about
            if not o and not no: continue
        O.append((im, o, no))
    return O
def learn(J, D, V, T, old, O, R, names, extra, r, B=int(A_.get('batch', 16))):
    t = J.t; F = t.nn.functional; r.shuffle(R); S = 0.; k = n_ = 0; g = (t.arange(352, device=J.dev) + .5) / 352
    for a in range(0, len(R) - B + 1, B):
        G = R[a:a + B]; h = J.see([x[0] for x in G]); at, W, box = [], [], []
        for i, (im, o, no) in enumerate(G):
            for w in r.sample(list(o), min(3, len(o))): at.append(i); W.append(w); box.append(o[w])
            no = r.sample(no, min(3, len(no)))
            for w in no: at.append(i); W.append(w); box.append([])
            at.append(i); W.append(r.choice([x for x in names if x not in o and x not in no and x not in K.COMMON])); box.append(None)   # nobody said whether it is there
            c = tints(im, o)
            if c: w, b, y, z = r.choice(c); at += [i, i]; W += ['%s %s' % (y, w), '%s %s' % (r.choice(z), w)]; box += [b, []]; n_ += 1
            at.append(i); W.append(r.choice(extra)); box.append(None)
        with t.no_grad(): J.C = None; z = J.ask2(h, at, W, old, J.eyes).sigmoid()
        U = sorted(set(W)); J.C = dict(zip(U, J.read(U, T).split(1))); y = J.ask2(h, at, W, D, V); L = []
        for q, b, u in zip(y, box, z):
            if b is None: L.append(4 * F.mse_loss(q.sigmoid(), u)); continue
            if not b: L.append(FALSE * F.binary_cross_entropy_with_logits(q.flatten().topk(3000).values, t.zeros(3000, device=J.dev))); continue
            m = t.zeros(352, 352, dtype=t.bool, device=J.dev)
            for x0, y0, x1, y1 in b: m |= ((g >= y0) & (g <= y1))[:, None] & ((g >= x0) & (g <= x1))[None]
            n = max(1, int(m.sum()))
            if n < 60: continue
            s = q[m].topk(max(20, int(.3 * n))).values; c = F.binary_cross_entropy_with_logits(s, t.ones_like(s)) + 2 * F.mse_loss(q[m].sigmoid(), u[m]); w = q[~m]
            if len(w) > 3000: v = w.topk(3000).values; c = c + .5 * F.binary_cross_entropy_with_logits(v, t.zeros_like(v))
            L.append(c)
        l = t.stack(L).mean(); O.zero_grad(set_to_none=True); l.backward(); t.nn.utils.clip_grad_norm_([p for g_ in O.param_groups for p in g_['params']], 1.); O.step(); S += float(l); k += 1
    J.C = None; return S / max(1, k), n_
class Both:                                                                        # what is printed also goes to barvy.txt
    def __init__(s, f): s.a, s.f = sys.stdout, open(f, 'a', encoding='utf-8')
    def write(s, x): s.a.write(x); s.f.write(x); s.f.flush()
    def flush(s): s.a.flush()
def wait(f, text):                                                                 # other work on the card goes first: until the text is in the file, or nothing was written there for 2.2 hours
    while text not in open(f, encoding='utf-8').read() and time.time() - os.path.getmtime(f) < 2.2 * 3600: print('  waiting for: ' + text, end='\r', flush=True); time.sleep(60)
    time.sleep(90)
def main():
    import torch, shutil; from safetensors.torch import save_file; os.makedirs(K.TMP, exist_ok=True); hours = float(A_.get('hours', 3)); most = int(A_.get('photos', 150000)); t0 = time.time()
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    if shutil.disk_usage(K.TMP).free < 5e9: print(' Malo mista na disku, je potreba asi 5 GB.'); return
    J = Judge(); print(' Pocita:', J.dev, flush=True); z = np.load(os.path.join(K.TMP, 'zkouska2.npz'), allow_pickle=True); X = [[(i, *o) for i, o in zip(z['i%d' % k], json.loads(str(z['o%d' % k])))] for k in (0, 1)]; few = int(A_.get('few', 0)); X = [x[:few] if few else x for x in X]
    names = [sorted({k for _, o, _ in X[0] for k in o}), K.COCO]; QS, IS = mereni.questions(X, mereni.sketches()); base, pl, _ = mereni.answers(J, QS, IS, V=J.eyes); np.savez(mereni.F('odpovedi_work_now.npz'), P=base); c0 = colours(J, X[0] + X[1], None, J.eyes); tone = lambda c: (c[0] - c[1] + c[2]) / 2; say = lambda c: print(' Barvy                  spravnou najde %.1f %%   spatnou pusti %.1f %%   spravna vyhraje nad spatnou %.1f %%   (%d dvojic)' % c, flush=True)
    print('\n Kontrola ted: %d otazek o %d obrazcich' % (len(QS), len(IS))); mereni.report(QS, base, pl); say(c0); first = top = tone(c0)
    old = copy.deepcopy(J.M.decoder).eval(); un = {k: v.to(J.dev) for k, v in (misto._m.get('old') or old).state_dict().items()}; raw = J.raw.state_dict(); D = copy.deepcopy(J.M.decoder); D.load_state_dict({k: 2 * v - un[k] for k, v in D.state_dict().items()}); D.train().requires_grad_(True); V = copy.deepcopy(J.raw).train().requires_grad_(True); J.eyes and V.load_state_dict({k: 2 * v - raw[k] for k, v in J.eyes.state_dict().items()})
    T = copy.deepcopy(J.raw_text); L_ = [T.encoder.layers[i].requires_grad_(True) for i in WORDS]; O = torch.optim.AdamW([dict(params=D.parameters(), lr=5e-5), dict(params=V.parameters(), lr=1e-6), dict(params=[p for l in L_ for p in l.parameters()], lr=1e-6)], weight_decay=.01); r = random.Random(); n0 = seen = 0; extra = [x[0] for x in slovnik.load() if x[2] == 'things']
    if os.path.exists(STATE): S = torch.load(STATE, map_location=J.dev, weights_only=True); D.load_state_dict(S['D']); V.load_state_dict(S['V']); T.load_state_dict(S['T']); O.load_state_dict(S['O']); n0, seen, top = S['n'], S['seen'], S['top']; print(' Navazuji, videla uz', seen, 'fotek')
    def used():                                                                    # half of what it learnt, half of what it knew, as the program asks it
        M, N, W = copy.deepcopy(D).eval(), copy.deepcopy(V).eval(), copy.deepcopy(T).eval(); M.load_state_dict({k: (v + un[k]) / 2 for k, v in D.state_dict().items()}); N.load_state_dict({k: (v + raw[k]) / 2 for k, v in V.state_dict().items()}); a = J.raw_text.state_dict(); W.load_state_dict({k: (v + a[k]) / 2 if v.is_floating_point() else v for k, v in T.state_dict().items()}); return M, N, W
    Q = queue.Queue(1); order = list(range(K.SHARDS)); random.Random(7).shuffle(order); end = threading.Event()
    def fetch():
        for n in order[n0:]:
            R = []
            for k in range(5):
                try: R = K.package(K.OI, 'data/train-%05d-of-%05d.parquet' % (n, K.SHARDS)); break
                except Exception as x: print('\n stahovani:', repr(x)[:150]); time.sleep(30 * (k + 1))
            while not end.is_set():
                try: Q.put(R, timeout=1); break
                except queue.Full: pass
            if end.is_set(): return
        Q.put(None)
    threading.Thread(target=fetch, daemon=True).start(); print('\n Ucim %.1f h. Zastavit jde kdykoli (Ctrl+C), priste to navaze.' % hours, flush=True); every = int(A_.get('every', 6)); last = False
    try:
        while seen < most and not last:
            R = Q.get()
            if R is None: break
            n0 += 1; R = R[:few] if few else R
            if not R: continue
            R = harder(R, r); names[0] = sorted(set(names[0]) | {k for _, o, _ in R for k in o}); D.train(); l, n = learn(J, D, V, T, old, O, R, names[0], extra, r); seen += len(R); last = time.time() - t0 > hours * 3600; print(' %d fotek   chyba %.4f   dvojic s barvou %d   ubehlo %.1f h' % (seen, l, n, (time.time() - t0) / 3600), flush=True)
            if n0 % every == 0 or last or seen >= most:
                M, N, W = used(); J.C = {}; J.T = W; P1, pl, _ = mereni.answers(J, QS, IS, M, N); z = mereni.compare(QS, base, P1); m, c = z['diff'], z['strict']; q = colours(J, X[0] + X[1], M, N, c); J.C = None; print(' Zkouska:'); mereni.tell(z); say(q)
                better = z['better'] or not z['bad'] and z['low'] > -.5 and q[1] < c0[1] - 3 and q[0] > c0[0] - 1   # surely better, or the same with fewer wrong colours let through; no group may be surely worse
                if better and m + tone(q) > top:
                    np.savez(mereni.F('odpovedi_work_barvy.npz'), P=P1)
                    top = m + tone(q); G = {k: x.detach().cpu().clone().contiguous() for k, x in D.state_dict().items()}; G['transposed_convolution.4.bias'] -= 2 * c; G.update({'oci.' + k: x.detach().cpu().half().contiguous() for k, x in V.state_dict().items()}); G.update({'slova.%d.%s' % (i, k): x.detach().cpu().half().contiguous() for i in WORDS for k, x in T.encoder.layers[i].state_dict().items()}); save_file(G, OUT + '.x'); os.replace(OUT + '.x', OUT); print(' Lepsi nez dosud, ulozeno.', flush=True)
                else: print(' Neni lepsi, nechavam predchozi.', flush=True)
            torch.save(dict(D=D.state_dict(), V=V.state_dict(), T=T.state_dict(), O=O.state_dict(), n=n0, seen=seen, top=top), STATE + '.x'); os.replace(STATE + '.x', STATE)
        print('\n Hotovo. Znamka na zacatku %.1f, nejlepsi %.1f. Pred vydanim jeste konecna sada: mereni.py final=1' % (first, top), flush=True)
    except KeyboardInterrupt: print('\n Zastaveno, prubeh je ulozeny.')
    finally: end.set()
if __name__ == '__main__':
    if 'after' in A_: wait(*A_['after'].split('|'))
    if 'just' in A_: sys.exit()                                                    # something else is started by the launcher now
    sys.stdout = Both(os.path.join(K.HERE, 'barvy.txt')); main()
