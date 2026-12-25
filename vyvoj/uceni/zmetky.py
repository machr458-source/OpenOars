# Learns from the marks of oznac.py to tell a spoiled picture (five legs, melted things) from a good one. What sees is the same model the check already uses, only one line of numbers on top is learnt.
#   python zmetky.py        teaches, examines on ideas it never saw and keeps the result only when it is worth something: engine/zmetky_uceni.npz
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(ROOT, 'engine')]
import numpy as np; import oznac as O
OUT = os.path.join(ROOT, 'engine', 'zmetky_uceni.npz'); WORTH = .75                # how often the worse of a good and a spoiled picture must be recognised (.5 = guessing)
def see(names):                                                                    # -> numbers of every picture: the whole of it, and the strongest and the usual of its pieces, because what is spoiled is often small
    import torch; from PIL import Image; from zvuk import misto as M; M.look([Image.new('RGB', (64, 64))], ['thing']); m, p = M._m['m'], M._m['p']; o = []
    for i in range(0, len(names), 8):
        x = p(images=[Image.open(O.F(n)).convert('RGB') for n in names[i:i + 8]], return_tensors='pt')['pixel_values']
        with torch.no_grad(): h = m.clip.vision_model(pixel_values=x, interpolate_pos_encoding=True).last_hidden_state
        o.append(torch.cat([h[:, 0], h[:, 1:].mean(1), h[:, 1:].std(1)], 1).float().numpy()); i % 80 == 72 and print('  divam se', i + 8, 'z', len(names), flush=True)
    return np.concatenate(o)
def teach(X, y, soft=30., steps=300):                                              # logistic regression, both kinds weigh the same; soft = the bigger, the simpler
    m, s = X.mean(0), X.std(0) + 1e-6; Z = (X - m) / s / X.shape[1] ** .5; w = np.zeros(Z.shape[1]); b = 0.; c = np.where(y == 1, .5 / max(1, (y == 1).sum()), .5 / max(1, (y == 0).sum())); vw, vb = w * 0, 0.
    for _ in range(steps):
        e = (1 / (1 + np.exp(-np.clip(Z @ w + b, -30, 30))) - y) * c; vw = .9 * vw - 4 * (Z.T @ e + w / (soft * 40)); vb = .9 * vb - .5 * e.sum(); w = w + vw; b += vb
    w = w / s / X.shape[1] ** .5; return w, b - m @ w
def order(a, y): g, b = a[y == 0], a[y == 1]; return float(((b[:, None] > g[None]) + .5 * (b[:, None] == g[None])).mean())   # a good and a spoiled picture: how often the spoiled one gets more
def exam(X, y, who, folds=5):                                                      # who = idea of every picture; pictures of one idea are never in both parts
    G = sorted(set(who)); np.random.default_rng(3).shuffle(G); a = np.zeros(len(y))
    for k in range(folds): t = np.isin(who, G[k::folds]); w, b = teach(X[~t], y[~t]); a[t] = X[t] @ w + b
    return a, order(a, y)
def main():
    R = {n: x for n, x in O.read().items() if os.path.exists(O.F(n))}; N = sorted(R); y = np.array([R[n] for n in N]); print(' Oznaceno %d obrazku, z toho %d zmetku.' % (len(N), y.sum()))
    if y.sum() < 30 or (y == 0).sum() < 30: return print(' To je malo, potreba je aspon 30 zmetku a 30 dobrych.')
    X = see(N); a, r = exam(X, y, np.array([n.split('_')[0] for n in N])); h = float(np.quantile(a[y == 0], .9)); print(' Zkouska na napadech, ktere nevidela: pozna horsi ze dvou v %d %%. Kdyz smi krive obvinit 10 %% dobrych, chyti %d %% zmetku.' % (round(100 * r), round(100 * float((a[y == 1] > h).mean()))))
    if r < WORTH: return print(' To nestaci, nic se nemeni. Pomuze vic oznacenych obrazku.')
    w, b = teach(X, y); np.savez(OUT, w=w.astype(np.float32), b=np.float32(b), h=np.float32(h), r=np.float32(r)); print(' Ulozeno.')
if __name__ == '__main__': main()
