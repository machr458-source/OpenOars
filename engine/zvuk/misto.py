# Measured on 1000 labelled photos (COCO): finds the main thing in 96 %, sees a thing that is not there in 10 %, picks the right one of two pictures in 97 %.
# Finds things in a picture by a word and says how much of the picture they take. Small model CLIPSeg (Apache 2.0, 0.6 GB), runs on the processor. Also understands short English requests such as "add clouds to the sky".
import os, re
import numpy as np
REPO = 'CIDAS/clipseg-rd64-refined'; FILES_ = ['config.json', 'preprocessor_config.json', 'tokenizer_config.json', 'special_tokens_map.json', 'vocab.json', 'merges.txt', 'model.safetensors']; _m = {}
COLOURS = ('red', 'orange', 'yellow', 'green', 'blue', 'brown', 'white', 'grey', 'black')
def shares(im, m):                                                                 # how much of a thing has which colour; m = its place, 352 x 352
    import cv2; H, S, V = [x[m].astype(int) for x in cv2.split(cv2.cvtColor(cv2.resize(np.asarray(im), (352, 352)), cv2.COLOR_RGB2HSV))]; g = S < 60; c = ~g & (V > 40)
    return [float(x.mean()) if len(H) else 0. for x in (c & (V > 70) & ((H < 7) | (H > 170)), c & (V >= 150) & (H >= 6) & (H < 22), c & (V > 120) & (H >= 20) & (H < 36), c & (H >= 36) & (H < 88), c & (V > 50) & (H >= 88) & (H < 135), c & (V < 175) & (H >= 4) & (H < 24), g & (V > 170), g & (V > 70) & (V <= 190), V <= 70)]
def dark(im, on, most=55):                                                         # is the thing only a silhouette? on = its place in the map
    from PIL import Image; q = np.asarray(Image.fromarray(np.asarray(im)).resize(on.shape[::-1])).max(-1); return bool(on.any()) and float(np.median(q[on])) < most
def coloured(im, a, said, right):                                                  # a = map of the thing, said = answers for "red thing", "orange thing"..., right = colours it may have. By words alone a wrong colour got through in 74 of 144 cases, together with the points in 5
    if a.max() < SEEN: return True                                                 # the thing is not there, that is said elsewhere
    on = a > max(.35, .6 * float(a.max()))
    if dark(im, on): return True                                                   # against the light or at night a brown bear is black: the colour cannot be told, so it is no mistake
    p = shares(im, on); return any(p[i] >= max(p) or said[i] >= max(said) - .02 and p[i] >= .15 for i in (COLOURS.index(x) for x in right))
SEEN, SURE = .4, .7                                                                # under SEEN the thing is not in the picture, over SURE it certainly is
EYES = 7, 8, 9                                                                     # the blocks of CLIP between the second and the third layer the check reads; the last two blocks are not read at all, so teaching those would change nothing
def through(blocks, x):
    for b in blocks: x = b(x, attention_mask=None); x = x[0] if isinstance(x, tuple) else x
    return x
def pack(d): import torch; s = d.abs().amax(-1, keepdim=True).clamp(min=1e-12) / 7; q = ((d / s).round() + 8).to(torch.uint8).flatten(); return q[::2] * 16 + q[1::2], s   # the taught change of the eyes in 4 bits: 10 MB instead of 43, the answers stay the same
def unpack(q, s, v): import torch; return (torch.stack([q >> 4, q & 15], 1).float() - 8).reshape(v.shape) * s.float()
def tint(f):                                                                       # the second half of the check: it learnt colours (vyvoj/uceni/barvy.py, joined by spoj.py) and is asked only for them. In everything it got better at colours and forgot some small things, so the first half still says what is there
    import copy, torch; from safetensors.torch import load_file; T = load_file(f); M = _m['m']; half = lambda n, k, v: (T[n + '.' + k].float() + v) / 2 if n + '.' + k in T else v + unpack(T[n + '4.' + k], T[n + 's.' + k], v) / 2 if n + '4.' + k in T else v
    D = copy.deepcopy(_m.get('old') or M.decoder); D.load_state_dict({k: (T[k].float() + v) / 2 for k, v in D.state_dict().items()}); V = copy.deepcopy(torch.nn.ModuleList(M.clip.vision_model.encoder.layers[i] for i in EYES)).float(); V.load_state_dict({k: half('oci', k, v) for k, v in V.state_dict().items()}); X = copy.deepcopy(_m.get('words') or M.clip.text_model)
    for i in sorted({k.split('.')[1] for k in T if k[:5] == 'slova'}): q = X.encoder.layers[int(i)]; q.load_state_dict({k: half('slova', i + '.' + k, v) for k, v in q.state_dict().items()})
    return D.eval(), V.eval(), X.eval()
