# The teacher of the check: a small free AI that can look (Qwen3.5) says "there" or "not there" for things nobody marked in the photo. Used by kontrola.py --ucitel folder_with_the_model.
import numpy as np
class Teacher:
    SURE = 2.                                                                      # how far apart yes and no must be (before softmax), otherwise the answer is not used
    def __init__(s, d, dev):
        import torch; from transformers import AutoTokenizer, AutoImageProcessor, AutoModelForImageTextToText
        s.t = torch; s.dev = dev; s.tok = AutoTokenizer.from_pretrained(d); s.tok.padding_side = 'left'; s.P = AutoImageProcessor.from_pretrained(d, backend='pil'); s.M = AutoModelForImageTextToText.from_pretrained(d, dtype=torch.bfloat16).eval().requires_grad_(False)
        s.yes, s.no = [sorted({s.tok.encode(x, add_special_tokens=False)[0] for x in X}) for X in (('Yes', 'yes'), ('No', 'no'))]; s.pad = s.tok.convert_tokens_to_ids('<|image_pad|>')
    def here(s, on): s.M.to(s.dev if on else 'cpu'); on or s.dev == 'cpu' or s.t.cuda.empty_cache()   # the card is not big enough for the teacher and the learning at once
    def ask(s, Q, B=24):                                                           # [(photo 352 x 352, thing)] -> how surely it is there: above zero yes, below no
        from PIL import Image; A = []; last = None
        for a in range(0, len(Q), B):
            G = Q[a:a + B]; pix, grid, S = [], [], []
            for im, w in G:
                if last is None or last[0] is not im: x = s.P(images=[Image.fromarray(im)], return_tensors='pt'); last = im, x['pixel_values'], x['image_grid_thw'], int(x['image_grid_thw'][0].prod()) // s.P.merge_size ** 2
                pix.append(last[1]); grid.append(last[2]); S.append(s.tok.apply_chat_template([dict(role='user', content=[dict(type='image'), dict(type='text', text='Is there a %s in the image? Answer only Yes or No.' % w)])], add_generation_prompt=True, enable_thinking=False, tokenize=False).replace('<|image_pad|>', '<|image_pad|>' * last[3]))
            z = s.tok(S, return_tensors='pt', padding=True); z['mm_token_type_ids'] = (z['input_ids'] == s.pad).long(); z.update(pixel_values=s.t.cat(pix), image_grid_thw=s.t.cat(grid))
            with s.t.no_grad(): q = s.M(**{k: v.to(s.dev) for k, v in z.items()}, logits_to_keep=1).logits[:, -1].float().cpu()
            A += (q[:, s.yes].logsumexp(1) - q[:, s.no].logsumexp(1)).tolist()
        return A
    def exam(s, R, r):                                                             # the same photos and people's marks as the check has in its exam -> right about marked things %, right about things surely not there %
        Q = [(x[0], w, True) for x in R for w in r.sample(list(x[1]), 1)] + [(x[0], w, False) for x in R for w in r.sample(x[2], min(1, len(x[2])))]; A = np.array(s.ask([q[:2] for q in Q])); y = np.array([q[2] for q in Q]); return 100 * float((A[y] > 0).mean()), 100 * float((A[~y] <= 0).mean()), 100 * float((np.abs(A) > s.SURE).mean())
    def lesson(s, J, R, D, V, words, r, most=6):                                   # -> {photo: {thing: is it there}}: from many things those the check itself is the least sure about
        s.here(False); Q = []; t = s.t
        with t.no_grad():
            for a in range(0, len(R), 16):
                G = R[a:a + 16]; h = J.see([x[0] for x in G]); C = [r.sample([w for w in words if w not in x[1] and w not in x[2]], 40) for x in G]
                y = t.cat([J.ask2([q[b:b + 4] for q in h], [i for i in range(len(C[b:b + 4])) for _ in range(40)], [w for c in C[b:b + 4] for w in c], D, V).flatten(1).amax(1) for b in range(0, len(G), 4)]).reshape(len(G), 40).cpu()
                for x, c, v in zip(G, C, y): Q += [(x[0], c[j]) for j in ((v + .405).abs().argsort()[:most - 1].tolist() + [r.randrange(40)])]
        s.here(True); A = s.ask(Q); s.here(False); say = {}
        for (im, w), v in zip(Q, A):
            if abs(v) > s.SURE: say.setdefault(id(im), {})[w] = v > 0
        return say
