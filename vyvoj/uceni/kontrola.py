# Teaches and examines the check of the picture (engine/zvuk/misto.py, CLIPSeg). Its small last part (about 1 million numbers) learns; with --oci also three blocks of its eyes (CLIP), a hundred times slower.
# Photos: Open Images (1.7 million with marked things; photos listed as CC BY 2.0, marks CC BY 4.0, Google). One package of about 1600 photos is downloaded, used and deleted, then the next one. Exam: photos it never learns from + COCO.
#   python kontrola.py [--fotek 100000] [--test] [--oci] [--ucitel folder_with_Qwen3.5]        --test = only the exam. Can be stopped at any time (Ctrl+C), next time it continues.
import os, sys, io, json, time, random, argparse, threading, queue
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); os.environ.setdefault('HF_HOME', os.path.join(ENG, 'modely')); sys.path.insert(0, ENG)
import numpy as np
OI, CO = 'vikhyatk/openimages-bbox', 'detection-datasets/coco'; SHARDS = 1103; TMP = os.path.join(HERE, 'data_kontrola'); BEST = os.path.join(ENG, 'kontrola_uceni.safetensors'); STATE = os.path.join(TMP, 'stav_ucitel.pt' if '--ucitel' in sys.argv else 'stav_oci.pt' if '--oci' in sys.argv else 'stav2.pt')
COCO = 'person,bicycle,car,motorcycle,airplane,bus,train,truck,boat,traffic light,fire hydrant,stop sign,parking meter,bench,bird,cat,dog,horse,sheep,cow,elephant,bear,zebra,giraffe,backpack,umbrella,handbag,tie,suitcase,frisbee,skis,snowboard,sports ball,kite,baseball bat,baseball glove,skateboard,surfboard,tennis racket,bottle,wine glass,cup,fork,knife,spoon,bowl,banana,apple,sandwich,orange,broccoli,carrot,hot dog,pizza,donut,cake,chair,couch,potted plant,bed,dining table,toilet,tv,laptop,mouse,remote,keyboard,cell phone,microwave,oven,toaster,sink,refrigerator,book,clock,vase,scissors,teddy bear,hair drier,toothbrush'.split(',')
COMMON = set('person man woman boy girl human face clothing footwear tree plant building house window furniture mammal animal vehicle wheel tire toy food flower houseplant land vehicle human body fashion accessory'.split())   # often in a photo without being marked, so never asked as "not there"
LIST = 'https://storage.googleapis.com/openimages/'; _no = {}
def absent(part, photo):                                                           # -> things a person looked for in this photo and said "not there"; most were first claimed by a machine, so these are the tricky questions. Labels CC BY 4.0, Google
    if part not in _no:
        import urllib.request; f = os.path.join(TMP, 'neni_%s.npz' % part)
        if not os.path.exists(f):
            K, V, C = [], [], {}
            for a in urllib.request.urlopen(LIST + 'v7/oidv7-class-descriptions-boxable.csv', timeout=60): a = a.decode('utf-8').strip().split(',', 1); C[a[0]] = (len(C), a[1].strip('"').lower())
            for a in urllib.request.urlopen(LIST + 'v5/' + part + '-annotations-human-imagelabels-boxable.csv', timeout=60):
                a = a.decode().strip().split(',')
                if len(a) == 4 and a[3] in ('0', '0.0') and a[2] in C: K.append(int(a[0], 16)); V.append(C[a[2]][0])
            K = np.array(K, np.uint64); i = np.argsort(K, kind='stable'); np.savez(f + '.x.npz', k=K[i], v=np.array(V, np.int32)[i], n=np.array([x[1] for x in C.values()])); os.replace(f + '.x.npz', f)
        z = np.load(f); _no[part] = z['k'], z['v'], z['n']
    k, v, n = _no[part]; h = np.uint64(int(photo[:16], 16)); a, b = np.searchsorted(k, h, 'left'), np.searchsorted(k, h, 'right'); return sorted({str(n[x]) for x in v[a:b]})
