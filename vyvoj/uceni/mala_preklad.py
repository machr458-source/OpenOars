# Teaches the small AI (Qwen3.5 2B) to put right what the translator (Marian) gets wrong. A real LoRA, 16 bit (the 4 bit one is not recommended for Qwen3.5); needs about 6 GB of the card and nothing new installed.
# Data: Tatoeba, sentences Czech - English translated by people (CC BY 2.0 FR, tatoeba.org). Marian translates the Czech side, half of them deliberately carelessly, so that it makes nonsense; the answer is the sentence of a person, or the translation unchanged when it was right.
# Exam: EXAM below, 60 wishes that are never learnt, for each the English words that must be there. The new one is kept only when it is better than the small AI with examples and than Marian alone.
#   python mala_preklad.py [minutes=60] [pairs=6000] [few]        results in nocni/uceni/preklad: preklad.txt, zkouska.json, lora.safetensors
import os, sys, re, json, time, bz2, random, math, urllib.request
ARGS = dict(a.split('=') for a in sys.argv[1:] if '=' in a); FEW = 'few' in sys.argv; sys.argv = sys.argv[:1]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [os.path.join(ROOT, 'vyvoj', 'zkouska')]; import night as G; v = G.v
from zvuk import mala; import torch
D = os.environ.get('OO_PREKLAD') or os.path.abspath(os.path.join(ROOT, '..', 'nocni', 'uceni', 'preklad')); os.makedirs(D, exist_ok=True); F = lambda n: os.path.join(D, n); URL = 'https://downloads.tatoeba.org/exports/per_language/'; RANK = 16
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(F('preklad.txt'), 'a', encoding='utf-8').write(s + '\n')
EXAM = [('Soustruh v dílně obrábí kov.', 'lathe', 'metal'), ('Modrý traktor oře pole.', 'blue', 'tractor', 'plou?gh|plow', 'field'), ('Kombajn seče pšenici za soumraku.', 'combine|harvester', 'wheat', 'dusk|twilight'), ('Kapr plave v rybníku mezi rákosím.', 'carp', 'pond', 'reeds?'), ('Tesař hobluje dlouhé prkno.', 'carpenter', 'plan(e|es|ing)\\b', 'board|plank'), ('Veverka louská ořech na větvi.', 'squirrel', 'nut|walnut', 'branch'),
        ('Pekař vytahuje chleby z pece.', 'baker', 'bread|loaves', 'oven'), ('Vrtulník přistává na louce.', 'helicopter', 'land', 'meadow'), ('Čáp stojí na jedné noze na komíně.', 'stork', 'one (leg|foot)', 'chimney'), ('Markýza se vysouvá nad terasou.', 'awning', 'terrace|patio'), ('Starý mlýn mele u potoka.', 'mill', 'grind|mill(s|ing)\\b', 'stream|brook|creek'), ('Kočár tažený dvěma koňmi jede po dlažbě.', 'carriage|coach', 'two', 'horses', 'cobble|paving|pavement'),
        ('Zmrzlý vodopád ve skalách.', 'frozen', 'waterfall', 'rocks?|cliffs?'), ('Rybář táhne síť do člunu.', 'fisherman', 'net', 'boat'), ('Hříbě pije ze studánky.', 'foal|colt', 'drink', 'spring|well'), ('Parní lokomotiva přijíždí do zasněženého nádraží.', 'steam', 'locomotive|engine|train', 'snowy|snow-covered|snowed', 'station'), ('Kovář kuje rozžhavenou podkovu na kovadlině.', 'blacksmith', 'forg|hammer', 'horseshoe', 'anvil'), ('Žlutý bagr nakládá hlínu na náklaďák.', 'yellow', 'excavator|digger', 'soil|dirt|earth|clay', 'truck|lorry'),
        ('Šedá látková roleta pomalu sjíždí dolů.', 'gr[ae]y', 'fabric|cloth', 'blind|shade', 'down'), ('Stará tramvaj zatáčí na náměstí v mlze.', 'tram|streetcar', 'square', 'fog|mist'), ('Plachetnice pluje kolem ledovce.', 'sailboat|sailing (ship|boat)', 'iceberg|glacier'), ('Dřevorubec řeže motorovou pilou kmen.', 'lumberjack|logger|woodcutter', 'chainsaw', 'trunk|log'), ('Včelař vyndává plást z úlu.', 'beekeeper', 'honeycomb|comb|frame', 'hive'), ('Jeřáb zvedá ocelový nosník.', 'crane', 'lift|rais|hoist', 'steel', 'beam|girder'),
        ('Srnka se pase na mýtině.', 'doe|roe|deer', 'graz', 'clearing|glade'), ('Kos sedí na plotě.', 'blackbird', 'fence'), ('Ježek se choulí v listí.', 'hedgehog', 'curl|huddl|crouch', 'leaves'), ('Hrnčíř točí mísu na kruhu.', 'potter', 'bowl', 'wheel'), ('Sklář fouká vázu.', 'glass', 'blow', 'vase'), ('Švec zašívá botu.', 'shoemaker|cobbler', 'sew|stitch|mend', 'shoe|boot'),
        ('Žebřiňák stojí u stodoly.', 'cart|wagon', 'barn'), ('Pára stoupá z hrnce na plotně.', 'steam', 'pot', 'stove|hob|cooker'), ('Rampouchy visí ze střechy.', 'icicles', 'hang', 'roof'), ('Husa vede housata k vodě.', 'goose', 'goslings', 'water'), ('Lanovka stoupá nad smrky.', 'cable car|cableway|funicular|gondola', 'spruce'), ('Svářeč svařuje trubku.', 'welder', 'weld', 'pipe|tube'), ('Fréza ořezává hliníkový blok.', 'mill|cutter', 'alumini?um', 'block'), ('Hodinář skládá kapesní hodinky.', 'watchmaker|clockmaker', 'pocket watch'),
        ('Zedník klade cihly do malty.', 'bricklayer|mason', 'bricks', 'mortar'), ('Vor pluje po klidné řece.', 'raft', 'calm|quiet', 'river'), ('Pavouk přede síť mezi trámy.', 'spider', 'spin|weav', 'web', 'beams|rafters'), ('Ovčák žene stádo přes brod.', 'shepherd', 'herd|flock|sheep', 'ford'), ('Dílenský svěrák drží trubku.', 'vi[cs]e', 'hold', 'pipe|tube'), ('Káně krouží nad strništěm.', 'buzzard|hawk', 'circl', 'stubble'), ('Vydra klouže po břehu do vody.', 'otter', 'slid|slip|glid', 'bank|shore', 'water'), ('Lucerna se houpe na lodi.', 'lantern', 'sway|swing|rock', 'ship|boat'),
        ('Pokrývač pokládá tašky na střechu.', 'roofer', 'tiles', 'roof'), ('Sypač sype silnici.', 'gritter|spreader|salt', 'road'), ('Sněžný pluh odhrnuje závěje.', 'snow ?plou?w|snow ?plough', 'drifts?'), ('Žaluzie se naklánějí proti slunci.', 'blinds|louvers|shutters', 'tilt|lean', 'sun'), ('Bříza se ohýbá ve větru.', 'birch', 'bend', 'wind'), ('Kachna čechrá peří.', 'duck', 'preen|ruffl|fluff', 'feathers'), ('Čmelák leze po jeteli.', 'bumblebee', 'crawl|climb|creep', 'clover'), ('Truhlář brousí desku stolu.', 'joiner|carpenter|cabinet', 'sand|grind|polish', 'table'),
        ('Vodní kolo se točí pod mostem.', 'water ?wheel', 'turn|spin|rotat', 'bridge'), ('Mlha se válí nad rašeliništěm.', 'fog|mist', 'bog|peat|moor'), ('Kotva klesá ke dnu.', 'anchor', 'sink|fall|drop|descend|go', 'bottom|seabed'), ('Kůň táhne pluh.', 'horse', 'pull|draw|drag', 'plou?gh|plow'), ('Hajný obchází krmelec.', 'gamekeeper|forester|ranger|warden', 'feed|rack|manger'), ('Obloha hoří červánky.', 'sky', 'red|crimson|dawn|sunset|glow')]
