# Night learning of descriptions: for the things the program did not manage to draw (engine/denik.txt) it draws the same wish from the same start with several descriptions and keeps the one that works.
#   plain = only the wish, dictionary = what the program does now, library = from the library, ai = the look written by the small AI
# Half of the pictures chooses, the other half is the exam: a description that is not better there too is not used. The result is engine/learnt.json, engine/zvuk/slovnik.py reads it. Can be stopped at any time, next time it continues.
#   python popisy.py [first=name,name,...] [things=24] [hours=3] [dir=data_popisy, another folder = another round]
import os, sys, json, time, gc, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); D = os.path.join(HERE, next((x[4:] for x in sys.argv if x.startswith('dir=')), 'data_popisy')); os.makedirs(D, exist_ok=True); sys.path[:0] = [HERE, os.path.join(HERE, 'velky'), os.path.join(ROOT, 'engine')]
import velky as V, vlastni as v; from zvuk import slovnik, denik; from zvuk.opravy import library
V.HERE = D; A = dict(x.split('=', 1) for x in sys.argv[1:]); END = time.time() + 3600 * float(A.get('hours', 3)); V.late = lambda: time.time() > END; say, F, put = V.say, V.F, V.put; WAYS = ('plain', 'dictionary', 'library', 'ai'); SEEDS = 4
def things(first, most):                                                           # the things that were still missing at the end, the most often missing first; people are not learnt
    C = collections.Counter()
    for r in denik.read():
        if r.get('pokusy'):
            for w in r['pokusy'][-1][1]:
                w = slovnik.clean(w.split()) if w[0] not in '>?' and not w.startswith(('movement: ', 'whole ', 'size ')) else []
                if w and slovnik.same(' '.join(w)) != 'person' and slovnik.known(' '.join(w)): C[' '.join(w)] += 1
    return list(dict.fromkeys(first + [w for w, _ in C.most_common()]))[:most]
def wishes(L, say_=lambda s: None):                                                # -> [{name, wish, texts}], two wishes for every thing
    B = library(); ai = v.dream([[t, '', 'look'] for t in L], say_) or [''] * len(L); o = []
    for t, a in zip(L, ai):
        A = 'An' if t[0] in 'aeiou' else 'A'
        for w in ('%s %s.' % (A, t), '%s %s outdoors in daylight.' % (A, t)):
            x = lambda s: (w + ' ' + s).strip(); f = 'The camera stays still at a distance and the whole %s is in the picture.' % t; n = B.get(t) or B.get(t.split()[-1]); lib = n[4] or 'The %s is %s.' % (t, n[2][:140].rstrip('. ')) if n else ''
            T = dict(plain='', dictionary=slovnik.look(w), library=lib, ai=a); o.append(dict(vec=t, druh='thing', zadani=w, says=T, texts={k: x((s + ' ' + f).strip()) for k, s in T.items() if s or k in ('plain', 'dictionary')}))
    return o
def marks(J, R):                                                                   # a picture is good when the check and the small AI both see the thing
    from PIL import Image; import numpy as np; from zvuk import mala; S = json.load(open(F('ai.json'))) if os.path.exists(F('ai.json')) else {}; todo = [n for n in R if n not in S and os.path.exists(F(n + '.jpg'))]; say('Small AI looks at', len(todo), 'pictures')
    if todo: A = mala.see([(np.asarray(Image.open(F(n + '.jpg')).convert('RGB')), J[int(n[4:].split('_')[0])]['vec']) for n in todo]); S.update(zip(todo, A)); put('ai.json', S)
    return {n: (R[n]['chybi'] == 0) + bool(S.get(n)) for n in R}                      # 0, 1 or 2
