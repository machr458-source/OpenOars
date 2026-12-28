# MOSS-SoundEffect v2.0 (OpenMOSS-Team/MOSS-SoundEffect-v2.0, Apache-2.0, commercial use allowed): sounds from a description.
# usage: moss.py out.wav seconds seed "english description"
import os, sys, json, types, wave, gc, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); os.environ['TORCHDYNAMO_DISABLE'] = '1'
import numpy as np, torch
a = types.ModuleType('audiotools'); a.AudioSignal = object; b = types.ModuleType('audiotools.ml'); b.BaseModel = torch.nn.Module; a.ml = b; sys.modules.update({'audiotools': a, 'audiotools.ml': b})
from huggingface_hub import hf_hub_download, snapshot_download; from verze import at; import orez
from safetensors.torch import load_file
from transformers import AutoTokenizer, AutoModel, AutoConfig
from mossfx.wan_audio_dit import WanAudioModel, sinusoidal_embedding_1d
from mossfx.dac_vae import DAC
from mossfx.flow_match import FlowMatchScheduler
from mossfx.rename import _convert_hf_dit_state_dict as conv
R = 'OpenMOSS-Team/MOSS-SoundEffect-v2.0'; DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; DT = torch.bfloat16; STEPS = int(os.environ.get('MOSS_STEPS', 60)); FULL = 30
def free(): gc.collect(); DEV == 'cuda' and torch.cuda.empty_cache()
@torch.inference_mode()
def main(out, sec, seed, text):
    s = min(sec, FULL); d = snapshot_download(R, allow_patterns=['text_encoder/*', 'tokenizer/*', '*/config.json'], **at(R)); tk = AutoTokenizer.from_pretrained(os.path.join(d, 'tokenizer'))
    t = tk([' '.join(text.split()) + f' duration: {s:.1f}s'], padding='max_length', truncation=True, max_length=512, return_tensors='pt'); n = int(t.attention_mask.sum())
    e = os.path.join(d, 'text_encoder'); m = (orez.filled(lambda: AutoModel.from_config(AutoConfig.from_pretrained(e)), sorted(glob.glob(os.path.join(e, '*.safetensors'))), DT) if os.environ.get('OO_Q8') else AutoModel.from_pretrained(os.path.join(d, 'text_encoder'), dtype=DT).eval()).to(DEV); c = m(input_ids=t.input_ids.to(DEV), attention_mask=t.attention_mask.to(DEV), use_cache=False).last_hidden_state.clone(); del m; free()
    c[:, n:] = 0; ctx = torch.cat([c, torch.zeros_like(c)]).to(DT); print('  zvuk: popis hotov', flush=True)
    k = json.load(open(os.path.join(d, 'transformer', 'config.json'))); torch.set_default_dtype(DT)
    M = WanAudioModel(**{x: (tuple(k[x]) if x == 'patch_size' else k[x]) for x in ('in_dim', 'out_dim', 'text_dim', 'freq_dim', 'eps', 'patch_size', 'has_image_input', 'dim', 'ffn_dim', 'num_heads', 'num_layers')}, vae_type=k.get('vae_type', 'dac')); torch.set_default_dtype(torch.float32)
    P_ = dict(M.named_parameters()); P_.update(M.named_buffers()); left = set(M.state_dict())
    big = hf_hub_download(R, 'transformer/diffusion_pytorch_model.safetensors', **at(R)); os.environ.get('OO_Q8') or orez.told(orez.small(big, half=lambda k, z: True))   # everything is copied into a 16 bit model anyway
    with orez.Open(big) as f:   # one tensor at a time, saves memory
        for n_ in f.keys():
            q_ = next(iter(conv({n_: 0}))); P_[q_].data.copy_(f.get_tensor(n_)); left.discard(q_)
    assert not left, left
    for m_ in M.modules():                                                         # norms and modulation in full precision, the rest in bf16
        if 'Norm' in type(m_).__name__: m_.float()
        if isinstance(getattr(m_, 'modulation', None), torch.nn.Parameter): m_.modulation.data = m_.modulation.data.float()
    M.eval().to(DEV)
    hop = 960
    x = torch.randn(1, k['in_dim'], 48000 * FULL // hop, generator=torch.Generator('cpu').manual_seed(seed)).to(DEV); S = FlowMatchScheduler(shift=5.0, sigma_min=0.0, extra_one_step=True); S.set_timesteps(STEPS, shift=5.0); ce = None
    with torch.autocast(DEV, dtype=DT):
        ce = M.text_embedding(ctx)
        for i, ts in enumerate(S.timesteps):
            with torch.autocast(DEV, enabled=False):
                M.time_embedding.float(); M.time_projection.float(); e = M.time_embedding(sinusoidal_embedding_1d(M.freq_dim, ts[None].to(DEV).float())); tm = M.time_projection(e).unflatten(1, (6, M.dim))
            h, (f,) = M.patchify(torch.cat([x, x]).to(DT), None); fr = torch.cat([M.freqs[j][:f].view(f, -1).expand(f, -1) for j in range(3)], -1).reshape(f, 1, -1); e2, tm2 = e.expand(2, -1), tm.expand(2, -1, -1)
            for bl in M.blocks: h = bl(h, ce, tm2, fr)
            p, q = M.unpatchify(M.head(h, e2), (f,)).float().chunk(2); x = S.step(q + 4.0 * (p - q), ts, x)
            if i % 20 == 19: print('  zvuk: krok', i + 1, 'z', STEPS, flush=True)
    P_ = None; del M; free()
    vf = hf_hub_download(R, 'vae/vae_128d_48k.pth', **at(R)); orez.told(orez.small_pth(vf, ['encoder.'])); w = torch.load(vf, map_location='cpu', weights_only=True, mmap=True); V = DAC(**w['metadata']['kwargs']); assert V.hop_length == hop; del V.encoder; V.load_state_dict({a_: b_ for a_, b_ in w['state_dict'].items() if not a_.startswith('encoder.')}); del w; free()
    V.eval().to(DEV); y = V.decode(x[:, :, :min(x.shape[2], int(s * 50) + 26)].float()); y = (y if torch.is_tensor(y) else y[0]).float().cpu().numpy().reshape(-1)[:int(s * 48000)]; o = y; F = 48000
    while len(o) < sec * 48000: r = np.linspace(0, 1, F); o = np.concatenate([o[:-F], o[-F:] * (1 - r) + y[:F] * r, y[F:]])   # longer video: the background goes round with a soft join
    o = o[:int(sec * 48000)]; q = min(4800, len(o) // 4); o[-q:] *= np.linspace(1, 0, q); o = o / max(1e-3, np.abs(o).max()) * .9
    with wave.open(out, 'wb') as g: g.setnchannels(1); g.setsampwidth(2); g.setframerate(48000); g.writeframes((o * 32767).astype('<i2').tobytes())
main(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]); print('  zvuk: hotovo', flush=True)
