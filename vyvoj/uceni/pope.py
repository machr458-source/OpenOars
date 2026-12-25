# The honest measure of the check: POPE, 9000 questions "is there a ... in the picture?" about 500 photos, the same exam big models get. Never learn from these photos and never tune anything by this result.
#   python pope.py        downloads 255 MB once into data_pope; on a common processor it takes 10 minutes to an hour
import os, sys, re, io, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); os.environ.setdefault('HF_HOME', os.path.join(ENG, 'modely')); sys.path.insert(0, ENG)
def main():
    import pyarrow.parquet as pq; from PIL import Image; from huggingface_hub import hf_hub_download; from zvuk import misto as M; Q, I = [], {}
    for s in ('random', 'popular', 'adversarial'):
        for b in pq.ParquetFile(hf_hub_download('lmms-lab/POPE', 'Full/%s-00000-of-00001.parquet' % s, repo_type='dataset', local_dir=os.path.join(HERE, 'data_pope'), token=False)).iter_batches(200):
            for r in b.to_pylist(): k = r['image_source']; Q.append((s, k, re.search(r'Is there an? (.+?) in the im', r['question'])[1], r['answer'].strip().lower() == 'yes')); I.setdefault(k, r['image']['bytes'])
    W = collections.defaultdict(set); [W[k].add(w) for _, k, w, _ in Q]; A = {}
    for n, (k, b) in enumerate(I.items()):
        w = sorted(W[k]); m = M.look([Image.open(io.BytesIO(b)).convert('RGB')], w)[0]; A.update({(k, x): float(y.max()) >= M.SEEN for x, y in zip(w, m)}); n % 50 == 49 and print('  ', n + 1, 'z', len(I), flush=True)
    for s, name in (('random', 'lehke'), ('popular', 'stredni'), ('adversarial', 'chytaky'), ('', 'CELKEM')): X = [(y, A[k, w]) for z, k, w, y in Q if s in ('', z)]; print(' %-8s %.1f %%' % (name, 100 * sum(a == b for a, b in X) / len(X)))
if __name__ == '__main__': main()
