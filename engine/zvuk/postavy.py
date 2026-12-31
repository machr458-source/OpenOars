# Characters that stay the same in the whole video: FLUX (kresba.py) draws an invented character from a description, the user picks one of three, and every scene that names it starts with a picture drawn from that pattern.
# Only characters invented here: a pattern must carry the mark of this program (kresba.own), photos of real people are refused there; names of real people are refused in the description.
import os, re, json, time, shutil, tempfile, subprocess, sys, threading
import numpy as np; from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(HERE, 'postavy'); LIST = os.path.join(D, 'postavy.json'); MOST = 3
LOOK = ' Photorealistic film still, natural light, sharp faces, everything in focus.'; CALL = ('Adam', 'David', 'Robert')   # names every translator leaves as they are
NAMED = re.compile(r'\b[^\W\d_a-z]\w+[ \-]+[^\W\d_a-z]\w+|\b(?:jako|like|wie|como|comme|jak|ako)\s+(?:(?:an?|the|der|die|das|un|una|le|la|el)\s+)?[^\W\d_a-z]\w+')
def named(t): t = re.sub(r'\bViking\w*', 'viking', t); return any(all(w[0].isupper() for w in re.findall(r'\w+', m[0])[-(1 if m[0][0].islower() else 2):]) for m in NAMED.finditer(t))   # "Karel Novák", "looks like Elvis": somebody real or known
def load():                                                                        # -> {name: {popis, en, file}}
    try: L = json.load(open(LIST, encoding='utf-8'))
    except (OSError, ValueError): return {}
    return {n: dict(x, file=os.path.join(D, x['file'])) for n, x in L.items() if os.path.exists(os.path.join(D, x['file']))}