def right(a, L): return all(re.search(r'\b(?:%s)' % w, a, re.I) for w in L)        # every thing of the wish is named
def points(A): return [right(a, x[1:]) for a, x in zip(A, EXAM)]
def get(n):
    f = F(os.path.basename(n))
    if not os.path.exists(f): urllib.request.urlretrieve(URL + n, f + '.x'); os.replace(f + '.x', f)
    return [l.rstrip('\n').split('\t') for l in bz2.open(f, 'rt', encoding='utf-8')]
def pairs(n):                                                                      # [(Czech, English)] - short whole sentences about something; those that name a thing from our library come first
    if os.path.exists(F('pary.json')): return json.load(open(F('pary.json'), encoding='utf-8'))[:n]
    from zvuk import slovnik; L = get('ces/ces-eng_links.tsv.bz2'); C = {x[0]: x[2] for x in get('ces/ces_sentences.tsv.bz2')}; need = {x[1] for x in L}; E = {x[0]: x[2] for x in get('eng/eng_sentences.tsv.bz2') if x[0] in need}; o = {}
    for a, b in L:
        c, e = C.get(a), E.get(b)
        if c and e and 3 <= len(c.split()) <= 14 and 3 <= len(e.split()) <= 18 and not re.search(r'[?"„“:;]|\b(Tom|Mary|Boston)', c + e) and not v.STOP.search(e): o.setdefault(c, e)
    P = list(o.items()); random.Random(1).shuffle(P); P.sort(key=lambda x: -len(slovnik.things(x[1]))); say('Tatoeba:', len(P), 'usable pairs'); json.dump(P, open(F('pary.json'), 'w', encoding='utf-8'), ensure_ascii=False); return P[:n]
