# ACE-Step 1.5 XL turbo (ACE-Step/acestep-v15-xl-turbo-diffusers, MIT, commercial use allowed): background music.
# usage: hudba.py out.wav seconds seed "english description|bpm=92" [lyrics]       the tempo has a place of its own, in the description the model does not hear it
import os, sys, wave, numpy as np, torch
from diffusers import AceStepPipeline; from verze import at
out, sec, seed, text = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; ly = sys.argv[5] if len(sys.argv) > 5 else '[Instrumental]'
R = 'ACE-Step/acestep-v15-xl-turbo-diffusers'; K = {}
text, _, B = text.partition('|bpm='); B = dict(bpm=int(B)) if B.isdigit() else {}
import glob, orez; from huggingface_hub import snapshot_download; d = snapshot_download(R, **at(R)); F = lambda n: sorted(glob.glob(os.path.join(d, n, '*.safetensors')))
if orez.on(F('transformer')[0]):                                                   # the big parts from files in 8 bits
    import diffusers; from transformers import AutoConfig, AutoModel
    K = {n: orez.filled(lambda: C.from_config(C.load_config(os.path.join(d, n))), F(n), torch.bfloat16) for n, C in (('transformer', diffusers.AceStepTransformer1DModel), ('condition_encoder', diffusers.AceStepConditionEncoder))}
    K['text_encoder'] = orez.filled(lambda: AutoModel.from_config(AutoConfig.from_pretrained(os.path.join(d, 'text_encoder'))), F('text_encoder'), torch.bfloat16)
p = AceStepPipeline.from_pretrained(R, torch_dtype=torch.bfloat16, **K, **at(R))
if torch.cuda.is_available(): p.enable_model_cpu_offload()                         # one part on the card at a time, fits 12 GB
p.vae.enable_tiling(); p.set_progress_bar_config(disable=True)
a = p(prompt=text, lyrics=ly, audio_duration=max(10., sec + 1), generator=torch.Generator('cpu').manual_seed(seed), **B).audios[0].float().cpu().numpy(); SR = p.sample_rate
a = np.atleast_2d(a)[:, :int(sec * SR)]; f = min(int(1.5 * SR), a.shape[1] // 3); a[:, -f:] *= np.linspace(1, 0, f); a = a / max(1e-3, np.abs(a).max()) * .9
with wave.open(out, 'wb') as w: w.setnchannels(a.shape[0]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a.T * 32767).astype('<i2').tobytes())
print('  hudba hotova', flush=True)
