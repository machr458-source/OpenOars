# Steadier picture: the video model listens more to the other frames when they do not agree. After Enhance-A-Video (NUS HPC-AI Lab, Apache 2.0, github.com/NUS-HPC-AI-Lab/Enhance-A-Video), written anew for our model.
import torch
from diffusers.models.transformers.transformer_ltx import LTXVideoAttnProcessor
now = dict(frames=0, weight=0., seen=[])
def score(q, k, f, weight):                                                        # q, k: batch, tokens, heads, size -> one number, how much to strengthen what the frames tell each other
    q, k = [x.unflatten(1, (f, -1)).permute(0, 2, 3, 1, 4) for x in (q, k)]        # every place of the picture by itself, over time
    a = (q * q.shape[-1] ** -.5 @ k.transpose(-1, -2)).float().softmax(-1); off = a.sum((-1, -2)) - a.diagonal(dim1=-1, dim2=-2).sum(-1)
    return (off.mean() / (f * f - f) * (f + weight)).clamp(min=1.)
class Processor(LTXVideoAttnProcessor):
    def __call__(self, attn, hidden_states, encoder_hidden_states=None, attention_mask=None, image_rotary_emb=None):
        o = super().__call__(attn, hidden_states, encoder_hidden_states, attention_mask, image_rotary_emb); f = now['frames']
        if not now['weight'] or f < 2 or encoder_hidden_states is not None or hidden_states.shape[1] % f: return o
        from diffusers.models.transformers.transformer_ltx import apply_rotary_emb
        q, k = attn.norm_q(attn.to_q(hidden_states)), attn.norm_k(attn.to_k(hidden_states))
        if image_rotary_emb is not None: q, k = apply_rotary_emb(q, image_rotary_emb), apply_rotary_emb(k, image_rotary_emb)
        s = score(q.unflatten(2, (attn.heads, -1)), k.unflatten(2, (attn.heads, -1)), f, now['weight']); now['seen'].append(float(s)); return o * s
def on(T, frames, weight):                                                         # frames = of the video; the model works with one for every eight
    now.update(frames=(frames - 1) // 8 + 1, weight=weight, seen=[])
    for b in T.transformer_blocks:
        if weight and not isinstance(b.attn1.processor, Processor): b.attn1.set_processor(Processor())
