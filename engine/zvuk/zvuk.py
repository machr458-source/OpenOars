# MMAudio (hkchengrex/MMAudio, code MIT, weights CC-BY-NC 4.0: only non-commercial use): sounds that follow the picture.
# usage: zvuk.py video.mp4 out.wav seconds seed "english description"
import os, sys, json, types, subprocess, wave, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
class C(dict):                                                                     # small stand-ins, so nothing else has to be installed
    __getattr__ = dict.__getitem__; __setattr__ = dict.__setitem__
def wrap(x): return C({k: wrap(v) for k, v in x.items()}) if isinstance(x, dict) else x
def yload(p):
    import yaml; return wrap(yaml.safe_load(open(p, encoding='utf-8')))
def mod(n, **k): m = types.ModuleType(n); m.__dict__.update(k); sys.modules[n] = m; return m
mod('timm').layers = mod('timm.layers', trunc_normal_=nn.init.trunc_normal_, to_2tuple=lambda x: (x, x)); mod('omegaconf', OmegaConf=type('O', (), dict(load=staticmethod(yload))))
mod('requests'); 'tqdm' in sys.modules or __import__('tqdm')
from safetensors.torch import load_file
from huggingface_hub import hf_hub_download; from verze import at
import imageio_ffmpeg
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; DT = torch.bfloat16; W = os.environ.get('ZV_W')
def w(n): return load_file(os.path.join(W, n) if W else hf_hub_download('Kijai/MMAudio_safetensors', n, **at('Kijai/MMAudio_safetensors')))
class Blk(nn.Module):
    def __init__(s, d, h): super().__init__(); s.h = h; s.ln_1 = nn.LayerNorm(d); s.ln_2 = nn.LayerNorm(d); s.attn = nn.Module(); s.attn.in_proj_weight = nn.Parameter(torch.empty(3 * d, d)); s.attn.in_proj_bias = nn.Parameter(torch.empty(3 * d)); s.attn.out_proj = nn.Linear(d, d); s.mlp = nn.Module(); s.mlp.c_fc = nn.Linear(d, 4 * d); s.mlp.c_proj = nn.Linear(4 * d, d)
    def forward(s, x, causal):
        B, N, D = x.shape; q = F.linear(s.ln_1(x), s.attn.in_proj_weight, s.attn.in_proj_bias).view(B, N, 3, s.h, D // s.h).permute(2, 0, 3, 1, 4)
        x = x + s.attn.out_proj(F.scaled_dot_product_attention(q[0], q[1], q[2], is_causal=causal).transpose(1, 2).reshape(B, N, D)); y = s.mlp.c_fc(s.ln_2(x)); return x + s.mlp.c_proj(y * torch.sigmoid(1.702 * y))
class Tr(nn.Module):
    def __init__(s, d, h, n): super().__init__(); s.resblocks = nn.ModuleList(Blk(d, h) for _ in range(n))
    def forward(s, x, causal=False):
        for b in s.resblocks: x = b(x, causal)
        return x
class Vis(nn.Module):
    def __init__(s): super().__init__(); s.conv1 = nn.Conv2d(3, 1280, 14, 14, bias=False); s.class_embedding = nn.Parameter(torch.empty(1280)); s.positional_embedding = nn.Parameter(torch.empty(730, 1280)); s.ln_pre = nn.LayerNorm(1280); s.transformer = Tr(1280, 16, 32); s.ln_post = nn.LayerNorm(1280); s.proj = nn.Parameter(torch.empty(1280, 1024))
class Clip(nn.Module):
    def __init__(s): super().__init__(); s.visual = Vis(); s.token_embedding = nn.Embedding(49408, 1024); s.positional_embedding = nn.Parameter(torch.empty(77, 1024)); s.transformer = Tr(1024, 16, 24); s.ln_final = nn.LayerNorm(1024); s.text_projection = nn.Parameter(torch.empty(1024, 1024)); s.logit_scale = nn.Parameter(torch.empty(()))
    def image(s, x):
        v = s.visual; x = v.conv1(x).flatten(2).transpose(1, 2); x = torch.cat([v.class_embedding.expand(len(x), 1, -1), x], 1) + v.positional_embedding
        return F.normalize(v.ln_post(v.transformer(v.ln_pre(x))[:, 0]) @ v.proj, dim=-1)
    def text(s, t): return F.normalize(s.ln_final(s.transformer(s.token_embedding(t) + s.positional_embedding, True)), dim=-1)
def frames(p, vf, a, b):
    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', p, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return torch.from_numpy(np.frombuffer(r, np.uint8).reshape(-1, a, b, 3).copy()).permute(0, 3, 1, 2)
def fit(x, n): return torch.cat([x, x[-1:].expand(max(0, n - len(x)), *x.shape[1:])])[:n]
def free(): import gc; gc.collect(); DEV == 'cuda' and torch.cuda.empty_cache()
def build(f, sd, dt):
    torch.set_default_dtype(dt); m = f(); torch.set_default_dtype(torch.float32)
    r = m.load_state_dict(sd, strict=False); sd.clear(); assert not [k for k in r.missing_keys if 'encoder' not in k], r.missing_keys[:5]; return m.eval().requires_grad_(False).to(DEV, dt)
@torch.inference_mode()
def main(vid, out, sec, seed, text, neg='music, singing, speech, voice over'):
    from mmaudio.model.networks import large_44k_v2; from mmaudio.ext.synchformer.synchformer import Synchformer; from mmaudio.ext.autoencoder.vae import get_my_vae
    SR = 44100; L = 8.0; H_ = 7.0; st = [0.0] if sec <= 9.5 else [i * H_ for i in range(int(np.ceil((sec - L) / H_)) + 1)]; dur = [max(1.0, sec if sec <= 9.5 else min(L, max(3., sec - s))) for s in st]
    a = fit(frames(vid, 'fps=8,scale=384:384:flags=bicubic', 384, 384), int(np.ceil(sec * 8)) + 24); b = fit(frames(vid, 'fps=25,scale=224:224:force_original_aspect_ratio=increase:flags=bicubic,crop=224:224', 224, 224), int(np.ceil(sec * 25)) + 75)
    M, S = torch.tensor([.48145466, .4578275, .40821073]).view(3, 1, 1), torch.tensor([.26862954, .26130258, .27577711]).view(3, 1, 1)
    from transformers import CLIPTokenizer
    tk = CLIPTokenizer.from_pretrained('openai/clip-vit-large-patch14', **at('openai/clip-vit-large-patch14')); t = torch.zeros(2, 77, dtype=torch.long)
    for i, s in enumerate((text, neg)): x = tk(s, truncation=True, max_length=77).input_ids; t[i, :len(x)] = torch.tensor(x)
    m = build(Clip, w('apple_DFN5B-CLIP-ViT-H-14-384_fp16.safetensors'), DT); tf = m.text(t.to(DEV)); cf = torch.cat([m.image(((x / 255 - M) / S).to(DEV, DT)) for x in a.split(8)]); del m; free(); print('  zvuk: popis a obraz hotovo', flush=True)
    m = build(Synchformer, {k: v for k, v in w('mmaudio_synchformer_fp16.safetensors').items() if k.startswith('vfeat')}, DT); sf = []
    for s, d in zip(st, dur):
        x = b[int(s * 25):int(s * 25) + int(d * 25)] / 127.5 - 1; n = (len(x) - 16) // 8 + 1; x = torch.stack([x[i * 8:i * 8 + 16] for i in range(n)])[:, None].to(DEV, DT); sf.append(torch.cat([m(y) for y in x.split(4)]).reshape(1, -1, 768))
    del m; free(); print('  zvuk: pohyb hotovo', flush=True)
    net = build(large_44k_v2, w('mmaudio_large_44k_v2_fp16.safetensors'), DT); Z = []; g = torch.Generator('cpu').manual_seed(seed)
    for s, d, y in zip(st, dur, sf):
        n = int(np.ceil(d * SR / 512 / 2)); c = cf[int(s * 8):int(s * 8) + int(d * 8)][None]; net.update_seq_lengths(n, c.shape[1], y.shape[1]); net.to(DEV)
        x = torch.randn(1, n, 40, generator=g).to(DEV, DT); co = net.preprocess_conditions(c, y, tf[:1]); em = net.get_empty_conditions(1, negative_text_features=tf[1:]); T = torch.linspace(0, 1, 26)
        for i in range(25): x = x + (T[i + 1] - T[i]).item() * net.ode_wrapper(T[i].to(DEV, DT), x, co, em, 4.5)
        Z.append(net.unnormalize(x).float())
    del net; free(); print('  zvuk: vymysleno', flush=True)
    def V():
        v = get_my_vae('44k'); return v
    v = build(V, {k: x for k, x in w('mmaudio_vae_44k_fp16.safetensors').items()}, torch.float32); v.remove_weight_norm(); mel = [v.decode(z.transpose(1, 2)) for z in Z]; del v; free()
    from mmaudio.ext.bigvgan_v2.bigvgan import BigVGAN, load_hparams_from_json
    R = 'nvidia/bigvgan_v2_44khz_128band_512x'; bg = BigVGAN(load_hparams_from_json(hf_hub_download(R, 'config.json', **at(R))), use_cuda_kernel=False); bg.load_state_dict(torch.load(hf_hub_download(R, 'bigvgan_generator.pt', **at(R)), map_location='cpu', weights_only=True)['generator']); bg.remove_weight_norm(); bg.eval().to(DEV)
    o = np.zeros(int(sec * SR) + SR * 9, np.float32); O = int((L - H_) * SR)
    for i, (s, k) in enumerate(zip(st, mel)):
        y = bg(k).float().cpu().numpy().reshape(-1); p = int(s * SR); r = np.sin(np.linspace(0, np.pi / 2, O))
        if i: y[:O] *= r; o[p:p + O] *= r[::-1]; o[p + O:] = 0
        o[p:p + len(y)] += y
    o = o[:int(sec * SR)]; o = o / max(1., np.abs(o).max() / .95); q = min(4410, len(o) // 4); o[-q:] *= np.linspace(1, 0, q)
    with wave.open(out, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((o * 32767).astype('<i2').tobytes())
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]); print('  zvuk: hotovo', flush=True)
