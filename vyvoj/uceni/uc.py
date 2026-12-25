# Step 2 of teaching: an add-on (LoRA) for the video model is taught from the clips. The model itself stays packed in 4 bits and is not changed, only the small add-on learns,
# so the big model should fit into a 12 GB card. Can be stopped at any time, it continues where it was.
#   python uc.py [--jmeno NAME] [--slovo TRIGGER] [--kroky 1500] [--maly]        --maly = the small model (cheap try, cards under 12 GB)
import os, sys, csv, json, math, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'engine')); import vlastni as v   # sets the folder of the models too
def layers(T): return {k: m for k, m in T.named_modules() if k.startswith('transformer_blocks.') and k.endswith(('.to_q', '.to_k', '.to_v', '.to_out.0'))}
def grow(T, rank, dev):                                                            # -> trainable parts; the same maths as in engine/zvuk/doplnky.py
    import torch; P = {}
    for k, m in layers(T).items():
        A = torch.nn.Parameter(torch.empty(rank, m.in_features, device=dev, dtype=torch.float32)); torch.nn.init.kaiming_uniform_(A, a=math.sqrt(5)); B = torch.nn.Parameter(torch.zeros(m.out_features, rank, device=dev, dtype=torch.float32)); P[k] = (A, B)
        m.register_forward_hook(lambda m, a, o, A=A, B=B: o + torch.nn.functional.linear(torch.nn.functional.linear(a[0], A.to(a[0].dtype)), B.to(a[0].dtype)).to(o.dtype))
    return P
def loss_of(T, x0, e, m, fps, first, gen):                                         # one step of teaching: noise is mixed into the clip and the model says what to take away
    import torch; from diffusers import LTXConditionPipeline as Q; b, c, f, h, w = x0.shape; n = torch.randn(x0.shape, generator=gen).to(x0); s = f * h * w
    mu = .95 + (2.05 - .95) * (s - 1024) / (4096 - 1024); z = torch.randn(1, generator=gen).item(); g = 1 / (1 + math.exp(-z)); g = math.exp(mu) / (math.exp(mu) + (1 / g - 1)); g = min(max(g, .001), .999)   # longer clips need more noise
    pk = lambda x: x.permute(0, 2, 3, 4, 1).reshape(b, s, c); X, N_ = pk(x0), pk(n); keep = torch.zeros(1, s, 1, device=x0.device, dtype=x0.dtype)
    if first: keep[:, :h * w] = 1                                                  # sometimes the first picture is given, as when a scene starts from a photo
    t = (1 - keep[..., 0]) * g; x = (1 - t[..., None]) * X + t[..., None] * N_
    G = torch.stack(torch.meshgrid(torch.arange(f), torch.arange(h), torch.arange(w), indexing='ij')).reshape(3, -1)[None].float().to(x0.device); G = torch.stack([(G[:, 0] * 8 - 7).clamp(min=0) / fps, G[:, 1] * 32, G[:, 2] * 32], 1)
    o = T(hidden_states=x, encoder_hidden_states=e, timestep=t.float() * 1000, encoder_attention_mask=m, video_coords=G, return_dict=False)[0]; return (((o.float() - (N_ - X).float()) ** 2) * (1 - keep)).sum() / (1 - keep).sum() / c
def save(P, path, meta):
    from safetensors.torch import save_file; import torch
    save_file({'transformer.%s.lora_%s.weight' % (k, n): x.detach().to('cpu', torch.bfloat16).contiguous() for k, y in P.items() for n, x in zip('AB', y)}, path + '.part', metadata={k: str(x) for k, x in meta.items()}); os.replace(path + '.part', path)
