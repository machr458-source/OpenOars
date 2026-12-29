# Joins the check in use with the one from the course of colours (barvy.py): the old one says what is there, the new one is asked only for colours, engine/zvuk/barva.safetensors is its half. Then measures other ways of joining too, about 15 minutes.
#   one check    = the numbers of both mixed, as big and as quick as today
#   two together = both answer and the answers are averaged, or the old one says whether the thing is there and only the colour is asked of the new one
#   python spoj.py data=folder data_kontrola      result in spoj.txt. The half for colours is put into the program only when it finds more right colours and lets fewer wrong ones through than today
import os, sys, copy, json
import barvy as Y, numpy as np, kontrola as K, mereni
from zvuk import misto
def pack(S, first):                                                                # what the course gave, small: changes of the eyes and of the part that reads in 4 bits
    G = {k: v.detach().cpu().float().contiguous() for k, v in S['D'].items()}
    for n, name, f in (('V', 'oci', first[1]), ('T', 'slova', first[2])):
        for k, v in S[n].items():
            if n == 'T' and not k.startswith(tuple('encoder.layers.%d.' % i for i in Y.WORDS)): continue
            k_ = k if n == 'V' else k.split('layers.', 1)[1]; d = v.detach().float().cpu() - f[k].float().cpu()
            if d.numel() % 2 or d.dim() < 2: G[name + '.' + k_] = v.detach().float().cpu().contiguous()
            else: q, s = misto.pack(d); G[name + '4.' + k_], G[name + 's.' + k_] = q, s.half()
    return G
def main():
    import torch; J = Y.Judge(); z = np.load(os.path.join(K.TMP, 'zkouska2.npz'), allow_pickle=True); X = [[(i, *o) for i, o in zip(z['i%d' % k], json.loads(str(z['o%d' % k])))] for k in (0, 1)]; few = int(Y.A_.get('few', 0)); X = [x[:few] if few else x for x in X]; R = X[0] + X[1]
    QS, IS = mereni.questions(X, mereni.sketches()); S = torch.load(Y.STATE, map_location=J.dev, weights_only=True); print(' Taught on', S['seen'], 'photos', flush=True)
    now = J.M.decoder.eval(), copy.deepcopy(J.eyes if J.eyes else J.raw).eval(), copy.deepcopy(J.raw_text).eval(); first = [{k: v.to(J.dev) for k, v in m.state_dict().items()} for m in (misto._m.get('old') or J.M.decoder, J.raw, J.raw_text)]   # the oldest one waits in the memory of the computer, not of the card
    def mix(t):                                                                    # 0 = the check in use, 1 = the new one as the program would use it (half of what it learnt, half of what it knew)
        o = []
        for m, f, n in zip(now, first, 'DVT'): q = copy.deepcopy(m); q.load_state_dict({k: v + t * ((S[n][k] + f[k]) / 2 - v) if v.is_floating_point() else v for k, v in m.state_dict().items()}); o.append(q.eval())
        return o
    def ask(t): M, N, W = mix(t); J.C, J.T = {}, W; a = mereni.answers(J, QS, IS, M, N)[0]; c = Y.tried(J, R, M, N); J.C = None; return a, c
    A = {t: ask(t) for t in (0., .25, .5, .75, 1.)}; p0, c0 = A[0.]
    def tell(name, p, c): q = mereni.compare(QS, p0, p); mereni_ = q['strict']; print('\n ' + name, flush=True); mereni.tell(q); print('   colours: right found %.1f %%, wrong let through %.1f %%, right surer than wrong %.1f %% (%d)' % Y.marks(c, mereni_), flush=True)
    print('\n In use today\n   colours: right found %.1f %%, wrong let through %.1f %%, right surer than wrong %.1f %% (%d)' % Y.marks(c0), flush=True)
    for t in (.25, .5, .75, 1.): tell('One check, %d %% of the new one' % (100 * t), *A[t])
    for w in (.3, .5, .7): tell('Two together, the new one has %d %% of the vote' % (100 * w), (1 - w) * p0 + w * A[1.][0], (1 - w) * c0 + w * A[1.][1])
    a, b = Y.marks(c0), Y.marks(A[1.][1]); f = os.path.join(K.ENG, 'zvuk', 'barva.safetensors')
    if b[0] > a[0] and b[1] < a[1] and b[2] > a[2]:
        from safetensors.torch import save_file; save_file(pack(S, first), f + '.x'); im = R[0][0]; misto._m.clear(); os.environ['OO_TINT'] = f + '.x'; w = 'red ' + next(iter(R[0][1])); x, y = misto.look([im], [w, w], [1])[0]; J.C, J.T = {}, mix(1.)[2]; h = J.see([im]); z = J.ask2(h, [0], [w], *mix(1.)[:2]).sigmoid()[0].detach().cpu().numpy(); J.C = None; d = float(np.abs(y - z).max()); print(' The packed half answers like the whole one, the largest difference %.3f; from the old half it differs by %.3f' % (d, float(np.abs(y - x).max())))
        if d < .15: os.replace(f + '.x', f); print(' JOINED: %s, %.0f MB, used from the next video' % (os.path.basename(f), os.path.getsize(f) / 1e6), flush=True)
        else: os.remove(f + '.x'); print(' NOT JOINED: the packed half answers differently', flush=True)
    else: print(' NOT JOINED: its colours are not better', flush=True)
    print('\n Two with divided work: things stay exactly as today, colours: right found %.1f %%, wrong let through %.1f %%, right surer than wrong %.1f %% (%d)' % Y.marks(A[1.][1])); print(' JOINING DONE', flush=True)
if __name__ == '__main__':
    sys.stdout = Y.Both(os.path.join(K.HERE, 'spoj.txt'))
    try: main()
    except Exception: import traceback; print(traceback.format_exc()); sys.exit(1)
