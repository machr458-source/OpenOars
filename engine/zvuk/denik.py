# Diary of mistakes: what was missing in the picture and whether another try helped. Only names of things (red tractor, high spruce), never the whole description; it stays in this computer (engine/denik.txt), unless the user sends the counts himself (poznatky.py).
import os, json, time
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'denik.txt')
def add(kind, words, tries, sec, seen=None):                                       # tries = [(mark in %, missing things)] in the order they were made
    try:
        L = open(FILE, encoding='utf-8').read().split('\n')[-2000:-1] if os.path.exists(FILE) else []
        L.append(json.dumps(dict(t=time.strftime('%Y-%m-%d %H:%M'), druh=kind, veci=list(words), pokusy=[[round(z), list(m)] for z, m in tries], s=round(sec)), ensure_ascii=False))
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
def hard(kind='video', most=20, after=''):                                                   # -> [(thing, how many times wanted, missing at first, missing even at the end)], the worst first
    D = {}
    for r in read():
        if r['druh'] != kind or not r['pokusy'] or r['t'] <= after: continue
        end = min((m for _, m in r['pokusy']), key=len)
        for w in r['veci']: d = D.setdefault(w, [0, 0, 0]); d[0] += 1; d[1] += w in r['pokusy'][0][1]; d[2] += w in end
    return sorted(((w, *d) for w, d in D.items() if d[1]), key=lambda x: (-x[3], -x[2], x[1]))[:most]
