# OpenOars worker: takes pictures + scene descriptions from "ulohy", writes videos to "hotovo".
import os, sys, re, json, time, zipfile, io, itertools, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
if '--hlidac' in sys.argv:                                                         # runs hidden, starts the worker again after an update or a crash; exit code 7 = stopped by the user
    import subprocess, socket; bad = 0
    try: from zvuk import knihovny; knihovny.repair()
    except Exception: traceback.print_exc()
    while bad < 3:
        try: socket.create_connection(('127.0.0.1', 47831), 1).close(); break
        except OSError: pass
        t = time.time(); k = subprocess.run([sys.executable, os.path.abspath(__file__)], stdin=subprocess.DEVNULL, stdout=sys.stdout, stderr=sys.stdout, creationflags=0x08000000 if os.name == 'nt' else 0).returncode
        if k == 7: break
        bad = bad + 1 if k and time.time() - t < 120 else 0; time.sleep(3)
    sys.exit()
[os.environ.pop(x, None) for x in ('HF_HUB_CACHE', 'HUGGINGFACE_HUB_CACHE', 'TRANSFORMERS_CACHE')]; os.environ['HF_HOME'] = os.environ.get('OO_MODELS') or os.path.join(HERE, 'modely')   # always the folder of the program, whatever other AI programs have set
os.environ['USE_HUB_KERNELS'] = 'NO'; os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')
os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')
import numpy as np, torch
from PIL import Image; from zvuk import pohyb, znacka, kontrola, doplnky, pamet, souhra, denik, filtr; from zvuk.verze import at
IN, OUT = os.path.join(ROOT, 'ulohy'), os.path.join(ROOT, 'hotovo'); os.makedirs(IN, exist_ok=True); os.makedirs(OUT, exist_ok=True)
TEST = os.environ.get('VR_TEST', ''); DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; DT = torch.bfloat16
def say(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); print(s, flush=True)
    with open(os.path.join(OUT, 'stav.txt'), 'a', encoding='utf-8') as f: f.write(s + '\n')
if DEV == 'cpu': say('Grafickou kartu (NVIDIA ani AMD) jsem nenašel. Počítám na procesoru, bude to velmi pomalé.')
VR = pamet.limited(torch.cuda.get_device_properties(0).total_memory / 1e9) if DEV == 'cuda' else 0
if DEV == 'cuda': say('Karta:', torch.cuda.get_device_name(0), round(VR, 1), 'GB', '(AMD, ROCm)' if torch.version.hip else '')
from diffusers import LTXConditionPipeline, LTXVideoTransformer3DModel, AutoencoderKLLTXVideo, FlowMatchEulerDiscreteScheduler, GGUFQuantizationConfig
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from diffusers.pipelines.ltx.pipeline_ltx_latent_upsample import LTXLatentUpsamplePipeline
from diffusers.pipelines.ltx.modeling_latent_upsampler import LTXLatentUpsamplerModel
from huggingface_hub import hf_hub_download
class Pipe(LTXConditionPipeline):                                                  # only one big part sits on the card at a time
    @property
    def _execution_device(self): return torch.device(DEV)
    def prepare_latents(self, *a, **k):
        r_ = super().prepare_latents(*a, **k); on(self.transformer, all_=(self.transformer, self.vae), tokens=r_[0].shape[1]); return r_
class Reload(Exception): pass
class Nudity(Exception): pass
class Nejde(Exception): pass                                                       # an ordinary refusal; the window shows its text translated
def clean(f):                                                                      # the finished picture is looked at before it is saved
    if kontrola.bad_video(f): raise Nudity('Ve videu vyšla nahota, proto se neuložilo. Zkus prosím jiný popis.')
PG = {}; W_ = dict(a=(0, .30), b=(.36, .50), c=(.88, .12))                        # share of the time: rough picture, details, final decoding
def prog(stage=None, done=1., **k):                                                # progress for the window of "vlastni"
    PG.update(k)
    if stage: a, b = W_[stage]; PG['pct'] = round((PG.get('kus', 1) - 1 + a + b * done) / max(PG.get('kusu', 1), 1), 4)
    PG['cas'] = time.time(); f = os.path.join(HERE, 'postup.json')
    try: open(f + '.x', 'w', encoding='utf-8').write(json.dumps(PG)); os.replace(f + '.x', f)
    except OSError: pass