def marian(S, careless=False):
    from transformers import MarianMTModel, MarianTokenizer; from zvuk.verze import at; n = 'Helsinki-NLP/opus-mt-cs-en'; k = at(n, 'refs/pr/1'); t = MarianTokenizer.from_pretrained(n, **k); m = MarianMTModel.from_pretrained(n, use_safetensors=True, **k).to(DEV).eval(); m.generation_config.max_length = None; o = []; torch.manual_seed(1)
    with torch.no_grad():
        for i in range(0, len(S), 64): o += t.batch_decode(m.generate(**t(S[i:i + 64], return_tensors='pt', padding=True).to(DEV), max_new_tokens=60, **(dict(do_sample=True, num_beams=1, temperature=1.25, top_k=60) if careless else dict(num_beams=4))), skip_special_tokens=True)
    return o
def near(a, b):                                                                    # how much two sentences share, 0 to 1: groups of three letters
    g = lambda s: {s[i:i + 3] for i in range(len(s) - 2)}; a, b = [g(re.sub(r'\W+', ' ', x.lower())) for x in (a, b)]; return 2 * len(a & b) / max(1, len(a) + len(b))
def examples(P):                                                                   # [(Czech, translation, answer)]
    S = [c for c, _ in P]; A, B = marian(S), marian(S, True); o = []
    for (c, e), a, b in zip(P, A, B):
        k = a if near(a, e) > .55 else e                                           # said well in other words: nothing to correct
        o.append((c, a, k)); near(b, k) < .8 and o.append((c, b, k))
    random.Random(2).shuffle(o); return o
def ask(c, a): return [dict(role='system', content=mala.CHECK), dict(role='user', content='Original: %s\nTranslation: %s' % (c, a))]
class Lora(torch.nn.Module):
    def __init__(s, l): super().__init__(); s.l = l; s.A = torch.nn.Parameter(torch.randn(RANK, l.in_features, device=l.weight.device) / RANK ** .5 * .1); s.B = torch.nn.Parameter(torch.zeros(l.out_features, RANK, device=l.weight.device)); s.on = True
    def forward(s, x): y = s.l(x); return y + ((x.float() @ s.A.T) @ s.B.T).to(y.dtype) if s.on else y
def dress(m):                                                                      # puts the add-on on the text part, the eyes stay as they are
    L = {}
    for n, x in list(m.named_modules()):
        if isinstance(x, torch.nn.Linear) and 'language_model' in n and n.rsplit('.', 1)[-1] in ('q_proj', 'v_proj', 'o_proj', 'in_proj_qkvz', 'in_proj_qkv', 'out_proj', 'up_proj', 'down_proj'): p, k = n.rsplit('.', 1); L[n] = Lora(x); setattr(m.get_submodule(p), k, L[n])
    return L
def answers(t, m, J, shots):                                                       # shots = with the examples from mala.py, as the program does it today
    o = []; X = [dict(role=r, content=c) for x in mala.CHECKS for r, c in zip(('user', 'assistant'), x)]
    for c, a in J:
        M = ask(c, a); M = M[:1] + (X if shots else []) + M[1:]; x = t.apply_chat_template(M, add_generation_prompt=True, enable_thinking=False, return_tensors='pt', return_dict=True).to(DEV)
        with torch.no_grad(): y = m.generate(**x, max_new_tokens=50, do_sample=False)
        o.append(t.decode(y[0][x['input_ids'].shape[1]:], skip_special_tokens=True).strip().split('\n')[0])
    return o
