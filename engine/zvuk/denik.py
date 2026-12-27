# Diary of mistakes: what was missing in the picture and whether another try helped. Only names of things (red tractor, high spruce), never the whole description; it stays in this computer (engine/denik.txt), unless the user sends the counts himself (poznatky.py).
import os, json, time
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'denik.txt')
def add(kind, words, tries, sec, ways=()):                                         # tries = [(mark in %, missing things)] in the order they were made, ways = what description each of them had
    try:
        L = open(FILE, encoding='utf-8').read().split('\n')[-2000:-1] if os.path.exists(FILE) else []
        L.append(json.dumps(dict(t=time.strftime('%Y-%m-%d %H:%M'), druh=kind, veci=list(words), pokusy=[[round(z), list(m)] for z, m in tries], s=round(sec), **({'cesty': list(ways)} if ways else {})), ensure_ascii=False))
        open(FILE + '.x', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); os.replace(FILE + '.x', FILE)
    except Exception as x: print('denik', repr(x)[:150])
def read():
    try: L = open(FILE, encoding='utf-8').read().split('\n')
    except OSError: return []
    o = []
    for x in L:
        try: o.append(json.loads(x))
        except ValueError: pass
    return o
def order(words, ways, least=3, better=.2):                                         # the loop learns: for these things begin with the description that made them visible most often -> ways in the best order
    N = {w: [0, 0] for w in ways}
    for r in read():
        for (_, miss), w in zip(r['pokusy'], r.get('cesty') or ()):
            for x in set(words) & set(r['veci']): 
                if w in N: N[w][0] += x not in miss; N[w][1] += 1
    share = lambda w: (N[w][0] + 1) / (N[w][1] + 2); known = [w for w in ways if N[w][1] >= least]; top = max(known, key=share, default=None)
    return [top] + [w for w in ways if w != top] if top and top != ways[0] and N[ways[0]][1] >= least and share(top) > share(ways[0]) + better else list(ways)
def hard(kind='video', most=20, after=''):                                                   # -> [(thing, how many times wanted, missing at first, missing even at the end)], the worst first
    D = {}
    for r in read():
        if r['druh'] != kind or not r['pokusy'] or r['t'] <= after: continue
        end = min((m for _, m in r['pokusy']), key=len)
        for w in r['veci']: d = D.setdefault(w, [0, 0, 0]); d[0] += 1; d[1] += w in r['pokusy'][0][1]; d[2] += w in end
    return sorted(((w, *d) for w, d in D.items() if d[1]), key=lambda x: (-x[3], -x[2], x[1]))[:most]