def main():
    a = argparse.ArgumentParser(); a.add_argument('--jmeno', default='moje_vec'); a.add_argument('--slovo', default=''); a.add_argument('--kroky', type=int, default=1500); a.add_argument('--maly', action='store_true'); a.add_argument('--rank', type=int, default=16); a.add_argument('--procesor', action='store_true'); a = a.parse_args()
    import torch; from PIL import Image; import numpy as np, imageio_ffmpeg; from safetensors.torch import save_file, load_file; from huggingface_hub import hf_hub_download; from diffusers import LTXVideoTransformer3DModel, AutoencoderKLLTXVideo, LTXConditionPipeline as Q, GGUFQuantizationConfig
    DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; DT = torch.bfloat16; D = os.path.join(HERE, 'data_' + ('2b' if a.maly else '13b')); os.makedirs(D, exist_ok=True); L = os.path.join(HERE, 'popisy.csv')
    if DEV == 'cpu' and not a.procesor: print(' Uceni potrebuje grafickou kartu NVIDIA.'); return
    if v.alive(): print(' Zavri nejdriv OpenOars, karta musi byt volna.'); return
    if not os.path.exists(L): print(' Nejdriv spust 1_PRIPRAV.'); return
    R = [(r['soubor'], (r['popis'] or '').strip()) for r in csv.DictReader(open(L, encoding='utf-8-sig'), delimiter=';')]; R = [(f, t) for f, t in R if len(t) > 7 and os.path.exists(os.path.join(HERE, 'klipy', f))]
    if len(R) < 3: print(' V popisy.csv jsou jen %d klipy s popisem, potreba jsou aspon 3 a dobre je 20 a vic.' % len(R)); return
    if any(v.STOP.search(t) for _, t in R): print(' Nektery popis je na tema, ktere program nedela.'); return
    print(' Klipu:', len(R)); from zvuk.slovnik import enrich; from zvuk.verze import at
    C = [((a.slovo + '. ') if a.slovo else '') + enrich(v.english(t), True) for _, t in R]; E = os.path.join(D, 'popisy.safetensors'); key = json.dumps(C)
    if not os.path.exists(E) or open(E + '.txt', encoding='utf-8').read() != key:
        X = v.encode(C, lambda s: print('\r ' + s + '      ', end='', flush=True)); print(); save_file({**{'e%d' % i: x[0] for i, x in enumerate(X)}, **{'m%d' % i: x[1] for i, x in enumerate(X)}}, E); open(E + '.txt', 'w', encoding='utf-8').write(key)
    small = lambda: os.environ.get('VR_2B') or hf_hub_download('Lightricks/LTX-Video', 'ltxv-2b-0.9.8-distilled.safetensors', **at('Lightricks/LTX-Video')); todo = [f for f, _ in R if not os.path.exists(os.path.join(D, f + '.lat'))]
    if todo:                                                                       # clips are packed once by the picture part of the model, then it leaves the card
        V = (AutoencoderKLLTXVideo.from_single_file(small(), torch_dtype=DT) if a.maly else AutoencoderKLLTXVideo.from_pretrained('Lightricks/LTX-Video-0.9.8-13B-distilled', subfolder='vae', torch_dtype=DT, **at('Lightricks/LTX-Video-0.9.8-13B-distilled'))).eval().to(DEV); V.enable_tiling()
        for i, f in enumerate(todo):
            g = imageio_ffmpeg.read_frames(os.path.join(HERE, 'klipy', f), pix_fmt='rgb24'); s = next(g)['size']; x = np.stack([np.frombuffer(b, np.uint8).reshape(s[1], s[0], 3) for b in g]); x = x[:(len(x) - 1) // 8 * 8 + 1]
            with torch.no_grad(): y = V.encode(torch.from_numpy(x.copy()).permute(3, 0, 1, 2)[None].to(DEV, DT) / 127.5 - 1).latent_dist.mode(); y = Q._normalize_latents(y.float(), V.latents_mean, V.latents_std, V.config.scaling_factor)
            save_file({'x': y.cpu().contiguous()}, os.path.join(D, f + '.lat')); print('\r Balim klip %d z %d   ' % (i + 1, len(todo)), end='', flush=True)
        print(); del V; DEV == 'cuda' and torch.cuda.empty_cache()
    print(' Nacitam model (poprve se stahuje %s)' % ('asi 6 GB' if a.maly else 'asi 8 GB'))
    if a.maly: T = LTXVideoTransformer3DModel.from_single_file(small(), torch_dtype=DT)
    else: T = LTXVideoTransformer3DModel.from_single_file(hf_hub_download('QuantStack/LTXV-13B-0.9.8-dev-GGUF', 'LTXV-13B-0.9.8-dev-Q4_K_S.gguf', **at('QuantStack/LTXV-13B-0.9.8-dev-GGUF')), quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config='Lightricks/LTX-Video-0.9.8-13B-distilled', subfolder='transformer', torch_dtype=DT, **at('Lightricks/LTX-Video-0.9.8-13B-distilled'))
    T.requires_grad_(False); T.to(DEV); T.enable_gradient_checkpointing(); T.train(); P = grow(T, a.rank, DEV); W = [x for y in P.values() for x in y]; O = torch.optim.AdamW(W, lr=2e-4, weight_decay=.01); st = os.path.join(D, a.jmeno + '.stav'); n0 = 0; hist = []
    if os.path.exists(st):
        S = torch.load(st, map_location='cpu', weights_only=True)
        if set(S['P']) == set(P) and next(iter(S['P'].values()))[0].shape[0] == a.rank:
            for k, (x, y) in S['P'].items(): P[k][0].data.copy_(x); P[k][1].data.copy_(y)
            O.load_state_dict(S['O']); n0 = S['n']; hist = S['hist']; print(' Navazuji od kroku', n0)
    out = os.path.join(ROOT, 'doplnky'); os.makedirs(out, exist_ok=True); path = os.path.join(out, a.jmeno + '.safetensors'); B = load_file(E); XX = [load_file(os.path.join(D, f + '.lat'))['x'] for f, _ in R]; gen = torch.Generator().manual_seed(1000 + n0); t0 = time.time(); rec = 0.
    def keep(n): torch.save(dict(P={k: (x.detach().cpu(), y.detach().cpu()) for k, (x, y) in P.items()}, O=O.state_dict(), n=n, hist=hist), st + '.part'); os.replace(st + '.part', st); save(P, path, dict(name=a.jmeno, trigger=a.slovo, base='LTX-Video 0.9.8 ' + ('2B' if a.maly else '13B'), steps=n, clips=len(R), made_with='OpenOars', license='LTX-Video Open Weights License 0.X'))
    print(' Ucim. Zastavit jde kdykoli (Ctrl+C), priste to navaze.')
    try:
        for n in range(n0 + 1, a.kroky + 1):
            i = int(torch.randint(len(R), (1,), generator=gen)); l = loss_of(T, XX[i].to(DEV, DT), B['e%d' % i].to(DEV, DT), B['m%d' % i].to(DEV), 15, bool(torch.rand(1, generator=gen) < .3), gen); l.backward(); torch.nn.utils.clip_grad_norm_(W, 1.)
            for q in O.param_groups: q['lr'] = 2e-4 * min(1, n / 50) * max(.05, 1 - n / a.kroky)
            O.step(); O.zero_grad(set_to_none=True); rec += float(l)
            if n % 10 == 0: hist.append(rec / 10); rec = 0.; s = (time.time() - t0) / (n - n0); print('\r krok %d z %d   chyba %.4f   %.1f s na krok   zbyva %d:%02d h   karta %.1f GB   ' % (n, a.kroky, sum(hist[-10:]) / len(hist[-10:]), s, (a.kroky - n) * s // 3600, (a.kroky - n) * s % 3600 // 60, torch.cuda.max_memory_allocated() / 1e9 if DEV == 'cuda' else 0), end='', flush=True)
            if n % 250 == 0 or n == a.kroky: keep(n)
        print('\n\n Hotovo. Doplnek je ve slozce doplnky, v OpenOars ho zapnes v Nastaveni.')
    except KeyboardInterrupt: keep(n - 1); print('\n Zastaveno, prubeh je ulozeny.')
    except torch.OutOfMemoryError: print('\n Karta nema dost pameti. Zavri ostatni programy, nebo zkus maly model: 2_UCENI.bat --maly')
if __name__ == '__main__': main()