def batch(t, B):
    X = []
    for c, a, k in B: q = t.apply_chat_template(ask(c, a), add_generation_prompt=True, enable_thinking=False, tokenize=False); q, r = t(q, add_special_tokens=False).input_ids, t(k, add_special_tokens=False).input_ids + [t.convert_tokens_to_ids('<|im_end|>')]; X.append((q + r, [-100] * len(q) + r))
    n = max(len(x) for x, _ in X); pad = t.pad_token_id; f = lambda y, z: torch.tensor([[z] * 0 + x + [z] * (n - len(x)) for x in y], device=DEV); return dict(input_ids=f([x for x, _ in X], pad), attention_mask=torch.tensor([[1] * len(x) + [0] * (n - len(x)) for x, _ in X], device=DEV)), f([y for _, y in X], -100)
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.halt_all(); say('TRANSLATION'); MIN = float(ARGS.get('minutes', 60)); ex = EXAM[:4] if FEW else EXAM; P = pairs(int(ARGS.get('pairs', 6000))); T = examples(P); hold, T = T[:4 if FEW else 150], T[4 if FEW else 150:]
    seen = {c for c, _, _ in hold}; T = [x for x in T if x[0] not in seen]; say(len(T), 'examples to learn,', sum(a != k for _, a, k in T), 'with something to correct'); J = list(zip([x[0] for x in ex], marian([x[0] for x in ex]))); H = [(c, a) for c, a, _ in hold]
    t, m, _, _ = mala.load(); m.requires_grad_(False); R = {'marian': [a for _, a in J], 'priklady': answers(t, m, J, True)}; h0 = answers(t, m, H, True); say('EXAM today: Marian %d, the small AI with examples %d of %d' % (sum(points(R['marian'])), sum(points(R['priklady'])), len(ex)))
    L = dress(m); Q = [p for x in L.values() for p in (x.A, x.B)]; o = torch.optim.AdamW(Q, lr=2e-4, weight_decay=0.); n = 2 if FEW else 8; steps = 3 if FEW else 2 * len(T) // n; t0 = time.time(); m.train(); run = []; say(len(L), 'places,', round(sum(p.numel() for p in Q) / 1e6, 1), 'M numbers, at most', steps, 'steps')
    for i in range(steps):
        done = max(i / steps, (time.time() - t0) / 60 / MIN)
        if done >= 1: break
        for g in o.param_groups: g['lr'] = 2e-4 * min(1, (i + 1) / 50) * (.5 + .5 * math.cos(math.pi * done))
        o.zero_grad(); e = 0.
        for b in range(0, n, 2):                                                   # two examples at a time; all eight at once took 17 GB and fell on a card with 12
            x, y = batch(t, [T[(i * n + b + j) % len(T)] for j in range(2)]); z = m(**x, use_cache=False).logits; q = torch.nn.functional.cross_entropy(z[:, :-1].float().reshape(-1, z.shape[-1]), y[:, 1:].reshape(-1), ignore_index=-100) * 2 / n; q.backward(); e += float(q); del x, y, z, q
        torch.nn.utils.clip_grad_norm_(Q, 1.); o.step(); run.append(e)
        if not i % 100 or FEW: say('  step', i + 1, 'of', steps, 'error %.3f' % (sum(run[-100:]) / len(run[-100:])), '%.0f min' % ((time.time() - t0) / 60), '%.1f GB' % (torch.cuda.max_memory_allocated() / 1e9) if DEV == 'cuda' else '')
    m.eval(); from safetensors.torch import save_file; save_file({n + '.' + k: getattr(x, k).detach().half().cpu().contiguous() for n, x in L.items() for k in 'AB'}, F('lora.safetensors')); R['doucena'] = answers(t, m, J, False); h1 = answers(t, m, H, False)
    a, b = points(R['priklady']), points(R['doucena']); up, down = sum(y and not x for x, y in zip(a, b)), sum(x and not y for x, y in zip(a, b)); q = [sum(near(x, k[2]) for x, k in zip(h, hold)) / len(hold) for h in (h0, h1)]; ok = up - down >= 3 and up >= 3 * down and sum(b) > sum(points(R['marian'])) and q[1] > q[0] - .01
    json.dump(dict(rozhodnuti=ok, lepsi=up, horsi=down, podobnost=q, vety=[dict(cesky=x[0], **{k: R[k][i] for k in R}, dobre={k: points(R[k])[i] for k in R}) for i, x in enumerate(ex)]), open(F('zkouska.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    say('EXAM after: Marian %d, with examples %d, taught %d of %d; put right %d, spoilt %d; closeness to people %.3f -> %.3f' % (sum(points(R['marian'])), sum(a), sum(b), len(ex), up, down, *q)); say('BETTER, may go into the program' if ok else 'NOT BETTER, the program stays as it is'); say('TRANSLATION DONE')
if __name__ == '__main__':
    try: main()
    except Exception: import traceback; say('FAILED', traceback.format_exc()[-1500:]); raise
