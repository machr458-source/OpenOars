# Names of things that the Czech translator does not know or takes for something else ("hoblík" -> "hobble"): preklad.txt says what they are in English.
# The wrong word is not looked for in a list: the translator itself tells which English words it made from which Czech one (its attention, layer 4), and exactly those are replaced.
import os, re, functools
from zvuk.opravy import plain, words
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preklad.txt')
SOFT = (('k', 'c'), ('h', 'z'), ('ch', 'š'), ('r', 'ř'), ('g', 'z'))               # hasák - hasáci, frézka - frézce
LITTLE = set('the a an is are was were in on at of to by it its and or with from for there here his her their he she they i not no has have had be been as that this these those one s'.split())
def forms(w):                                                                      # a Czech word in all cases, singular and plural -> regular expression
    s, e = w, ''
    if re.search('[ýáéí]$', w) and len(w) > 3 and w[-2:] != 'ní' or re.search('(?:ční|lní|ské|cký|ský)$', w): return re.escape(w[:-1]) + '(?:ý|á|é|í|ého|ému|ém|ým|ých|ými|ou|ého|ího|ímu|ím|ích|ími)'
    def hard(s): return next((s[:-len(a)] + '(?:%s|%s)' % (a, b) for a, b in SOFT if s.endswith(a)), re.escape(s))
    if w.endswith('a'):
        s = w[:-1]; g = re.escape(s[:-1]) + 'e' + s[-1] if len(s) > 2 and s[-1] in 'kcrlnv' and s[-2] not in 'aeiouyáéíóúůý' else re.escape(s); return '(?:%s(?:a|y|u|o|ou|e|ě|ám|ách|ami)|%s)' % (hard(s), g)
    if w[-1] in 'eě': return re.escape(w[:-1]) + '(?:e|ě|i|í|ím|ích|emi|ěmi|ete|ata)?'
    if w[-1] == 'o': return hard(w[:-1]) + '(?:o|a|u|em|e|ě|ů|ům|y|ech|ách)?'
    if w[-1] == 'í': return re.escape(w[:-1]) + '(?:í|ím|ích|ími)'
    if w[-1] in 'yi': return hard(w[:-1]) + '(?:y|i|e|ů|ům|ech|ích|ách|ám|ami|ími)?'
    m = re.fullmatch(r'(.+[^aeiouyáéíóúůý])e([kclnrť])', w)
    if m: return '(?:%s|%s(?:u|em|y|e|i|ů|ům|ech|ích|a|ovi|ové))' % (re.escape(w), re.escape(m[1]) + ('(?:k|c)' if m[2] == 'k' else m[2]))
    if w.endswith('ůl'): return '(?:%s|%sol(?:u|e|em|y|ů|ům|ech))' % (w, w[:-2])
    return hard(w) + ('(?:e|i|í|em|ů|ům|ím|ích|emi|a|ovi|ové)?' if re.search('(?:[cčřšžjňťď]|tel)$', w) else '(?:u|e|ě|em|y|i|ů|ům|ech|ích|a|ovi|ové)?')
@functools.lru_cache(1)
def terms():                                                                       # -> [(expression, the same without accents, English, all the English names that are right)], the longest first
    o = []
    for l in open(FILE, encoding='utf-8'):
        l = l.strip()
        if not l or l[0] == '#': continue
        c, e = l.split(' = ', 1); E = e.split('|')
        for w in c.split('|'):
            r = r'\b%s\b' % r'\s+'.join(forms(x) for x in w.split()); o.append((len(w), re.compile(r, re.I), re.compile(plain(r), re.I), E))
            if ' ' not in w: o.append((len(w) + .5 if len(w) > 3 else 9, re.compile(r'\b%s\b' % w, re.I), re.compile(r'\b%s\b' % plain(w), re.I), E))   # kos is a blackbird, though it is also "many scythes"
    return [x[1:] for x in sorted(o, key=lambda x: -x[0])]
@functools.lru_cache(2)
def every(bare):                                                                   # all words of all names in one expression
    W = {x for l in open(FILE, encoding='utf-8') if l[0] != '#' and ' = ' in l for w in l.split(' = ')[0].split('|') for x in w.split()}; r = '|'.join(forms(x) for x in W); return re.compile(plain(r) if bare else r)
