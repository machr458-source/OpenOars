# The small AI (Qwen3.5 2B, Apache-2.0): writes only the scene (place, light, one movement) and looks at the sketch when the check hesitates. How things look comes from the dictionary and the library, not from it.
#   python mala.py in.json out.json        in = [[wish, facts, 'scena', 'zblizka' or 'fix:what was missing'], [original, translation, 'oprav'] = right words, [sentence, '', 'pohyb'] = only what moves]; a process of its own, so the memory is free again afterwards
import os, sys, json, re; os.environ['USE_HUB_KERNELS'] = 'NO'                         # transformers would download foreign code for speed and run it (it also needs triton, which is not on Windows)
REPO = 'Qwen/Qwen3.5-2B'; FILES = ['*.json', '*.jinja', '*.txt', '*.safetensors']; LOW, HIGH = .01, .99   # between these answers of the check the small AI is asked (POPE, 450 photos: check alone 84.3 %, asked between .1 and .9 87.0 %, between .01 and .99 89.0 %, small AI alone 89.6 %)
RULES = '''You get a short wish for one shot of a realistic video and facts about the main thing. How the thing looks is already written elsewhere, so do not describe its colour, shape or material.
Write only the scene, two or three short sentences in plain English, present tense, at most 45 words: where it is and what is in the background, the light, and ONE slow simple movement that fits it.
Everything the wish says must stay as it is, even when it is strange. If the wish names no place, choose one where the thing is normally found, use the facts. Everything has to fit together like in nature: in winter there are no green leaves, water always flows or moves, plants move a little. Do not add water, snow or rain unless the wish says so. No people, no other animals, no text, no music, no camera movement.'''
AGAIN = '''\nThe first picture was wrong: the main thing could not be seen. Write a simpler scene: the whole main thing stands in the middle, nothing covers it and nothing of it is cut off, and the background is plain and far away.'''
SHOW = [('Wish: A hare.\nFacts: Hares live in open fields and meadows.', 'It sits in dewy grass at the edge of a meadow, with a blurred forest behind it. Low morning sun shines from the side. It slowly turns its head.', 'It sits in the middle of the picture, all of it can be seen. Behind it is only a blurred green meadow in soft morning light. It slowly turns its head.'),
        ('Wish: A lathe in a forest.\nFacts: machine tool for shaping metal or wood', 'It stands on mossy ground between tall trees. Soft daylight falls through the leaves. Its spindle slowly turns.', 'It stands whole in the middle on mossy ground. The trees are far behind it and blurred. Its spindle slowly turns.')]
LOOK = '''You get the name of a thing. Write ONE sentence of at most 25 words in plain English that says how it looks in a photo: its shape, its parts, its usual colour and material. Only what can be seen, nothing about its use or history.'''
LOOKS = [('hedgehog', 'The hedgehog is a small round animal with short brown spines on its back, a pointed face, a black nose and short legs.'), ('anvil', 'The anvil is a heavy dark iron block with a flat top, a pointed horn on one side and a narrow waist, standing on a tree stump.')]
FIX = '''\nThe first picture was wrong: "%s" was missing in it. Say in the first sentence where exactly it is in the picture, near and clearly visible, not covered, and how the main thing meets it or passes it.'''
# Two jobs learnt from the clip Raise the Oars (128 prompts, 107 of its videos looked through: the camera ran away in 8 of 37 without "static camera" and in 1 of 36 with it): right words, and only what moves. The fixed part of the sentence (camera, no blur) is added by shot(), the small AI cannot forget it.
CHECK = '''You check a machine translation of one sentence. If every word is right, repeat the translation unchanged. If a word is nonsense or wrong, correct only that word. Never add things, never leave things out, keep every place, number and colour. Answer with one line, the English sentence only.'''
CHECKS = [('Original: Pejsek hlídá ovce na kopci.\nTranslation: The dog watches sheep on a hill.', 'The dog watches sheep on a hill.'), ('Original: Kombajn seká obilí.\nTranslation: The combine axes grain.', 'The combine harvests grain.'), ('Original: Jeřáb zvedá trám nad zasněženým dvorem.\nTranslation: The crane lifts a beam above the snow yard.', 'The crane lifts a beam above the snowy yard.')]
MOVE = '''A sharp first picture of the shot already exists. You get what it shows. Write how it moves, for a video model: two or three short sentences in plain English, present tense, at most 40 words.
First the ONE action from the sentence, done slowly and calmly by the same thing. Then what moves a little beside or behind it: grass, leaves, water, smoke, steam, clouds, clothes or fur.
Name only things from the sentence and things that always belong to them. Buildings, furniture and things lying on a table never move. If the main thing is still, only air, light, steam, water or clouds move. Whoever walks, runs, swims or drives stays inside the picture. Nothing happens after something else. No looks, no colours, no sounds, no camera.'''
MOVES = [('A white horse pulls a cart full of hay along a field road.', 'The horse slowly walks forward and the cart rolls behind it, its wheels turn. The hay trembles a little. The grass on both sides moves in the light wind.'), ('A vase and a clock stand on a shelf.', 'The vase and the clock stay in their place. The light from the side softly changes and fine dust slowly floats in the air.'), ('A seagull flies above the sea.', 'The seagull flaps both long wings in slow complete strokes, high above its back and then all the way down. Its body lifts with every stroke. Small waves roll below it.'), ('Sailors hold raised oars on a ship.', 'The sailors hold the oars almost still, the oars only sway very slightly. Their clothes move in the wind and small waves slowly pass the ship.'), ('A deer walks in a clearing.', 'The deer slowly lifts one leg after another, walks almost on the spot and stays in the middle of the picture. Its ears turn. The grass around it moves in the light wind.'), ('An awning slides out over a terrace.', 'The awning slowly slides out in one smooth straight movement. The terrace and the wall stay in their place. The leaves behind them tremble in the light wind.')]
def shot(en, go, face=False, camera='Static camera, locked shot.'): return ('%s %s. %s.%s Slow calm natural movement, no motion blur, sharp fine detail.' % (camera, en.rstrip('. '), go.rstrip('. '), ' The whole movement stays inside the picture.' * bool(camera.startswith('Static') and re.search(r'\b(?:walk|run|gallop|swim|driv|step|jump|crawl|roll|mov|fl(?:y|ies))\w*\s+(?:\w+\s+)?(?:forward|along|through|across|away|ahead)', go)))).strip() + ' Sharp detailed realistic face with clear eyes.' * bool(face)   # the pattern that worked: camera, who and where, one slow action, what moves around
def able(c):                                                                       # c = the card (name, GB); without a card the processor writes the scene, if the computer has enough memory
    if c and c[1] >= 7.5: return True
    try: import psutil; return psutil.virtual_memory().total > 14e9
    except Exception: return False