def package(repo, name, most=9999):                                                           # -> [(photo 352 x 352, {thing: [boxes 0..1]}, [things surely not there])]; the file is deleted at once
    import pyarrow.parquet as pq; from huggingface_hub import hf_hub_download; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
    repo == OI and absent(name.split('/')[1].split('-')[0], '0' * 16); p = hf_hub_download(repo, name, repo_type='dataset', local_dir=TMP); R = []
    def one(r):
        try: i = Image.open(io.BytesIO(r['image']['bytes'])); i.draft('RGB', (704, 704)); W, H = r.get('width') or i.width, r.get('height') or i.height; i = np.asarray(i.convert('RGB').resize((352, 352), Image.BICUBIC))
        except Exception: return None
        o = {}; J = r['objects']
        if isinstance(J, dict): J = [dict(label=COCO[c], b=(b[0] / W, b[1] / H, b[2] / W, b[3] / H)) for c, b in zip(J['category'], J['bbox'])]
        else: J = [dict(label=x['label'].lower(), b=(x['xmin'], x['ymin'], x['xmax'], x['ymax'])) for x in J if not x.get('is_depiction')]
        for x in J: o.setdefault(x['label'], []).append(x['b'])
        return (i, o, [x for x in (absent(name.split('/')[1].split('-')[0], r['image']['path']) if repo == OI else ()) if x not in o]) if o else None
    f = pq.ParquetFile(p)
    with ThreadPoolExecutor(8) as T:
        for b in f.iter_batches(batch_size=64):
            R += [x for x in T.map(one, b.to_pylist()) if x]
            if len(R) >= most: break
    f.close(); os.remove(p); return R[:most]
class Judge:
    def __init__(s, load=True):
        import torch; from zvuk import misto; s.t = torch; s.dev = 'cuda' if torch.cuda.is_available() else 'cpu'; misto.look([np.zeros((64, 64, 3), np.uint8)], ['a']); s.M, s.P = misto._m['m'], misto._m['p']; s.W = {}
        s.M.to(s.dev).requires_grad_(False); s.eyes = misto._m['eyes'].to(s.dev) if 'eyes' in misto._m else None; s.through = misto.through; import copy; s.raw = copy.deepcopy(torch.nn.ModuleList(s.M.clip.vision_model.encoder.layers[i] for i in misto.EYES)).float(); s.half = torch.float16 if s.dev == 'cuda' else torch.float32; s.M.clip.vision_model.to(s.half); s.mean, s.std = [torch.tensor(x, device=s.dev).view(1, 3, 1, 1) for x in (s.P.image_processor.image_mean, s.P.image_processor.image_std)]
    def word(s, w):
        if w not in s.W:
            with s.t.no_grad(): s.W[w] = s.M.get_conditional_embeddings(batch_size=1, **{k: v.to(s.dev) for k, v in s.P.tokenizer([w], return_tensors='pt', truncation=True).items() if k in ('input_ids', 'attention_mask')}).float()
        return s.W[w]
    def ask2(s, h, at, words, D, V): return s.ask(h[:2] + [s.through(V, h[1])] if V else h, at, words, D)
    def see(s, ims):
        with s.t.no_grad(): x = (s.t.from_numpy(np.stack(ims)).to(s.dev).permute(0, 3, 1, 2).float() / 255 - s.mean) / s.std; h = s.M.clip.vision_model(x.to(s.half), output_hidden_states=True, interpolate_pos_encoding=True).hidden_states; return [h[i + 1].float() for i in s.M.extract_layers]
    def ask(s, h, at, words, D=None): return (D or s.M.decoder)([x[at] for x in h], s.t.cat([s.word(w) for w in words])).logits.reshape(len(words), 352, 352)
def questions(o, names, r, no=4): there = list(o); size = lambda k: max((b[2] - b[0]) * (b[3] - b[1]) for b in o[k]); return max(there, key=size), r.choice(there), r.sample([x for x in names if x not in o and x not in COMMON], no)
def often(R):                                                                       # where every thing is marked (COCO): what is usually seen together with the things in the photo and is missing this time
    from collections import Counter; N = Counter(k for _, o, _ in R for k in o); P = Counter((a, b) for _, o, _ in R for a in o for b in o if a != b); return [(i, o, sorted((b for b in N if b not in o), key=lambda b: -max(P[a, b] / N[a] for a in o))[:3]) for i, o, _ in R]
