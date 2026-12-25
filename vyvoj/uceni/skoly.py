# How much to trust whom: votes of many people about many pictures, every field (blinds, stairs, animals) by itself. Not connected to anything yet, "python skoly.py" tries it on made-up schools.
#   weight of a person in a field = how well he answers pictures with a known answer (they look like any other), at most TOP; who only guesses or answers the opposite has none
#   field = how much the weighted people agree; where they do not, nothing is decided and more work is sent there
import math, random, collections
TOP, FIRST, SURE = 2.5, 6, .7                                                      # most weight of one person; so many known answers are taken as half right in advance, so a newcomer starts low; how sure a decision has to be
def weights(V, known):                                                             # V = {(person, field, picture): 1 or -1}, known = {picture: 1 or -1} -> {(person, field): weight}
    n = collections.defaultdict(lambda: [0, 0])
    for (p, f, i), v in V.items():
        if i in known: n[p, f][0] += v == known[i]; n[p, f][1] += 1
    q = {k: (a + FIRST / 2) / (b + FIRST) for k, (a, b) in n.items()}; return {k: min(TOP, max(0., math.log(x / (1 - x)))) for k, x in q.items()}
def decide(V, known, W=None):                                                      # -> {(field, picture): (answer or 0, how sure 0..1)}
    S = collections.defaultdict(lambda: [0., 0.])
    for (p, f, i), v in V.items():
        if i not in known: w = 1. if W is None else W.get((p, f), 0.); S[f, i][0] += w * v; S[f, i][1] += w
    o = {}
    for k, (a, b) in S.items(): c = abs(a) / b if b else 0.; s = 1 / (1 + math.exp(-abs(a))) if W is not None else (1 + c) / 2; o[k] = ((1 if a > 0 else -1) if a and s >= SURE and (W is None or b >= TOP) else 0, round(s, 3))
    return o
def able(V, known, least=.75):                                                    # fields that passed: weights come from one half of the known answers, the field then has to answer the other half; lucky guessers fail here
    K = sorted(known, key=str); ok = collections.defaultdict(list)
    for h in (0, 1):
        A = {i: known[i] for i in K[h::2]}; B = {i: known[i] for i in K[1 - h::2]}
        for (f, i), (a, _) in decide({k: v for k, v in V.items() if k[2] in B}, {}, weights(V, A)).items(): a and ok[f].append(a == B[i])
    return {f for f, x in ok.items() if len(x) >= 5 and sum(x) / len(x) >= least}
def play(seed=1, votes=20, pictures=200, control=30):                              # field: (people who know it, how often they are right, people who guess, cheats who all lie the same way)
    r = random.Random(seed); F = dict(rolety=(50, .9, 0, 0), schody=(0, .9, 200, 0), zvirata=(40, .8, 40, 0), vlaky=(20, .85, 10, 40)); V, truth = {}, {}
    for f, (good, right, guess, bad) in F.items():
        P = [(f, i) for i in range(pictures)]; K = [(f, 'k%d' % i) for i in range(control)]; truth.update({i: r.choice((1, -1)) for i in P + K})
        for n, (kind, many) in enumerate((('zna', good), ('hada', guess), ('podvadi', bad))):
            for p in range(many):
                for i in r.sample(P, votes) + r.sample(K, votes // 3): t = truth[i]; V[(f, kind, p), f, i] = t if kind == 'zna' and r.random() < right else -t if kind != 'hada' else r.choice((1, -1))
    known = {i: t for i, t in truth.items() if str(i[1])[0] == 'k'}; o = {}
    for name, W in (('jeden clovek jeden hlas', None), ('podle vahy cloveka', weights(V, known)), ('podle vahy cloveka i oboru', weights(V, known))):
        D = decide(V, known, W); G = able(V, known) if 'oboru' in name else set(F); D = {k: x if k[0] in G else (0, 0.) for k, x in D.items()}; o[name] = {}
        for f in F: X = [(a, truth[i]) for (g, i), (a, _) in D.items() if g == f]; y = [a == t for a, t in X if a]; o[name][f] = (round(100 * sum(y) / len(y)) if y else None, round(100 * len(y) / pictures))
    return o
if __name__ == '__main__':
    R = [play(s) for s in range(20)]
    for name in R[0]:
        print(name)
        for f in R[0][name]: a = [x[name][f][0] for x in R if x[name][f][0] is not None]; print('  %-8s rozhodne %3d %% obrazku, z toho spravne %s' % (f, sum(x[name][f][1] for x in R) / len(R), '%d %%' % (sum(a) / len(a)) if a else '-'))
