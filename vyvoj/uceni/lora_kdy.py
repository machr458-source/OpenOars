# When should the add-on (LoRA) work? The first one obeyed better (things missing 26 % -> 21 %) but melted the picture, sharpness .86. Here it is switched on only in the first steps, which decide what is in the picture; the last ones, which make it sharp, stay plain.
# Four ways on the same 96 exam pictures, the best one then on 192 more and on 8 short videos. Uses what rozhodci.py left in its folder (OO_LORA), adds only new files. Result: kdy.txt, kdy.json, kdy_porovnani.jpg. About an hour and a half.
import os, sys, json, time; ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import rozhodci as Z; HERE = Z.HERE; D = os.environ.get('OO_LORA') or os.path.abspath(os.path.join(HERE, '..', '..', '..', 'nocni', 'uceni', 'data_rozhodci_13b')); F = lambda n: os.path.join(D, n)
WAYS = [('brzy', 1., .975), ('brzy15', 1.5, .975), ('uplne', 1., .987), ('pul', .6, 0.)]   # name, strength, works while there is at least this much noise
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(F('kdy.txt'), 'a', encoding='utf-8').write(s + '\n')
def score(A, B, vA=(1.,), vB=(1.,)): ok, why, z = Z.verdict(A, B, vA, vB); return ok, why, z, z['rozdil'] - 2 * max(0., .95 - z['ostrost']) - 2 * max(0., .97 - z['kontrast'])   # better obeying must not be paid by a melted picture
def main():
    import torch, numpy as np, cv2; from PIL import Image; from safetensors.torch import load_file, save_file; from huggingface_hub import hf_hub_download; from diffusers import LTXVideoTransformer3DModel as TM, AutoencoderKLLTXVideo as VM, GGUFQuantizationConfig; from zvuk.verze import at; from zvuk import doplnky
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    P = json.load(open(F('plan.json'), encoding='utf-8')); X, nL = P['zkouska'], len(P['uceni']); B = load_file(F('texty.safetensors')); DEV, DT = 'cuda', torch.bfloat16; E = lambda I: torch.cat([B['e%d' % i] for i in I]).to(DEV, DT); M = lambda I: torch.cat([B['m%d' % i] for i in I]).to(DEV); L = F('poslusnost.safetensors'); BIG = 'Lightricks/LTX-Video-0.9.8-13B-distilled'; GG = 'QuantStack/LTXV-13B-0.9.8-distilled-GGUF'
    pics = lambda s, K: [('z%d_%d_%s.lat' % (i, k, s), nL + i, 500000 + 100 * i + k, 1) for i in range(len(X)) for k in K]; vids = lambda s: [('h%d_%s.lat' % (i, s), nL + len(X) + i, 600000 + i, 10) for i in range(len(Z.GO))]; _m = {}
    def model():
        if 'T' not in _m: say('model'); _m['T'] = TM.from_single_file(hf_hub_download(GG, 'LTXV-13B-0.9.8-distilled-Q4_K_S.gguf', **at(GG)), quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config=BIG, subfolder='transformer', torch_dtype=DT, **at(BIG)).requires_grad_(False).eval().to(DEV)
        return _m['T']
    def free(): import gc; _m.clear(); gc.collect(); torch.cuda.empty_cache()
    def draw(J, way=None):
        J = [j for j in J if not os.path.exists(F(j[0]))]; t = time.time()
        if not J: return
        T = model(); doplnky.off(T); way and doplnky.add(T, [(L, way[1], way[2])]); k = 0
        while k < len(J):
            n = 1 if J[k][3] > 1 else 4; G = J[k:k + n]; x = Z.draw(T, E([g[1] for g in G]), M([g[1] for g in G]), torch.cat([Z.noise(g[2], g[3]) for g in G]))
            for g, y in zip(G, x): save_file({'x': y.clone().contiguous()}, F(g[0]) + '.x'); os.replace(F(g[0]) + '.x', F(g[0]))
            k += len(G)
        say('  drawn', len(J), way[0] if way else 'plain', '%.1f min' % ((time.time() - t) / 60))
    R = json.load(open(F('kdy_znamky.json'))) if os.path.exists(F('kdy_znamky.json')) else {}
    def judge(J):
        todo = [j for j in J if j[0] not in R]
        if todo:
            free(); V = VM.from_pretrained(BIG, subfolder='vae', torch_dtype=DT, **at(BIG)).eval().to(DEV); V.enable_tiling(); V.use_framewise_decoding = True
            for n, i, _, f in todo:
                g, r = Z.seen(V, load_file(F(n))['x'], X[i - nL][1] if i < nL + len(X) else [' '.join(Z.GO[i - nL - len(X)].split()[1:3])], f)
                if f > 1: q = [cv2.cvtColor(cv2.resize(y, (336, 192)), cv2.COLOR_RGB2GRAY) for y in g[::4]]; r['pohyb'] = float(np.mean([np.hypot(*np.moveaxis(cv2.calcOpticalFlowFarneback(y, z, None, .5, 3, 15, 3, 5, 1.2, 0), -1, 0)).mean() for y, z in zip(q, q[1:])]))
                Image.fromarray(g[len(g) // 2]).save(F('kdy_' + n + '.jpg'), quality=88); R[n] = r
            json.dump(R, open(F('kdy_znamky.json') + '.x', 'w')); os.replace(F('kdy_znamky.json') + '.x', F('kdy_znamky.json')); del V; free()
        return [R[j[0]] for j in J]
    few = int(ARGS[0]) if ARGS else 0; cut = lambda J: J[:few] if few else J; K0, K1 = range(2), range(2, 6); say('LORA, when')
    for w in WAYS: draw(cut(pics(w[0], K0)), w)
    A = judge(cut(pics('bez', K0))); full = judge(cut(pics('s', K0))); all_ = {'cela': score(A, full)}
    for w in WAYS: all_[w[0]] = score(A, judge(cut(pics(w[0], K0))))
    for n, (ok, why, z, q) in all_.items(): say('  %-7s' % n, 'better by %.3f +- %.3f' % (z['rozdil'], z['nejistota']), 'missing %.1f -> %.1f %%' % (100 * z['chybi_bez'], 100 * z['chybi_s']), 'sharp %.2f contrast %.2f size %.2f' % (z['ostrost'], z['kontrast'], z['plocha']), 'mark %.3f' % q)
    best = max(WAYS, key=lambda w: all_[w[0]][3]); say('BEST', best); draw(cut(pics('bez', K1))); draw(cut(pics(best[0], K1)), best); draw(vids(best[0])[:few or 8], best)
    a, b = [judge(cut(pics(s, K0)) + cut(pics(s, K1))) for s in ('bez', best[0])]; va, vb = [[r['pohyb'] for r in judge(vids(s)[:few or 8])] for s in ('bez', best[0])]; ok, why, z, q = score(a, b, va, vb)
    json.dump(dict(prosel=ok, duvody=why, jak=best, prvni={n: x[2] for n, x in all_.items()}, **z), open(F('kdy.json'), 'w'), indent=1); S = Image.new('RGB', (4 * 448, 8 * 256))
    for u in range(min(16, few or 16)):
        for c, s in enumerate(('bez', best[0])): S.paste(Image.open(F('kdy_z%d_0_%s.lat.jpg' % (u * 3 if not few else u // 2, s))).resize((448, 256)), ((u % 2) * 896 + c * 448, u // 2 * 256))
    S.save(F('kdy_porovnani.jpg'), quality=88); say('RESULT', 'PASSED' if ok else 'DID NOT PASS: ' + ', '.join(why), json.dumps(z)); say('LORA DONE')
if __name__ == '__main__': main()
