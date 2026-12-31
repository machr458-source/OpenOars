# FLUX.2 [klein] 4B (Black Forest Labs, Apache-2.0, commercial use allowed) in the small 4 bit form (5.1 GB together with its text model; 8 bit had 8.6 GB): draws one picture from a description, and with up to four pictures as patterns it keeps the same character in another place.
# usage: kresba.py in.json       in = [{popis (English), predlohy [png], seed, w, h, out (.png)}]; patterns are only pictures drawn by this program, see own()
import os, sys, json, time, gc, threading
def guard(n):                                                                      # the drawing ends together with the window, also when the window crashed
    import psutil
    while psutil.pid_exists(n): time.sleep(2)
    os._exit(3)
if os.environ.get('OO_OKNO'): threading.Thread(target=guard, args=(int(os.environ['OO_OKNO']),), daemon=True).start()
H = os.path.dirname(os.path.abspath(__file__)); sys.path[0] = os.path.dirname(H); os.environ['USE_HUB_KERNELS'] = 'NO'
import numpy as np, torch; from huggingface_hub import hf_hub_download; from zvuk.verze import at
B, F, T = 'black-forest-labs/FLUX.2-klein-4B', 'unsloth/FLUX.2-klein-4B-GGUF', 'Qwen/Qwen3-4B-GGUF'
Q = os.environ.get('OO_FLUX') or 'Q4_K_M'                                          # another form only for comparing, for example Q8_0
NEED = [(B, ['transformer/config.json', 'vae/config.json', 'vae/diffusion_pytorch_model.safetensors', 'scheduler/scheduler_config.json', 'text_encoder/config.json', 'tokenizer/tokenizer.json', 'tokenizer/tokenizer_config.json', 'tokenizer/chat_template.jinja']), (F, ['flux-2-klein-4b-%s.gguf' % Q]), (T, ['Qwen3-4B-%s.gguf' % Q])]
def quick():                                                                       # can this processor count with 16 bit numbers directly? An ordinary one is about 10 times slower with them than with 32 bit ones
    try: return not os.environ.get('OO_SLOW') and torch.cpu._is_avx512_bf16_supported()
    except Exception: return False
def step(x): print('podil %.3f' % x, flush=True)                                   # how much is done, the window shows it
GB = torch.cuda.get_device_properties(0).total_memory / 1e9 if torch.cuda.is_available() else 0; DEV = 'cuda' if GB > 5.5 else 'cpu'; DT = torch.bfloat16 if DEV == 'cuda' or quick() else torch.float32; TEXT = 'cuda' if GB > 9.5 else 'cpu'; LAYERS = 27   # only the first 27 layers of the text model are used (their results 9, 18 and 27)
NAMES = dict(attn_q='self_attn.q_proj', attn_k='self_attn.k_proj', attn_v='self_attn.v_proj', attn_output='self_attn.o_proj', attn_q_norm='self_attn.q_norm', attn_k_norm='self_attn.k_norm', ffn_gate='mlp.gate_proj', ffn_up='mlp.up_proj', ffn_down='mlp.down_proj', attn_norm='input_layernorm', ffn_norm='post_attention_layernorm')
from zvuk.znacka import drawn_picture as own                                     # is it a picture this program drew? A photo of a real person must not become a pattern
def reader(path, cfg):                                                             # the text model, one tensor at a time from the small file to its 16 bit place on the card
    from gguf import GGUFReader; from gguf.quants import dequantize; from transformers import Qwen3Config, Qwen3Model
    c = json.load(open(cfg, encoding='utf-8')); c.update(num_hidden_layers=LAYERS, layer_types=c['layer_types'][:LAYERS]); c = Qwen3Config(**c); c._attn_implementation = 'sdpa'; torch.set_default_dtype(DT)
    try:
        with torch.device('meta' if TEXT == 'cpu' else TEXT): m = Qwen3Model(c)     # on the card it needs about 7 GB; the processor keeps only one layer at a time in the memory (about 1 GB)
    finally: torch.set_default_dtype(torch.float32)
    m.norm = torch.nn.Identity(); W = {}
    for t in GGUFReader(path).tensors:
        n = t.name.split('.'); k = 'embed_tokens.weight' if t.name == 'token_embd.weight' else 'layers.%s.%s.weight' % (n[1], NAMES[n[2]]) if n[0] == 'blk' and int(n[1]) < LAYERS else None
        if k: W[k] = t
    left = {k for k, _ in m.named_parameters()} - set(W); assert not left, sorted(left)[:5]
    def fill(x, pre): [p.data.copy_(torch.from_numpy(np.ascontiguousarray(dequantize(W[pre + k].data, W[pre + k].tensor_type))).reshape(p.shape)) for k, p in x.named_parameters()]
    if TEXT == 'cpu':
        m.rotary_emb = type(m.rotary_emb)(c); fill(m.embed_tokens.to_empty(device='cpu'), 'embed_tokens.')
        for i, y in enumerate(m.layers): y.register_forward_pre_hook(lambda y, a, i=i: step(.2 * i / LAYERS) or fill(y.to_empty(device='cpu'), 'layers.%d.' % i)); y.register_forward_hook(lambda y, a, o: y.to('meta') and None)
    else: fill(m, '')
    return m.eval()
