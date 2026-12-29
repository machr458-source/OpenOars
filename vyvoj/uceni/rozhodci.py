# The model learns from its own best pictures. It draws every idea several times, the check (engine/zvuk/misto.py) picks a picture where nothing is missing, and an add-on (LoRA) learns from the picked ones.
# At the end comes an exam on things and sentences it never learnt from, with and without the add-on. The model itself is never changed and nothing is switched on by itself. Every part can be stopped and goes on next time.
#   python rozhodci.py [--maly] [--napadu 240] [--pokusu 4] [--kroku 400] [--jmeno poslusnost]
import os, sys, json, math, time, random, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); import uc, vlastni as v; from zvuk import doplnky, misto, denik
S = [1., .993, .987, .981, .975, .909, .725, 0.]                                   # the steps the program draws its rough picture in
W, H = 672, 384; EXAM, EXAM_K = 48, 2
THINGS = ('red tractor|white sailing ship|brown horse|orange cat|black dog|yellow bus|blue car|wooden cabin|stone bridge|hot air balloon|green parrot|grey elephant|steam train|red bicycle|white lighthouse|old windmill|brown bear|red fox|wooden boat|yellow taxi|white swan|big oak tree|red umbrella|wooden table|'
          'blue tent|white sheep|spotted cow|red fire truck|wooden chair|stone fountain|small airplane|yellow excavator|grey donkey|brown deer|white goose|wooden cart|red phone booth|green garden bench|blue motorcycle|white rabbit').split('|')