def known(w, bare=False): return bool(every(bare).fullmatch(w))                    # a rare word on the list is not a typing error of a common one: "loutna" (lute) is no "loutka" (puppet)
def wanted(text):                                                                  # things from the list in a Czech text -> [(from, to, their English names)]
    o = []; bare = text.isascii(); R = words('cs')[0]
    for r, p, E in terms():
        for m in (p if bare else r).finditer(text):
            if bare and not r.fullmatch(m[0]) and any(x in R for x in m[0].lower().split()): continue   # "v parku" without accents is a park, not a sausage
            if not any(m.start() < b and a < m.end() for a, b, _ in o): o.append((m.start(), m.end(), E))
    return sorted(o)
def there(E, en): return any(re.search(r'\b%s(?:e?s)?\b' % re.escape(x), en, re.I) for x in E)
def lost(text, en): return [E for _, _, E in wanted(text) if not there(E, en)]    # names that should be in the English text and are not
def many(w): return w if w.endswith('s') and not w.endswith('ss') else w[:-1] + 'ies' if re.search('[^aeiou]y$', w) else w + 'es' if re.search('(?:s|x|z|ch|sh)$', w) else w + 's'
def put(s, en, t, m):                                                              # one Czech sentence and its translation; t, m = the translator -> the translation with the right names
    import torch
    for a, b, E in wanted(s):
        if there(E, en): continue
        x = t([s], return_tensors='pt'); y = t(text_target=[en], return_tensors='pt')['input_ids']; S = t.convert_ids_to_tokens(x['input_ids'][0]); O = t.convert_ids_to_tokens(y[0]); K = []; at = 0
        for i, q in enumerate(S):                                                  # which pieces of the sentence belong to the name
            if q == '</s>': continue
            q = q.replace('▁', ' ').strip(); j = s.find(q, at) if q else -1
            if j >= 0: at = j + len(q); a <= j < b and K.append(i)
        if not K: continue
        with torch.no_grad(): A = m(**x, decoder_input_ids=torch.cat([torch.full((1, 1), m.config.decoder_start_token_id), y[:, :-1]], 1), output_attentions=True).cross_attentions[4][0].mean(0)
        P = (A[:, K].sum(1) / A[:, :len(S) - 1].sum(1).clamp(min=1e-6)).tolist(); W = []   # [word, how much of it comes from the name, from, to]
        at = 0
        for i, q in enumerate(O):
            if q == '</s>': continue
            c = q.replace('▁', ''); j = en.find(c, at) if c else -1
            if j < 0: continue
            at = j + len(c)
            if W and not q.startswith('▁') and W[-1][2] == j: W[-1][1] = max(W[-1][1], P[i]) if re.search(r'\w', c) else W[-1][1]; W[-1][2] = at if re.search(r"[\w'-]", c) else W[-1][2]
            elif re.search(r'\w', c): W.append([j, P[i], at])
        T = [i for i, (j, p, k) in enumerate(W) if p > .5 and en[j:k].lower() not in LITTLE]
        if not T: continue
        q = max(T, key=lambda i: W[i][1]); f = l = q
        while f - 1 in T: f -= 1
        while l + 1 in T: l += 1
        old = en[W[f][0]:W[l][2]]; tail = "'s" if old.endswith("'s") else ''; old = old.removesuffix("'s"); h = en[:W[f][0]]; new = many(E[0]) if re.search('[^s]s$', old) and plain(old.lower()) != plain(s[a:b].lower()) and not re.search(r'\b(?:an?|one|this|that)\s+(?:[\w-]+\s+)?$', h, re.I) and not re.search(r"\b(?:there's|is)\s+$", h, re.I) else E[0]; k = f and en[W[f - 1][0]:W[f - 1][2]].lower()
        if not many(new) == new and (not f and not h.strip() or k and (k.endswith("'s") or k in LITTLE and k not in ('the', 'a', 'an', 'its', 'his', 'her', 'their', 'this', 'that', 'one', 'no', 'these', 'those'))) and not (many(E[0]) == new): h += 'The ' if not h.strip() else 'a '
        h = re.sub(r'\b([Aa])n?(\s+)$', lambda z: z[1] + ('n' if new[0] in 'aeiou' else '') + z[2], h); en = h + (new[0].upper() + new[1:] if not h.strip() or h.rstrip()[-1:] in '.!?' else new) + tail + en[W[l][2]:]
    return en