def write(L): os.makedirs(D, exist_ok=True); json.dump({n: dict(x, file=os.path.basename(x['file'])) for n, x in L.items()}, open(LIST + '.x', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(LIST + '.x', LIST)
def save(name, popis, en, png):
    L = load(); os.makedirs(D, exist_ok=True); f = os.path.join(D, 'postava_%d.png' % int(time.time() * 1000)); shutil.copy(png, f); old = L.get(name); L[name] = dict(popis=popis, en=en, file=f); write(L); old and os.path.exists(old['file']) and os.remove(old['file'])
def drop(name): L = load(); x = L.pop(name, None); write(L); x and os.path.exists(x['file']) and os.remove(x['file'])
def draw(J, tell=lambda s: None, share=lambda x: None):                                                  # the drawing runs in a process of its own; tell gets how many pictures are ready and may raise to stop it
    d = tempfile.mkdtemp(); f = os.path.join(d, 'in.json'); json.dump(J, open(f, 'w', encoding='utf-8')); py = os.path.join(os.path.dirname(sys.executable), 'python.exe') if os.name == 'nt' else sys.executable; log = []
    k = subprocess.Popen([py, os.path.join(HERE, 'zvuk', 'kresba.py'), f], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8='1', OO_OKNO=str(os.getpid()), PYTHONWARNINGS='ignore'), creationflags=0x08000000 if os.name == 'nt' else 0)
    try:
        tell(0)
        def read():
            for l in k.stdout:
                l = l.decode('utf-8', 'replace').strip()
                if l.startswith('podil '): share(float(l[6:]))
                else: log.append(l); del log[:-12]
        r = threading.Thread(target=read, daemon=True); r.start()
        while r.is_alive(): r.join(1); tell(sum(os.path.exists(j['out']) for j in J))      # asks every second, so a cancelled drawing ends at once
        k.wait()
    finally: k.poll() is None and k.kill(); k.wait(); shutil.rmtree(d, ignore_errors=True)
    if k.returncode in (-9, 137) or any('not enough memory' in l or 'MemoryError' in l for l in log): raise MemoryError('kresba')   # Linux ends a program without a word when the memory is full
    if k.returncode or not all(os.path.exists(j['out']) for j in J): raise RuntimeError('kresba: ' + ' | '.join(log)[-400:])
def tries(en, folder, tell=lambda s: None, n=3):                                   # three different looks of a new character -> [png]
    s = int(time.time()) % 100000; P = [os.path.join(folder, 'navrh_%d_%d.png' % (s, i)) for i in range(n)]
    draw([dict(popis=en.rstrip('. ') + '. Alone, seen from the front, from the knees up, a simple natural background.' + LOOK, seed=s + 7919 * i, w=1344, h=768, out=p) for i, p in enumerate(P)], tell); return P
def form(name): return re.compile(r'\b%s\w{0,4}\b' % re.escape(name[:max(3, len(name) - 2)]))   # Karel, Karla, Karlem; with a capital letter, so an ordinary word is not taken for a name
def who(text, names): return [n for n in names if form(n).search(text)]
def words(text, names, L, english):                                                # the task for one scene: who is in which picture and what happens; the names go through the translator as Adam, David, Robert
    t = text
    for n, c in zip(names, CALL): t = form(n).sub(c, t)
    e = english(t).rstrip('. ') + '.'; nth = ('first', 'second', 'third')
    for i, c in enumerate(CALL[:len(names)]): e = re.sub(r"\b%s\b" % c, 'the character from the %s picture' % nth[i], e)
    head = 'Use the reference pictures: %s. Same faces, same clothes, same colours.' % ', '.join('%s is in the %s picture' % (L[n]['en'].strip().rstrip('.'), nth[i]) for i, n in enumerate(names))
    return head + ('' if 'the character from' in e else ' The scene shows the character from the first picture.') + ' ' + e[0].upper() + e[1:] + LOOK
def human(en):
    from zvuk import keep; return keep.human(en) or bool(re.search(r'\b(?:grandm|grandf|mother|father|girl|lady|fisherman|sailor|chief|king|queen|knight|wizard|witch|farmer|soldier|child|guy|gentleman)\w*', en.lower()))
def same(png, n, L):                                                               # is it still the same face? None = not a person or the face is not seen
    if not human(L[n]['en']): return None
    from zvuk import keep; R = lambda p: np.ascontiguousarray(np.asarray(Image.open(p).convert('RGB'))); s = keep.person(R(L[n]['file']), R(png), 'person'); return None if s is None else s
def scenes(S, names, english, folder, tall, tell=lambda a, b: None):              # gives every scene that names a character its first picture -> new scenes
    L = load(); names = [n for n in names if n in L][:MOST]; S = [dict(x) for x in S]
    if not names: return S
    any_ = any(who(x['text'], names) for x in S); T = {}                            # nobody is named: the first one plays in every scene
    for i, x in enumerate(S):
        W = who(x['text'], names) if any_ else names[:1]
        if W and not x.get('img'): T[i] = W
    if not T: return S
    w, h = (768, 1344) if tall else (1344, 768); s = int(time.time()) % 100000; task = {i: words(S[i]['text'], W, L, english) for i, W in T.items()}; J = lambda I, k: [dict(popis=task[i], predlohy=[L[n]['file'] for n in T[i]], seed=s + 101 * i + k, w=w, h=h, out=os.path.join(folder, 'scena_%d_%d.png' % (i, k))) for i in I]
    A = J(T, 0); draw(A, lambda n: tell(n, len(A))); best = {i: j['out'] for i, j in zip(T, A)}; mark = lambda p, i: min([q for q in (same(p, n, L) for n in T[i]) if q is not None] or [1.])
    try:
        from zvuk import keep; bad = [i for i in T if mark(best[i], i) < keep.PERSON]
        if bad:                                                                    # once more where the face is another one, the better picture stays
            B = J(bad, 5); draw(B, lambda n: tell(n, len(B)))
            for i, j in zip(bad, B): best[i] = max((best[i], j['out']), key=lambda p: mark(p, i))
    except (OSError, ValueError) as x: print('podoba nezkontrolovana', repr(x)[:150])
    for i, p in best.items():
        S[i].update(img=p); v = dict(S[i].get('volby') or {}); v.get('kamera') or re.search(r'(?i)kamer|camera|kamera|cámara|caméra', S[i]['text']) or v.update(kamera='Stojí'); S[i]['volby'] = v   # a moving camera loses people
    return S
THING = r'(?P<n>(?:garage |front |back |sliding |wooden |metal |cellar )*(?:doors?|gates?|shutters?|blinds?|pergola|lamellas|louvres|slats|curtains?|windows?|roof))'
STATE = ((r'(?:opens?|go(?:es)? up|rises?|rolls? up|moves? up)', 'completely closed'), (r'closes?', 'completely open'))
def begin(e):                                                                      # "a garage door opens" -> the first picture must show it closed, otherwise the video has nothing to do and closes it; None = nothing like that in the shot
    for r, t in STATE:
        m = re.search(r'(?i)\b' + THING + r'(?P<g>(?:\s+(?!and\b|with\b)[\w-]+){0,2}?)\s+' + r + r'\b', e)
        if m:
            n = m['n'].lower(); t = 'rolled up to the top' if t == 'completely open' and re.search('shutter|blind', n) else t; many = n.endswith(('s', 'lamellas')) and not n.endswith('ss'); rest = re.split(r'\s+and\s+|,\s*(?=(?:a|an|the)\b.*\binside)', e[m.end():], maxsplit=1)[0]; return e[:m.start()] + m['n'] + (' are ' if many else ' is ') + t + rest.rstrip('. ') + '.'
def right(X, v, tell):                                                             # the texts of the user -> right English: the translator, the small AI puts it right, and what the dictionary knows for sure has the last word
    from zvuk import preklad; E = [v.english(x) for x in X]; F_ = [n for n, x in enumerate(X) if v.lang(x) != 'en' and x not in (getattr(v, '_m', None) or {}).get('prepis', {})]; A = v.dream([[X[n], E[n], 'oprav'] for n in F_], tell) if F_ else []
    for n, a in zip(F_, A):
        if a and len(preklad.lost(X[n], a)) <= len(preklad.lost(X[n], E[n])): E[n] = v.sure(X[n], a)
    return E
def still(text, v, P, w, h, look, tell, ai, drawn=lambda n: None, share=lambda x: None):                 # just a picture: one description, P = where the pictures go, each from another start -> the English description
    from zvuk import slovnik; e = right([text], v, tell)[0] if ai else v.english(text); s = int(time.time()) % 100000
    d = ' '.join(x for x in (e.rstrip('. ') + '.', slovnik.looks(e), look, LOOK.strip()) if x); m = getattr(v, '_m', {}); [m.pop(x) for x in list(m) if x.startswith('mt')]; import gc; gc.collect(); draw([dict(popis=d, seed=s + 7919 * n, w=w, h=h, out=p) for n, p in enumerate(P)], drawn, share); return e
def first(S, v, folder, tall, tell, drawn=lambda a, b: None):                         # the way of the clip Raise the Oars for every scene without a picture: right words, a sharp first picture by FLUX, then the video model is told only what moves -> new scenes; v = the program itself (engine/vlastni.py)
    from zvuk import mala, slovnik; S = [dict(x) for x in S]; T = [i for i, x in enumerate(S) if not (x.get('img') or x.get('end') or x.get('join')) and '\n' not in x['text'].strip()]
    if not T: return S
    X = [S[i]['text'].strip() for i in T]; E = right(X, v, tell)
    M = v.dream([[e, '', 'pohyb'] for e in E], tell) or [''] * len(T); w, h = (768, 1344) if tall else (1344, 768); s = int(time.time()) % 100000; J = []
    for n, (i, e, m) in enumerate(zip(T, E, M)):
        V = dict(S[i].get('volby') or {}); own = re.search(r'(?i)kamer|camera|cámara|caméra', X[n]); cam = v.chosen(dict(volby=dict(kamera=V.get('kamera')))); V.get('kamera') in ('Z výšky', 'Zblízka') or V.pop('kamera', None); look = v.chosen(dict(volby=V))
        J.append(dict(popis=' '.join(x for x in (begin(e) or e.rstrip('. ') + '.', slovnik.looks(e), look, LOOK.strip()) if x), seed=s + 101 * n, w=w, h=h, out=os.path.join(folder, 'prvni_%d.png' % i)))
        if m: S[i]['raw'] = mala.shot(e, mala.moves(e, m), '' if own else 'Static camera, locked shot.' if not cam or 'still' in cam or V.get('kamera') else cam)
    draw(J, lambda n: drawn(n, len(J)))
    for i, j in zip(T, J): S[i]['img'] = j['out']
    return S