def load(looks=False):
    import torch; from transformers import AutoTokenizer, AutoModelForImageTextToText, AutoImageProcessor; from zvuk.verze import at; dev = 'cuda' if torch.cuda.is_available() else 'cpu'; t = AutoTokenizer.from_pretrained(REPO, **at(REPO)); t.padding_side = 'left'
    return t, AutoModelForImageTextToText.from_pretrained(REPO, dtype=torch.bfloat16 if dev == 'cuda' or os.environ.get('OO_SMALL') else torch.float32, device_map={'': dev}, use_kernels=False, **at(REPO)).eval(), dev, AutoImageProcessor.from_pretrained(REPO, backend='pil', **at(REPO)) if looks else None
def write(J, seen=lambda n: None):                                                 # -> one scene for every [wish, facts, way]
    import torch; t, m, dev, _ = load(); o = []
    for i, (wish, facts, way) in enumerate(J):
        n = 2 if way == 'zblizka' else 1; plain = way == 'look'; ask = lambda w, f: 'Wish: %s\nFacts: %s' % (w, f or 'none')
        M = [dict(role='system', content=RULES + (FIX % way[4:] if way.startswith('fix:') else AGAIN if n == 2 else ''))] + [dict(role=r, content=c) for x in SHOW for r, c in (('user', x[0]), ('assistant', x[n]))] + [dict(role='user', content=ask(wish, facts))]
        if plain: M = [dict(role='system', content=LOOK)] + [dict(role=r, content=c) for x in LOOKS for r, c in zip(('user', 'assistant'), x)] + [dict(role='user', content=wish)]
        if way in ('oprav', 'pohyb'): M = [dict(role='system', content=CHECK if way == 'oprav' else MOVE)] + [dict(role=r, content=c) for x in (CHECKS if way == 'oprav' else MOVES) for r, c in zip(('user', 'assistant'), x)] + [dict(role='user', content='Original: %s\nTranslation: %s' % (wish, facts) if way == 'oprav' else wish)]
        x = t.apply_chat_template(M, add_generation_prompt=True, enable_thinking=False, return_tensors='pt', return_dict=True).to(dev)
        with torch.no_grad(): y = m.generate(**x, max_new_tokens=80, do_sample=False)
        y = t.decode(y[0][x['input_ids'].shape[1]:], skip_special_tokens=True).strip().replace('\n', ' '); o.append(y[:y.rfind('.') + 1] or y); seen(i + 1)
    return o
