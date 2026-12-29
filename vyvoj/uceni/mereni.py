# How good the check of the picture (misto.py) really is, measured so that it cannot be fooled by choosing the best try again and again. Proposed by the author of the project on 29 Dec.
#   - what "is not there" counts only when somebody confirmed it (Open Images: a person said no; COCO: everything of the 80 things is marked). A thing nobody marked is "we do not know" and is neither right nor wrong
#   - every number has its 95 % range; two checks are compared photo by photo (bootstrap) and on ten random halves: the caution is chosen on one half and judged on the other one
#   - separately for every thing, size, number of things, edge, overlap, light, and for moved, blurred and darkened views and real sketches; a group that got surely worse stops the new check even when the total is better
#   - the FINAL set (other photos, never used before) is opened only for a release, every opening is written down in final_otevreno.txt
#   python mereni.py                     the check in use, on the working set            env OO_CHECK = another check, OO_DATA = folder with the photos
#   python mereni.py name=new against=now     compares with saved answers; prahy=1 looks whether other limits for some things or sizes would help; final=1 = the final set, only before a release
import os, sys, json, time, random
A_ = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x) if os.path.basename(sys.argv[0]) == 'mereni.py' else {}
if A_: sys.argv = sys.argv[:1]
import numpy as np, kontrola as K
SMALL, LARGE, SURELY, SPLITS = .03, .2, 60, 10                                     # a thing under 3 % of the picture is small, over 20 % large; a group is judged from 60 questions
F = lambda n: os.path.join(K.TMP, n)
def pack(X): return {k + str(n): (np.stack([x[0] for x in Y]) if k == 'i' else json.dumps([x[1:] for x in Y])) for n, Y in enumerate(X) for k in 'io'}
def unpack(p): z = np.load(p, allow_pickle=True); return [[(i, *o) for i, o in zip(z['i%d' % k], json.loads(str(z['o%d' % k])))] for k in (0, 1)]
def final():                                                                       # 2000 photos of each source that no exam and no teaching ever used
    p = F('final.npz')
    if not os.path.exists(p):
        a = [x for f in ('data/test-00002-of-00071.parquet', 'data/test-00003-of-00071.parquet') for x in K.package(K.OI, f, 1000)]; b = [x for f in ('data/val-00000-of-00002-c4f2e391ee4aba11.parquet', 'data/val-00001-of-00002-7af5414a3b178949.parquet') for x in K.package(K.CO, f, 2000)[1000:]]   # the first 1000 are in the working set
        np.savez(p + '.x.npz', **pack([a, K.often(b)])); os.replace(p + '.x.npz', p)
    open(F('final_otevreno.txt'), 'a').write(time.strftime('%d.%m.%Y %H:%M ') + A_.get('name', 'now') + '\n'); n = len(open(F('final_otevreno.txt')).readlines()); print(' FINAL set, opened %d times until now. The more often, the less it says.' % n, flush=True); return unpack(p)
def sketches():                                                                    # pictures the program really drew, with answers of a person: nacrty/seznam.json = [{file, yes: [things], no: [things]}]; what the person was not sure about is in neither
    from PIL import Image; p = F(os.path.join('nacrty', 'seznam.json')); L = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    return [(np.asarray(Image.open(F(os.path.join('nacrty', x['file']))).convert('RGB').resize((352, 352))), x['yes'], x['no']) for x in L]
def view(im, B, how):                                                              # the same photo as another moment of a video -> (picture, boxes)
    import cv2; f = lambda x0, y0, x1, y1: [[(b[0] - x0) / (x1 - x0), (b[1] - y0) / (y1 - y0), (b[2] - x0) / (x1 - x0), (b[3] - y0) / (y1 - y0)] for b in B]
    if how == 'dark': return (im * .3).astype(np.uint8), B
    if how == 'blurred': k = np.zeros((17, 17), np.float32); k[8] = 1 / 17; return cv2.filter2D(im, -1, k), B
    x0, y0, x1, y1 = (.14, .07, 1., .93) if how == 'moved' else (.1, .1, .9, .9); g = im[int(y0 * 352):int(y1 * 352), int(x0 * 352):int(x1 * 352)]; return cv2.resize(g, (352, 352), interpolation=cv2.INTER_LINEAR), f(x0, y0, x1, y1)