def exam(J, R, names, D=None, B=16, V=None):                                               # -> main thing found, any thing found, made up, made up in tricky questions, right one of two pictures, found in the right place (all %)
    r = random.Random(1); m = [[], [], [], [], []]; t = J.t
    with t.no_grad():
        for a in range(0, len(R), B):
            G = R[a:a + B]; h = J.see([x[0] for x in G]); Q = [questions(x[1], names, r) for x in G]; C = [r.sample(x[2], min(3, len(x[2]))) for x in G]; at = [i for i in range(len(G)) for _ in range(9)]; y = J.ask2(h, at, [w for q, c in zip(Q, C) for w in (q[0], q[1], *q[2], *(c + ['a'] * 3)[:3])], D, V).sigmoid().reshape(len(G), 9, -1); v = y.max(-1).values.cpu().numpy(); p = y[:, 0].argmax(-1).cpu().numpy()
            for i, (x, q) in enumerate(zip(G, Q)): cy, cx = p[i] // 352 / 352, p[i] % 352 / 352; m[3].append(any(b[0] - .02 <= cx <= b[2] + .02 and b[1] - .02 <= cy <= b[3] + .02 for b in x[1][q[0]]))
            m[0] += list(v[:, 0]); m[1] += list(v[:, 1]); m[2] += list(v[:, 2:6]); m[4] += [z for i, c in enumerate(C) for z in v[i, 6:6 + len(c)]]
    return dict(b=np.array(m[0]), y=np.array(m[1]), n=np.array(m[2]), c=np.array(m[4]), misto=100 * float(np.mean(m[3])), fotek=len(R))
def rate(e, s=0.):                                                                 # the answers turned into %; s = how much stricter the check should be (taken from every answer before the limit)
    h = 1 / (1 + (.6 / .4) * np.exp(-s)); return dict(hlavni=100 * float((e['b'] >= h).mean()), nahodna=100 * float((e['y'] >= h).mean()), vymysli=100 * float((e['n'] >= h).mean()), chytaky=100 * float((e['c'] >= h).mean()), dvojice=100 * float((e['b'] > e['n'][:, 0]).mean()), misto=e['misto'], fotek=e['fotek'])
STRICT = [0., .25, .5, .75, 1., 1.25, 1.5]
def best(E): return max(((sum(mark(rate(e, s)) for e in E), s) for s in STRICT), key=lambda x: x[0])   # teaching makes the check bolder; it is given back its caution -> (mark, strictness)
def tell(t, e): print(' %-22s hlavni vec %.1f %%   nahodna %.1f %%   vymysli si %.1f %%   na chytacich %.1f %%   ze dvou obrazku %.1f %%   spravne misto %.1f %%   (%d fotek)' % (t, e['hlavni'], e['nahodna'], e['vymysli'], e['chytaky'], e['dvojice'], e['misto'], e['fotek']), flush=True)
def mark(e): return (e['hlavni'] + e['nahodna']) / 2 - (e['vymysli'] + e['chytaky']) / 2 + e['misto'] / 2   # one number for "better"
def learn(J, D, old, O, R, names, extra, r, B=16, V=None, say=None):                                 # one package: marked things must light up inside their boxes and nowhere else, things that are not there not at all; the rest stays as before
    t = J.t; F = t.nn.functional; r.shuffle(R); S = 0.; k = 0; g = (t.arange(352, device=J.dev) + .5) / 352
    for a in range(0, len(R) - B + 1, B):
        G = R[a:a + B]; h = J.see([x[0] for x in G]); at, W, box = [], [], []
        for i, (_, o, no) in enumerate(G):
            for w in r.sample(list(o), min(3, len(o))): at.append(i); W.append(w); box.append(o[w])
            no = r.sample(no, min(3, len(no))); T = (say or {}).get(id(G[i][0]), {})
            for w in (y for y in T if T[y]): at.append(i); W.append(w); box.append('there')   # the teacher says yes, nobody marked where
            for w in no + [y for y in T if not T[y]]: at.append(i); W.append(w); box.append([])
            if say is None: at.append(i); W.append(r.choice([x for x in names if x not in o and x not in no and x not in COMMON])); box.append(None)   # nobody marked it and nobody refused it: we do not know, so the old answer stays
            at.append(i); W.append(r.choice(extra)); box.append(None)               # a word nobody marked: the answer must not change
        y = J.ask2(h, at, W, D, V)
        with t.no_grad(): z = J.ask2(h, at, W, old, J.eyes).sigmoid()
        L = []
        for q, b, u in zip(y, box, z):
            if b is None: L.append(4 * F.mse_loss(q.sigmoid(), u)); continue
            if b == 'there': v = q.flatten()[u.flatten().topk(300).indices]; L.append(F.binary_cross_entropy_with_logits(v, t.ones_like(v))); continue      # it should light up where it was the most sure before
            if not b: L.append(F.binary_cross_entropy_with_logits(q.flatten().topk(3000).values, t.zeros(3000, device=J.dev))); continue
            m = t.zeros(352, 352, dtype=t.bool, device=J.dev)
            for x0, y0, x1, y1 in b: m |= ((g >= y0) & (g <= y1))[:, None] & ((g >= x0) & (g <= x1))[None]
            n = max(1, int(m.sum()))
            if n < 60: continue
            s = q[m].topk(max(20, int(.3 * n))).values; c = F.binary_cross_entropy_with_logits(s, t.ones_like(s)) + 2 * F.mse_loss(q[m].sigmoid(), u[m]); w = q[~m]   # a third of the box surely is the thing; its shape is kept from the old answer
            if len(w) > 3000: v = w.topk(3000).values; c = c + .5 * F.binary_cross_entropy_with_logits(v, t.zeros_like(v))
            L.append(c)
        l = t.stack(L).mean(); O.zero_grad(set_to_none=True); l.backward(); t.nn.utils.clip_grad_norm_([p for g in O.param_groups for p in g['params']], 1.); O.step(); S += float(l); k += 1
    return S / max(1, k)