def look(ims, words, hues=()):                                                     # pictures (arrays or PIL) -> [picture][word] = map 352 x 352, 0..1; a picture is seen only once, more words cost almost nothing; hues = which of the words ask about a colour
    import torch; from PIL import Image
    if not _m:
        from transformers import CLIPSegProcessor, CLIPSegForImageSegmentation; from zvuk.verze import at
        _m.update(p=CLIPSegProcessor.from_pretrained(REPO, **at(REPO)), m=CLIPSegForImageSegmentation.from_pretrained(REPO, use_safetensors=True, **at(REPO)).eval(), w={})
        f = os.environ.get('OO_CHECK') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kontrola_uceni.safetensors')   # taught by vyvoj/uceni/kontrola.py, exists only when it passed its exam
        if not os.path.exists(f): f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kontrola.safetensors')   # what comes with the program, taught on more than half a million photos of Open Images and by the answers of a small free AI (Qwen3.5 2B); measured by POPE 84.2 %
        if os.path.exists(f):
            from safetensors.torch import load_file
            try:                                                                   # half of what it learnt and half of what it knew: fewer invented things, and what was not in the photos is not forgotten; blinds are asked of the untaught one only
                import copy; T = load_file(f); D = _m['m'].decoder; old = copy.deepcopy(D); a = D.state_dict(); D.load_state_dict({k: (v.float() + a[k]) / 2 for k, v in T.items() if k[:3] != 'oci' and k[:5] != 'slova'}); _m['old'] = old
                if any(k[:3] == 'oci' for k in T): V = copy.deepcopy(torch.nn.ModuleList(_m['m'].clip.vision_model.encoder.layers[i] for i in EYES)); a = V.state_dict(); V.load_state_dict({k: (T['oci.' + k].float() + v) / 2 if 'oci.' + k in T else v + unpack(T['oci4.' + k], T['ocis.' + k], v) / 2 for k, v in a.items()}); _m['eyes'] = V
                if any(k[:5] == 'slova' for k in T):                               # the last blocks that read words learnt too; blinds are read by the untaught ones
                    X = _m['m'].clip.text_model; _m['words'] = copy.deepcopy(X)
                    for i in {k.split('.')[1] for k in T if k[:5] == 'slova'}: q = X.encoder.layers[int(i)]; a = q.state_dict(); q.load_state_dict({k: (T['slova.%s.%s' % (i, k)].float() + v) / 2 for k, v in a.items()})
            except Exception as x: print('kontrola_uceni', repr(x)[:150])
        f = os.environ.get('OO_TINT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'barva.safetensors')
        if os.path.exists(f):
            try: _m['tint'] = tint(f)
            except Exception as x: print('barva', repr(x)[:150])
    M, P, W = _m['m'], _m['p'], _m['w']; o = []
    with torch.no_grad():
        for w in words:
            if w not in W: W[w] = M.get_conditional_embeddings(batch_size=1, **{k: v for k, v in P.tokenizer([w], return_tensors='pt', truncation=True).items() if k in ('input_ids', 'attention_mask')})
        for x in ims:
            x = x if isinstance(x, Image.Image) else Image.fromarray(np.ascontiguousarray(x)); h = M.clip.vision_model(P.image_processor(images=x, return_tensors='pt')['pixel_values'], output_hidden_states=True, interpolate_pos_encoding=True).hidden_states; n = len(words)
            e = torch.cat([W[w] for w in words]); L = [h[i + 1].expand(n, -1, -1) for i in M.extract_layers]; r = M.decoder(L if 'eyes' not in _m else L[:2] + [through(_m['eyes'], h[EYES[0]]).expand(n, -1, -1)], e).logits.reshape(n, 352, 352); u = [i for i, w in enumerate(words) if 'old' in _m and re.search(r'blind|shutter|awning|screen', w)]
            if u and 'words' in _m: q = P.tokenizer([words[i] for i in u], return_tensors='pt', truncation=True, padding=True); e[u] = M.clip.text_projection(_m['words'](input_ids=q['input_ids'], attention_mask=q['attention_mask']).pooler_output)
            if u: r[u] = _m['old']([x[u] for x in L], e[u]).logits.reshape(len(u), 352, 352)
            t = [i for i in hues if i not in u] if 'tint' in _m else []
            if t: D, V, X = _m['tint']; q = P.tokenizer([words[i] for i in t], return_tensors='pt', truncation=True, padding=True); g = M.clip.text_projection(X(input_ids=q['input_ids'], attention_mask=q['attention_mask']).pooler_output); r[t] = D([h[i + 1].expand(len(t), -1, -1) for i in M.extract_layers[:2]] + [through(V, h[EYES[0]]).expand(len(t), -1, -1)], g).logits.reshape(len(t), 352, 352)
            o.append(r.sigmoid().float().numpy())
    return o
def maps(ims, word): return [x[0] for x in look(ims, [word])]
def slid(H, ims, way):                                                              # did a blind go down (up)? H = its maps in three pictures; the glass and the blind light up alike, so the change of the picture inside is measured -> 0..1
    import cv2; m = np.maximum(H[0], H[-1]) > .4
    if not m.any(): return 0.
    g = [cv2.GaussianBlur(cv2.resize(x, m.shape[::-1]), (0, 0), 2).astype(int) for x in ims]; d = lambda a, b: np.abs(g[a] - g[b]).max(-1) > 30; y = np.arange(m.shape[0])[:, None]; top = m & (y < np.median(np.nonzero(m)[0])); low = m & ~top
    turn = d(0, 1)[top].mean() - d(0, 1)[low].mean(); return 0. if turn * (1 if way == 'down' else -1) < -.6 else float(d(0, 2)[m].mean())   # going down covers the upper half first
STILL = .06                                                                        # a thing that got less far (part of the width of the picture) did not really go anywhere
def ground(a, b, f, g):                                                            # when the camera goes with a car, the car stays in the picture but the road under it runs: likeness of the fine detail just below and beside the thing, 1 = it stands
    import cv2; k = cv2.dilate(((a > .4) | (b > .4)).astype(np.uint8), np.ones((9, 9), np.uint8)); r = (cv2.dilate(k, np.ones((61, 61), np.uint8)) > 0) & (k == 0)
    if not k.any(): return 1.
    r &= np.arange(k.shape[0])[:, None] > np.median(np.nonzero(k)[0])
    if r.sum() < 300: return 1.
    z = [cv2.cvtColor(cv2.resize(x, k.shape[::-1], interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32) for x in (f, g)]; z = [cv2.GaussianBlur(x, (0, 0), 1) - cv2.GaussianBlur(x, (0, 0), 6) for x in z]
    if min(x[r].std() for x in z) < .5: return 1.                                  # smooth ground says nothing
    return float(np.corrcoef(z[0][r], z[1][r])[0, 1])
def travel(a, b, f, g):                                                            # how far a thing got between two pictures; when the camera follows it, the surroundings move instead
    import cv2; P = []
    for m in (a, b):
        k = m > .4
        if not k.any(): return 1.                                                  # it came or left
        y, x = np.nonzero(k); P.append((x.mean() / 352, y.mean() / 352, (k.mean()) ** .5))
    own = max(((P[0][0] - P[1][0]) ** 2 + (P[0][1] - P[1][1]) ** 2) ** .5, abs(P[0][2] - P[1][2])); s = [cv2.resize(cv2.cvtColor(np.ascontiguousarray(z), cv2.COLOR_RGB2GRAY), (160, 160)).astype(np.float32) for z in (f, g)]
    away = cv2.resize(((a <= .3) & (b <= .3)).astype(np.float32), (160, 160)); win = cv2.createHanningWindow((160, 160), cv2.CV_32F); mid = [z - (z * away).sum() / max(1., away.sum()) for z in s]; (dx, dy), sure = cv2.phaseCorrelate(mid[0] * away * win, mid[1] * away * win); return max(own * min(2., max(1., .3 / P[0][2])), (dx * dx + dy * dy) ** .5 / 160 if sure > .15 else 0., STILL + .04 if ground(a, b, f, g) < .8 else 0.)   # a small thing far away is judged by its own size
def grown(a, b):                                                                   # how many times the area of a thing changed between two pictures; 1 = it stays, or it is not seen well enough to say
    x, y = float((a > .4).mean()), float((b > .4).mean()); return 1. if min(float(a.max()), float(b.max())) < SURE or min(x, y) < .005 else max(x, y) / min(x, y)
def cut(h, most=.4): m = h > .4; return sum(float(e.mean()) > most for e in (m[:6].any(0), m[-6:].any(0), m[:, :6].any(1), m[:, -6:].any(1)))   # at how many edges of the picture a big part of the thing is cut off
def found(im, word): h = maps([im], word)[0]; return float(h.max()), float((h > .4).mean())   # -> certainty, share of the picture
TREE = r'trees?|spruces?|pines?|firs?|oaks?|birch(?:es)?|palms?|conifers?|willows?|maples?|cypress(?:es)?|bush(?:es)?|forest'; HOME = r'house|cabin|castle|cottage|tower|building|hut|barn'
TALL = r'trees?|spruces?|pines?|firs?|oaks?|birch(?:es)?|palms?|conifers?|house|cabin|tower|castle|lamps?|windmill|statue|fountain|flagpole'
GROUND = ('grass', 'lawn', 'ground', 'field', 'pavement', 'snow', 'sand')
def spot(im, what, avoid, on=GROUND):                                                         # a free place on the ground for a thing nobody said where to put -> box (x, y, width, height) 0..1, None = no ground in the picture
    avoid = [x for x in avoid if x not in on and x.split()[-1] not in GROUND + ('meadow', 'beach', 'road', 'garden', 'lake', 'sea', 'river', 'forest')]; n = len(on); H = look([im], list(on) + avoid)[0]; G = H[:n].max(0) > .4; A = H[n:].max(0) > .4 if len(H) > n else np.zeros_like(G)
    w, h = (.26, .5) if re.search(r'\b(?:%s)$' % TALL, what, re.I) else (.24, .28); S = G.shape[0]; best = None
    for x in np.arange(.01, 1 - w, .04):
        c = slice(int(x * S), int((x + w) * S)); R = np.where(G[:, c].mean(1) > .3)[0]
        if len(R) < 4: continue
        b = float(np.percentile(R, 60)) / S; y = max(0., b - h); q = G[int((b - .06) * S):int((b + .03) * S) + 1, c].mean() - 1.5 * A[int(y * S):int(b * S), c].mean()
        if best is None or q > best[0]: best = (q, (float(x), y, w, min(1 - y, b + .04 - y)))
    return best[1] if best and best[0] > .6 else None                              # better to ask than to draw over a wall
UP = r'clouds?|sun|moon|stars?|rainbows?|birds?|planes?|airplanes?|balloons?|lightning|fireworks|aurora|kites?|snowflakes?'
BY = r'in front of|behind|next to|near|beside|between|around|under|above'; ON = BY + r'|to|onto|on|into|inside|in|over|at|across|along'   # BY: next to a thing, not in it, so the place has to be marked by hand
def wish(en):                                                                      # -> what should be there, where to look for the place, the whole new sentence; None = not understood; where '' = the place is missing
    s = re.sub(r'[♪"„“”]', '', en).strip().rstrip('.!').strip(); a = lambda x: re.sub(r'^(?:the|a|an|some|any)\s+', '', x.strip(), flags=re.I)
    m = re.match(r'(?:please )?(?:remove|delete|erase|wipe|get rid of|take away|cancel|clear) (.+?)(?: (?:from|in|on|off) .+)?$', s, re.I)
    if m: return dict(co='', kde=a(m[1]), veta='')
    m = re.match(r'(?:please )?(?:instead of|in place of) (.+?),? (?:put|give|add|have|make|let there be|place|do|use) (.+)$', s, re.I) or re.match(r'(?:please )?(?:change|turn|replace|swap|convert|transform|exchange|make) (.+?) (?:to|into|with|for|by) (.+)$', s, re.I)
    if m: return dict(co=m[2], kde=a(m[1]), veta=m[2][:1].upper() + m[2][1:] + '.')
    m = re.match(r'(?:please )?(?:add|put|place|insert|fill|give|draw|complete|bring) (?:in )?(.+?) instead of (.+)$', s, re.I)
    if m: return dict(co=m[1], kde=a(m[2]), veta=m[1][:1].upper() + m[1][1:] + '.')
    m = re.match(r'(?:please )?(?:add|put|place|insert|fill|give|draw|complete|bring|let there be) (?:in )?(.+?)(?: (%s) (.+))?$' % ON, s, re.I)
    if m:
        k = (a(m[3]) if m[3] and not re.fullmatch(BY, m[2], re.I) else 'sky' if not m[3] and re.search(r'\b(?:%s)$' % UP, m[1], re.I) else ''); r = (m[2] or 'in').lower(); r = 'in' if r == 'to' and k == 'sky' else 'on' if r == 'to' else r; q = m[3] or (k and 'the sky')
        return dict(co=m[1], kde=k, veta=m[1][:1].upper() + m[1][1:] + (' %s %s.' % (r, q) if q else '.'), **(dict(navic=True) if k and k != 'sky' and r in ('on', 'in', 'onto', 'at', 'over', 'into') else {}))
    m = re.match(r'(?:please )?(?:let|make|paint|colou?r|recolou?r|dye|have) (.+?) (?:be |to be |become |in )?((?:(?:very|more|dark|light|bright|deep) )?\w+)$', s, re.I) or re.match(r'(.+?) (?:should be|will be|to be|is|are) (.+)$', s, re.I)
    if m: return dict(co=m[2] + ' ' + a(m[1]), kde=a(m[1]), veta='%s is %s.' % (m[1][:1].upper() + m[1][1:], m[2]))
    return None
