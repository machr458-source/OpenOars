# Velky nocni test: co nejvic pomuze, aby na obrazku bylo to, co clovek chce? 411 veci, dve zadani na kazdou, kazde ctyrmi zpusoby ze stejneho startu.
#   zadani = jen to, co clovek napsal; slovnik = dnesni program; knihovna = s popisem vzhledu z knihovny; ai = vzhled od programu a scena od male AI
# Nic v programu nemeni. Kresli do 6:30, pak se vyhodnoti. Zastavit jde kdykoli, priste navaze.
import os, sys, json, time, gc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [os.path.join(ROOT, 'uceni'), os.path.join(ROOT, 'engine')]
import torch; from safetensors.torch import save_file, load_file; from safetensors import safe_open
F = lambda n: os.path.join(HERE, n); DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; DT = torch.bfloat16; WAYS = ('zadani', 'slovnik', 'knihovna', 'ai'); STOP_AT = (6, 30); T0 = time.time()
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(F('prubeh.txt'), 'a', encoding='utf-8').write(s + '\n')
def put(n, d): json.dump(d, open(F(n) + '.x', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(F(n) + '.x', F(n))
def late():                                                                        # is it after 6:30 of the night that began when the test started?
    t = time.localtime(T0); end = time.mktime((t.tm_year, t.tm_mon, t.tm_mday + (t.tm_hour >= 12), *STOP_AT, 0, 0, 0, -1)); return time.time() > max(end, T0 + 1800)
RULES = '''You get a short wish for one shot of a realistic video and facts about the main thing. How the thing looks is already written elsewhere, so do not describe its colour, shape or material.
Write only the scene, two or three short sentences in plain English, present tense, at most 45 words: where it is and what is in the background, the light, and ONE slow simple movement that fits it.
Everything the wish says must stay as it is, even when it is strange. If the wish names no place, choose one where the thing is normally found, use the facts. No people, no other animals, no text, no music, no camera movement.'''
SHOW = [('Wish: A hare.\nFacts: Hares live in open fields and meadows.', 'It sits in dewy grass at the edge of a meadow, with a blurred forest behind it. Low morning sun shines from the side. It slowly turns its head.'),
        ('Wish: A lathe in a forest.\nFacts: machine tool for shaping metal or wood', 'It stands on mossy ground between tall trees. Soft daylight falls through the leaves. Its spindle slowly turns.')]
def scenes(J):
    done = json.load(open(F('sceny.json'), encoding='utf-8')) if os.path.exists(F('sceny.json')) else {}
    todo = [j['zadani'] for j in J if j['zadani'] not in done]
    if todo:
        from transformers import AutoTokenizer, AutoModelForCausalLM; d = os.environ.get('QWEN') or os.path.join(ROOT, 'scenarista', 'model')
        if not os.path.exists(os.path.join(d, 'config.json')): say('Mala AI neni stazena, jede se bez ni'); return done
        t = AutoTokenizer.from_pretrained(d); m = AutoModelForCausalLM.from_pretrained(d, dtype=DT).eval().to(DEV); say('AI pise sceny:', len(todo)); s = time.time(); K = {j['zadani']: j for j in J}
        for i, w in enumerate(todo):
            M = [dict(role='system', content=RULES)] + [dict(role=r, content=c) for a, b in SHOW for r, c in (('user', a), ('assistant', b))] + [dict(role='user', content='Wish: %s\nFacts: %s' % (w, K[w]['fakta'] or 'none'))]
            x = t.apply_chat_template(M, add_generation_prompt=True, enable_thinking=False, return_tensors='pt', return_dict=True).to(DEV)
            with torch.no_grad(): o = m.generate(**x, max_new_tokens=80, do_sample=False)
            o = t.decode(o[0][x['input_ids'].shape[1]:], skip_special_tokens=True).strip().replace('\n', ' '); done[w] = o[:o.rfind('.') + 1] or o
            if i % 25 == 24 or i == len(todo) - 1: put('sceny.json', done); say('  sceny', i + 1, 'z', len(todo), '- zbyva', round((time.time() - s) / (i + 1) * (len(todo) - i - 1) / 60), 'min')
        del m; gc.collect(); DEV == 'cuda' and torch.cuda.empty_cache()
    return done
def texts(J, C):                                                                   # -> [(number of the wish, way, text)] without texts that are the same as another one of the wish
    import vlastni as v; o = []
    for i, j in enumerate(J):
        c = C.get(j['zadani'], ''); c = '' if v.STOP.search(c) else c; seen = set()
        for w, x in zip(WAYS, (j['zadani'], j['slovnik'], j['knihovna'], ' '.join((j['zadani'], j['vzhled'], c)) if c else '')):
            if x and x not in seen: seen.add(x); o.append((i, w, x))
    return o
def encoded(L, part=300):                                                          # texts turned into numbers, in files; only the used part of every text is kept
    import vlastni as v; at = {}; os.makedirs(F('texty'), exist_ok=True); X = list(dict.fromkeys(x for *_, x in L))
    for a in range(0, len(X), part):
        f = F('texty/%04d.safetensors' % a)
        if not os.path.exists(f):
            Y = v.encode([x.rstrip('. ') + '. Realistic photo, sharp fine detail.' for x in X[a:a + part]], lambda s: None); D = {}
            for k, (e, m) in enumerate(Y): n = int(m.sum()); D['e%d' % k] = e[:, :n].contiguous().clone(); assert bool(m[0, :n].all())
            save_file(D, f + '.x'); os.replace(f + '.x', f); del Y, D; say('  texty', min(a + part, len(X)), 'z', len(X))
        at.update({x: (f, 'e%d' % k) for k, x in enumerate(X[a:a + part])})
    H = {}
    def get(x): f, k = at[x]; H.setdefault(f, safe_open(f, 'pt')); return H[f].get_tensor(k)
    return get
def group(get, X):                                                                 # texts of different length together
    Y = [get(x) for x in X]; n = max(y.shape[1] for y in Y); E = torch.zeros(len(Y), n, Y[0].shape[2], dtype=DT); M = torch.zeros(len(Y), n)
    for i, y in enumerate(Y): E[i, :y.shape[1]] = y[0].to(DT); M[i, :y.shape[1]] = 1
    return E.to(DEV), M.to(DEV)
def name(i, w, s): return 'obr/%d_%s_%d' % (i, w, s)
def paint(L, get, T, Z, seeds=1):
    os.makedirs(F('obr'), exist_ok=True); G = {}
    for i, w, x in L: G.setdefault(i, []).append((w, x))
    t = time.time(); k = 0; full = len(G) * seeds
    for s in range(seeds):
        for i, W in G.items():
            W = [(w, x) for w, x in W if not os.path.exists(F(name(i, w, s) + '.lat'))]; k += 1
            if not W: t = time.time() if k == 1 else t; continue
            if late(): say('Je 6:30, kresleni konci'); return
            E, M = group(get, [x for _, x in W]); N = Z.noise(7000 + 10 * i + s); y = Z.draw(T, E, M, torch.cat([N] * len(W)))
            for (w, _), q in zip(W, y): f = F(name(i, w, s) + '.lat'); save_file({'x': q.clone().contiguous()}, f + '.x'); os.replace(f + '.x', f)
            if k % 20 == 0: say('  kreslim', k, 'z', full, '- jedno kolo je', len(G), ', karta %.1f GB' % (torch.cuda.max_memory_allocated() / 1e9 if DEV == 'cuda' else 0))
def spoil(L, get, T, Z):                                                           # the same wishes and starts once more with the add-on that failed: pictures known to be the worse ones, nobody has to mark them
    from zvuk import doplnky; f = os.path.join(ROOT, 'uceni', 'data_rozhodci_13b', 'poslusnost.safetensors')
    if not os.path.exists(f) or late(): return
    doplnky.add(T, [(f, 1.)]); X = [(i, x) for i, w, x in L if w == 'slovnik' or w == 'zadani' and not any(a == i and b == 'slovnik' for a, b, _ in L)]; X = [q for q in X if not os.path.exists(F(name(q[0], 'zmetek', 0) + '.lat'))]; say('Kreslim schvalne zmetky:', len(X))
    for k in range(0, len(X), 4):
        if late(): say('Je 6:30, kresleni konci'); return
        Q = X[k:k + 4]; E, M = group(get, [x for _, x in Q]); y = Z.draw(T, E, M, torch.cat([Z.noise(7000 + 10 * i) for i, _ in Q]))
        for (i, _), q in zip(Q, y): g = F(name(i, 'zmetek', 0) + '.lat'); save_file({'x': q.clone().contiguous()}, g + '.x'); os.replace(g + '.x', g)
        k % 80 == 76 and say('  zmetky', k + 4, 'z', len(X))
def judged(J, L, V, Z, seeds=1):
    from PIL import Image; R = json.load(open(F('znamky.json'))) if os.path.exists(F('znamky.json')) else {}; todo = [(i, w, s) for s in range(seeds) for i, w in [(i, w) for i, w, _ in L] + [(i, 'zmetek') for i in range(len(J))] if os.path.exists(F(name(i, w, s) + '.lat')) and name(i, w, s) not in R]; say('Vyhodnocuji', len(todo), 'obrazku')
    for k, (i, w, s) in enumerate(todo):
        n = name(i, w, s); g, r = Z.seen(V, load_file(F(n + '.lat'))['x'], [J[i]['vec']]); Image.fromarray(g[0]).save(F(n + '.jpg'), quality=86); R[n] = r
        if k % 100 == 99 or k == len(todo) - 1: put('znamky.json', R); say('  ', k + 1, 'z', len(todo)); summary(J, R)
    return R
def summary(J, R):                                                                 # only wishes drawn in both ways are compared
    X = {}
    for n, r in R.items(): i, w, s = n[4:].rsplit('_', 2)[0], *n[4:].rsplit('_', 2)[1:]; X.setdefault((int(i), s), {}).update({w: r} if w in WAYS else {})
    o = dict(obrazku=len(R)); see = lambda r: r['chybi'] == 0
    for w in WAYS: q = [r[w] for r in X.values() if w in r]; o[w] = dict(obrazku=len(q), vec_je_videt=round(100 * sum(map(see, q)) / len(q), 1)) if q else {}
    for w in WAYS[1:]: q = [(see(r['zadani']), see(r[w])) for r in X.values() if w in r and 'zadani' in r]; o[w].update(pomohl=sum(b and not a for a, b in q), uskodil=sum(a and not b for a, b in q)) if q else None
    D = {}
    for (i, _), r in X.items():
        for w, z in r.items(): D.setdefault(J[i]['druh'], {}).setdefault(w, []).append(see(z))
    o['podle_druhu'] = {k: {w: round(100 * sum(z) / len(z)) for w, z in d.items()} for k, d in D.items()}; b = {}
    for (i, _), r in X.items(): b.setdefault(J[i]['vec'], []).extend(see(z) for z in r.values())
    o['nikdy_neni_videt'] = sorted(k for k, z in b.items() if len(z) > 3 and not any(z)); put('vysledek.json', o)
def sheets(J, R, rows=10):
    from PIL import Image, ImageDraw; I = sorted({int(n[4:].split('_')[0]) for n in R if n.endswith('_0')})[:200]
    for p in range(0, len(I), rows):
        S = Image.new('RGB', (4 * 340, rows * 214), 'white'); d = ImageDraw.Draw(S)
        for r, i in enumerate(I[p:p + rows]):
            d.text((6, r * 214 + 3), '%s   |  zadani - slovnik - knihovna - ai' % J[i]['zadani'], fill='black')
            for c, w in enumerate(WAYS):
                f = F(name(i, w, 0) + '.jpg')
                if os.path.exists(f): S.paste(Image.open(f).resize((336, 192)), (c * 340 + 2, r * 214 + 18))
        S.save(F('prehled_%02d.jpg' % (p // rows + 1)), quality=85)
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    import shutil; from diffusers import LTXVideoTransformer3DModel as TM, AutoencoderKLLTXVideo as VM, GGUFQuantizationConfig; from huggingface_hub import hf_hub_download; import rozhodci as Z; from zvuk.verze import at
    J = json.load(open(F('zadani.json'), encoding='utf-8')); say('Start, zadani:', len(J), 'volne misto %.0f GB' % (shutil.disk_usage(HERE).free / 1e9))
    if shutil.disk_usage(HERE).free < 6e9: return say('Na disku je malo mista (potrebuje 6 GB).')
    L = texts(J, scenes(J)); put('texty.json', L); say('Prevadim texty:', len(L)); get = encoded(L); GG, BIG = 'QuantStack/LTXV-13B-0.9.8-distilled-GGUF', 'Lightricks/LTX-Video-0.9.8-13B-distilled'
    say('Nacitam video model'); T = TM.from_single_file(hf_hub_download(GG, 'LTXV-13B-0.9.8-distilled-Q4_K_S.gguf', **at(GG)), quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config=BIG, subfolder='transformer', torch_dtype=DT, **at(BIG)).eval().to(DEV)
    paint(L, get, T, Z); spoil(L, get, T, Z); del T; gc.collect(); DEV == 'cuda' and torch.cuda.empty_cache()
    V = VM.from_pretrained(BIG, subfolder='vae', torch_dtype=DT, **at(BIG)).eval().to(DEV); R = judged(J, L, V, Z); sheets(J, R); say('HOTOVO', open(F('vysledek.json'), encoding='utf-8').read()[:600])
if __name__ == '__main__':
    try: main()
    except BaseException as x: import traceback; say('CHYBA', repr(x)[:300], traceback.format_exc()[-1200:]); raise