def main():
    a = argparse.ArgumentParser(); a.add_argument('--fotek', type=int, default=100000); a.add_argument('--test', action='store_true'); a.add_argument('--oci', action='store_true'); a.add_argument('--ucitel'); a = a.parse_args(); import torch, copy; from safetensors.torch import save_file; from zvuk import slovnik, misto
    import shutil; os.makedirs(TMP, exist_ok=True); fr = shutil.disk_usage(TMP).free / 1e9; print(' Volne misto na disku: %.0f GB (potreba je asi 8 GB, fotky se po pouziti hned mazou).' % fr)
    if fr < 8: print(' To je malo, uvolni prosim misto a spust to znovu.'); return
    print(' Nacitam kontrolu a zkousku (poprve se stahne asi 1.8 GB)…', flush=True); J = Judge(); print(' Pocita:', J.dev); E = os.path.join(TMP, 'zkouska2.npz')
    if os.path.exists(E): z = np.load(E, allow_pickle=True); X = [[(i, *o) for i, o in zip(z['i%d' % k], json.loads(str(z['o%d' % k])))] for k in (0, 1)]
    else:
        X = [[x for f in F_ for x in package(repo, f, 1000)] for repo, F_ in ((OI, ('data/test-00000-of-00071.parquet', 'data/test-00001-of-00071.parquet')), (CO, ('data/val-00000-of-00002-c4f2e391ee4aba11.parquet', 'data/val-00001-of-00002-7af5414a3b178949.parquet')))]
        X[1] = often(X[1]); np.savez(E, **{k + str(n): (np.stack([x[0] for x in Y]) if k == 'i' else json.dumps([x[1:] for x in Y])) for n, Y in enumerate(X) for k in 'io'})
    names = [sorted({k for _, o, _ in X[0] for k in o}), COCO]; T = ('Open Images', 'COCO'); base = [rate(exam(J, Y, n, V=J.eyes)) for Y, n in zip(X, names)]; print('\n Kontrola ted:'); [tell(t, e) for t, e in zip(T, base)]
    if a.test: return
    old = copy.deepcopy(J.M.decoder).eval(); un = misto._m.get('old') or old; un = {k: v.to(J.dev) for k, v in un.state_dict().items()}; D = copy.deepcopy(J.M.decoder); D.load_state_dict({k: 2 * v - un[k] for k, v in D.state_dict().items()}); D.train().requires_grad_(True); V = None
    if a.oci: V = copy.deepcopy(J.raw).train().requires_grad_(True); raw = J.raw.state_dict(); J.eyes and V.load_state_dict({k: 2 * v - raw[k] for k, v in J.eyes.state_dict().items()})
    O = torch.optim.AdamW([dict(params=D.parameters(), lr=1e-4)] + ([dict(params=V.parameters(), lr=1e-6)] if V else []), weight_decay=.01); r = random.Random(); n0 = seen = 0; top = sum(map(mark, base)); first = top; extra = [x[0] for x in slovnik.load() if x[2] == 'things']
    if os.path.exists(STATE): S = torch.load(STATE, map_location=J.dev, weights_only=True); D.load_state_dict(S['D']); V and V.load_state_dict(S['V']); O.load_state_dict(S['O']); old.load_state_dict(S['old']); n0, seen, top, first = S['n'], S['seen'], S['top'], S['first']; print(' Navazuji, videla uz', seen, 'fotek')
    def used(): M = copy.deepcopy(D).eval(); M.load_state_dict({k: (v + un[k]) / 2 for k, v in D.state_dict().items()}); N = copy.deepcopy(V); V and N.load_state_dict({k: (v + raw[k]) / 2 for k, v in V.state_dict().items()}); return M, N   # what the program really asks: half of what it learnt, half of the untaught one (engine/zvuk/misto.py)
    if a.ucitel:
        from ucitel import Teacher; T_ = Teacher(a.ucitel, J.dev); T_.here(True)
        for t, Y in zip(T, X): print(' Ucitel, %-14s co je na fotce, pozna %.1f %%   na chytacich odpovi spravne %.1f %%   jisty si je v %.0f %%' % (t, *T_.exam(Y[:300], random.Random(2))), flush=True)
        T_.here(False); things = sorted((set(COCO) | set(names[0]) | set(extra)) - COMMON); many = COCO * 4 + names[0] + things
    Q = queue.Queue(1); order = list(range(SHARDS)); random.Random(6 if a.ucitel else 5).shuffle(order); end = threading.Event()
    def fetch():
        for n in order[n0:]:
            for k in range(5):
                try: R = package(OI, 'data/train-%05d-of-%05d.parquet' % (n, SHARDS)); break
                except Exception as x: print('\n stahovani:', repr(x)[:150]); time.sleep(30 * (k + 1)); R = []
            while not end.is_set():
                try: Q.put(R, timeout=1); break
                except queue.Full: pass
            if end.is_set(): return
        Q.put(None)
    threading.Thread(target=fetch, daemon=True).start(); t0 = time.time(); s0 = seen; print('\n Ucim. Zastavit jde kdykoli (Ctrl+C), priste to navaze.', flush=True)
    try:
        while seen < a.fotek:
            R = Q.get()
            if R is None: break
            n0 += 1
            if not R: continue
            names[0] = sorted(set(names[0]) | {k for _, o, _ in R for k in o}); t1 = time.time(); say = T_.lesson(J, R, D.eval(), V or J.eyes, many, r) if a.ucitel else None; a.ucitel and print('\n Ucitel odpovedel: je tam %d, neni %d   (%.0f s)' % (sum(v for x in say.values() for v in x.values()), sum(not v for x in say.values() for v in x.values()), time.time() - t1), flush=True); D.train(); l = learn(J, D, old, O, R, names[0], extra, r, V=V or J.eyes, say=say); seen += len(R); v = (seen - s0) / (time.time() - t0); print('\r %d z %d fotek   chyba %.4f   %.0f fotek/s   zbyva %.1f h   ' % (seen, a.fotek, l, v, (a.fotek - seen) / v / 3600), end='', flush=True)
            if n0 % (5 if a.ucitel else 10) == 0 or seen >= a.fotek:
                U, N = used(); E_ = [exam(J, Y, n, U, V=N or J.eyes) for Y, n in zip(X, names)]; m, c = best(E_); print('\n Zkouska (opatrnost %.2f):' % c); [tell(t, rate(x, c)) for t, x in zip(T, E_)]
                if m > top:
                    top = m; W = {k: x.detach().cpu().clone().contiguous() for k, x in D.state_dict().items()}; W['transposed_convolution.4.bias'] -= 2 * c; W.update({'oci.' + k: x.detach().cpu().half().contiguous() for k, x in V.state_dict().items()} if V else {}); save_file(W, BEST + '.x'); os.replace(BEST + '.x', BEST); print(' Lepsi nez dosud, ulozeno.')
                else: print(' Neni lepsi, nechavam predchozi.')
            torch.save(dict(V=V.state_dict() if V else None, D=D.state_dict(), O=O.state_dict(), old=old.state_dict(), n=n0, seen=seen, top=top, first=first), STATE + '.x'); os.replace(STATE + '.x', STATE)
        print('\n Hotovo.', 'Kontrola se zlepsila a OpenOars uz pouziva novou.' if os.path.exists(BEST) else 'Kontrola se nezlepsila, zustava puvodni.')
    except KeyboardInterrupt: print('\n Zastaveno, prubeh je ulozeny.')
    finally: end.set()
if __name__ == '__main__': main()