VIEWS = 'moved', 'closer', 'blurred', 'dark'
def traits(im, w, B, all_):                                                        # what makes this question easy or hard
    a = [(b[2] - b[0]) * (b[3] - b[1]) for b in B]; m = max(a); b = B[a.index(m)]; n = sum(len(v) for v in all_.values()); o = ['small' if m < SMALL else 'large' if m > LARGE else 'middle', 'one thing' if n == 1 else '2 to 5 things' if n < 6 else '6 and more things']
    if b[0] < .01 or b[1] < .01 or b[2] > .99 or b[3] > .99: o.append('at the edge')
    c = lambda q: max(0, min(b[2], q[2]) - max(b[0], q[0])) * max(0, min(b[3], q[3]) - max(b[1], q[1])) / max(1e-6, m)
    if any(c(q) > .4 for k, v in all_.items() for q in v if k != w and k not in K.COMMON): o.append('overlapped')
    return o
def light(im): v = float(im.max(-1).mean()); return 'dark photo' if v < 75 else 'bright photo' if v > 190 else 'usual light'
def questions(X, S=(), views=400):                                                 # -> [dict(photo, word, there, boxes, groups, source)] and the pictures; always the same for the same photos, so two checks answer exactly the same questions
    Q, I = [], []
    for s, Y in enumerate(X):
        r = random.Random(100 + s); V = 0
        for i, o, no in Y:
            n = len(I); I.append(i); o = {k: v for k, v in o.items() if k not in K.COMMON}; l = light(i); W = r.sample(sorted(o), min(4, len(o)))
            if s == 1: rest = sorted(set(K.COCO) - set(o) - set(no) - {'person'}); no = list(no) + r.sample(rest, 1)   # COCO marks all of its things, so the rest surely is not there; for Open Images only what a person refused
            for w in W: Q.append(dict(photo=n, word=w, there=True, boxes=o[w], groups=traits(i, w, o[w], o) + [l], source=s))
            for w in no[:4]:
                if w not in K.COMMON: Q.append(dict(photo=n, word=w, there=False, boxes=[], groups=[l], source=s))
            if W and V < views:
                w = max(W, key=lambda k: max((b[2] - b[0]) * (b[3] - b[1]) for b in o[k])); how = VIEWS[V % 4]; j, B = view(i, o[w], how); B = [b for b in B if min(b[2], 1) - max(b[0], 0) > .3 * (b[2] - b[0]) and min(b[3], 1) - max(b[1], 0) > .3 * (b[3] - b[1])]
                if B: I.append(j); V += 1; Q.append(dict(photo=len(I) - 1, word=w, there=True, boxes=B, groups=['view: ' + how], source=s)); no and no[0] not in K.COMMON and Q.append(dict(photo=len(I) - 1, word=no[0], there=False, boxes=[], groups=['view: ' + how], source=s))
    for i, yes, no in S:
        I.append(i); [Q.append(dict(photo=len(I) - 1, word=w, there=t, boxes=[], groups=['real sketches'], source=2)) for t, L in ((True, yes), (False, no)) for w in L]
    return Q, I
def answers(J, Q, I, D=None, V=None, B=16):                                        # -> how sure it is about every question, is the surest point inside the marked place, how big the found place is
    from collections import defaultdict; P, place, area = np.zeros(len(Q)), np.ones(len(Q), bool), np.zeros(len(Q)); G = defaultdict(list); [G[q['photo']].append(k) for k, q in enumerate(Q)]; N = sorted(G)
    with J.t.no_grad():
        for a in range(0, len(N), B):
            n = N[a:a + B]; h = J.see([I[k] for k in n]); at = [(c, k) for c, p in enumerate(n) for k in G[p]]
            for b in range(0, len(at), 64):
                z = at[b:b + 64]; y = J.ask2(h, [c for c, _ in z], [Q[k]['word'] for _, k in z], D, V).sigmoid().reshape(len(z), -1); v, p = [x.cpu().numpy() for x in y.max(1)]; s = (y > .4).float().mean(1).cpu().numpy()
                for (_, k), v_, p_, s_ in zip(z, v, p, s): P[k], area[k] = v_, s_; cy, cx = p_ // 352 / 352, p_ % 352 / 352; Q[k]['boxes'] and place.__setitem__(k, any(b[0] - .02 <= cx <= b[2] + .02 and b[1] - .02 <= cy <= b[3] + .02 for b in Q[k]['boxes']))
    return P, place, area