def choose(J, L, M):                                                               # -> {thing: result}; the best way of the first seeds has to win again on the other ones
    names = {(i, w) for i, w, _ in L}; o = {}
    for t in dict.fromkeys(j['vec'] for j in J):
        I = [i for i, j in enumerate(J) if j['vec'] == t]; pt = lambda w, S: sum(M.get(V.name(i, w if (i, w) in names else 'plain', s), 0) for i in I for s in S); a, b = range(SEEDS // 2 * 2)[::2], range(SEEDS // 2 * 2)[1::2]; full = 2 * len(I) * len(a); W = [w for w in WAYS if any((i, w) in names for i in I)]
        if not any(V.name(i, 'plain', s) in M for i in I for s in b): continue
        now = 'dictionary'; best = max(W, key=lambda w: (pt(w, a), w == now)); o[t] = dict(before=[pt(now, a), pt(now, b)], best=best, after=[pt(best, a), pt(best, b)], of=full, all={w: pt(w, a) + pt(w, b) for w in W}, use=best != now and pt(best, a) >= pt(now, a) + 2 and pt(best, b) >= pt(now, b) + 1, text=J[I[0]]['says'][best])
    return o
def main():
    import torch, ctypes; os.name == 'nt' and ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # the computer must not fall asleep
    if os.path.exists(F('J.json')): J = json.load(open(F('J.json'), encoding='utf-8'))
    else: N = things([x for x in A.get('first', '').split(',') if x], int(A.get('things', 24))); say('Things:', ', '.join(N)); J = wishes(N); put('J.json', J)
    L = []
    for i, j in enumerate(J):
        seen = {}
        for w in WAYS:
            x = j['texts'].get(w)
            if x and x not in seen: seen[x] = w; L.append((i, w, x))
    v.fetch_models(v.needed(v.card()) + v.EYES, lambda x: None, {}); get = V.encoded(L); from diffusers import LTXVideoTransformer3DModel as TM, AutoencoderKLLTXVideo as VM, GGUFQuantizationConfig; from huggingface_hub import hf_hub_download; import rozhodci as Z; from zvuk.verze import at; GG, BIG = 'QuantStack/LTXV-13B-0.9.8-distilled-GGUF', 'Lightricks/LTX-Video-0.9.8-13B-distilled'
    say('Pictures:', len(L) * SEEDS); T = TM.from_single_file(hf_hub_download(GG, 'LTXV-13B-0.9.8-distilled-Q4_K_S.gguf', **at(GG)), quantization_config=GGUFQuantizationConfig(compute_dtype=V.DT), config=BIG, subfolder='transformer', torch_dtype=V.DT, **at(BIG)).eval().to(V.DEV)
    V.paint(L, get, T, Z, SEEDS); del T; gc.collect(); torch.cuda.empty_cache(); v2 = VM.from_pretrained(BIG, subfolder='vae', torch_dtype=V.DT, **at(BIG)).eval().to(V.DEV); V.summary = lambda *a: None; R = V.judged(J, L, v2, Z, SEEDS); del v2; gc.collect(); torch.cuda.empty_cache()
    R = {n: r for n, r in R.items() if '_zmetek_' not in n}; O = choose(J, L, marks(J, R)); put('result.json', O); K = {t: dict(text=x['text'], way=x['best'], before=sum(x['before']), after=sum(x['after']), of=2 * x['of']) for t, x in O.items() if x['use']}
    f = slovnik.LEARNT; old = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; json.dump({**old, **K}, open(f + '.x', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(f + '.x', f)
    for t, x in O.items(): say('%-22s before %s after %s of %d | %s%s | %s' % (t, x['before'], x['after'], x['of'], x['best'], ' USED' if x['use'] else '', x['all']))
    e = [(x['before'][1], x['after'][1] if x['use'] else x['before'][1], x['of']) for x in O.values()]; say('EXAM: before %d, after %d of %d points; learnt %d of %d things' % (*map(sum, zip(*e)), len(K), len(O)))
if __name__ == '__main__':
    try: main()
    except BaseException as x: import traceback; say('ERROR', repr(x)[:300], traceback.format_exc()[-1500:]); raise