NEW = 'yellow submarine|pink flamingo|grey wolf|white caravan|brown owl|red helicopter|wooden barrel|black goat|blue suitcase|stone tower|orange tiger|green kayak'.split('|')   # these are only in the exam
PLACE = 'on a green field|by a calm lake|in a snowy forest|on a sandy beach|under a high mountain|in an old town street|on a wide meadow|by a river|in front of a brick house|in a flower garden|on a wooden pier|on a hill at sunset'.split('|')
ALSO = 'a wooden fence|a small house|a big rock|a street lamp|a haystack|a wooden bench|a pile of logs|a church|a well|a yellow boat|a red barrel|a tall tree'.split('|')
GO = ['A red tractor drives across a green field.', 'A brown horse gallops along a sandy beach.', 'A white sailing ship sails on the sea.', 'A black dog runs across a meadow.', 'A steam train passes over a stone bridge.', 'A yellow bus drives through an old town street.', 'A red fox walks through a snowy forest.', 'A blue car drives along a country road.']
def ideas(n, more=()):                                                             # -> [(sentence, things to look for)]: n to learn from, then EXAM for the exam
    r = random.Random(11); o = []
    def one(a): b = r.choice([x for x in ALSO if x.split()[-1] != a.split()[-1]]); p = r.choice(PLACE); return ('%s %s stands %s, next to it there is %s.' % ('An' if a[0] in 'aeiou' else 'A', a, p, b), [a, b.split(' ', 1)[1]])
    import zkouska_siroka; no = zkouska_siroka.known(); T = THINGS + [x for x in more if x not in THINGS + NEW and x.split()[-1] not in {y.split()[-1] for y in no}] * 2   # what is in the wide exam is not learnt twice as often
    while len(o) < n:
        x = one(T[len(o) % len(T)])
        if x not in o: o.append(x)
    X = []
    while len(X) < EXAM:
        x = one(NEW[len(X) // 2 % len(NEW)] if len(X) % 2 else r.choice(THINGS))
        if x not in o + X: X.append(x)
    return o, X
def pack(x): b, c, f, h, w = x.shape; return x.permute(0, 2, 3, 4, 1).reshape(b, f * h * w, c)
def noise(seed, f=1):                                                              # the same noise the program starts from
    import torch; return torch.randn((1, 128, f, H // 32, W // 32), generator=torch.Generator('cpu').manual_seed(seed))
def coords(f, dev, n=1):
    import torch; h, w = H // 32, W // 32; G = torch.stack(torch.meshgrid(torch.arange(f), torch.arange(h), torch.arange(w), indexing='ij')).reshape(3, -1)[None].float().to(dev); return torch.stack([(G[:, 0] * 8 - 7).clamp(min=0) / 15, G[:, 1] * 32, G[:, 2] * 32], 1).expand(n, -1, -1)
def draw(T, E, M, N):                                                              # -> finished latents [n, tokens, 128]; several at once, unpacking the big model is the slow part
    import torch; X = pack(N).to(T.device, torch.float32); G = coords(N.shape[2], T.device, len(X))
    with torch.no_grad():
        for a, b in zip(S, S[1:]): X = X + (b - a) * T(hidden_states=X.to(E.dtype), encoder_hidden_states=E, timestep=torch.full(X.shape[:2], a * 1000., device=X.device), encoder_attention_mask=M, video_coords=G, return_dict=False)[0].float()
    return X.cpu()
def seen(V, x, words, f=1):                                                        # latent -> picture(s), what the check says and the numbers against cheating
    import torch, numpy as np, cv2; y = x.reshape(1, f, H // 32, W // 32, 128).permute(0, 4, 1, 2, 3).to(V.device)
    from diffusers import LTXConditionPipeline as Q
    with torch.no_grad(): y = Q._denormalize_latents(y, V.latents_mean, V.latents_std, V.config.scaling_factor).to(V.dtype); g = V.decode(y, torch.tensor([.05], device=V.device, dtype=V.dtype) if V.config.timestep_conditioning else None, return_dict=False)[0]
    g = ((g[0].float().cpu().permute(1, 2, 3, 0).numpy() + 1) * 127.5).clip(0, 255).astype(np.uint8); m = misto.look([g[len(g) // 2]], words)[0]; p = [float(a.max()) for a in m]; q = cv2.cvtColor(g[len(g) // 2], cv2.COLOR_RGB2GRAY)
    return g, dict(z=sum(min(a / misto.SURE, 1.) for a in p) / len(p), chybi=sum(a < misto.SEEN for a in p), plocha=float(np.mean([(a > .4).mean() for a in m])), ostrost=float(cv2.Laplacian(q, cv2.CV_64F).var()), kontrast=float(q.std()))
def pick(R):                                                                       # R = answers for the tries of one idea -> which one to learn from, or None; of the good ones the most ordinary size, so that things do not grow only to please the check
    L = [i for i, r in enumerate(R) if not r['chybi'] and r['z'] >= .9]
    if not L: return None
    m = sorted(R[i]['plocha'] for i in L)[len(L) // 2]; return min(L, key=lambda i: abs(R[i]['plocha'] - m))
def verdict(A, B, vA, vB):                                                         # A, B = exam without and with the add-on, the same ideas and seeds; vA, vB = movement of the videos -> (use it?, reasons, numbers)
    avg = lambda L, k: sum(x[k] for x in L) / len(L); d = [b['z'] - a['z'] for a, b in zip(A, B)]; m = sum(d) / len(d); se = (sum((x - m) ** 2 for x in d) / max(1, len(d) - 1) / len(d)) ** .5; ratio = {k: avg(B, k) / max(1e-9, avg(A, k)) for k in ('plocha', 'ostrost', 'kontrast')}; mv = sum(vB) / max(1e-9, sum(vA)); why = []
    if not (m > .02 and m > 2 * se): why.append('zlepseni neni jiste')
    if avg(B, 'chybi') >= avg(A, 'chybi'): why.append('veci chybi porad stejne')
    if ratio['plocha'] > 1.35: why.append('veci jen zvetsuje')
    if not .9 < ratio['ostrost'] < 1.3 or not .94 < ratio['kontrast'] < 1.2: why.append('obraz se zkazil')   # .86 and .93 were melted wolves and torn bricks
    if mv < .75: why.append('videa se min hybou')
    return not why, why, dict(bez=round(avg(A, 'z'), 4), s=round(avg(B, 'z'), 4), rozdil=round(m, 4), nejistota=round(2 * se, 4), chybi_bez=round(avg(A, 'chybi') / 2, 4), chybi_s=round(avg(B, 'chybi') / 2, 4), pohyb=round(mv, 3), **{k: round(x, 3) for k, x in ratio.items()})
def main():
    a = argparse.ArgumentParser(); a.add_argument('--maly', action='store_true'); a.add_argument('--napadu', type=int, default=240); a.add_argument('--pokusu', type=int, default=4); a.add_argument('--kroku', type=int, default=400); a.add_argument('--jmeno', default='poslusnost'); a.add_argument('--naraz', type=int, default=4); a.add_argument('--procesor', action='store_true'); a = a.parse_args()
    import torch, numpy as np; from PIL import Image; from safetensors.torch import save_file, load_file; from huggingface_hub import hf_hub_download; from diffusers import LTXVideoTransformer3DModel as TM, AutoencoderKLLTXVideo as VM, GGUFQuantizationConfig; from zvuk.verze import at
    DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; DT = torch.bfloat16; D = os.path.join(HERE, 'data_rozhodci_' + ('2b' if a.maly else '13b')); os.makedirs(D, exist_ok=True); t00 = time.time(); say = lambda *x: print(time.strftime('%H:%M:%S '), *x, flush=True)
    if DEV == 'cpu' and not a.procesor: return print(' Uceni potrebuje grafickou kartu NVIDIA.')
    if v.alive(): return print(' Zavri nejdriv OpenOars, karta musi byt volna.')
    F = lambda n: os.path.join(D, n); plan = F('plan.json')
    if os.path.exists(plan): P = json.load(open(plan, encoding='utf-8'))
    else: L, X = ideas(a.napadu, [w for w, *_ in denik.hard(most=12) if w[0] != '>' and len(w.split()) < 4]); P = dict(uceni=L, zkouska=X, pokusu=a.pokusu); json.dump(P, open(plan, 'w', encoding='utf-8'), ensure_ascii=False)   # what the program really had trouble with (the diary) is learnt twice as often
    L, X, K = P['uceni'], P['zkouska'], P['pokusu']; C = [x[0] for x in L + X] + GO; nL, nX = len(L), len(X)
    if not os.path.exists(F('texty.safetensors')):
        say('Prevadim', len(C), 'zadani'); Y = v.encode([c.rstrip('.') + '. Realistic photo, sharp fine detail, daylight.' for c in C], lambda s: print('\r ' + s + '      ', end='', flush=True)); print(); save_file({k + str(i): x[j].contiguous() for i, x in enumerate(Y) for j, k in enumerate('em')}, F('texty.x')); os.replace(F('texty.x'), F('texty.safetensors')); del Y
    B = load_file(F('texty.safetensors')); E = lambda I: torch.cat([B['e%d' % i] for i in I]).to(DEV, DT); M = lambda I: torch.cat([B['m%d' % i] for i in I]).to(DEV); small = lambda: os.environ.get('VR_2B') or hf_hub_download('Lightricks/LTX-Video', 'ltxv-2b-0.9.8-distilled.safetensors', **at('Lightricks/LTX-Video')); BIG = 'Lightricks/LTX-Video-0.9.8-13B-distilled'; GG = 'QuantStack/LTXV-13B-0.9.8-distilled-GGUF'
    def model():
        say('Nacitam model'); T = TM.from_single_file(small(), config=os.path.join(ROOT, 'engine', 'zvuk', 'ltx2b'), subfolder='transformer', torch_dtype=DT) if a.maly else TM.from_single_file(hf_hub_download(GG, 'LTXV-13B-0.9.8-distilled-Q4_K_S.gguf', **at(GG)), quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config=BIG, subfolder='transformer', torch_dtype=DT, **at(BIG)); T.requires_grad_(False); return T.eval().to(DEV)
    def painter(): V = (VM.from_single_file(small(), config=os.path.join(ROOT, 'engine', 'zvuk', 'ltx2b'), subfolder='vae', torch_dtype=DT) if a.maly else VM.from_pretrained(BIG, subfolder='vae', torch_dtype=DT, **at(BIG))).eval().to(DEV); V.enable_tiling(); V.use_framewise_decoding = True; return V
    def free():
        import gc; gc.collect(); DEV == 'cuda' and torch.cuda.empty_cache()
    def jobs(T, J, what):                                                          # J = [(file, text, seed, pieces of time)], in groups of the same length; finished ones are skipped
        J = [j for j in J if not os.path.exists(F(j[0]))]; t = time.time(); k = 0
        while k < len(J):
            f = J[k][3]; n = 1 if f > 1 else a.naraz; G = J[k:k + n]; G = [g for g in G if g[3] == f]; x = draw(T, E([g[1] for g in G]), M([g[1] for g in G]), torch.cat([noise(g[2], f) for g in G]))
            for g, y in zip(G, x): save_file({'x': y.clone().contiguous()}, F(g[0]) + '.x'); os.replace(F(g[0]) + '.x', F(g[0]))
            k += len(G); s = time.time() - t; k % 20 < len(G) and say(what, k, 'z', len(J), '- zbyva', round(s / k * (len(J) - k) / 60), 'min, karta %.1f GB' % (torch.cuda.max_memory_allocated() / 1e9 if DEV == 'cuda' else 0))
    def judge(J, name, keep_=()):                                                  # -> answers of the check for every finished file; keep_ = files to save as pictures
        f = F(name); R = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; todo = [j for j in J if j[0] not in R]
        if todo:
            V = painter()
            for i, (n, w, fr) in enumerate(todo):
                g, r = seen(V, load_file(F(n))['x'], w, fr)
                if fr > 1: import cv2; q = [cv2.cvtColor(cv2.resize(y, (336, 192)), cv2.COLOR_RGB2GRAY) for y in g[::4]]; r['pohyb'] = float(np.mean([np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(y, z, None, .5, 3, 15, 3, 5, 1.2, 0), -1, 0)).mean() for y, z in zip(q, q[1:])]))
                if n in keep_: Image.fromarray(g[len(g) // 2]).save(F(n) + '.jpg', quality=88)
                R[n] = r
                if i % 40 == 39 or i == len(todo) - 1: json.dump(R, open(f + '.x', 'w')); os.replace(f + '.x', f); say('Kontrola posoudila', i + 1, 'z', len(todo))
            del V; free()
        return R
    # 1. drawing and picking
    J1 = [('u%d_%d.lat' % (i, k), i, 100 * i + k, 1) for i in range(nL) for k in range(K)]; X0 = [('z%d_%d_%%s.lat' % (i, k), nL + i, 500000 + 100 * i + k, 1) for i in range(nX) for k in range(EXAM_K)] + [('h%d_%%s.lat' % i, nL + nX + i, 600000 + i, 10) for i in range(len(GO))]
    ex = lambda s: [(n % s, i, q, f) for n, i, q, f in X0]; need = [j for j in J1 + ex('bez') if not os.path.exists(F(j[0]))]
    if need: T = model(); jobs(T, need, 'Kreslim'); del T; free()
    R = judge([(n, L[i][1], 1) for n, i, _, _ in J1], 'vyber.json', {'u%d_%d.lat' % (i, k) for i in range(12) for k in range(K)}); G = []
    for i in range(nL):
        r = [R['u%d_%d.lat' % (i, k)] for k in range(K)]; k = pick(r)
        if k is not None: G.append((i, k, 1 + 2 * sum(x['chybi'] > 0 for x in r) / K))   # an idea that sometimes fails teaches more than one that always works
    bad = sum(x['chybi'] > 0 for x in R.values()); say('Vybrano', len(G), 'z', nL, 'napadu; neco chybelo na', bad, 'z', len(R), 'obrazku')
    if len(G) < max(2, nL // 6): return say('Dobrych obrazku je malo, neni se z ceho ucit.')
    # 2. learning
    out = F(a.jmeno + '.safetensors'); st = F(a.jmeno + '.stav')
    if not os.path.exists(out):
        T = model(); T.enable_gradient_checkpointing(); T.train(); Q_ = uc.grow(T, 8, DEV); Z = [x for y in Q_.values() for x in y]; O = torch.optim.AdamW(Z, lr=1e-4, weight_decay=.01); n0 = 0; r = random.Random(5); rec = []; DEV == 'cuda' and torch.cuda.reset_peak_memory_stats()
        if os.path.exists(st):
            s = torch.load(st, map_location='cpu', weights_only=True); n0 = s['n']; O.load_state_dict(s['O']); r = random.Random(5 + n0)
            for k, (x, y) in s['P'].items(): Q_[k][0].data.copy_(x); Q_[k][1].data.copy_(y)
            say('Navazuji od kroku', n0)
        t = time.time(); GX = coords(1, DEV, a.naraz)
        for n in range(n0 + 1, a.kroku + 1):
            I = r.choices(G, [w for *_, w in G], k=a.naraz); x0 = torch.stack([load_file(F('u%d_%d.lat' % (i, k)))['x'] for i, k, _ in I]).to(DEV, torch.float32); N = torch.cat([pack(noise(100 * i + k)) for i, k, _ in I]).to(DEV)   # the very noise each picture came from: the model learns the straight way between the two and stays as quick as it was
            g = torch.tensor([r.choice(S[:-1]) for _ in I], device=DEV)[:, None, None]; y = T(hidden_states=((1 - g) * x0 + g * N).to(DT), encoder_hidden_states=E([i for i, *_ in I]), timestep=(g[..., 0] * 1000).expand(-1, x0.shape[1]), encoder_attention_mask=M([i for i, *_ in I]), video_coords=GX, return_dict=False)[0]
            l = ((y.float() - (N - x0)) ** 2).mean(); l.backward(); torch.nn.utils.clip_grad_norm_(Z, 1.)
            for q in O.param_groups: q['lr'] = 1e-4 * min(1, n / 30) * max(.1, 1 - n / a.kroku)
            O.step(); O.zero_grad(set_to_none=True); rec.append(float(l.detach()))
            if not math.isfinite(rec[-1]): raise RuntimeError('uceni se rozbilo')
            if n % 20 == 0 or n == n0 + 1: s = (time.time() - t) / (n - n0); say('krok', n, 'z', a.kroku, 'chyba %.4f' % (sum(rec[-40:]) / len(rec[-40:])), '%.1f s na krok, zbyva %d min, karta %.1f GB' % (s, (a.kroku - n) * s / 60, torch.cuda.max_memory_allocated() / 1e9 if DEV == 'cuda' else 0))
            if n % 50 == 0 or n == a.kroku: torch.save(dict(P={k: (x.detach().cpu(), y.detach().cpu()) for k, (x, y) in Q_.items()}, O=O.state_dict(), n=n), st + '.x'); os.replace(st + '.x', st)
        uc.save(Q_, out, dict(name='Poslusnejsi zadani', trigger='', base='LTX-Video 0.9.8 ' + ('2B' if a.maly else '13B'), steps=a.kroku, made_with='OpenOars', license='LTX-Video Open Weights License 0.X')); del T, Q_, Z, O; free()
    # 3. the exam
    if any(not os.path.exists(F(j[0])) for j in ex('s')): T = model(); doplnky.add(T, [(out, 1.)]); jobs(T, ex('s'), 'Zkouska'); del T; free()
    w = lambda i: X[i - nL][1] if i < nL + nX else [' '.join(C[i].split()[1:3])]; J = ex('bez') + ex('s'); R = judge([(n, w(i), f) for n, i, _, f in J], 'zkouska.json', {n for n, *_ in J if n[0] == 'h' or n.split('_')[1] == '0'}); g = lambda s, f: [R[n] for n, _, _, k in ex(s) if (k > 1) == f]
    ok, why, z = verdict(g('bez', False), g('s', False), [r['pohyb'] for r in g('bez', True)], [r['pohyb'] for r in g('s', True)])
    A = [Image.new('RGB', (4 * 448, 4 * 256)) for _ in (0, 1)]                      # two sheets for the eyes of a person: left without, right with the add-on
    for u in range(16): [A[u // 8].paste(Image.open(F('z%d_0_%s.lat.jpg' % (u % nX, s))).resize((448, 256)), ((u % 2) * 896 + c * 448, u % 8 // 2 * 256)) for c, s in enumerate(('bez', 's'))]
    [x.save(F('porovnani_%d.jpg' % (i + 1)), quality=88) for i, x in enumerate(A)]; json.dump(dict(prosel=ok, duvody=why, **z), open(F('vysledek.json'), 'w'), indent=1); say('VYSLEDEK', json.dumps(z))
    if ok: d = os.path.join(ROOT, 'doplnky'); os.makedirs(d, exist_ok=True); import shutil; shutil.copy(out, os.path.join(d, a.jmeno + '.safetensors')); say('PROSEL. Doplnek je ve slozce doplnky, zapnes ho v Nastaveni. Nejdriv se podivej na porovnani_1.jpg a porovnani_2.jpg.')
    else: say('NEPROSEL:', ', '.join(why) + '. Nic se nezmenilo.')
    say('Celkem', round((time.time() - t00) / 60), 'min')
if __name__ == '__main__': main()