def wilson(k, n): z = 1.96; p = k / n; d = 1 + z * z / n; c = p + z * z / 2 / n; e = z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5; return 100 * (c - e) / d, 100 * (c + e) / d   # the 95 % range of a share
def right(Q, P, h): t = np.array([q['there'] for q in Q]); return (P >= h) == t
def limit(s): return 1 / (1 + (.6 / .4) * np.exp(-s))                              # s = how much stricter than .4 the check is (kontrola.rate)
class Photos:                                                                      # sums for every photo, so that drawing photos again and again is quick; the mark = the mean of "finds what is there" and "does not invent", both sources weigh the same
    def __init__(s, Q): s.n = 1 + max(q['photo'] for q in Q); s.p = np.array([q['photo'] for q in Q]); s.t = np.array([q['there'] for q in Q]); s.c = np.array([q['source'] for q in Q]); s.N = [np.bincount(s.p[m], minlength=s.n) for m in s.parts()]
    def parts(s): return [(s.c == c) & (s.t == t) for c in (0, 1) for t in (True, False)]
    def sums(s, ok): return [np.bincount(s.p[m], weights=ok[m], minlength=s.n) for m in s.parts()]
    def mark(s, R, w): return 100 * np.mean([(w * a).sum(-1) / np.maximum(1, (w * b).sum(-1)) for a, b in zip(R, s.N)], 0)   # w = how many times each photo was drawn, [tries, photos]
def compare(Q, P0, P1, h0=.4, n=1000):                                             # new check against the old one -> dict(better?, reasons, numbers)
    S = Photos(Q); r = np.random.default_rng(5); R0 = S.sums(right(Q, P0, h0)); C = {s: S.sums(right(Q, P1, limit(s))) for s in K.STRICT}; every = np.ones(S.n); s1 = max(K.STRICT, key=lambda s: S.mark(C[s], every)); D = []
    for _ in range(SPLITS): a = r.random(S.n) < .5; s = max(K.STRICT, key=lambda s: S.mark(C[s], a)); D.append(float(S.mark(C[s], ~a) - S.mark(R0, ~a)))
    w = r.poisson(1, (n, S.n)).astype(np.float32); d = S.mark(C[s1], w) - S.mark(R0, w); lo, hi = np.percentile(d, (2.5, 97.5)); m = float(S.mark(C[s1], every) - S.mark(R0, every)); a, b = right(Q, P0, h0), right(Q, P1, limit(s1)); bad, good = [], []
    for g, k in by(Q).items():                                                     # the 99.5 % range, because there are many groups and one of them would look worse just by chance
        if len(k) < SURELY: continue
        p = S.p[k]; u, i = np.unique(p, return_inverse=True); e = np.bincount(i, weights=b[k].astype(float) - a[k]); c = np.bincount(i); w = r.poisson(1, (600, len(u))); x = 100 * (w * e).sum(1) / np.maximum(1, (w * c).sum(1)); l, q = np.percentile(x, (.25, 99.75)); q < 0 and bad.append((g, 100 * e.sum() / c.sum(), len(k))); l > 0 and good.append((g, 100 * e.sum() / c.sum(), len(k)))
    why = ([] if lo > 0 else ['the difference is not sure']) + ([] if sum(x > 0 for x in D) >= 9 else ['better only on %d of 10 halves' % sum(x > 0 for x in D)]) + (['worse: ' + ', '.join('%s %.1f' % x[:2] for x in sorted(bad, key=lambda x: x[1])[:6])] if bad else [])
    return dict(better=not why, why=why, diff=m, low=float(lo), high=float(hi), halves=D, strict=s1, bad=bad, good=good)
def by(Q):                                                                         # {group: [questions]}; "there" and "not there" are kept apart, they fail in different ways; rare things together
    from collections import defaultdict, Counter; G = defaultdict(list); N = Counter(q['word'] for q in Q)
    for k, q in enumerate(Q):
        t = 'finds' if q['there'] else 'does not invent'
        for g in q['groups'] + [('Open Images', 'COCO', 'sketches')[q['source']], q['word'] if N[q['word']] >= SURELY else 'rare things']: G[t + ': ' + g].append(k)
    return G
