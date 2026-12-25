# For the author of OpenOars: joins what people sent (issues "[poznatky]") into a new common setting. Nothing is changed by itself, the result is written next to this file for checking.
#   python secti.py poslane.json [folder with files from the mailbox]          poslane.json = output of: gh api --paginate "repos/machr458-source/OpenOars/issues?state=all&per_page=100"
import os, sys, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine')); from zvuk import doplnky as D
LEAST, MOST, PACE = 100, 200, .5                                                   # fewest votes for a change; most votes counted from one person; how far one round may go
def read(issues):                                                                  # one person has one vote for one try, the last one counts
    V, W = {}, collections.Counter(); per = collections.Counter(); who = collections.defaultdict(set)
    for i in sorted(issues, key=lambda x: x.get('created_at', '')):
        if 'pull_request' in i or not str(i.get('title', '')).startswith('[poznatky]'): continue
        u = (i.get('user') or {}).get('login', '?')
        for l in (i.get('body') or '')[:60000].split('\n'):
            try: x = json.loads(l)
            except ValueError: continue
            if isinstance(x, dict) and isinstance(x.get('volba'), list) and len(x['volba']) == 3:
                m, n, w = x['volba']
                if m in ('13b', '2b') and isinstance(n, int) and 0 <= n < 100000 and w in (1, -1) and ((u, m, n) in V or per[u] < MOST): per[u] += (u, m, n) not in V; V[u, m, n] = w
            if isinstance(x, dict) and isinstance(x.get('slovo'), list) and len(x['slovo']) == 4 and all(isinstance(y, str) and len(y) < 520 for y in x['slovo']): who[tuple(x['slovo'])].add(u)
    return V, [(len(u), w) for w, u in sorted(who.items(), key=lambda q: -len(q[1]))]
def more(issues):                                                                  # -> {model: (people, common setting from their nights, weighted by the gain)}, [(thing, people, wanted, missing at first, missing at the end)]
    N, H = {}, {}
    for i in sorted(issues, key=lambda x: x.get('created_at', '')):
        if 'pull_request' in i or not str(i.get('title', '')).startswith('[poznatky]'): continue
        u = (i.get('user') or {}).get('login', '?')
        for l in (i.get('body') or '')[:60000].split('\n'):
            try: x = json.loads(l); a = x.get('noc'); b = x.get('chybi')
            except (ValueError, AttributeError): continue
            num = lambda y: type(y) in (int, float)
            if isinstance(a, list) and len(a) == 3 and a[0] in ('13b', '2b') and num(a[1]) and 0 < a[1] < 1 and isinstance(a[2], list) and len(a[2]) == 18 and all(num(y) and abs(y) <= .12 for y in a[2]): N[u, a[0]] = a[1:]   # the last night of a person counts
            for y in b[:10] if isinstance(b, list) else ():
                if isinstance(y, list) and len(y) == 4 and isinstance(y[0], str) and len(y[0]) < 60 and all(type(z) is int and 0 <= z < 1000 for z in y[1:]): h = H.setdefault(y[0], [set(), 0, 0, 0]); h[0].add(u); h[1:] = [p + q for p, q in zip(h[1:], y[1:])]
    G = {}
    for m in ('13b', '2b'):
        L = [v for (_, k), v in N.items() if k == m]; w = sum(g for g, _ in L)
        if L: G[m] = len(L), [round(sum(g * z[k] for g, z in L) / w, 4) for k in range(18)]
    return G, sorted(((w, len(h[0]), *h[1:]) for w, h in H.items()), key=lambda x: (-x[1], -x[4]))
