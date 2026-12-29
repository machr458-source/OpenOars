# The small AI (Qwen3.5 2B, Apache-2.0): writes only the scene (place, light, one movement) and looks at the sketch when the check hesitates. How things look comes from the dictionary and the library, not from it.
#   python mala.py in.json out.json        in = [[wish, facts, 'scena', 'zblizka' or 'fix:what was missing'], [original, translation, 'oprav'] = right words, [sentence, '', 'pohyb'] = only what moves, [sentence, '', 'ruchy'] = what is heard, ['Wish: ...' or 'Shot: ...', '', 'hudba'] = music and its tempo]; a process of its own, so the memory is free again afterwards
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
First the ONE action the sentence itself names, done slowly and calmly by the same thing. If the sentence names no movement, a person or an animal stays in its place and only breathes, blinks or slightly turns the head. Never invent an action: nobody picks up, lifts, holds, drops, throws, eats, jumps, falls or walks away unless the sentence says so. Then what moves a little beside or behind it: grass, leaves, water, smoke, steam, clouds, clothes or fur.
The examples only show the way, take no things or animals from them. Name only things from the sentence and things that always belong to them. Buildings, furniture and things lying on a table never move. If the main thing is still, only air, light, steam, water or clouds move. Whoever walks, runs, swims or drives does it almost on the spot and stays inside the picture. Nothing happens after something else. No looks, no colours, no sounds, no camera.'''
KIN = [r'gull|bird|eagle|hawk|crow|owl|duck|swan|parrot|dragon', r'dogs?|cats?|horse|cow|bear|fox|deer|wolf|hare|rabbit|lion|elephant|sheep|goat|hens?|chicken', r'\w*m[ae]n|baker|blacksmith|baby|wom[ae]n|boy|girl|child\w*|grand\w+|granny|people|crew|crowd|chief|king|queen|farmer|firefighter|sailors?|friends?|cook|knight|soldier\w*', r'car|tractor|truck|bus|train|locomotive|lorry|motorcycle|bicycle|excavator|crane', r'ship|boat|sail\w*|raft', r'machine|lathe|drill|saw|press|engine|robot', r'houses?|church|wall|window|shutters?|blinds?|awning|door|gate|pergola|terrace|garage', r'sea|waves?|storm|river|lake|waterfall|lighthouse', r'table|shelf|cups?|teapot|vase|cake|bottle|plate']   # things that move in the same way
def like(en, n=5):                                                                 # the n proven examples closest to the shot: vzory.json (54 lines written on the pattern of the clip Raise the Oars and of the shots that came out in our trials) and the user's own winners in engine/vzory_moje.json -> [(shot, movement)], the closest last, it has the most weight
    H = os.path.dirname(os.path.abspath(__file__)); L = []
    for f in (os.path.join(H, 'vzory.json'), os.path.join(os.path.dirname(H), 'vzory_moje.json')):
        try: L += [tuple(x[:2]) for x in json.load(open(f, encoding='utf-8'))]
        except (OSError, ValueError, TypeError): pass
    W = lambda t: {w[:5] for w in re.findall(r'[a-z]{3,}', t.lower())} - set('the and with from into over under front behind beside their his her its through along'.split()) - {'behin', 'besid', 'throu'}
    G = lambda t, R: {i for i, r in enumerate(R) if re.search(r'\b(?:%s)' % r + r'\b' * (R is KIN), t, re.I)}; w, k, a = W(en), G(en, KIN), G(en, ACTS)
    return sorted(L, key=lambda x: 2 * len(w & W(x[0])) + 3 * len(k & G(x[0], KIN)) + 3 * len(a & G(x[0], ACTS)) - 2 * len(G(x[0], ACTS) - a))[-n:]
# The movement the user wrote stays; what the small AI made up on top of it goes away. Of 10 shots with its sentences only 3 came out clean: a feed bag dropping into a mouth, dogs jumping out of the picture, a wave over the whole lighthouse.
ACTS = [r'walk|run|ran|gallop|trot|chas|swim|driv|rid(?:e|ing)|sail|arriv|leaving|leaves\s+(?:the|its|his|her)\b|com(?:e|ing)|go(?:es|ing)?\b|cross|climb|crawl|march|plough|plow|fl(?:y|ies|ew)|pass(?:es|ing)?\b|mov\w+\s+(?:\w+\s+){0,2}(?:forward|along|through|across|away|ahead|toward)|step', r'jump|leap|hop(?:s|ping)|bound(?:s|ing)',
        r'slid|unroll|roll(?:s|ing)?\b|open(?:s|ing)\b|clos(?:es|ing)\b|extend|descend|lower(?:s|ing)|go(?:es|ing)\s+(?:down|up)|com(?:es|ing)\s+(?:down|up)|(?:pull|rais|lift)\w*'] + r'hold|held|lift|rais|pick|drop|throw|grab|catch(?!\w* (?:the )?(?:\w+ )?light)|push|put|takes|taking|giv|carr|feed|scatter|eats|eating|bite|biting|drink|hug|touch|reach|danc|flip|fight|pour|tilt|places|placed|placing|fall|crash|shatter|burst|explod|splash|spark|break|collaps|smash'.split('|')   # ways to say the same action; one of them in the shot allows the others
AIR = r'\b(?:wind|breeze|air|waves?|water|river|stream|sea|smoke|steam|clouds?|fog|mist|grass|leaves|leaf|branch(?:es)?|flowers?|rain|snow\w*|\w*light|sun|dust|fur|hair|clothes|coat|flames?|fire|shadows?|curtains?)\b'
def calm(en, go):                                                                  # en = the shot, go = its movement by the small AI -> only what the shot names itself, '' = nothing is left
    if not re.search(r'forward|ahead|toward', en): go = re.sub(r'(?<!lean)(?<!leans)\s+(?:forward|ahead|toward?s? the camera)\b', '', go)
    W = lambda t: set(re.findall(r'[a-z]{3,}', t.lower())); P = [W(c) for _, g in like(en) for c in re.split(r'[.,]', g) if c.strip()]; B = lambda t: {i for i in range(5) if re.search(r'\b(?:%s)\b' % KIN[i], t, re.I)}; own = B(en)
    foreign = lambda x: B(x) - own or not own & {0, 1, 2} and re.search(r'\bbreath', x)   # a cat that is not in the shot, a church that breathes
    proven = lambda x: any(len(W(x) & g) >= .7 * len(W(x)) for g in P)             # said just like in a proven example
    made_up = lambda x: foreign(x) or not proven(x) and any((m := re.search(r'\b(?:%s)' % a, x, re.I)) and not re.search(r'\b(?:rain|snow\w*|light|leaves)\b' if a in ('fall', 'crash', 'splash', 'burst') else AIR, x[:m.start()], re.I) and not re.search(r'\b(?:%s)' % a, en, re.I) for a in ACTS); keep = []
    for x in filter(None, (x.strip() for x in go.split('.'))):
        c = x.split(', '); n = next((i for i, y in enumerate(c) if made_up(y)), len(c)); n < len(c) and print('  vymysleny pohyb pryc:', ', '.join(c[n:]), flush=True); n and keep.append(', '.join(c[:n]))
    return '. '.join(keep) + '.' * bool(keep)
STILL = 'The movement is small, slow and calm.'     # when nothing is left; a movement in the shot itself is still said by the shot
# What is HEARD: the models for music and sounds got the description of the picture ("a fox runs through a forest") and made what they liked of it.
SOUND = '''You get one shot of a video. Write what can be heard in it, for a model that makes sounds: one line in plain English, at most 22 words. Two or three concrete sounds with their character and what makes them, the main one first. Only sounds, nothing that is just seen, no colours, no music, no speech, no camera.'''
SOUNDS = [('A white horse pulls a cart full of hay along a field road.', 'Slow heavy hoof steps on a dirt road, wooden cart wheels creaking, light wind in the grass.'), ('A candle burns on a table in a quiet room.', 'Soft quiet flicker of a candle flame, faint room silence, a distant clock ticking.'), ('An excavator digs a hole.', 'Deep diesel engine rumble, metal bucket scraping into gravel, stones falling down.')]
SONG = '''You get a wish for music or one shot of a video. Write the description of instrumental background music that fits it, for a model that makes music: one line in plain English, at most 26 words: genre, mood, two or three named instruments and how they are played, the sound. Say first what the wish names. No singing, no story, no picture, no tempo in numbers.
Then write | and the tempo as one number: slow 60 to 80, middle 90 to 120, fast 130 to 160.'''
SONGS = [('Shot: A white horse pulls a cart full of hay along a field road.', 'Warm pastoral folk, peaceful and sunny, gently plucked acoustic guitar, soft wooden flute melody, light upright bass, close natural sound | 76'), ('Wish: wild pirate music with drums', 'Wild pirate sea shanty instrumental, big booming tom drums on every beat, stomping percussion, fast fiddle melody, accordion chords, raw powerful sound | 138'), ('Shot: A thief walks through a dark museum.', 'Tense dark spy film score, sneaking plucked double bass, muted trumpet, quiet brushed drums, dry close sound | 92')]
def tune(y):                                                                       # "description | 92" -> what hudba.py takes: "description|bpm=92"
    t, _, b = y.partition('|'); b = re.search(r'\d{2,3}', b); return t.strip(' .') + ', instrumental' * ('instrumental' not in t.lower()) + ('|bpm=%d' % min(160, max(55, int(b[0]))) if b else '')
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
        if way in ('ruchy', 'hudba'): M = [dict(role='system', content=SOUND if way == 'ruchy' else SONG)] + [dict(role=r, content=c) for x in (SOUNDS if way == 'ruchy' else SONGS) for r, c in zip(('user', 'assistant'), x)] + [dict(role='user', content=wish)]
        if way in ('oprav', 'pohyb', 'pohyb2'): M = [dict(role='system', content=CHECK if way == 'oprav' else MOVE)] + [dict(role=r, content=c) for x in (CHECKS if way == 'oprav' else like(wish)) for r, c in zip(('user', 'assistant'), x)] + [dict(role='user', content='Original: %s\nTranslation: %s' % (wish, facts) if way == 'oprav' else wish)]; way == 'pohyb2' and torch.manual_seed(i)
        x = t.apply_chat_template(M, add_generation_prompt=True, enable_thinking=False, return_tensors='pt', return_dict=True).to(dev)
        with torch.no_grad(): y = m.generate(**x, max_new_tokens=80, **(dict(do_sample=True, temperature=.6, top_p=.9) if way == 'pohyb2' else dict(do_sample=False)))   # pohyb2 = another try of the same, to choose from
        y = t.decode(y[0][x['input_ids'].shape[1]:], skip_special_tokens=True).strip().replace('\n', ' '); o.append(y if way == 'hudba' else y[:y.rfind('.') + 1] or y); seen(i + 1)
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
