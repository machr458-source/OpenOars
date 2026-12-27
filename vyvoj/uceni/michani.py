# How much of what the check has learnt should the program use? Tries several shares of the taught and the untaught numbers on the exam of kontrola.py (nothing is learnt here). POPE is only shown, it decides nothing.
#   python michani.py [photos of the exam, 2000 = all]        the winner is stored beside as kontrola_michana.safetensors, the check in use stays as it is
import os, sys, io, re, json, time, copy, random, collections, numpy as np
sys.argv, most = sys.argv[:1] + ['--oci'], int(sys.argv[1]) if len(sys.argv) > 1 else 2000
import kontrola as K
SHARES = [(0., 0.), (.5, .5), (.65, .65), (.8, .8), (1., 1.), (.5, 1.), (1., .5)]       # (last part, eyes)
def main():
    import torch, pyarrow.parquet as pq; from PIL import Image; from huggingface_hub import hf_hub_download; from safetensors.torch import save_file; from zvuk import misto, slovnik
    J = K.Judge(); print(' Pocita:', J.dev, flush=True); S = torch.load(K.STATE, map_location=J.dev, weights_only=True); un = {k: v.to(J.dev) for k, v in (misto._m.get('old') or J.M.decoder).state_dict().items()}; raw = J.raw.state_dict(); print(' Naucena na', S['seen'], 'fotkach', flush=True)
    z = np.load(os.path.join(K.TMP, 'zkouska2.npz'), allow_pickle=True); X = [[(i, *o) for i, o in zip(z['i%d' % k][:most], json.loads(str(z['o%d' % k])))] for k in (0, 1)]; names = [sorted({k for _, o, _ in X[0] for k in o}), K.COCO]
    Q, I = [], {}
    for s in ('random', 'popular', 'adversarial'):
        for b in pq.ParquetFile(hf_hub_download('lmms-lab/POPE', 'Full/%s-00000-of-00001.parquet' % s, repo_type='dataset', local_dir=os.path.join(K.HERE, 'data_pope'), token=False)).iter_batches(200):
            for r in b.to_pylist(): k = r['image_source']; Q.append((s, k, re.search(r'Is there an? (.+?) in the im', r['question'])[1], r['answer'].strip().lower() == 'yes')); k in I or I.setdefault(k, np.asarray(Image.open(io.BytesIO(r['image']['bytes'])).convert('RGB').resize((352, 352), 3)))
    W = collections.defaultdict(set); [W[k].add(w) for _, k, w, _ in Q]; I = dict(list(I.items())[:max(8, most // 4)]); r = random.Random(7); extra = [x[0] for x in slovnik.load() if x[2] == 'things']; other = [(x[0], r.sample(extra, 4)) for x in X[0][:400]]
    def top(ims, words, D, V): h = J.see(ims); return J.ask2(h, [i for i, w in enumerate(words) for _ in w], [a for w in words for a in w], D, V).flatten(1).amax(1).float().cpu()
    keep = None; win = (-1e9,)
    for d, v in SHARES:
        t0 = time.time(); D = copy.deepcopy(J.M.decoder).eval(); D.load_state_dict({k: d * x + (1 - d) * un[k] for k, x in S['D'].items()}); V = copy.deepcopy(J.raw).eval(); V.load_state_dict({k: v * x + (1 - v) * raw[k] for k, x in S['V'].items()})
        E = [K.exam(J, Y, n, D, V=V) for Y, n in zip(X, names)]; m, c = K.best(E); print('\n Nauceneho: posledni cast %d %%, oci %d %%   znamka %.1f   opatrnost %.2f' % (100 * d, 100 * v, m, c)); [K.tell(t, K.rate(e, c)) for t, e in zip(('Open Images', 'COCO'), E)]
        with torch.no_grad():
            o = torch.cat([top([x[0] for x in other[a:a + 16]], [x[1] for x in other[a:a + 16]], D, V) for a in range(0, len(other), 16)]) - c >= -.405; keep = o if keep is None else keep
            A = {}
            for k, im in I.items(): w = sorted(W[k]); A.update({(k, a): bool(y - c >= -.405) for a, y in zip(w, top([im], [w], D, V))})
        p = [100 * np.mean([A[k, w] == y for z_, k, w, y in Q if s in ('', z_) and (k, w) in A]) for s in ('random', 'popular', 'adversarial', '')]; print(' POPE                   lehke %.1f %%   stredni %.1f %%   chytaky %.1f %%   CELKEM %.1f %%' % tuple(p)); print(' slova, ktera se neucila: odpoved jina nez u neucene kontroly %.1f %%   (%.0f s)' % (100 * float((o != keep).float().mean()), time.time() - t0), flush=True)
        if m > win[0]: win = m, d, v, c, {k: x.clone() for k, x in D.state_dict().items()}, {k: x.clone() for k, x in V.state_dict().items()}
    m, d, v, c, D, V = win; D['transposed_convolution.4.bias'] -= c; F = os.path.join(K.ENG, 'kontrola_michana.safetensors')      # misto.py halves what it loads with the untaught one, so twice the way is stored
    save_file({**{k: (2 * x - un[k]).cpu().contiguous() for k, x in D.items()}, **{'oci.' + k: (2 * x - raw[k]).cpu().half().contiguous() for k, x in V.items()}}, F); print('\n Nejlepsi podle zkousky: posledni cast %d %%, oci %d %%. Ulozeno vedle: %s' % (100 * d, 100 * v, os.path.basename(F)))
if __name__ == '__main__': main()