def top(): g = torch.cuda.max_memory_allocated() / 1e9 if DEV == 'cuda' else 0; DEV == 'cuda' and torch.cuda.reset_peak_memory_stats(); return g   # the most memory of the card since the last question
@torch.inference_mode()
def main(J):
    from diffusers import Flux2KleinPipeline, Flux2Transformer2DModel, AutoencoderKLFlux2, FlowMatchEulerDiscreteScheduler, GGUFQuantizationConfig; from transformers import AutoTokenizer; from PIL import Image
    f = {(r, x): hf_hub_download(r, x, **at(r)) for r, X in NEED for x in X}; d = os.path.dirname(os.path.dirname(f[B, 'vae/config.json'])); t0 = time.time()
    for j in J:
        for p in j.get('predlohy') or []:
            if not own(p): raise SystemExit('predloha neni z tohoto programu: ' + os.path.basename(p))
    k = AutoTokenizer.from_pretrained(os.path.join(d, 'tokenizer')); m = reader(f[T, NEED[2][1][0]], f[B, 'text_encoder/config.json']); E = {}
    for j in J:
        if j['popis'] in E: continue                                               # more tries of the same description
        x = k(k.apply_chat_template([dict(role='user', content=j['popis'])], tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors='pt', padding='max_length', truncation=True, max_length=512).to(TEXT)
        h = m(input_ids=x.input_ids, attention_mask=x.attention_mask, output_hidden_states=True, use_cache=False).hidden_states; E[j['popis']] = torch.cat([h[i] for i in (9, 18, 27)], -1).to('cpu', DT)
    del m, h; gc.collect(); DEV == 'cuda' and torch.cuda.empty_cache(); print('  kresba: zadani prectena', round(time.time() - t0), 's, spicka %.1f GB' % top(), flush=True)
    M = Flux2Transformer2DModel.from_single_file(f[F, NEED[1][1][0]], quantization_config=GGUFQuantizationConfig(compute_dtype=DT), config=d, subfolder='transformer', torch_dtype=DT); V = AutoencoderKLFlux2.from_pretrained(os.path.join(d, 'vae'), torch_dtype=DT)
    p = Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(os.path.join(d, 'scheduler')), vae=V, text_encoder=None, tokenizer=None, transformer=M, is_distilled=True).to(DEV); p.set_progress_bar_config(disable=True); from zvuk import znacka
    def after(n):
        def f(p, i, t, k):
            step(.25 + .75 * (n + (i + 1) / 4.4) / len(J))
            if DEV == 'cpu' and i == 3 and n == len(J) - 1:                        # nothing more to draw: its memory is needed for turning the result into a picture
                for q in M.parameters(): q.data = torch.empty(0)
            return k
        return f
    for n, j in enumerate(J):
        if n and time.time() - t0 > 60 * float(os.environ.get('OO_MINUTES') or 1e9): print('  kresba: cas vyprsel', flush=True); break
        im = p(image=[Image.open(q).convert('RGB') for q in j['predlohy']] if j.get('predlohy') else None, prompt_embeds=E[j['popis']].to(DEV), width=j.get('w', 1344), height=j.get('h', 768), num_inference_steps=4, guidance_scale=1., callback_on_step_end=after(n), generator=torch.Generator('cpu').manual_seed(j.get('seed', 1))).images[0]
        Image.fromarray(znacka.picture(np.ascontiguousarray(np.asarray(im)))).save(j['out']); print('  kresba:', n + 1, 'z', len(J), os.path.basename(j['out']), round(time.time() - t0), 's, spicka %.1f GB' % top(), flush=True)
if __name__ == '__main__': main(json.load(open(sys.argv[1], encoding='utf-8')))
