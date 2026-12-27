# MOSS-TTS-Local-Transformer-v1.5 (OpenMOSS-Team, Apache-2.0, commercial use allowed): natural speech in 31 languages, Czech too.
# usage: hlas.py in.json       in = [{text, jazyk ("Czech"), hlas (file .npy of a voice, or nothing = a new invented voice), seed, out (.wav), kody (where to keep the voice of this sentence, .npy), pokyn (who speaks and how, English), kolem (sounds around); the last two only a trial}]
# A voice is a few seconds of codes spoken by the model itself, so everybody has the same grandmother every time. Voices of real people cannot be put in: the part that reads recordings is neither here nor downloaded.
import os, sys, json, wave, gc, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[0] = os.path.dirname(H); os.environ['USE_HUB_KERNELS'] = 'NO'
import numpy as np, torch; from huggingface_hub import hf_hub_download; from safetensors import safe_open; from transformers import PreTrainedTokenizerFast; from zvuk.verze import at; from zvuk import orez
R, C = 'OpenMOSS-Team/MOSS-TTS-Local-Transformer-v1.5', 'OpenMOSS-Team/MOSS-Audio-Tokenizer-v2'; NEED = [(R, ['config.json', 'model.safetensors', 'tokenizer.json']), (C, ['config.json', 'model-00002-of-00003.safetensors', 'model-00003-of-00003.safetensors'])]
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'; DT = torch.bfloat16 if DEV == 'cuda' else torch.float32
def fill(m, files, skip=()):                                                       # one tensor at a time straight to its place, so the memory of the computer is not needed twice
    P = dict(m.named_parameters(remove_duplicate=False)); P.update(m.named_buffers()); have = set()
    for f in files:
        with safe_open(f, 'pt') as z:
            for k in z.keys():
                if k.startswith(skip) if skip else False: continue
                P[k].data.copy_(z.get_tensor(k)); have.add(P[k].data.data_ptr())
    return {k for k in m.state_dict() if P[k].data.data_ptr() not in have}   # tied weights are written once under one of their names
def prompt(t, c, text, lang, ref, around=None, how=None):                                                 # the form the model was taught, from its processing_moss_tts.py
    e = lambda s: t.encode(s, add_special_tokens=False); N = c.n_vq + 1
    def rows(ids): r = torch.full((len(ids), N), c.audio_pad_token_id, dtype=torch.long); r[:, 0] = torch.tensor(ids); return r
    a = [c.im_start_token_id] + e('user\n') + e('<user_inst>\n- Reference(s):\n'); b = e('\n- Instruction:\n%s\n- Tokens:\nNone\n- Quality:\nNone\n- Sound Event:\nNone\n- Ambient Sound:\n%s\n- Language:\n%s\n- Text:\n' % (how or 'None', around or 'None', lang or 'None')) + e(text) + e('\n</user_inst>') + [c.im_end_token_id] + e('\n') + [c.im_start_token_id] + e('assistant\n') + [c.audio_start_token_id]
    if ref is None: return rows(a + e('None') + b)
    q = torch.full((len(ref), N), c.audio_user_slot_token_id, dtype=torch.long); q[:, 1:] = torch.from_numpy(ref.astype(np.int64)); return torch.cat([rows(a + [c.audio_start_token_id]), q, rows([c.audio_end_token_id] + b)])
@torch.inference_mode()
def main(J):
    from zvuk.mosstts.configuration_moss_tts import MossTTSLocalConfig; from zvuk.mosstts.modeling_moss_tts import MossTTSLocalModel
    from zvuk.mosstts.configuration_moss_audio_tokenizer import MossAudioTokenizerConfig; from zvuk.mosstts.modeling_moss_audio_tokenizer import MossAudioTokenizerModel
    F = {r: [hf_hub_download(r, f, **at(r)) for f in fs] for r, fs in NEED}; orez.told(sum(orez.small(f, ['encoder.'], lambda k, z: k.startswith('decoder.') and len(z) > 1) for f in F[C][1:])); t = PreTrainedTokenizerFast(tokenizer_file=F[R][2]); t0 = time.time()
    k = json.load(open(F[R][0], encoding='utf-8')); k['attn_implementation'] = 'sdpa'; c = MossTTSLocalConfig(**k); torch.set_default_dtype(DT)
    try:
        with torch.device(DEV): m = MossTTSLocalModel(c)
    finally: torch.set_default_dtype(torch.float32)
    left = fill(m, [F[R][1]]); assert not left, sorted(left)[:5]
    m.eval(); print('  rec: model pripraven', round(time.time() - t0), 's', flush=True); O = []
    for n, j in enumerate(J):
        torch.manual_seed(int(j.get('seed', 1))); r = np.load(j['hlas']) if j.get('hlas') else None; x = prompt(t, c, ' '.join(j['text'].split()), j.get('jazyk'), r, j.get('kolem'), j.get('pokyn'))[None].to(DEV); most = int(12.5 * (j.get('nejvys') or 4 + len(j['text']) * .16))   # speech takes about .07 s a letter; a sentence that never ends is cut
        for again in range(4):                                                     # sometimes it ends before it says anything
            s, y = m.generate(input_ids=x, max_new_tokens=most, do_sample=True, audio_temperature=1.7, audio_top_p=.8, audio_top_k=25, audio_repetition_penalty=1.)[0]; y = y[:, 1:]; y = y[(y != c.audio_pad_token_id).all(1)]
            if len(y) > 3: break
        O.append(y); print('  rec: veta', n + 1, 'z', len(J), round(len(y) / 12.5, 1), 's', flush=True)
        if j.get('kody'): np.save(j['kody'], y.numpy().astype(np.uint16))
    del m; gc.collect(); DEV == 'cuda' and torch.cuda.empty_cache()
    k = json.load(open(F[C][0], encoding='utf-8')); k.update(encoder_kwargs=[dict(x, num_layers=0) if 'num_layers' in x else x for x in k['encoder_kwargs']], attention_implementation='sdpa'); c = MossAudioTokenizerConfig(**k); V = MossAudioTokenizerModel(c); V.encoder = torch.nn.ModuleList(); left = {x for x in fill(V, F[C][1:], ('encoder.',)) if not x.startswith('encoder.')}; assert not left, sorted(left)[:5]
    V.eval().to(DEV)
    for j, y in zip(J, O):
        if not len(y): print('  rec: TICHO, veta se nepovedla:', j['text'][:60], flush=True); continue
        a = V.decode(y.T[:, None].to(DEV), num_quantizers=y.shape[1], chunk_duration=8, return_dict=True).audio[0].float().cpu().numpy(); a = np.atleast_2d(a); a = a / max(1e-3, np.abs(a).max()) * .9
        with wave.open(j['out'], 'wb') as w: w.setnchannels(a.shape[0]); w.setsampwidth(2); w.setframerate(c.sampling_rate); w.writeframes((a.T * 32767).astype('<i2').tobytes())
    print('  rec: hotovo', round(time.time() - t0), 's', flush=True)
if __name__ == '__main__': main(json.load(open(sys.argv[1], encoding='utf-8')))
