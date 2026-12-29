# Can the check in use and the one from the course of colours (barvy.py) be joined, so that the colours get better and nothing is lost? Teaches nothing, only measures, about 15 minutes.
#   one check    = the numbers of both mixed, as big and as quick as today
#   two together = both answer and the answers are averaged, or the old one says whether the thing is there and only the colour is asked of the new one
#   python spoj.py data=folder data_kontrola      result in spoj.txt; nothing in the program changes
import os, sys, copy, json
import barvy as Y, numpy as np, kontrola as K, mereni
from zvuk import misto
def main():
    import torch; J = Y.Judge(); z = np.load(os.path.join(K.TMP, 'zkouska2.npz'), allow_pickle=True); X = [[(i, *o) for i, o in zip(z['i%d' % k], json.loads(str(z['o%d' % k])))] for k in (0, 1)]; few = int(Y.A_.get('few', 0)); X = [x[:few] if few else x for x in X]; R = X[0] + X[1]
    QS, IS = mereni.questions(X, mereni.sketches()); S = torch.load(Y.STATE, map_location=J.dev, weights_only=True); print(' Taught on', S['seen'], 'photos', flush=True)
    now = J.M.decoder.eval(), copy.deepcopy(J.eyes if J.eyes else J.raw).eval(), copy.deepcopy(J.raw_text).eval(); first = [(misto._m.get('old') or J.M.decoder).state_dict(), J.raw.state_dict(), J.raw_text.state_dict()]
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
    print('\n Two with divided work: things stay exactly as today, colours: right found %.1f %%, wrong let through %.1f %%, right surer than wrong %.1f %% (%d)' % Y.marks(A[1.][1])); print(' JOINING DONE', flush=True)
if __name__ == '__main__': sys.stdout = Y.Both(os.path.join(K.HERE, 'spoj.txt')); main()
