# Our check and a small free AI that can look (Qwen3.5) answer the same POPE questions, plain and with two tricks, to know how far we are. Measuring only: never learn from these photos.
#   python oko.py folder_with_the_model [how many photos, 500 = all] [jen]        jen = without the tricks and Florence, five times faster
import os, sys, re, io, json, time, collections, random
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = [x for x in (os.path.join(os.path.dirname(HERE), 'engine'), os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine')) if os.path.isdir(os.path.join(x, 'zvuk'))][0]; os.environ.setdefault('HF_HOME', os.path.join(ENG, 'modely')); sys.path.insert(0, ENG)
ASK, BOX = 'Is there a %s in the image? Answer only Yes or No.', 'If there is a %s in the image, write its box as [x1, y1, x2, y2]. If it is not in the image, write NONE.'
LIKE = {'person': ['man', 'woman', 'men', 'women', 'people', 'boy', 'girl', 'child', 'children', 'player', 'surfer', 'skier', 'rider'], 'tv': ['television', 'monitor'], 'couch': ['sofa'], 'dining table': ['table'], 'motorcycle': ['motorbike'], 'airplane': ['plane', 'aircraft'], 'cell phone': ['phone', 'smartphone'], 'potted plant': ['houseplant', 'flowerpot'], 'cow': ['cattle'], 'donut': ['doughnut'], 'refrigerator': ['fridge'], 'bicycle': ['bike'], 'cup': ['mug']}
def main():
    import torch, pyarrow.parquet as pq; from PIL import Image; from huggingface_hub import hf_hub_download; from transformers import AutoTokenizer, AutoImageProcessor, AutoModelForImageTextToText
    d, most = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 500; only = 'jen' in sys.argv[3:]; dev = 'cuda' if torch.cuda.is_available() else 'cpu'; Q, I = [], {}
    for s in ('random', 'popular', 'adversarial'):
        for b in pq.ParquetFile(hf_hub_download('lmms-lab/POPE', 'Full/%s-00000-of-00001.parquet' % s, repo_type='dataset', local_dir=os.path.join(HERE, 'data_pope'), token=False)).iter_batches(100):
            for r in b.to_pylist(): k = r['image_source']; Q.append((s, k, re.search(r'Is there an? (.+?) in the im', r['question'])[1], r['answer'].strip().lower() == 'yes')); I.setdefault(k, r['image']['bytes'])
    W = collections.defaultdict(set); [W[k].add(w) for _, k, w, _ in Q]; K = sorted(I); random.Random(3).shuffle(K); K = K[:most]; A = {}
    t = AutoTokenizer.from_pretrained(d); t.padding_side = 'left'; P = AutoImageProcessor.from_pretrained(d, backend='pil'); M = AutoModelForImageTextToText.from_pretrained(d, dtype=torch.bfloat16).eval().to(dev)
    yes, no, box, none = [sorted({t.encode(x, add_special_tokens=False)[0] for x in X}) for X in (('Yes', 'yes'), ('No', 'no'), ('[', '[[', '[0', '[1'), ('NONE', 'None', 'none'))]; pad = t.convert_tokens_to_ids('<|image_pad|>'); T = time.time(); print(' Pocita:', dev, ' naucena kontrola:', os.path.exists(os.path.join(ENG, 'kontrola_uceni.safetensors')), flush=True)
    F = 'florence-community/Florence-2-base'; FV = dict(revision='00921df66db728a9ceb750f5eca43e5c203a2051', token=False)
    try: assert not only, 'vynechana'; from transformers import AutoProcessor, Florence2ForConditionalGeneration; FP = AutoProcessor.from_pretrained(F, backend='pil', **FV); FM = Florence2ForConditionalGeneration.from_pretrained(F, dtype=torch.float32, use_safetensors=True, **FV).eval().to(dev)
    except Exception as x: FM = None; print(' Florence nejde:', repr(x)[:200])
    from zvuk import misto; misto.look([Image.new('RGB', (64, 64))], ['a']); C, CP, E = misto._m['m'].to(dev), misto._m['p'], {}; LIM = -.405      # .4 of our check before the sigmoid
    def ours(ims, words, noise=False):                                             # -> for every (picture, word) the map before the sigmoid
        px = CP.image_processor(images=ims, return_tensors='pt')['pixel_values']; px = px * .08 ** .5 + torch.randn_like(px) * .92 ** .5 if noise else px
        with torch.no_grad():
            for a in set(words) - set(E): E[a] = C.get_conditional_embeddings(batch_size=1, **{q: v.to(dev) for q, v in CP.tokenizer([a], return_tensors='pt', truncation=True).items() if q in ('input_ids', 'attention_mask')})
            h = C.clip.vision_model(px.to(dev), output_hidden_states=True, interpolate_pos_encoding=True).hidden_states; at = [0] * len(words) if len(ims) == 1 else list(range(len(words))); return C.decoder([h[i + 1][at] for i in C.extract_layers], torch.cat([E[a] for a in words])).logits.reshape(len(words), 352, 352).float().cpu()
    asked = [0] * 4
    for i, k in enumerate(K):
        w = sorted(W[k]); im = Image.open(io.BytesIO(I[k])).convert('RGB'); im.thumbnail((448, 448)); x = P(images=[im], return_tensors='pt'); g = x['image_grid_thw']; n = int(g[0].prod()) // P.merge_size ** 2
        torch.manual_seed(i); c = x['pixel_values']; blind = c * .08 ** .5 + torch.randn_like(c) * .92 ** .5      # almost only noise: what it says here it says without looking (Visual Contrastive Decoding, arXiv 2311.16922)
        def ask(text, pix, one, two):
            S = [t.apply_chat_template([dict(role='user', content=[dict(type='image'), dict(type='text', text=text % a)])], add_generation_prompt=True, enable_thinking=False, tokenize=False).replace('<|image_pad|>', '<|image_pad|>' * n) for a in w]; q = []
            for j in range(0, len(w), 4):
                z = t(S[j:j + 4], return_tensors='pt', padding=True); b = len(z['input_ids']); z['mm_token_type_ids'] = (z['input_ids'] == pad).long(); z.update(pixel_values=pix.repeat(b, 1), image_grid_thw=g.repeat(b, 1))
                with torch.no_grad(): q.append(M(**{a: c.to(dev) for a, c in z.items()}, logits_to_keep=1).logits[:, -1].float().cpu())
            q = torch.cat(q); return q[:, one].logsumexp(1) - q[:, two].logsumexp(1)
        e = ask(ASK, c, yes, no); h, f = (e, e) if only else (ask(ASK, blind, yes, no), ask(BOX, c, box, none))
        Y = ours([im], w); o = Y.amax((1, 2)); u = 2 * o - ours([im], w, True).amax((1, 2)); near = o.clone(); L = [j for j in range(len(w)) if o[j] > -1.7]; cut = []      # second trick: go to the place it points at and ask there again
        for j in L: ys, xs = torch.nonzero(Y[j].sigmoid() > .5 * o[j].sigmoid(), as_tuple=True); a = [(int(q.min()) + int(q.max())) / 704 for q in (xs, ys)]; m = [max(.2, .65 * (int(q.max()) - int(q.min())) / 352) for q in (xs, ys)]; cut.append(im.crop((int(max(0, a[0] - m[0]) * im.width), int(max(0, a[1] - m[1]) * im.height), int(min(1, a[0] + m[0]) * im.width), int(min(1, a[1] + m[1]) * im.height))))
        for j in range(0, len(L), 8): near[L[j:j + 8]] = ours(cut[j:j + 8], [w[q] for q in L[j:j + 8]] if len(cut[j:j + 8]) > 1 else [w[L[j]]]).amax((1, 2))
        if FM:                                                                     # asked for a thing it draws a box even when the thing is not there, so it only lists what it sees
            txt = ''
            for T_ in ('<OD>', '<MORE_DETAILED_CAPTION>'):
                x_ = FP(text=T_, images=im, return_tensors='pt').to(dev)
                with torch.no_grad(): txt += ' ' + re.sub(r'<[^>]+>', ' ', FP.batch_decode(FM.generate(**x_, max_new_tokens=256, num_beams=1, do_sample=False), skip_special_tokens=False)[0]).lower()
            A.setdefault('Florence, vypis', {}).update({(k, a): 1. if any(re.search(r'\b%s(e?s)?\b' % q, txt) for q in [a] + LIKE.get(a, [])) else -1. for a in w})
        p = o.sigmoid(); sure = (p < .2) | (p > .7); wide = (p < .1) | (p > .9); asked = [a + b for a, b in zip(asked, (len(w), int((~sure).sum()), int((~wide).sum()), int((p >= .4).sum())))]
        for name, v in (('nase kontrola', o - LIM), ('nase, naslepo', u - LIM), ('nase, zblizka', (o + near) / 2 - LIM), ('nase, oba triky', (u + near) / 2 - LIM), ('mala AI', e), ('mala AI, naslepo', 2 * e - h), ('mala AI, souradnice', e + f), ('mala AI, oba triky', 2 * e - h + f), ('nase, nejiste AI', torch.where(sure, o - LIM, e)), ('nase, casteji AI', torch.where(wide, o - LIM, e)), ('nase, AI potvrdi ano', torch.where(p < .4, o - LIM, e))): only and any(q in name for q in ('naslepo', 'triky', 'souradnice')) or A.setdefault(name, {}).update({(k, a): float(y) for a, y in zip(w, v)})
        if i % 10 == 9: print('  ', i + 1, 'z', len(K), ' %.1f s na fotku' % ((time.time() - T) / (i + 1)), flush=True)
    print(' AI se pta u: nejiste %.0f %%, casteji %.0f %%, potvrdi ano %.0f %% otazek' % tuple(100 * a / asked[0] for a in asked[1:]))
    json.dump({n: [[*k, v] for k, v in B.items()] for n, B in A.items()}, open(os.path.join(HERE, 'oko.json'), 'w')); key = os.path.join(HERE, 'repope.json'); fix = {tuple(x[:3]): x[3] for x in json.load(open(key))} if os.path.exists(key) else {}
    for n, B in A.items():
        for new in (0, 1) if fix else (0,):
            r = []
            for s in ('random', 'popular', 'adversarial', ''): X = [(fix[z, k, w] if new else y, B[k, w] > 0) for z, k, w, y in Q if s in ('', z) and (k, w) in B and (not new or (z, k, w) in fix)]; r.append(100 * sum(a == b for a, b in X) / len(X))
            print(' %-20s %-13s lehke %.1f   stredni %.1f   chytaky %.1f   CELKEM %.1f %%   pozna %.1f   vymysli %.1f' % (n, 'opraveny klic' if new else 'POPE', *r, 100 * sum(b for a, b in X if a) / sum(a for a, _ in X), 100 * sum(b for a, b in X if not a) / sum(not a for a, _ in X)), flush=True)
if __name__ == '__main__': main()