def tests(issues, files=(), kolo=None):                                                      # the common test of all computers -> {model: (computers, steps, [(effect of a number, its uncertainty)])}
    from zvuk import noc; kolo = kolo or noc.ROUND; R = {}; per = collections.Counter()
    for i in list(issues) + [dict(title='[poznatky]', user=dict(login=''), body=x) for x in files]:   # files = what came through the mailbox
        if 'pull_request' in i or not str(i.get('title', '')).startswith('[poznatky]'): continue
        u = (i.get('user') or {}).get('login', '?')
        for l in (i.get('body') or '')[:60000].split('\n'):
            try: a = json.loads(l).get('test')
            except (ValueError, AttributeError): continue
            if isinstance(a, list) and len(a) == 4 and a[0] == kolo and a[1] in ('13b', '2b') and type(a[2]) is int and 0 < a[2] < 10 ** 6 and isinstance(a[3], str) and len(a[3]) == 2 * noc.TEAM * noc.STEPS and all(y in noc.MARK for y in a[3]) and len(set(a[3])) > 1 and (a[1], a[2]) not in R and (per[u] < 5 or not u): R[a[1], a[2]] = a[3]; per[u] += 1
    o = {}
    for m in ('13b', '2b'):
        half = lambda x: sum(map(noc.MARK.index, x)) / 61 / noc.TEAM; X = [(half(v[k:k + noc.TEAM]) - half(v[k + noc.TEAM:k + 2 * noc.TEAM]), noc.way(c, k // (2 * noc.TEAM))[0]) for (q, c), v in R.items() if q == m for k in range(0, len(v), 2 * noc.TEAM)]
        if not X: continue
        n = len(X); mean = sum(y for y, _ in X) / n; se = (sum((y - mean) ** 2 for y, _ in X) / max(1, n - 1) / n) ** .5; o[m] = sum(q == m for q, _ in R), n, [(round(sum(y * d[k] for y, d in X) / n, 4), round(se, 4)) for k in range(18)]
    return o
def step(model, V):                                                                # -> new setting, number of votes, how much the votes agree (0 = chance)
    L = [(n, w) for (u, m, n), w in V.items() if m == model]; z = D.common(model); N = len(L)
    if N < LEAST: return None, N, 0.
    g = [sum(w * s for (n, w), s in ((x, D.shift(x[0], 1)[k] / D.STEP) for x in L)) / N for k in range(len(z))]; sure = [x if abs(x) * N ** .5 > 2 else 0. for x in g]   # only what is clearly more than chance
    return [round(max(-.25, min(.25, a + PACE * D.STEP * b / max(.2, max(map(abs, sure)) or 1))), 4) for a, b in zip(z, sure)], N, max(map(abs, g))
def main():
    I = json.load(open(sys.argv[1], encoding='utf-8')); V, W = read(I); G, H = more(I); [print('%s: noci od %d lidi, spolecne nastaveni (jen k vyzkouseni):' % (m, n), z) for m, (n, z) in G.items()]; [print('%s: spolecny test, %d pocitacu, %d kroku; jiste (vic nez 3x nejistota):' % (m, c, n), [(k, b) for k, (b, e) in enumerate(B) if abs(b) > 3 * e] or 'zatim nic') for m, (c, n, B) in tests(I, [open(os.path.join(p, f), encoding='utf-8').read(5000) for p, _, F in os.walk(sys.argv[2]) for f in F if f.endswith('.json')] if len(sys.argv) > 2 else ()).items()]; [print('  chybi: %-24s lidi %d, chteno %d, napoprve %d, i nakonec %d' % x) for x in H[:30]]
    o = json.load(open(D.SET, encoding='utf-8'))
    for m in ('13b', '2b'):
        z, n, a = step(m, V); print('%s: %d hlasu%s' % (m, n, '' if z else ', na zmenu je potreba aspon %d' % LEAST))
        if z and any(z): o[m] = z; print('  nove nastaveni:', z)
    o['hlasu'] = len(V); json.dump(o, open(os.path.join(HERE, 'tahla_navrh.json'), 'w')); open(os.path.join(HERE, 'slova_navrh.txt'), 'w', encoding='utf-8').write(''.join('%dx\t%s\n' % (n, '\t'.join(w)) for n, w in W)); print('slov ke kontrole:', len(W))
if __name__ == '__main__': main()
