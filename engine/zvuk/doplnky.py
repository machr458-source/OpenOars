# Add-ons (LoRA) and fine settings of the video model. Both only add to what the layers return, the model itself is never changed, so they work with the packed (GGUF) model too and can be taken off at any time.
import os, re, json, random
DIMS = {4096: '13b', 2048: '2b'}; PARTS = ('attn1', 'attn2', 'ff'); GROUPS = 6; STEP = .03   # fine settings: strength of 3 parts of the block in 6 groups of blocks; STEP = one try in one direction
SET = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tahla.json')       # the common setting, comes with updates
class Bad(Exception): pass
def names(keys):                                                                   # -> {layer: {'A': key, 'B': key, 'alpha': key}}; both usual ways of naming
    o = {}
    for k in keys:
        m = re.match(r'(?:transformer\.|diffusion_model\.|model\.)*(transformer_blocks\.\d+\..+?|proj_in|patchify_proj|proj_out)\.(lora_A|lora_B|lora_down|lora_up|alpha)(?:\.default)?(?:\.weight)?$', k)
        if m: o.setdefault(m[1].replace('patchify_proj', 'proj_in'), {})[dict(lora_A='A', lora_down='A', lora_B='B', lora_up='B').get(m[2], 'alpha')] = k
    return {k: x for k, x in o.items() if 'A' in x and 'B' in x}
def read(path):                                                                    # what an add-on is, without loading it; only the safe format, which cannot hold a program
    from safetensors import safe_open
    if not path.lower().endswith('.safetensors'): raise Bad('Doplněk musí být soubor .safetensors.')
    try:
        with safe_open(path, 'pt') as f: K = list(f.keys()); N = names(K); M = f.metadata() or {}; S = {k: f.get_slice(x['A']).get_shape() + f.get_slice(x['B']).get_shape() for k, x in N.items() if '.attn1.to_q' in k}
    except Exception as x: raise Bad('Soubor nejde přečíst, je poškozený.') from x
    if not S: raise Bad('Tohle není doplněk pro LTX-Video.')
    a = next(iter(S.values()))
    if a[1] != a[2] and a[1] not in DIMS or a[1] not in DIMS: raise Bad('Doplněk je pro jiný model než LTX-Video 0.9.')
    return dict(model=DIMS[a[1]], rank=a[0], spoustec=str(M.get('trigger') or M.get('modelspec.trigger_phrase') or '')[:80], jmeno=str(M.get('name') or M.get('modelspec.title') or os.path.basename(path)[:-12])[:60], udaje=' '.join(str(x) for x in M.values())[:4000])
def off(T):                                                                        # back to the plain model
    for h in T.__dict__.pop('_dop', []): h.remove()
    for m in T.modules():
        for k in [k for k in m._buffers if k.startswith('_lo')]: del m._buffers[k]; m._non_persistent_buffers_set.discard(k)
def add(T, items):                                                                 # items = [(file, strength)] or (file, strength, from): from .975 = it works only while there is that much noise or more. The first steps decide what is in the picture, the last ones make it sharp
    import torch; from safetensors.torch import load_file; L = dict(T.named_modules()); H = T.__dict__.setdefault('_dop', []); done = 0
    def clock(m, a, k): t = k.get('timestep', a[2] if len(a) > 2 else None); T.__dict__['_noise'] = 1. if t is None else float(t.max()) / 1000
    if any(len(x) > 2 and x[2] for x in items): H.append(T.register_forward_pre_hook(clock, with_kwargs=True))
    for n, (path, s, *lo) in enumerate(items):
        W = load_file(path); N = names(W); lo = float(lo[0]) if lo and lo[0] else 0.
        for k, x in N.items():
            m = L.get(k)
            if m is None: continue
            A, B = W[x['A']], W[x['B']]
            if A.shape[1] != m.in_features or B.shape[0] != m.out_features: raise Bad('Doplněk je pro jinou velikost modelu, než používá tahle karta.')
            q = float(s) * (float(W[x['alpha']]) / A.shape[0] if 'alpha' in x else 1.); d = next(m.parameters()).device
            m.register_buffer('_loa%d' % n, A.to(d, torch.bfloat16), persistent=False); m.register_buffer('_lob%d' % n, B.to(d, torch.bfloat16), persistent=False)
            H.append(m.register_forward_hook(lambda m, a, o, n=n, q=q, lo=lo: o if T.__dict__.get('_noise', 1.) < lo - 1e-3 else o + torch.nn.functional.linear(torch.nn.functional.linear(a[0], getattr(m, '_loa%d' % n).to(a[0].dtype)), getattr(m, '_lob%d' % n).to(a[0].dtype)).to(o.dtype) * q)); done += 1
    if items and not done: raise Bad('Doplněk se s modelem nepotkal.')
    return done
def common(model): from zvuk import noc; return [a + b for a, b in zip(shared(model), noc.used(model))]   # the setting everybody has + what this computer has learnt at night
def shared(model):                                                                 # nothing = the model as its authors made it
    try: z = json.load(open(SET, encoding='utf-8')).get(model) or []
    except (OSError, ValueError): z = []
    return z if len(z) == GROUPS * len(PARTS) and all(isinstance(x, (int, float)) and abs(x) <= .25 for x in z) else [0.] * (GROUPS * len(PARTS))
def shift(seed, sign): r = random.Random(int(seed)); return [sign * STEP * (1 if r.random() < .5 else -1) for _ in range(GROUPS * len(PARTS))]   # a try is fully given by one number and a direction
def tune(T, model, tr=None, own=None):                                             # tr = (seed, direction) of a try; own = a whole setting, for night learning
    z = own or [a + b for a, b in zip(common(model), shift(*tr) if tr else [0.] * (GROUPS * len(PARTS)))]; B = T.transformer_blocks; H = T.__dict__.setdefault('_dop', [])
    for i, b in enumerate(B):
        for j, p in enumerate(PARTS):
            k = 1 + z[i * GROUPS // len(B) * len(PARTS) + j]
            if k != 1: H.append(getattr(b, p).register_forward_hook(lambda m, a, o, k=k: o * k))
    return z