def report(Q, P, place, h=.4, say=print):
    ok = right(Q, P, h); G = by(Q); names = {g for q in Q for g in q['groups']} | {'Open Images', 'COCO', 'sketches', 'rare things'}; say(' %-34s %6s   %6s   %s' % ('', 'right', 'range', 'questions'))
    for g in sorted((g for g in G if g.split(': ', 1)[1] in names), key=lambda g: (g.split(': ')[0], g)): k = G[g]; n = len(k); a, b = wilson(ok[k].sum(), n); say(' %-34s %5.1f %%   %.1f to %.1f   %d%s' % (g, 100 * ok[k].mean(), a, b, n, '' if n >= SURELY else '   (few, says little)'))
    t = np.array([q['there'] and bool(q['boxes']) for q in Q]) & ok; a, b = wilson(place[t].sum(), max(1, t.sum())); say(' %-34s %5.1f %%   %.1f to %.1f   %d' % ('in the right place', 100 * place[t].mean(), a, b, t.sum())); W = [(100 * ok[k].mean(), g, len(k)) for g, k in G.items() if g.split(': ', 1)[1] not in names and len(k) >= SURELY]
    say(' The weakest things: ' + ', '.join('%s %.0f %% (%d)' % (g, a, n) for a, g, n in sorted(W)[:12]))
def limits(Q, P, area, say=print):                                                 # would other limits for some things or sizes help? found on half of the photos, believed only when the other half says the same: fewer false finds for sure, at most 1 % more things missed
    r = random.Random(8); half = {p: r.random() < .5 for p in {q['photo'] for q in Q}}; G = {}; H = np.arange(.2, .85, .05); t = np.array([q['there'] for q in Q]); A = np.array([half[q['photo']] for q in Q]); good = {}
    for k, q in enumerate(Q): G.setdefault('thing: ' + q['word'], []).append(k); G.setdefault('found place: ' + ('small' if area[k] < .02 else 'large' if area[k] > .25 else 'middle'), []).append(k)
    for g, k in G.items():
        k = np.array(k); a, b = k[A[k]], k[~A[k]]
        if min(t[a].sum(), (~t[a]).sum(), t[b].sum(), (~t[b]).sum()) < 25: continue
        bal = lambda k, h: ((P[k][t[k]] >= h).mean() + (P[k][~t[k]] < h).mean()) / 2; h = float(max(H, key=lambda h: bal(a, h) - .02 * abs(h - .4))); y, n = P[b][t[b]], P[b][~t[b]]; miss = 100 * ((y < h).mean() - (y < .4).mean()); fa = (n >= .4).astype(int) - (n >= h); s = fa.std() / len(fa) ** .5
        if h > .4 and fa.mean() - 1.96 * s > 0 and miss <= 1: good[g] = round(h, 2); say('  %-28s limit %.2f: false finds %.1f -> %.1f %%, missed %+.1f %%' % (g, h, 100 * (n >= .4).mean(), 100 * (n >= h).mean(), miss))
    say(' Other limits proved useful for %d of %d groups.' % (len(good), len(G))); return good
def main():
    f = open(os.path.join(K.HERE, 'mereni.txt'), 'a', encoding='utf-8')
    def say(x): print(x, flush=True); f.write(x + '\n'); f.flush()
    last = 'final' in A_; name = A_.get('name', 'now'); part = 'final' if last else 'work'; X = final() if last else unpack(F('zkouska2.npz')); few = int(A_.get('few', 0)); X = [x[:few] if few else x for x in X]; Q, I = questions(X, sketches()); J = K.Judge(); say('\n %s  %s, %s set: %d questions about %d pictures' % (time.strftime('%d.%m. %H:%M'), name, part, len(Q), len(I))); P, place, area = answers(J, Q, I, V=J.eyes)
    np.savez(F('odpovedi_%s_%s.npz' % (part, name)), P=P, place=place, area=area); report(Q, P, place, say=say); good = limits(Q, P, area, say) if 'prahy' in A_ else None; good is not None and json.dump(good, open(F('prahy_%s.json' % name), 'w'), indent=1)
    if 'against' in A_: c = compare(Q, np.load(F('odpovedi_%s_%s.npz' % (part, A_['against'])))['P'], P); tell(c, say)
def tell(c, say=print): say(' %s: %+.2f %% (95 %% range %+.2f to %+.2f), on ten halves %+.2f to %+.2f, caution %.2f. %s' % ('BETTER' if c['better'] else 'NOT BETTER', c['diff'], c['low'], c['high'], min(c['halves']), max(c['halves']), c['strict'], '; '.join(c['why']))); c['good'] and say('   surely better: ' + ', '.join('%s %+.1f' % x[:2] for x in sorted(c['good'], key=lambda x: -x[1])[:8])); c['bad'] and say('   surely worse: ' + ', '.join('%s %+.1f' % x[:2] for x in sorted(c['bad'], key=lambda x: x[1])[:8]))
if __name__ == '__main__': main()
