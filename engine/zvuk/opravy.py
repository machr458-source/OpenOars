# Autocorrection before translating: accents left out ("cerveny traktor" -> "červený traktor"), common typing errors, and which language a text is written in.
# Word lists: slova/*.gz, the most used words of every language, the most used first (from wordfreq by Robyn Speer, CC BY-SA 4.0, see LICENCES.md).
import os, re, gzip, unicodedata, functools
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slova'); LANGS = ('cs', 'sk', 'de', 'es', 'fr', 'pl', 'en')
def plain(s): return ''.join(c for c in unicodedata.normalize('NFD', s.replace('ł', 'l').replace('ß', 'ss').replace('œ', 'oe').replace('æ', 'ae')) if not unicodedata.combining(c))
@functools.lru_cache(8)
def words(l):                                                                      # -> {word: place in the list}, {word without accents: its most used form}
    with gzip.open(os.path.join(HERE, l + '.gz'), 'rt', encoding='utf-8') as f: L = f.read().split('\n')
    R = {w: n for n, w in enumerate(L)}; P = {}
    for w in L: P.setdefault(plain(w), w)
    return R, P
@functools.lru_cache(1)
def common():                                                                      # the 15 000 most used words of every language without accents -> {word: [(language, weight)]}
    D = {}
    for l in LANGS:
        with gzip.open(os.path.join(HERE, l + '.gz'), 'rt', encoding='utf-8') as f:
            seen = set()
            for n, w in enumerate(f):
                if n >= 15000: break
                w = plain(w.strip())
                if w not in seen: seen.add(w); D.setdefault(w, []).append((l, 1. if n < 3000 else .8))
    return D
# shortcut: Slovak without accents may be taken for Czech, the languages share most words; compare the places in both lists when somebody misses it
def tongue(t):                                                                     # -> {language: how much of the text belongs to it, 0..1}
    W = [plain(w) for w in re.findall(r"[^\W\d_]+", t.lower())]; D = common(); o = dict.fromkeys(LANGS, 0.)
    for w in W:
        for l, v in D.get(w, ()): o[l] += v / len(W)
    return o
OWN = {'cs': dict(byt='byt', bytu='bytu', screenova='screenová', screenove='screenové', screenovou='screenovou', zaluzie='žaluzie', markyza='markýza', dite='dítě', pas='pás')}   # what these words mean in a description of a video
def near(w, abc):                                                                  # everything one typing error away
    S = [(w[:i], w[i:]) for i in range(len(w) + 1)]
    return {a + b[1:] for a, b in S if b} | {a + b[1] + b[0] + b[2:] for a, b in S if len(b) > 1} | {a + c + b[1:] for a, b in S if b for c in abc} | {a + c + b for a, b in S for c in abc}
def wish(text, l=None):                                                                    # "ať plave" (let it swim) is translated as an order to somebody: "Tell him to swim". Without the first word it is a plain sentence. Czech "nech" is a real order (leave the cat alone), only Slovak "nech" is this one
    def one(m): o = m[3] + (' ' + m[2].strip() if m[2] else ''); return m[1] + o[:1].upper() + o[1:]
    return re.sub(r'(^|[.!?]\s+)(?:%s)\s+((?:se|si|sa|się)\s+)?([^\W\d_]+)' % ('nech' if l == 'sk' else 'ať|niech'), one, text, flags=re.I)
def fix(text, l):
    from zvuk import preklad
    try: R, P = words(l)
    except OSError: return text
    bare = l != 'en' and text.isascii(); E = words('en')[0] if l != 'en' else {}
    def one(m):
        w = m[0]; s = w.lower(); p = plain(s); first = not text[:m.start()].strip(' \n"„“”\'(') or text[:m.start()].rstrip(' \n"„“”\'(')[-1:] in '.!?:'
        if len(s) < 2 or w.isupper() and len(w) > 1 or w[0].isupper() and not first: return w   # names and abbreviations stay
        n = s
        if l == 'cs' and (not bare and preklad.known(s) or p not in P and preklad.known(p, True)): return w
        if bare and s in OWN.get(l, ()): n = OWN[l][s]
        elif bare and p in P and (s not in R or R[P[p]] < .7 * R[s]): n = P[p]       # no accents anywhere: the most used form; about as common as what was typed (konci - končí) = what was typed stays
        elif not s.isascii(): pass                                                 # accents are there: the user knows how it is written
        elif l == 'de' and re.search('[aou]e', p) and (u := P.get(re.sub('([aou])e', r'\1', p), '')) and re.search('[äöü]', u) and R[u] < R.get(s, 9e9): n = u   # ue = ü
        elif s in R: pass
        elif p in P: n = P[p]
        elif len(p) > 4 and E.get(s, 9e9) > 20000:                                 # a typing error: one letter wrong, missing, doubled or swapped
            c = [P[x] for x in near(p, 'abcdefghijklmnopqrstuvwxyz') if x in P and x[0] == p[0] and x[-1] == p[-1] and R[P[x]] < 40000]   # the first and the last letter stay, endings are grammar
            if c: n = min(c, key=R.get)
        return w if n == s else n[:1].upper() + n[1:] if w[0].isupper() else n
    return re.sub(r"[^\W\d_]+", one, text)
@functools.lru_cache(1)
def library():                                                                     # things that can be seen, from WordNet and Wikipedia: {name: [name, kind, what it is, parts, look, place]}
    with gzip.open(os.path.join(os.path.dirname(HERE), 'knihovna.gz'), 'rt', encoding='utf-8') as f: return {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in f}
def slip(text, before, times=3):                                                   # the same scene as in the last videos, only one word is new -> (new word, the usual one), else None. "liska v lese" three times, now "lodka v lese"
    words_ = lambda t: list(dict.fromkeys(w for w in re.findall(r'[^\W\d_]+', t.lower()) if len(w) > 2)); same = lambda a, b: plain(a)[:max(3, min(len(a), len(b)) - 2)] == plain(b)[:max(3, min(len(a), len(b)) - 2)]
    W = words_(text); C = {}
    for t in before[:10]:
        V = words_(t); new, old = [w for w in W if not any(same(w, v) for v in V)], [v for v in V if not any(same(w, v) for w in W)]
        if len(W) > 1 and len(new) == len(old) == 1: C.setdefault((new[0], plain(old[0])[:4]), []).append(old[0])
    best = max(C.items(), key=lambda x: len(x[1]), default=None)
    return (best[0][0], best[1][0]) if best and len(best[1]) >= times and not any(same(best[0][0], v) for t in before[:10] for v in words_(t)) else None