def show(fr):                                                                      # three pictures: start, middle, end
    try: im = Image.fromarray(np.concatenate([fr[0], fr[len(fr) // 2], fr[-1]], 0 if fr[0].shape[1] > fr[0].shape[0] else 1)); im.thumbnail((640, 900)); f = os.path.join(HERE, 'nahled'); im.save(f + '.x.jpg', quality=88); os.replace(f + '.x.jpg', f + '.jpg'); PG['nahled'] = time.time()
    except Exception as ex: print('nahled', repr(ex))
def rough(V, lat):                                                                 # cheap look at the rough version; five moments, because a camera goes through a door between the start and the middle
    try:
        o = []; x = lat; T_ = x.shape[2]
        for i in sorted({0, T_ // 4, T_ // 2, 3 * T_ // 4, T_ - 1}): o.append(V.decode(x[:, :, i:i + 1].to(DT), torch.tensor([.05], device=x.device, dtype=DT) if V.config.timestep_conditioning else None, return_dict=False)[0][0, :, 0].float().cpu())
        o = [((y.permute(1, 2, 0).numpy() + 1) * 127.5).clip(0, 255).astype(np.uint8) for y in o]; show(o); return o
    except Exception as ex: print('hruby nahled', repr(ex))
ME = os.path.getmtime(os.path.abspath(__file__))
def fresh():
    if os.path.getmtime(os.path.abspath(__file__)) != ME: raise Reload()
def free():
    if DEV != 'cuda': return 0
    r_ = '%.1f, spicka %.1f' % (torch.cuda.mem_get_info()[0] / 1e9, torch.cuda.max_memory_allocated() / 1e9); torch.cuda.reset_peak_memory_stats(); return r_
LIM = [0.]
def limit():                                                                     # never spill into slow shared memory: fail fast instead
    if DEV == 'cuda':
        f, t = torch.cuda.mem_get_info(); LIM[0] = min(max(f + torch.cuda.memory_reserved() - .35e9, .5 * t), .97 * t, *([VR * 1e9 - .6e9] if VR * 1e9 < .97 * t else [])); torch.cuda.set_per_process_memory_fraction(LIM[0] / t)
_s = [0.]
def step(p, i, t, k):
    n = time.time(); DEV == 'cuda' and torch.cuda.empty_cache(); say('  krok', i + 1, round(n - _s[0], 1), 's, volno', free(), 'GB'); _s[0] = n; prog(PG.get('faze', 'a'), (i + 1) / (7 if PG.get('faze') == 'a' else 3)); return {}
def full():                                                                        # processors without bfloat16 (most of them) count in it up to 200x slower: there every layer counts in float32 and only the result is short, memory stays the same
    import functools; F = torch.nn.functional; c = torch.randn(1, 64, 3, 24, 24); k = torch.randn(64, 64, 3, 3, 3)
    def took(f):
        o = []
        for _ in range(4): t = time.perf_counter(); f(); o.append(time.perf_counter() - t)
        return min(o)
    c2, k2 = c.to(DT), k.to(DT)
    if took(lambda: F.conv3d(c2, k2)) < 3 * took(lambda: F.conv3d(c, k)): return False
    def wide(f):
        @functools.wraps(f)
        def g(*a, **q):
            if (a[0] if a else next(iter(q.values()))).dtype != DT: return f(*a, **q)
            up = lambda y: y.float() if torch.is_tensor(y) and y.dtype == DT else y; return f(*map(up, a), **{n: up(y) for n, y in q.items()}).to(DT)
        return g
    for n in ('linear', 'conv2d', 'conv3d', 'scaled_dot_product_attention'): setattr(F, n, wide(getattr(F, n)))
    say('Procesor neumi kratka cisla, pocitam v dlouhych'); return True
def load():
    if DEV == 'cpu' and not hasattr(torch.nn.functional.linear, '__wrapped__'): full()
    limit(); say('Volna pamet karty', free(), 'GB'); big = pamet.large(VR) or TEST == '13b'; say('Nacitam model', '13B' if big else '2B', '(poprve se stahuje, chvili to trva)')
    R13 = 'Lightricks/LTX-Video-0.9.8-13B-distilled'
    if big:
        g = hf_hub_download('QuantStack/LTXV-13B-0.9.8-distilled-GGUF', 'LTXV-13B-0.9.8-distilled-%s.gguf' % ('Q2_K' if TEST else 'Q8_0' if VR > 22 else 'Q6_K' if VR > 15 else 'Q4_K_S'), **at('QuantStack/LTXV-13B-0.9.8-distilled-GGUF'))
        T = LTXVideoTransformer3DModel.from_single_file(g, quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config=R13, subfolder='transformer', torch_dtype=DT, **at(R13))
        V = AutoencoderKLLTXVideo.from_pretrained(R13, subfolder='vae', torch_dtype=DT, **at(R13))
    else:
        g = os.environ.get('VR_2B') or hf_hub_download('Lightricks/LTX-Video', 'ltxv-2b-0.9.8-distilled.safetensors', **at('Lightricks/LTX-Video'))
        F2 = os.path.join(HERE, 'zvuk', 'ltx2b'); T = LTXVideoTransformer3DModel.from_single_file(g, torch_dtype=DT, config=F2, subfolder='transformer'); V = AutoencoderKLLTXVideo.from_single_file(g, torch_dtype=DT, config=F2, subfolder='vae')   # the description of the model comes with the program, not from the internet
    U = LTXLatentUpsamplerModel.from_pretrained('Lightricks/ltxv-spatial-upscaler-0.9.7', subfolder='latent_upsampler', torch_dtype=DT, **at('Lightricks/ltxv-spatial-upscaler-0.9.7'))
    V.enable_tiling(); V.use_framewise_decoding = True; S = FlowMatchEulerDiscreteScheduler(num_train_timesteps=1000, shift=1.0, use_dynamic_shifting=False)
    p = Pipe(scheduler=S, vae=V, text_encoder=None, tokenizer=None, transformer=T); q = LTXLatentUpsamplePipeline(vae=V, latent_upsampler=U)
    for m in (T, V, U): m.eval()
    say('Model pripraven'); return p, q
def on(*mods, all_=(), tokens=0):                                                  # tokens = size of the picture for the video model: how much room its computing needs
    pamet.busy[0] = bool(tokens)
    for m in all_:
        if hasattr(m, 'transformer_blocks'): pamet.release(m)
        if m not in mods: m.to('cpu')
    if DEV == 'cuda': torch.cuda.empty_cache()
    for m in mods:
        if tokens and DEV == 'cuda' and hasattr(m, 'transformer_blocks'):
            own = sum(x.numel() * x.element_size() for x in [*m.parameters(), *m.buffers()] if x.device.type == 'cuda')   # it may still be there from the picture before
            n = pamet.place(m, DEV, LIM[0] - torch.cuda.memory_allocated() + own - pamet.need(tokens))
            if n: say('  velky model po castech:', len(m.transformer_blocks) - n, 'bloku na karte,', n, 'v pameti pocitace')
        else: m.to(DEV)
def empty(p, q): import gc; on(all_=(p.transformer, p.vae, q.latent_upsampler)); gc.collect(); torch.cuda.empty_cache()   # after a lack of memory
def watch(fr, words, ask=False):                                                              # are the things from the description in the picture? -> (mark 0..1, missing things); without the small model nothing is checked
    if any(w[0] == '?' for w in words):                                            # what happens in the picture: "?digging|Is the bucket ...?"; only the small AI can tell, without it nothing is said about it
        rest = [w for w in words if w[0] != '?']; Q = [w[1:].split('|', 1) for w in words if w[0] == '?']; s, m = watch(fr, rest, ask) if rest else (1., []); from zvuk import mala
        if not ask or VR < 7.5 or not mala.able(('', VR)): return s, m
        try: P_ = [fr[len(fr) // 3], fr[2 * len(fr) // 3]]; A_ = mala.see([(f, q) for _, q in Q for f in P_]); bad = [n for i, (n, _) in enumerate(Q) if not any(A_[2 * i:2 * i + 2])]; say('  dej:', ', '.join('%s %s' % (n, 'ne' if n in bad else 'ano') for n, _ in Q)); return s * (1 - .5 * len(bad) / len(Q)), m + bad
        except Exception as ex: say('  dej nejde zkontrolovat', repr(ex)[:150]); return s, m
    if 'night' in words:                                                           # a village asked for at night was painted in full sun: the brightness tells it best
        rest = [w for w in words if w != 'night']; s, m = watch(fr, rest, ask) if rest else (1., []); b = float(np.mean([f.mean() for f in fr])); say('  jas:', round(b)); return (s, m) if b < 85 else (s * .5, m + ['night'])
    whole = 'whole' in words; keep = 'size' in words; words = [w for w in words if w not in ('whole', 'size')]; go = [w[1:] for w in words if w[0] == '>']; hue = {w.split('|')[0]: w.split('|')[1].split('/') for w in words if w[0] != '>' and '|' in w}; words = [w.split('|')[0] for w in words if w[0] != '>']   # ">tractor" = the tractor should also get somewhere
    try:
        from zvuk import misto, slovnik; n = len(words) + len(go); noun = {w: re.sub(r'^(?:%s)\s+' % slovnik.COL, '', w) for w in hue}; H = misto.look(fr, [slovnik.same(w) for w in words] + [w.split('|')[0] for w in go] + ['window'] + [y for w in hue for y in [noun[w]] + [x + ' ' + noun[w] for x in misto.COLOURS]], [n + 1 + k * (1 + len(misto.COLOURS)) + 1 + i for k in range(len(hue)) for i in range(len(misto.COLOURS))]); c = [max(float(y[i].max()) for y in H) for i in range(len(words))]
        from zvuk import mala; Q = [i for i, w in enumerate(words) if (0 if ask == 'all' else mala.LOW) <= c[i] < mala.HIGH and not re.search(slovnik.BLIND, w)] if ask and VR >= 7.5 and mala.able(('', VR)) else []   # the check hesitates: the small AI looks too
        if Q:
            try:
                P_ = [(fr[max(range(len(H)), key=lambda j: float(H[j][i].max()))], words[i]) for i in Q]; A_ = mala.see(P_)
                for i, a in zip(Q, A_): say('  mala AI:', words[i], '%.2f' % c[i], '->', 'je tam' if a else 'neni tam'); c[i] = max(c[i], misto.SURE) if a else min(c[i], misto.SEEN / 2)
            except Exception as ex: say('  mala AI nejde', repr(ex)[:150])
        for k, w in enumerate(hue):                                                # a blue tractor is not the red one that was asked for
            q = n + 1 + k * (1 + len(misto.COLOURS)); j = max(range(len(H)), key=lambda j: float(H[j][q].max())); i = words.index(w)
            if c[i] >= misto.SEEN and not misto.coloured(fr[j], H[j][q], [float(x.max()) for x in H[j][q + 1:q + 1 + len(misto.COLOURS)]], hue[w]): c[i] = misto.SEEN * .9; say('  jina barva:', w)
        k3 = [0, len(H) // 2, -1]; H, fr = [H[k] for k in k3], [fr[k] for k in k3]        # movement is measured from start, middle and end
        for i, w in enumerate(go, len(words)):
            w, _, way = w.partition('|'); s = misto.slid([np.maximum(y[i], y[n]) for y in H], fr, way) / 5 if way and w != 'awning' else misto.travel(H[0][i], H[-1][i], fr[0], fr[-1]); say('  pohyb:', w, round(100 * s), '%')
            if s < misto.STILL: return sum(min(x / misto.SURE, 1) for x in c) / max(1, len(c)) * (.6 + 6 * s), [w for w, x in zip(words, c) if x < misto.SEEN] + ['movement: ' + w]
        s, m = sum(min(x / misto.SURE, 1) for x in c) / max(1, len(c)), [w for w, x in zip(words, c) if x < misto.SEEN]
        if whole and words and words[0] not in m and min(misto.cut(y[0]) for y in H) > 1: say('  uriznute:', words[0]); return s * .8, m + ['whole ' + words[0]]   # a bear without a head got through as a good one
        if keep and words and words[0] not in m and (g_ := misto.grown(H[0][0], H[-1][0])) > 2.2: say('  meni velikost:', words[0], '%.1fx' % g_); return s * .8, m + ['size ' + words[0]]   # a fish grew to twice its size although nobody came nearer
        return s, m
    except Exception as ex: say('  kontrola nejde', repr(ex)[:150]); return 1., []
WHY = {}                                                                           # {missing thing: where the mistake was} of the last piece
def render(p, q, job, img, emb, words=()):
    T, V, U = p.transformer, p.vae, q.latent_upsampler; A = (T, V, U)
    w, h = job.get('w', 672), job.get('h', 384); n, fps, seed = job['frames'], job.get('fps', 24), job.get('seed', 1)
    E, M = emb['e'].to(DEV, DT), emb['m'].to(DEV); gen = lambda: torch.Generator('cpu').manual_seed(seed)
    def cond(W, H): return None if not img else [LTXVideoCondition(video=[x.resize((W, H), Image.LANCZOS) for x in im], frame_index=int(i), strength=float(s)) if isinstance(im, list) else LTXVideoCondition(image=im.resize((W, H), Image.LANCZOS), frame_index=int(i), strength=float(s)) for im, i, s in img]
    kw = dict(prompt_embeds=E, prompt_attention_mask=M, num_frames=n, frame_rate=fps, guidance_scale=1.0, image_cond_noise_scale=0.0, callback_on_step_end=step)
    souhra.on(T, n, job.get('souhra', 0.))
    with torch.no_grad():
        best = None; T_ = []; t0 = time.time(); way = list(job.get('cesta') or ['']); at = 0; ways = []; used = {0}; was = []; first = None
        for r in range(1 + (job.get('hlidat', 2) if words else 0)):
            if r:                                                                  # the model did not draw the thing from the description before: first the scene which the small AI wrote just for what is missing, else the next one
                rest = [k for k in range(1, 10) if 'e%d' % (k + 1) in emb and k not in used]; name_ = lambda k: (way + [str(j + 1) for j in range(len(way), 10)])[k]; k = next((k for k in rest if name_(k)[:4] == 'fix:' and name_(k)[4:] in was), next((k for k in rest if name_(k)[:4] != 'fix:'), None))
                if k is not None: kw.update(prompt_embeds=emb['e%d' % (k + 1)].to(DEV, DT), prompt_attention_mask=emb['m%d' % (k + 1)].to(DEV)); at = k; used.add(k); say('  zkousim jiny popis:', name_(k))
            # the rough picture is checked against the description at once; when something is missing, another one is tried and the best goes on
            prog('a', 0, faze='a', text='Hrubý obraz' if not r else 'Něco chybí, zkouším jiný náčrt'); _s[0] = time.time(); on(V, all_=A); lat = p(conditions=cond(w, h), width=w, height=h, timesteps=[1000, 993, 987, 981, 975, 909, 725], generator=torch.Generator('cpu').manual_seed(seed + 1000 * r), output_type='latent', **kw).frames
            on(V, all_=A); see = rough(V, p._denormalize_latents(lat, V.latents_mean, V.latents_std, V.config.scaling_factor) if lat.ndim == 5 else lat)
            if not words or not see: best = (1., lat, kw, see, []); break
            z, miss = watch(see, words, True); ways.append((way + [''] * 9)[at]); T_.append((100 * z, [x.replace('movement: ', '>') for x in miss])); say('  kontrola nacrtu:', round(100 * z), '%', 'chybi: ' + ', '.join(miss) if miss else 'v poradku'); first = first or (see, miss); best = (z, lat, dict(kw), see, miss) if best is None or z > best[0] else best
            if not miss or miss == was and not any('e%d' % (k + 1) in emb and k not in used for k in range(1, 10)): break   # twice the same missing and no other description left: more tries would not help
            was = miss
        WHY.clear(); thing = lambda L: [x for x in L if not x.startswith(('movement: ', 'whole ', 'size ')) and x != 'night' and not any(w[0] == '?' and w[1:].split('|')[0] == x for w in words)]
        if T_ and thing(best[4]): two = watch(best[3], words, 'all')[1]; WHY.update({x: denik.cause(x, x not in two) for x in thing(best[4])}); say('  why:', ', '.join('%s = %s' % x for x in WHY.items()))   # the video is made even so, but the diary knows where the mistake was
        if T_: denik.add('video', [w.split('|')[0] for w in words if w not in ('whole', 'size')], T_, time.time() - t0, ways if any(ways) else (), dict(WHY)); [denik.pair(best[3][len(best[3]) // 2], first[0][len(first[0]) // 2], x) for x in thing(first[1])[:1] if x not in best[4]]
        if souhra.now['seen']: say('  souhra: nejvic', round(max(souhra.now['seen']), 3), 'prumer', round(sum(souhra.now['seen']) / len(souhra.now['seen']), 3))
        lat, kw = best[1:3]; say('  zvetsuji'); on(U, V, all_=A); prog('b', 0, faze='b', text='Detaily'); up = q(latents=lat, output_type='latent', adain_factor=1.0, tone_map_compression_ratio=0.6).frames   # as the authors recommend for 0.9.8: colours of the rough picture, more detail
        _s[0] = time.time(); on(V, all_=A); lat = p(conditions=cond(2 * w, 2 * h), width=2 * w, height=2 * h, denoise_strength=0.999, timesteps=[1000, 909, 725, 421], latents=up, generator=gen(), output_type='latent', **kw).frames
        souhra.now['weight'] = 0.
        say('  dokresleno, skladam obraz'); prog('c', 0, text='Skládám obraz'); on(V, all_=A); lat = p._denormalize_latents(lat, V.latents_mean, V.latents_std, V.config.scaling_factor).to(DT)
        ts = None
        if V.config.timestep_conditioning:
            ts = torch.tensor([0.05], device=lat.device, dtype=DT); lat = 0.975 * lat + 0.025 * torch.randn(lat.shape, generator=gen()).to(lat)
        vid = V.decode(lat, ts, return_dict=False)[0]
    return ((vid[0].float().cpu().permute(1, 2, 3, 0).numpy() + 1) * 127.5).clip(0, 255).astype(np.uint8)
KEEP = 9                                                                           # frames handed over to the next part, so the motion goes on
def matched(new, old):                                                             # same colours as the end of the previous part, fading back is not needed
    a = new[:KEEP].reshape(-1, 3).astype(np.float32); b = old[-KEEP:].reshape(-1, 3).astype(np.float32); k = np.clip(b.std(0) / (a.std(0) + 1e-3), .85, 1.15); o = b.mean(0) - a.mean(0) * k
    lut = np.clip(np.arange(256)[:, None] * k + o, 0, 255).astype(np.uint8); return np.stack([lut[:, c][new[..., c]] for c in range(3)], -1)
def write(f, fps, smooth, dst, hd=False, sign=False, neat=False):                              # hd: True = Full HD, 2160 = 4K, 720 = HD; enlarged by a small model, by plain scaling when that is not possible
    import imageio_ffmpeg; short = hd if hd in (720, 2160) else 1080; size = (short * 16 // 9, short); size = size[::-1] if f.shape[1] > f.shape[2] else size; mark_ = lambda x: znacka.picture(np.ascontiguousarray(x)) if sign else x
    vf = []; few = smooth and fps <= 15                                            # 15 pictures a second become 30
    def save(to, vf, crf, mk, enc=None):
        w_ = imageio_ffmpeg.write_frames(to, (f.shape[2], f.shape[1]), fps=2 * fps if few else fps, codec=enc[1] if enc else 'libx264', macro_block_size=1, output_params=(['-vf', ','.join(vf)] if vf else []) + (enc[2:] if enc else ['-crf', str(crf)])); w_.send(None)
        for x in pohyb.doubled(f) if few else f: w_.send(np.ascontiguousarray(mk(x)).tobytes())                 # the invisible mark "made by AI"
        w_.close()
    if not hd and neat and DEV != 'cuda':                                          # no fast card: only the light sharpening, the processor manages it
        from zvuk import zvetsi; one = lambda x: (zvetsi.crisp(torch.from_numpy(np.ascontiguousarray(x)).permute(2, 0, 1)[None].float() / 255).clamp(0, 1) * 255 + .5).byte()[0].permute(1, 2, 0).numpy(); return save(dst, vf, 14, lambda x: mark_(one(x)))
    if not hd and not neat: return save(dst, vf, 14, mark_)
    if not hd: size = (f.shape[2], f.shape[1])                                     # the same size, only smooth edges and a sharper picture
    from zvuk import zvetsi; m = dst + '.maly.mp4'
    try:
        if DEV != 'cuda': raise RuntimeError('bez karty by to trvalo moc dlouho')
        prog(text='Zostřuji a zvětšuji' if hd and hd != 720 else 'Vyhlazuji hrany'); save(m, vf, 8, lambda x: x); DEV == 'cuda' and torch.cuda.empty_cache(); t = time.time(); zvetsi.film(m, dst, size, os.path.join(os.environ['HF_HOME'], 'zvetseni'), DEV, mark_); say('  zvetseno', '%dx%d' % size, round(time.time() - t), 's')
    except Exception as ex:
        if not hd: say('  smoothing failed, the picture stays as it was', repr(ex)[:200]); return save(dst, vf, 14, mark_)
        say('  zvetseni modelem se nepovedlo, zvetsuji obycejne', repr(ex)[:200]); z = '%d:%d' % size; save(dst, vf + ['scale=%s:force_original_aspect_ratio=increase:flags=lanczos,crop=%s,unsharp=5:5:0.6' % (z, z)], 14, mark_, zvetsi.codec(imageio_ffmpeg.get_ffmpeg_exe()))
    finally: os.path.exists(m) and os.remove(m)
def faces(p, q, job, g):                                                          # small faces come out blurred: each group is computed again larger by the same model and put back
    from zvuk import oblicej
    try:
        A = (p.transformer, p.vae, q.latent_upsampler); H, W = g.shape[1:3]; T = oblicej.tracks(g, os.path.join(os.environ['HF_HOME'], 'oblicej')); G = oblicej.groups(T, W, H, 2)
        if not G: return g
        say('  obliceje:', len(T), 'v', len(G), 'vyrezech'); full = 672 * 384 * job.get('mensi', 1.) * (.12 if TEST else .6); h0 = PG.get('text'); t = time.time()
        for F_, P, w, h in G:
            c = [g[i, y:y + h, x:x + w] for i, (x, y) in enumerate(P)]; k = (full * w / h) ** .5; j = dict(job, w=max(4, round(k / 32)) * 32, h=max(4, round(full / k / 32)) * 32); n = refine(p, q, j, c, job['obl'], 'Zpřesňuji obličeje'); g = oblicej.back(g, n, F_, P, w, h)
        clean(g); show(g); prog(text=h0); say('  obliceje hotove', round(time.time() - t), 's')
    except Nudity: raise
    except Exception as ex: say('  obliceje se nepovedly, zustavaji puvodni', repr(ex)[:200])
    return g
def make(p, q, job, img, embs, dst):                                               # parts are joined into scenes, scenes into the video; a cut starts again from the picture
    fps = job.get('fps', 24); parts = job.get('parts') or [job['frames']]; cuts = set(job.get('cuts') or []) | {0}; f = None; files = []; sec = 0
    part = lambda k: dst + '.%d.%03d.mp4' % (job.get('w', 672), k); st_ = sorted(cuts); skip = set()
    for k, a in enumerate(st_):                                                    # scenes finished before a restart are not computed again
        b = (st_ + [len(parts)])[k + 1]
        if not os.path.exists(part(k)): break
        files.append(part(k)); skip |= set(range(a, b)); sec += (sum(parts[a:b]) - KEEP * (b - a - 1)) / fps
    def flush():
        nonlocal f, sec
        if f is not None and job.get('lips') and job.get('wav'):                   # the character in the video says the speech
            try:
                from zvuk import lips; a = os.path.join(HERE, 'lips.wav'); open(a, 'wb').write(job['wav']); y = lips.speak(np.ascontiguousarray(f), a, fps, os.path.join(os.environ['HF_HOME'], 'oblicej'), start=sec); os.remove(a); say('  usta:', 'mluvi' if y is not None else 'nejsou videt'); f = f if y is None else y
            except Exception as ex: say('  usta nejdou', repr(ex)[:200])
        if f is not None: x = part(len(files)); write(filtr.use(f, job.get('filtr')), fps, job.get('smooth'), x + '.x.mp4', job.get('hd'), True, job.get('neat')); os.replace(x + '.x.mp4', x); files.append(x); sec += len(f) / fps; f = None
    NOTE = []; CAUSE = {}
    for i, (e, W_) in (job.get('between') or {}).items():                          # the way from one photo to another: first the picture between them (an open door...), the camera then goes to it and through it
        say('  obraz mezi fotkami'); job['last'] = dict(job.get('last') or {}); job['last'][int(i)] = Image.fromarray(render(p, q, dict(job, frames=1, seed=job.get('seed', 1) + 50), [], e, W_)[0])
    guide = {}
    for a_, b_, box in job.get('way') or []:                                       # from one photo through a door or a window into another: points of the way made of the photos themselves
        from zvuk import passage; W0_, H0_ = 2 * job.get('w', 672), 2 * job.get('h', 384); guide.update({a_ + i: g for i, g in passage.points(img[a_][0][0], job['last'][b_], box, parts[a_:b_ + 1], KEEP, (W0_, H0_)).items()}); say('  cesta otvorem', [round(x, 2) for x in box])
    for i, (e, n) in enumerate(zip(embs, parts)):
        if i in skip: continue
        W_ = [] if i in guide else (job.get('veci') or [[]] * len(parts))[i]
        prog(kus=i + 1, kusu=len(parts))
        if len(parts) > 1: say('  kus', i + 1, 'z', len(parts))
        if i in cuts: flush()
        first = img.get(i) if f is None else [([Image.fromarray(x) for x in f[-KEEP:]], 0, 1.0)]; last = (job.get('last') or {}).get(i)   # a scene can also be told how it ends
        g = render(p, q, dict(job, frames=n, cesta=((job.get('cesty') or []) + [None] * len(parts))[i], seed=job.get('seed', 1) + i), (first or []) + (guide.get(i) or ([(last, n - 1, 1.0)] if last else [])), e, W_)
        clean(g); show(g)
        if W_: miss = watch([g[k * (len(g) - 1) // 4] for k in range(5)], W_, 'all')[1]; t0_ = sec + (len(f) if f is not None else 0) / fps; miss and NOTE.append([round(t0_, 1), miss]); CAUSE.update({x: y for x, y in WHY.items() if x in miss}); say('  kontrola kusu:', 'chybi ' + ', '.join(miss) if miss else 'v poradku')
        if job.get('obl'): g = faces(p, q, job, g)
        if job.get('foto'): f = np.repeat(g[:1], int(fps), 0)                      # one picture: a second of still video for the list in the window, the picture itself is saved next to it
        elif f is None: f = g
        else:
            g = matched(g, f); t = np.linspace(0, 1, KEEP + 2)[1:-1, None, None, None]; f = np.concatenate([f[:-KEEP], (f[-KEEP:] * (1 - t) + g[:KEEP] * t).astype(np.uint8), g[KEEP:]])
    flush(); on(all_=(p.transformer, p.vae, q.latent_upsampler)); import imageio_ffmpeg
    if len(files) == 1: os.replace(files[0], dst + '.part.mp4')
    else:
        import subprocess; lst = os.path.join(HERE, 'casti.txt'); open(lst, 'w', encoding='utf-8').write(''.join("file '%s'\n" % x.replace('\\', '/').replace("'", "'\\''") for x in files))
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', dst + '.part.mp4'], check=True); [os.remove(x) for x in files]
    tr = invent(job, sec, dst + '.part.mp4'); noted(job['id'], NOTE, CAUSE)
    if job.get('wav'): a = os.path.join(HERE, 'hlas.wav'); open(a, 'wb').write(job['wav']); tr['hlas'] = a   # speech prepared by "vlastni"
    mix(dst + '.part.mp4', dst + '.zvuk.mp4', tr, sec, job.get('vol') or {}, job['id']); job.get('foto') and photo(dst + '.zvuk.mp4', dst[:-4] + '.png'); keep(job['id'], tr); os.replace(dst + '.zvuk.mp4', dst); os.remove(dst + '.part.mp4')
def photo(v, to):                                                                  # the picture out of its short video, so it has the filter, the enlarging and the invisible mark; the note "made by AI" is written into it too
    from PIL.PngImagePlugin import PngInfo; ff('-i', v, '-frames:v', '1', to + '.x.png'); i = PngInfo(); i.add_itxt('XML:com.adobe.xmp', xmp()); Image.open(to + '.x.png').convert('RGB').save(to + '.y.png', pnginfo=i); os.remove(to + '.x.png'); os.replace(to + '.y.png', to)
def ff(*a):
    import subprocess, imageio_ffmpeg; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', *a], check=True)
def child(cmd):                                                                  # a process for sounds or music; when it fails, its last words are a part of the message
    import subprocess, threading; k = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); t = threading.Timer(5400, k.kill); t.start(); last = b''
    try:
        while x := k.stdout.read1(4096): last = (last + x)[-3000:]; sys.stdout.write(x.decode('utf-8', 'replace')); sys.stdout.flush()
        if k.wait(): raise RuntimeError('code %s: ' % k.returncode + ' '.join(last.decode('utf-8', 'replace').split())[-400:])
    finally: t.cancel(); k.poll() is None and k.kill()
def invent(job, sec, vid, strict=False):                                           # sounds and music, each in its own process: if one fails, a new video still gets finished; an edit (strict) fails as a whole
    tr = {}; S = str(job.get('seed', 1))
    if job.get('sfx'):
        say('  vymyslim zvuky (poprve se stahuje asi 6 GB)'); prog(text='Vymýšlím zvuky (poprvé se stahuje asi 6 GB)', pct=.97 if not strict else .3); a = os.path.join(HERE, 'ruchy.wav')
        try: child([sys.executable] + ([os.path.join(HERE, 'zvuk', 'moss.py')] if job.get('sfxm') == 'moss' else [os.path.join(HERE, 'zvuk', 'zvuk.py'), vid]) + [a, '%.3f' % sec, S, job['sfx']]); tr['ruchy'] = a
        except Exception as ex:
            if strict: raise
            say('  zvuky se nepovedly, video bude bez nich:', str(ex)[-400:])
    if job.get('music'):
        say('  skladam hudbu (poprve se stahuje asi 11 GB)'); prog(text='Skládám hudbu (poprvé se stahuje asi 11 GB)', pct=.98 if not strict else .6); a = os.path.join(HERE, 'hudba.wav')
        try: child([sys.executable, os.path.join(HERE, 'zvuk', 'hudba.py'), a, '%.3f' % sec, S, job['music']]); tr['hudba'] = a
        except Exception as ex:
            if strict: raise
            say('  hudba se nepovedla, video bude bez ni:', str(ex)[-400:])
    return tr
xmp, mark = znacka.xmp, znacka.mark
def mix(src, dst, tr, sec, vol, name, kind='trainedAlgorithmicMedia'):             # the picture is only copied; the comment tells the window later that the video is ours
    t = 'hlas' in tr and vol.get('hlas', 100) > 0; F = dict(hlas='1', puvodni='1', ruchy='0.45,loudnorm=I=-26:TP=-6,aresample=44100' if t else '1,loudnorm=I=-18:TP=-2,aresample=44100', hudba='1,loudnorm=I=%d:TP=-3,aresample=44100' % (-27 if t else -20))
    made = any(k != 'puvodni' and vol.get(k, 100) > 0 for k in tr); tr = [(p, F[k], vol.get(k, 100) / 100) for k, p in tr.items() if vol.get(k, 100) > 0]
    if not kind and made: kind = 'compositeWithTrainedAlgorithmicMedia'            # somebody's own video: it says AI only when there is something from AI in it
    end = ['-c:v', 'copy', '-metadata', 'comment=OpenOars ' + name, *(['-metadata', 'description=' + ('AI-generated video' if kind.startswith('trained') else 'Contains AI-generated parts') + ' (OpenOars)'] if kind else []), '-movflags', '+faststart', '-t', '%.3f' % sec, dst]
    if not tr: ff('-i', src, '-map', '0:v', *end); return kind and mark(dst, kind)
    fl = ';'.join('[%d:a]aresample=44100,volume=%s,volume=%.2f,apad[a%d]' % (i + 1, f, v, i) for i, (_, f, v) in enumerate(tr)) + ';' + ''.join('[a%d]' % i for i in range(len(tr))) + 'amix=inputs=%d:normalize=0,alimiter=limit=0.95[o]' % len(tr)
    w = os.path.join(HERE, 'smes.wav'); ff('-i', src, *sum((['-i', p] for p, _, _ in tr), []), '-filter_complex', fl, '-map', '[o]', '-ar', '44100', '-c:a', 'pcm_s16le', '-t', '%.3f' % sec, w); made and znacka.sound_file(w)
    ff('-i', src, '-i', w, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '160k', *end); os.remove(w); kind and mark(dst, kind)
def noted(name, L, why=None):                                                                # what the check did not find, for the page of the finished video
    f = os.path.join(HERE, 'zdroje', name, 'info.json')
    try:
        i = json.load(open(f, encoding='utf-8')); i['chybi'] = L; i['why'] = why or {}; open(f + '.x', 'w', encoding='utf-8').write(json.dumps(i, ensure_ascii=False)); os.replace(f + '.x', f)
    except Exception as ex: print('noted', repr(ex))
def keep(name, tr):                                                                # separate speech, music and sounds stay in engine/zdroje, so the sound can be changed later without computing the picture
    try:
        d = os.path.join(HERE, 'zdroje', name); os.makedirs(d, exist_ok=True)
        for k, p in tr.items(): ff('-i', p, '-sample_fmt', 's16', os.path.join(d, k + '.flac'))
    except Exception as ex: say('  stopy se neulozily', repr(ex)[:150])
def refine(p, q, job, fr, emb, name=None):                                               # the same picture computed again in more detail: shape and movement stay
    T, V, U = p.transformer, p.vae, q.latent_upsampler; A = (T, V, U); w, h, n = 2 * job['w'], 2 * job['h'], len(fr); V.use_framewise_encoding = True
    with torch.no_grad():
        prog('c' if name else 'a', 0, faze='b', text=name or 'Čtu opravované místo'); on(V, all_=A); x = torch.from_numpy(np.stack([np.asarray(Image.fromarray(y).resize((w, h), Image.LANCZOS)) for y in fr])).permute(3, 0, 1, 2)[None].to(DEV, DT) / 127.5 - 1
        lat = V.encode(x).latent_dist.mode(); del x; lat = p._normalize_latents(lat.float(), V.latents_mean, V.latents_std, V.config.scaling_factor); prog('c' if name else 'b', 0, text=name or 'Opravuji místo'); _s[0] = time.time()
        lat = p(width=w, height=h, denoise_strength=0.999, timesteps=[725, 421] if name else [909, 725, 421], latents=lat, generator=torch.Generator('cpu').manual_seed(job.get('seed', 1)), output_type='latent', prompt_embeds=emb['e'].to(DEV, DT), prompt_attention_mask=emb['m'].to(DEV), num_frames=n, frame_rate=15, guidance_scale=1.0, callback_on_step_end=step).frames
        prog('c', 0, text=name or 'Skládám obraz'); on(V, all_=A); lat = p._denormalize_latents(lat, V.latents_mean, V.latents_std, V.config.scaling_factor).to(DT); ts = None
        if V.config.timestep_conditioning: ts = torch.tensor([0.05], device=lat.device, dtype=DT); lat = 0.975 * lat + 0.025 * torch.randn(lat.shape, generator=torch.Generator('cpu').manual_seed(1)).to(lat)
        vid = V.decode(lat, ts, return_dict=False)[0]
    return ((vid[0].float().cpu().permute(1, 2, 3, 0).numpy() + 1) * 127.5).clip(0, 255).astype(np.uint8)
def inpaint(p, q, job, fr, where, emb, known=0, draft=False):                                   # only the marked pieces of the picture are invented again, everything else is given to the model as finished; where = [piece of time, height, width] True/False
    T, V, U = p.transformer, p.vae, q.latent_upsampler; A = (T, V, U); w, h, n = 2 * job['w'], 2 * job['h'], len(fr); V.use_framewise_encoding = True; gen = torch.Generator('cpu').manual_seed(job.get('seed', 1)); _s[0] = time.time()
    with torch.no_grad():
        on(V, all_=A); x = torch.from_numpy(np.stack(fr)).permute(3, 0, 1, 2)[None].to(DEV, DT) / 127.5 - 1; l0 = p._normalize_latents(V.encode(x).latent_dist.mode().float(), V.latents_mean, V.latents_std, V.config.scaling_factor); del x
        _, c, F_, H, W = l0.shape; pack = lambda y: y.permute(0, 2, 3, 4, 1).reshape(1, -1, c); k = torch.from_numpy(where[:F_].copy()).float(); k[:known] = 0; k = k.reshape(1, -1, 1).to(DEV)
        S = [.909, .725, .421, 0.] if draft else [1., .993, .987, .981, .975, .909, .725, .421, 0.]   # a finished draft only gets its detail
        X = pack(l0) * (1 - k) + (pack(torch.randn(l0.shape, generator=gen).to(l0)) * S[0] + pack(l0) * (1 - S[0])) * k; G = torch.stack(torch.meshgrid(torch.arange(F_), torch.arange(H), torch.arange(W), indexing='ij')).reshape(3, -1)[None].float().to(DEV); G = torch.stack([(G[:, 0] * 8 - 7).clamp(min=0) / 15, G[:, 1] * 32, G[:, 2] * 32], 1)
        E, M = emb['e'].to(DEV, DT), emb['m'].to(DEV); on(T, all_=A, tokens=X.shape[1]); PG['faze'] = 'z'
        for i, (a, b) in enumerate(zip(S, S[1:])):
            o = T(hidden_states=X.to(DT), encoder_hidden_states=E, timestep=k[..., 0] * a * 1000, encoder_attention_mask=M, video_coords=G, return_dict=False)[0].float(); X = X + (b - a) * o * k
            m_ = time.time(); say('  krok', i + 1, round(m_ - _s[0], 1), 's, volno', free(), 'GB'); _s[0] = m_; PG['pct'] = round((PG['kus'] - 1 + (i + 1) / len(S)) / PG['kusu'] * .9, 3); prog()
        on(V, all_=A); lat = p._denormalize_latents(X.reshape(1, F_, H, W, c).permute(0, 4, 1, 2, 3), V.latents_mean, V.latents_std, V.config.scaling_factor).to(DT); vid = V.decode(lat, torch.tensor([.05], device=DEV, dtype=DT) if V.config.timestep_conditioning else None, return_dict=False)[0]
    return ((vid[0].float().cpu().permute(1, 2, 3, 0).numpy() + 1) * 127.5).clip(0, 255).astype(np.uint8)
def change(p, q, job, src, dst):                                                   # something is added, changed or removed at the place found by a word or marked by hand; the rest of the picture stays
    import imageio_ffmpeg, cv2; from zvuk import misto; e = job['fix']; g = imageio_ffmpeg.read_frames(src); I = next(g); g.close(); W, H = I['size']; F = 30; A, B = round(e['od'] * F), round(e['do'] * F)
    z = min(1., (1344 * 768 * job.get('mensi', 1.) * (.25 if TEST else 1) / W / H) ** .5); w, h = [max(4, round(x * z / 64)) * 64 for x in (W, H)]; j = dict(job, w=w // 2, h=h // 2); say('  zmena mista', e['slovo'] or 'oznacene', w, 'x', h)
    prog('a', 0, text='Hledám místo v obraze', kus=1, kusu=1); old = list(read(src, (w, h), ['-ss', '%.3f' % (A / F), '-t', '%.3f' % ((B - A) / F)], ['-vf', 'scale=%d:%d:flags=lanczos,fps=15' % (w, h)])); R = len(old); N = max(25, -(-(R - 1) // 8) * 8 + 1); old += [old[-1]] * (N - R)
    if e['slovo']:
        L = np.stack(misto.maps(old[::8], e['slovo'])); top = float(L.max())
        if top < misto.SEEN: raise Nejde('Tohle místo jsem v obraze nenašel.')
        L = L / top; Q = np.pad(L, ((1, 1), (0, 0), (0, 0)), 'edge'); L = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    else: x, y, a, b = e['box']; one = np.zeros((352, 352), np.float32); one[int(y * 352):int((y + b) * 352) + 1, int(x * 352):int((x + a) * 352) + 1] = 1; L = np.stack([one] * len(old[::8]))
    grow = np.ones((25, 25) if e['pryc'] else (11, 11), np.uint8); L = np.stack([cv2.dilate((y > .4).astype(np.float32), grow) for y in L]); D = np.stack([L[max(0, i - 1):i + 1].max(0) for i in range(len(L))])   # a piece of time covers 8 pictures
    D = np.stack([cv2.resize(cv2.dilate(y, np.ones((15, 15), np.uint8)), (w // 32, h // 32), interpolation=cv2.INTER_AREA) > .25 for y in D]); say('  meni se', round(100 * float(D.mean())), '% obrazu')
    soft = [cv2.GaussianBlur(cv2.resize(y, (w, h)), (0, 0), max(2, w / 160)) for y in L]
    def at_(i): a = min(i / 8, len(soft) - 1.); k = int(a); return soft[k] * (1 - a + k) + soft[min(k + 1, len(soft) - 1)] * (a - k)
    parts = []; a = 0
    while a < N - KEEP or not parts: n = min(89, N - a); parts.append((a, n)); a += n - KEEP if n == 89 else n
    KS = [R // 6, R // 2, R - 1]; full = re.sub(r'^(?:the|an?|some) ', '', e['co']); WS = [full.split()[-1] if full else e['slovo']] + [x for x in e.get('znam') or []] + [full or e['slovo']]; before = None   # asked step by step: is there a tree? is it a tall spruce?
    def grade(v):                                                                  # what share of the place shows the wanted thing (or no longer the removed one), less what should not have got there (a second house in the sky)
        nonlocal before
        if before is None: before = misto.look([old[i] for i in KS], WS)
        Z = []
        for i, x, y in zip(KS, before, misto.look([v[i] for i in KS], WS)): m = soft_[i // 8] > .5; m = m if m.any() else np.ones_like(m); c = (y[0] > .4)[m].mean(); alien = max([float((y[u] > .4)[m].mean() - (x[u] > .4)[m].mean()) for u in range(1, len(WS) - 1)] + [0.]); right = 1. if float(y[-1][m].max()) >= misto.SEEN else .4; Z.append((min(1., c * (1 if e['slovo'] else 2)) * right if e['co'] else 1 - c) - alien)
        return float(np.mean(Z))
    soft_ = [cv2.resize(y, (352, 352)) for y in soft]; ask = bool(e['co'] or e['slovo']); T_ = []; t0 = time.time()
    def draw(base, size, seed, draft=False):                                       # the whole length at one size; the next piece starts from the finished end of the one before
        W_, H_ = size; new = list(base); C = D if size == (w, h) else D.reshape(len(D), H_ // 32, 2, W_ // 32, 2).any((2, 4)); src_ = small if size != (w, h) else old
        for i, (a, n) in enumerate(parts):
            prog(kus=i + 1, kusu=len(parts), text='Zpřesňuji změnu' if draft else 'Zkouším změnu v malém'); g = inpaint(p, q, dict(j, w=W_ // 2, h=H_ // 2, seed=seed), new[a:a + n], C[a // 8:a // 8 + (n - 1) // 8 + 1], e['emb'], 2 if i else 0, draft)
            for u in range(KEEP if i else 0, n): m = cv2.resize(at_(a + u), (W_, H_))[..., None]; new[a + u] = (src_[a + u] * (1 - m) + g[u] * m).round().astype(np.uint8)
        return new
    small = [cv2.resize(x, (w // 2, h // 2), interpolation=cv2.INTER_AREA) for x in old]; best = None
    for r in range(5 if ask else 1):                                               # tried small first, where the model draws whole things best and a try is quick; only a good one is computed large
        d = draw(small, (w // 2, h // 2), job.get('seed', 1) + 1000 * r)
        if not ask: best = (1., d); break
        z = grade(d); T_.append((100 * z, [] if z >= .3 else [e['co'] or 'bez: ' + e['slovo']])); say('  kontrola zmeny:', e['co'] or 'bez: ' + e['slovo'], round(100 * z), '%'); best = (z, d) if best is None or z > best[0] else best
        if z >= .3: break
    if T_: denik.add('zmena' if e['co'] else 'odstraneni', [e['co'] or e['slovo']], T_, time.time() - t0)
    if best[0] < 0: raise Nejde('Změna se nepovedla ani na pátý pokus, video zůstalo beze změny. Zkus ji napsat jinak nebo označ jiné místo.')   # a spoiled picture helps nobody
    big = [(o * (1 - at_(i)[..., None]) + cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC) * at_(i)[..., None]).round().astype(np.uint8) for i, (o, d) in enumerate(zip(old, best[1]))]
    best = (best[0], draw(big, (w, h), job.get('seed', 1), True))
    new = np.stack(best[1][:R]); clean(new); show(new); on(all_=(p.transformer, p.vae, q.latent_upsampler)); m = HERE + '/vyrez.mp4'; prog(text='Skládám obraz'); write(new, 15, True, m)
    it = read(m, (W, H), [], ['-vf', 'scale=%d:%d:flags=lanczos,fps=%d' % (W, H, F)]); o = imageio_ffmpeg.write_frames(dst, (W, H), fps=F, codec='libx264', macro_block_size=1, output_params=['-crf', '14']); o.send(None); last = None
    for i, f in enumerate(read(src, (W, H), [], ['-vf', 'fps=%d' % F])):
        if A <= i < B:
            last = next(it, last)
            if last is not None: a_ = cv2.resize(at_((i - A) / 2), (W, H)); k = a_[..., None]; f = (f * (1 - k) + last * k).round().astype(np.uint8); f = znacka.picture(np.ascontiguousarray(f), a_)
        o.send(np.ascontiguousarray(f).tobytes())
    o.close(); os.remove(m)
def read(src, size, *a):                                                           # frames of a video one by one
    import subprocess, imageio_ffmpeg; W, H = size
    k = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', *a[0], '-i', src, *a[1], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL)
    while True:
        b = k.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    k.wait()
def fix(p, q, job, src, dst):                                                      # one place of the video is cut out, computed at full size and put back with soft edges
    import imageio_ffmpeg; e = job['fix']; g = imageio_ffmpeg.read_frames(src); I = next(g); g.close(); W, H = I['size']; F = 30
    x, y, w, h = e['box']; x, y = int(x * W) // 2 * 2, int(y * H) // 2 * 2; w, h = min(W - x, max(32, int(w * W) // 2 * 2)), min(H - y, max(32, int(h * H) // 2 * 2)); full = 672 * 384 * job.get('mensi', 1.) * (.2 if TEST else 1)
    j = dict(job, w=max(8, round((full * w / h) ** .5 / 32)) * 32, h=max(8, round((full * h / w) ** .5 / 32)) * 32); crop = 'crop=%d:%d:%d:%d' % (w, h, x, y); say('  oprava mista', w, 'x', h, '->', 2 * j['w'], 'x', 2 * j['h'])
    A, B, whole = round(e['od'] * F), round(e['do'] * F), e['cele']; box = (x, y, w, h); T = None; lo = A; fa = fb = not whole   # fa, fb: fade in and out
    if e['znovu']:                                                                 # the new picture has to travel with the thing it belongs to
        prog('a', 0, text='Sleduji pohyb'); ref = round(e['vzor'] * F); lo = min(A, ref); T, c1, c2 = pohyb.follow(itertools.islice(read(src, (W, H), [], ['-vf', 'fps=%d' % F]), lo, max(B, ref + 1)), ref - lo, box); B = min(B, lo + len(T))
        if lo + c1 > A: A = lo + c1; fa = whole = False                            # a cut to another scene: the place ends there
        if lo + c2 + 1 < B: B = lo + c2 + 1; fb = whole = False
        far = pohyb.moved(T[A - lo:B - lo], box) if B > A else 0; say('  pohyb mista', round(far), 'bodu')
        if far < 2: T = None
    if T: old = [pohyb.cut_out(f, T[A - lo + 2 * i], box) for i, f in enumerate(itertools.islice(read(src, (W, H), [], ['-vf', 'fps=%d' % F]), A, B, 2))]
    else: old = list(read(src, (w, h), ['-ss', '%.3f' % (A / F), '-t', '%.3f' % ((B - A) / F)], ['-vf', crop + ',fps=15']))
    old += [old[-1]] * max(0, 25 - len(old)); N = len(old); parts = []; a = 0
    if e['znovu']:
        n = min(89, -(-(N - 1) // 8) * 8 + 1); r = next(read(src, (w, h), ['-ss', '%.3f' % e['vzor']], ['-vf', crop, '-frames:v', '1'])); r = Image.fromarray(r); prog(kus=1, kusu=1)
        new = render(p, q, dict(j, frames=n, fps=15), [(r, 0, 1.0), (r, n - 1, 1.0)] if e['drzet'] else [(r, 0, 1.0)], e['emb'])
    else:
        while a < N - KEEP or not parts: n = 89 if N - a > 89 else max(25, -(-(N - a - 1) // 8) * 8 + 1); parts.append((a, n)); a += n - KEEP
        new = None
        for i, (a, n) in enumerate(parts):
            prog(kus=i + 1, kusu=len(parts)); c = old[a:a + n]; c += [c[-1]] * (n - len(c)); g = refine(p, q, j, c, e['emb']); t = np.linspace(0, 1, KEEP + 2)[1:-1, None, None, None]
            new = g if new is None else np.concatenate([new[:-KEEP], (new[-KEEP:] * (1 - t) + g[:KEEP] * t).astype(np.uint8), g[KEEP:]])
    new = new[:N]; clean(new); show(new); on(all_=(p.transformer, p.vae, q.latent_upsampler)); m = HERE + '/vyrez.mp4'; write(new, 15, True, m)
    b = max(6, int(min(w, h) * .12)); ex, ey = [np.minimum(np.where(bool(l_), np.arange(n_) / b, 1), np.where(bool(r_), (n_ - 1 - np.arange(n_)) / b, 1)).clip(0, 1) for n_, l_, r_ in ((w, T or x > 0, T or x + w < W), (h, T or y > 0, T or y + h < H))]; M = np.minimum(ey[:, None], ex[None]).astype(np.float32); M = M * M * (3 - 2 * M)
    ring = M < .999; ring = ring if ring.sum() > 200 else np.ones_like(ring); small = lambda f: np.asarray(Image.fromarray(f).resize((w, h), Image.LANCZOS))   # colours follow the edge, which touches the untouched picture
    s_ = np.linspace(0, N - 1, 5).astype(int); o_, n_ = np.concatenate([old[i][ring] for i in s_]).astype(np.float32), np.concatenate([small(new[i])[ring] for i in s_]).astype(np.float32); k = np.clip(o_.std(0) / (n_.std(0) + 1e-3), .85, 1.15); lut = np.clip(np.arange(256)[:, None] * k + o_.mean(0) - n_.mean(0) * k, 0, 255).astype(np.float32)
    it = read(m, (w, h), [], ['-vf', 'scale=%d:%d:flags=lanczos,fps=%d' % (w, h, F)]); o = imageio_ffmpeg.write_frames(dst, (W, H), fps=F, codec='libx264', macro_block_size=1, output_params=['-crf', '14']); o.send(None); last = None; end = 10 ** 9 if whole else B; seat = pohyb.Seat(w, h) if e['znovu'] else None; I_ = np.eye(3)
    for i, f in enumerate(read(src, (W, H), [], ['-vf', 'fps=%d' % F])):
        if A <= i < end:
            last = next(it, last)
            if last is not None:
                t = min(1., (i - A + 1) / 8 if fa else 1., (B - i) / 8 if fb else 1.); f = f.copy(); P_ = T[min(i - lo, len(T) - 1)] if T else I_; z = np.stack([lut[:, u][last[..., u]] for u in range(3)], -1).round().astype(np.uint8)
                if seat: z = seat(z, pohyb.cut_out(f, P_, box))
                q_ = pohyb.put_back(f, z, M * np.float32(t), P_, box)
                if q_: x0, y0, a_ = q_; hh, ww = a_.shape; f[y0:y0 + hh, x0:x0 + ww] = znacka.picture(f[y0:y0 + hh, x0:x0 + ww].copy(), a_, (x0, y0), (W, H))
        o.send(np.ascontiguousarray(f).tobytes())
    o.close(); os.remove(m)
def edit(job, dst, p=None, q=None):                                                                # change of a finished video: cut the ends, replace or mute speech, music and sounds
    e = job['edit']; a, sec, v = e['od'], e['do'] - e['od'], dst + '.part.mp4'; prog(text='Upravuji video', pct=.1); cut = ['-ss', '%.3f' % a, '-t', '%.3f' % sec]
    if e['copy']: ff('-i', e['src'], '-map', '0:v:0', '-c', 'copy', v)
    else: ff(*cut, '-i', e['src'], '-map', '0:v:0', '-vf', 'crop=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', v)
    if job.get('fix'):
        for z in (1., .7, .45):                                                    # smaller when the card has not enough memory
            try: (change if job['fix'].get('zmena') else fix)(p, q, dict(job, mensi=z), v, dst + '.oprava.mp4'); break
            except torch.OutOfMemoryError: say('  nevejde se, zkousim mensi')
            empty(p, q)
        else: raise RuntimeError('nevejde se do pameti')
        os.replace(dst + '.oprava.mp4', v)
    tr = {}
    for k, y in e['keep'].items(): o = os.path.join(HERE, k + '.wav'); ff(*cut, '-i', y, '-vn', '-ar', '44100', o); tr[k] = o
    tr.update(invent(job, sec, v, True)); prog(text='Upravuji video', pct=.9)
    if job.get('wav'): o = os.path.join(HERE, 'hlas.wav'); open(o, 'wb').write(job['wav']); tr['hlas'] = o
    mix(v, dst + '.zvuk.mp4', tr, sec, job.get('vol') or {}, job['id'], '' if e.get('cizi') else 'trainedAlgorithmicMedia'); keep(job['id'], tr); os.path.exists(e['src'][:-4] + '.png') and photo(dst + '.zvuk.mp4', dst[:-4] + '.png'); os.replace(dst + '.zvuk.mp4', dst); os.remove(v)   # a picture stays a picture
def equip(T, j):                                                                   # add-ons and fine settings of this job; the ones of the job before are taken off
    doplnky.off(T); m = doplnky.DIMS.get(T.config.num_attention_heads * T.config.attention_head_dim, ''); home = os.path.join(ROOT, 'doplnky')
    L = [(os.path.join(home, os.path.basename(f)), min(1.5, max(0., float(s)))) for f, s in j.get('lora') or []]; L = [x for x in L if os.path.exists(x[0])]
    try:
        if L: say('  doplnky:', ', '.join(os.path.basename(f) for f, _ in L), '-', doplnky.add(T, L), 'vrstev')
    except doplnky.Bad as x: raise RuntimeError(str(x)) from x
    doplnky.tune(T, m, j.get('tahla'))
_night = {}
def night(p, q):                                                                   # one step of night learning when the user has switched it on; a new job waits at most for its end
    import cv2; from zvuk import noc
    try: on_ = json.load(open(os.path.join(HERE, 'nastaveni.json'), encoding='utf-8'))
    except (OSError, ValueError): on_ = {}
    if not on_.get('noc') or not os.path.exists(noc.EMB) or _night.get('bad', 0) > 2: return False
    try:
        from safetensors.torch import load_file
        if p is None: prog(text='Noční učení: načítám model'); p, q = load()
        _night['p'] = (p, q); T, V = p.transformer, p.vae; A = (T, V, q.latent_upsampler); m = doplnky.DIMS.get(T.config.num_attention_heads * T.config.attention_head_dim, ''); E = _night.setdefault('e', load_file(noc.EMB)); K = {s: i for i, (s, _) in enumerate(noc.ideas())}
        def marks(Z, I, salt=0, each=False):
            S = []; W, H = (320, 192) if TEST else (672, 384)
            with torch.no_grad():
                for z in Z:
                    doplnky.off(T); doplnky.tune(T, m, own=z); L = []
                    for s, _ in I: i = K[s]; x = p(prompt_embeds=E['e%d' % i].to(DEV, DT), prompt_attention_mask=E['m%d' % i].to(DEV), width=W, height=H, num_frames=1, frame_rate=15, guidance_scale=1.0, timesteps=[1000, 993, 987, 981, 975, 909, 725], generator=torch.Generator('cpu').manual_seed(7 + i + salt), output_type='latent').frames; L.append(p._denormalize_latents(x, V.latents_mean, V.latents_std, V.config.scaling_factor).to(DT))
                    S.append(L)
                on(V, all_=A); ts = torch.tensor([.05], device=DEV, dtype=DT) if V.config.timestep_conditioning else None; o = []; marks.look = []
                for L in S: F_ = [((V.decode(x, ts, return_dict=False)[0][0, :, 0].float().cpu().permute(1, 2, 0).numpy() + 1) * 127.5).clip(0, 255).astype(np.uint8) for x in L]; R = [watch([f], w)[0] for f, (_, w) in zip(F_, I)]; G_ = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in F_]; marks.look.append((float(np.mean([cv2.Laplacian(g, cv2.CV_64F).var() for g in G_])), float(np.mean([g.std() for g in G_])))); o.append(R if each else sum(R) / len(R))
            return o
        if on_.get('pomoc') and noc.common(m, marks, say): prog(text='Noční učení: společný test'); _night['bad'] = 0; return True
        if on_.get('posilat') and not _night.get('poslano'): from zvuk import poznatky; _night['poslano'] = 1; say('  spolecny test odeslan:', poznatky.post())   # tried once after every start
        s = noc.turn(m, marks, say); prog(text='Noční učení', noc=s['n']); _night['bad'] = 0
    except Exception as ex: _night['bad'] = _night.get('bad', 0) + 1; say('  nocni uceni se nepovedlo', repr(ex)[:200])
    finally:
        if p is not None: doplnky.off(p.transformer); on(all_=(p.transformer, p.vae, q.latent_upsampler))
    return True
def measure(j, t, w, h, W0, H0):                                                   # minutes for one part of the best size: the window uses it for its estimate
    if j['id'].startswith('vlastni') and not j.get('edit') and not j.get('sfx') and not j.get('music') and not j.get('foto') and w == W0:
        f = os.path.join(HERE, 'rychlost.json'); m = (time.time() - t) / 60 / max(len(j.get('parts') or [1]), 1) / {320: .2, 448: .45, 544: .7}.get(max(w, h), 1.)
        try: m = .5 * m + .5 * json.load(open(f))['min']
        except Exception: pass
        json.dump({'min': round(m, 2)}, open(f, 'w'))
def tidy():                                                                        # jobs with all results are thrown away, so that a deleted video is never made again
    for z in os.listdir(IN):
        if not z.endswith('.zip'): continue
        try:
            with zipfile.ZipFile(os.path.join(IN, z)) as Z: I = [''.join(c for c in j['id'] if c.isalnum() or c in '_-') for j in json.loads(Z.read('ulohy.json'))]
            if all(os.path.exists(os.path.join(OUT, i + '.mp4')) or os.path.exists(os.path.join(OUT, i + '.mp4.chyba')) for i in I): os.remove(os.path.join(IN, z))
        except Exception: pass
def main():
    from safetensors.torch import load as st
    import socket; L = socket.socket()                                            # one worker only; also tells "vlastni" that the card is in service
    try: L.bind(('127.0.0.1', 47831)); L.listen(5)
    except OSError: print('The port 47831 is taken: OpenOars already runs in another window, or another program uses it.', flush=True); sys.exit(1)   # never go on without the port, the window could not stop the work
    import threading
    def ear():
        while True:
            try:
                c = L.accept()[0]; c.settimeout(.5)
                if c.recv(4) == b'STOP':
                    say('ZASTAVENO z okna')
                    try:                                                           # music and sounds run in their own processes
                        import psutil; [x.kill() for x in psutil.Process().children(recursive=True)]
                    except Exception: pass
                    os._exit(7)
            except OSError: pass
            finally: c.close()
    threading.Thread(target=ear, daemon=True).start()
    open(os.path.join(OUT, 'stav.txt'), 'w').close(); PG.clear(); p = q = None; told = False
    while True:
        work = []; tidy()
        for z in sorted(x for x in os.listdir(IN) if x.endswith('.zip')):
            try:
                with zipfile.ZipFile(os.path.join(IN, z)) as Z:
                    for j in json.loads(Z.read('ulohy.json')):
                        name = ''.join(c for c in j['id'] if c.isalnum() or c in '_-'); d = os.path.join(OUT, name + '.mp4')
                        if not os.path.exists(d) and not os.path.exists(d + '.chyba'): work.append((z, j, name, d))
            except Exception: pass                                                 # still being copied
        fresh()
        if not work:
            if os.path.exists(os.path.join(IN, 'KONEC')): os.remove(os.path.join(IN, 'KONEC')); say('KONEC'); os._exit(7)   # an empty file KONEC in the folder ulohy: no more work, the card is let go
            if not told: say('CEKAM na dalsi ulohy'); told = True; PG.clear(); prog(text='Čekám na práci')
            if TEST: return
            if night(p, q): p, q = _night['p']; continue
            time.sleep(4); continue
        told = False; z, j, name, d = work[0]
        if p is not None and not TEST and pamet.large(VR) != (p.transformer.config.num_attention_heads * p.transformer.config.attention_head_dim == 4096): raise Reload()   # the user has chosen the other model
        if p is None and (not j.get('edit') or j.get('fix')): prog(text='Načítám model (poprvé se stahuje, chvíli to trvá)'); kontrola.load(); p, q = load()   # editing does not need the video model
        t = time.time(); say('Delam', name, '- zbyva', len(work)); PG.clear(); prog(jmeno=name, od=t, pct=0, fronta=len(work) - 1, text='Připravuji')
        try:
            if j.get('edit'):
                with zipfile.ZipFile(os.path.join(IN, z)) as Z: j = dict(j, wav=Z.read(j['voice'])) if j.get('voice') else j; j = dict(j, fix=dict(j['fix'], emb=st(Z.read('a0.emb')))) if j.get('fix') else j
                p and equip(p.transformer, j); edit(j, d, p, q); say('HOTOVO', name, round(time.time() - t), 's'); prog(pct=1, text='Hotovo'); continue
            with zipfile.ZipFile(os.path.join(IN, z)) as Z:
                pic = lambda a: Image.open(io.BytesIO(Z.read(a))).convert('RGB'); im = {int(k): [(pic(a), 0, 1.0)] for k, a in j['shots'].items()} if 'shots' in j else dict.fromkeys(set(j.get('cuts') or []) | {0}, [(pic(a), i, s) for a, i, s in j['images']]); j = dict(j, last={int(k): pic(a) for k, a in (j.get('ends') or {}).items()}, between={k: (st(Z.read(a)), w) for k, (a, w) in (j.get('between') or {}).items()}); e = [st(Z.read(x)) for x in (j['emb'] if isinstance(j['emb'], list) else [j['emb']])]; j = dict(j, wav=Z.read(j['voice'])) if j.get('voice') else j; j = dict(j, obl=st(Z.read(j['obl']))) if j.get('obl') else j
            pamet.extra[0] = 0.; equip(p.transformer, j); W0, H0 = j.get('w', 672), j.get('h', 384)
            for w_, h_ in [(W0, H0)] + [(b, a) if H0 > W0 else (a, b) for a, b in ((608, 352), (544, 320), (480, 256)) if a < max(W0, H0)]:
                again = True
                while again:
                    try: make(p, q, dict(j, w=w_, h=h_), im, e, d); break
                    except torch.OutOfMemoryError: again = pamet.more(); say('  nevejde se', 2 * w_, 'x', 2 * h_, '- zkousim', 'mene modelu na karte' if again else 'mensi')
                    empty(p, q)
                else: continue
                break
            else: raise RuntimeError('nevejde se do pameti')
            say('HOTOVO', name, round(time.time() - t), 's'); measure(j, t, w_, h_, W0, H0); prog(pct=1, text='Hotovo')
        except Reload: raise
        except Exception as ex:
            open(d + '.chyba', 'w', encoding='utf-8').write(traceback.format_exc()); say('CHYBA', name, repr(ex)[:300]); prog(text='Nepovedlo se: ' + repr(ex)[:120], pct=0)
            if DEV == 'cuda': torch.cuda.empty_cache()
try: main()
except Reload: say('Nova verze programu, spoustim znovu')