WAY = '''You get what the first picture shows, what the last picture shows and a wish. One video shot goes from the first picture to the last one without a cut.
Write exactly four lines, each one short sentence in plain English, present tense, at most 22 words:
1. what starts to move in the first picture and where the camera goes,
2. what is on the way between the two places: a door, a corridor, a path or a landscape that joins them,
3. how the camera arrives at the last picture,
4. one still picture from the middle of the way: the door, corridor or path from line 2, seen from the first place, and behind it the last place with its things.
Use only things from the pictures and the wish, and what is needed between them. No people, no text, no numbers.'''
WAYS = ('First: A small kitchen with a wooden table and a window.\nLast: A garden with an apple tree and a white bench.\nWish: we go out to the garden', 'The camera moves slowly past the wooden table towards the back door of the kitchen.\nThe door opens and the camera passes over a stone step into bright daylight.\nThe camera glides over the grass and stops in front of the apple tree and the white bench.\nAn open wooden door in the middle of a dark kitchen wall, and behind it a sunny garden with an apple tree and a white bench.')
def way(J):                                                                        # [[wish, [first picture, last picture], 'way']] -> [three sentences and what the picture in the middle shows, on four lines, '' = it did not work]
    import torch; from PIL import Image; t, m, dev, P = load(True); pad = t.convert_tokens_to_ids('<|image_pad|>'); o = []
    def ask(M, im=None, n=90):
        z = t.apply_chat_template(M, add_generation_prompt=True, enable_thinking=False, tokenize=False); k = {}
        if im is not None: k = dict(P(images=[im], return_tensors='pt')); z = z.replace('<|image_pad|>', '<|image_pad|>' * (int(k['image_grid_thw'][0].prod()) // P.merge_size ** 2))
        z = t(z, return_tensors='pt'); k.update(z)
        if im is not None: k['mm_token_type_ids'] = (z['input_ids'] == pad).long()
        with torch.no_grad(): y = m.generate(**{a: b.to(dev) for a, b in k.items()}, max_new_tokens=n, do_sample=False)
        return t.decode(y[0][z['input_ids'].shape[1]:], skip_special_tokens=True).strip()
    for wish, F, _ in J:
        D = []
        for f in F: i = Image.open(f).convert('RGB'); i.thumbnail((448, 448)); D.append(ask([dict(role='user', content=[dict(type='image'), dict(type='text', text='Say in one short sentence what place and what things this picture shows. At most 20 words.')])], i, 50).split('\n')[0])
        y = ask([dict(role='system', content=WAY), dict(role='user', content=WAYS[0]), dict(role='assistant', content=WAYS[1]), dict(role='user', content='First: %s\nLast: %s\nWish: %s' % (*D, wish or 'none'))], n=170)
        L = [x for x in (re.sub(r'^\s*\d[.)]\s*', '', x).strip() for x in y.split('\n')) if x]; o.append('\n'.join(L) if len(L) == 4 else ''); print('  way:', D, L, flush=True)
    return o
def see(Q):                                                                        # [(picture, thing or a whole question?)] -> is it there? only for a moment on the card, then the video model gets it back
    import torch; from PIL import Image; t, m, dev, P = load(True); o = []; yes, no = [sorted({t.encode(x, add_special_tokens=False)[0] for x in X}) for X in (('Yes', 'yes'), ('No', 'no'))]; pad = t.convert_tokens_to_ids('<|image_pad|>')
    try:
        for im, w in Q:
            i = Image.fromarray(im); i.thumbnail((448, 448)); x = P(images=[i], return_tensors='pt'); n = int(x['image_grid_thw'][0].prod()) // P.merge_size ** 2
            z = t(t.apply_chat_template([dict(role='user', content=[dict(type='image'), dict(type='text', text=(w if w.endswith('?') else 'Is there a %s in the image?' % w) + ' Answer only Yes or No.')])], add_generation_prompt=True, enable_thinking=False, tokenize=False).replace('<|image_pad|>', '<|image_pad|>' * n), return_tensors='pt'); z['mm_token_type_ids'] = (z['input_ids'] == pad).long(); z.update(pixel_values=x['pixel_values'], image_grid_thw=x['image_grid_thw'])
            with torch.no_grad(): y = m(**{k: v.to(dev) for k, v in z.items()}, logits_to_keep=1).logits[0, -1].float()
            o.append(bool(y[yes].logsumexp(0) > y[no].logsumexp(0)))
    finally: del m; import gc; gc.collect(); dev == 'cuda' and torch.cuda.empty_cache()
    return o
if __name__ == '__main__':                                                         # the folder of this file must leave the path: zvuk.py in it would hide the package zvuk
    sys.path[0] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try: J = json.load(open(sys.argv[1], encoding='utf-8')); json.dump(way(J) if J[0][2] == 'way' else write(J, lambda n: print('KROK', round(100 * n / len(J)), flush=True)), open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
    except BaseException:                                                          # why it did not work stays in engine/mala.txt; the video is made without it
        import traceback; x = traceback.format_exc(); open(os.path.join(sys.path[0], 'mala.txt'), 'w', encoding='utf-8').write(x); print(x, flush=True); raise SystemExit(1)
