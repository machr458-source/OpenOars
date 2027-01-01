# OpenOars window: picture + description in seven languages -> job for worker.py. Everything runs on this computer, nothing is uploaded.
import os, sys, json, time, io, re, types, zipfile, threading, hashlib, socket, mmap, struct, warnings
warnings.filterwarnings('ignore')
if sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, 'w')              # started without a console
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
HALF = os.path.join(HERE, 'zaloha', 'unfinished.json')                              # is there only while an update swaps the files
def undo_update():                                                                  # an update was cut in the middle: the old files return from engine/zaloha, so old and new are never mixed
    for f in json.load(open(HALF, encoding='utf-8')):
        p, q = [os.path.join(b, *f.split('/')) for b in (ROOT, os.path.join(HERE, 'zaloha'))]; d = open(q, 'rb').read(); open(p + '.new', 'wb').write(d); f.endswith('.sh') and os.chmod(p + '.new', 0o755); os.replace(p + '.new', p)
    os.remove(HALF)
if os.path.exists(HALF): undo_update()
[os.environ.pop(x, None) for x in ('HF_HUB_CACHE', 'HUGGINGFACE_HUB_CACHE', 'TRANSFORMERS_CACHE')]; os.environ['HF_HOME'] = os.environ.get('OO_MODELS') or os.path.join(HERE, 'modely')   # always the folder of the program, whatever other AI programs have set
os.environ['USE_HUB_KERNELS'] = 'NO'; os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1'); os.environ.setdefault('HF_HUB_DISABLE_XET', '1')   # plain downloads: they report every piece and can be cancelled
IN, OUT = [os.path.join(ROOT, x) for x in ('ulohy', 'hotovo')]
for d in (IN, OUT): os.makedirs(d, exist_ok=True)
PORT = 47831; PY = os.path.join(os.path.dirname(sys.executable), 'python.exe') if os.name == 'nt' else sys.executable   # with a console the output can be read
VERSION = '0.6.7'; TERMS = 1; REPO = 'machr458-source/openoars'                                 # where the update button looks for a new version
SET = os.path.join(HERE, 'nastaveni.json')
_lock = threading.RLock()
def write(p, d):                                                                   # whole file at once: a crash or two writers can never leave a half of it
    with _lock:
        with open(p + '.x', 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
        for k in range(20):
            try: os.replace(p + '.x', p); break
            except PermissionError: time.sleep(.05)                                # Windows: somebody is just reading it
def setting(**k):
    with _lock:
        try: d = json.load(open(SET, encoding='utf-8'))
        except Exception: d = {}
        if k: d.update(k); write(SET, d)
        return d
def system_lang():                                                                 # first start: the language of Windows; Czech and Slovak get Czech, everybody else English
    try:
        import ctypes; return {0x05: 'cs', 0x1b: 'cs', 0x07: 'de', 0x15: 'pl', 0x0a: 'es', 0x0c: 'fr'}.get(ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff, 'en')
    except Exception: return {'sk': 'cs'}.get(os.environ.get('LANG', '')[:2], os.environ.get('LANG', '')[:2]) if os.environ.get('LANG', '')[:2] in ('cs', 'sk', 'de', 'pl', 'es', 'fr') else 'en'
UI = setting().get('jazyk') or system_lang()
try: TX = json.load(open(os.path.join(HERE, 'jazyky.json'), encoding='utf-8'))         # translations of the window; key = Czech text
except Exception: TX = {}
def t_(x): return TX.get(UI, {}).get(x, x)
STOP = re.compile(r'\b(nah(?:[áaéeýyíi](?:ho|mu|ch|mi|m)?|ou|ot[ayouěeáé]\w*|at[áaéeýyíioů]\w*)|sex(?!t[aáe]n|tet|t[oa]s?\b)\w*|porn\w*|erot\w*|(?:vy|od)?svl[ée][kč]\w*|prsa|ňadr\w*|nud(?:e|es|ity|is[mt]\w*|apl\w*)|naked\w*|topless|undress\w*|breast\w*|nipple\w*|genital\w*|lingerie'
    r'|stript[eý]\w*|hentai|nsfw|xxx|orga[sz]m\w*|masturb\w*|penis\w*|vagin\w*|bradavk\w*|(?:bez|w[ií]thout|no|ohne|sin|sans) (?:any |sus |ses |ihre |seine )?(?:oblečení|oblečenia|oblečeni|šatů|clothes|clothing|kleidung|kleider|ropa|vêtements?|vetements?|ubrań|ubrania)'
    r'|nackt\w*|entkleid\w*|entblöß\w*|brüste\w*|busen|desnud\w*|desvest\w*|tetas|senos|nue|nues|nudité\w*|dénud\w*|déshabill\w*|seins|nag(?:a|i|ie|iego|iej|iemu|im|ich|imi|ą|ość|ości|ością)|rozebran\w*|rozbier\w*|bielizn\w*)\b', re.I)   # Czech, Slovak, English, German, Spanish, French, Polish
class No(Exception): pass
BORN = os.path.getmtime(__file__)                                                  # the version of the program this window runs
class Cancel(Exception): pass
_m = {}
def plain(o):                                                                      # "make a video of a fox" -> "A fox": the model draws what it reads, it does not take orders
    for a, b in ((r'^(?:please,? )?(?:make|create|do|shoot|generate) (?:me )?(?:a |the )?(?:short )?(?:video|film|clip|movie) (?:out of|from|of|with) (?:those|these|the|my) (?:photos?|pictures?|images?)\b\.?', 'The camera slowly moves closer.'), (r'^(?:please,? )?(?:make|create|do|shoot|generate) (?:me )?(?:an? |the )?(?:short )?(?:video|film|clip|movie) (?:of|with|about|showing|where|in which|how)\s+', ''), (r'^(?:please,? )?(?:make|create) (?:me )?(?=(?:an?|the) )', ''), (r'^let (?:it|this|that|them) (?:turn|rotate|spin)\w*(?: around)?\b\.?', 'The thing in the middle, the base under it and everything lying on it slowly turn together in one direction like one solid piece. Everything above and around stays exactly in its place. The camera stays still.'), (r'\b(?:construction |belt )?(d)igger(s?)\b', r'excavator\2')): o = re.sub(a, b, o, flags=re.I)
    return re.sub(r'\ba (?=excavator)', 'an ', re.sub(r'\bA (?=excavator)', 'An ', o[:1].upper() + o[1:]))
WRONG = ((r'\bkosatk', 'orcs?|killer whales?|okat?a', 'orca'), (r'\bfrézk', 'milling cutters?|cutters?|mills?|milling', 'milling machine'), (r'\bsoustruh', 'toasters?|turners?|spinners?|machines?', 'lathe'), (r'\brolet', "roll's|rolls?", 'blind'), (r'\bmark[ýy]z', 'marquees?|canvas roofs?|canopy|tents?', 'awning'), (r'\bledn\w+ medvě', 'ice bears?', 'polar bear'), (r'\bkohout', 'cocks?|taps?|faucets?', 'rooster'), (r'\bstop[ya]\b(?=.*\bsně)', 'traces?|tracks?', 'footprints'))   # what the translation regularly takes for something else: (word of the user, what comes out, what it should be)
OUTSIDE = re.compile(r'(?i)^(?!.*(?:látk|latk|screen|textil|plát|plat[eě]n)).*\b(?:venkovn|předokenn|predokenn)\w*\s+(?:\w+\s+){0,2}rolet')
def sure(text, o):                                                                 # the words we know for certain; also used after the small AI has corrected the translation
    o = next((re.sub(r'\b(?:%s)\b' % w, r, o, flags=re.I) for c, w, r in WRONG if re.search(c, text, re.I) and not re.search(r'\b%s\b' % r, o, re.I)), o)
    if OUTSIDE.search(text): o = re.sub(r'(?i)\bscroll\w* (?=roll)', '', re.sub(r'(?i)\b(?:(?:scroll|scrolling|roller|rolling|roll-up) )*(?:blind|shade)(s?)\b', r'roller shutter\1', o))   # an outdoor "roleta" is the one of slats, says the man who makes them; a fabric one is called so
    return o
def english(text, l=None):                                                         # l = the language when it is known
    if text.strip() in (_m.get('prepis') or {}): return _m['prepis'][text.strip()]     # rewritten after a complaint, the user still sees his own words
    from zvuk import opravy; l = l or lang(text); text = opravy.fix(text, l); text = text if l == 'en' else opravy.wish(text, l)   # accents left out and typing errors first: the translator does not understand them
    for a, b in ((r'\bscreen(ov\w*)?\s+(rolet\w*)', r'venkovní látkové \2'), (r'\bscreen(y|ů|ům|ech)\b', 'venkovní látkové rolety'), (r'\bscreen(em|u)?\b(?=.*[ěščřžýáíéůú])', 'venkovní látková roleta'), (r'\bpředokenní\s+(rolet\w*)', r'venkovní rolovací \1'), (r'\bmarkýz(a|y|u|ou|e)\b', r'plátěná stříška'), (r'\bjde(?=\s+(?:po|do|k|ke|na|přes|kolem|lesem|loukou|městem|ulicí|vedle|za|před|mezi|pomalu|rychle|sám|sama)\b)', 'kráčí'), (r'\bjdou(?=\s+(?:po|do|k|ke|na|přes|kolem|lesem|loukou|městem|ulicí|vedle|za|před|mezi|pomalu|rychle|spolu)\b)', 'kráčejí'), (r'\b(rolet[ay])\s+(?:jede|jedou)\b', r'\1 sjíždí'), (r'(?<!stavební )\bbagr(y?)\b', r'stavební bagr\1'), (r'\bna dn[eě] mo[rř]e\b', 'na dně moře'), (r'(?<!ledové )\bkře\b', 'ledové kře'), (r'(\bfrézk\w+\s+)obráb(í|ějí)\b', r'\1frézuje'), (r'(\bsoustruh\w*\s+)obráb(í|ějí)\b', r'\1soustruží'), (r'(\w)\s+jak\s+(?=\w+(?:je|í|á|e)\b)', r'\1, jak ')): text = re.sub(a, b, text, flags=re.I)   # words the translation does not know
    l = l or lang(text)
    if l == 'en': return plain(text.strip())
    from transformers import MarianMTModel, MarianTokenizer
    rev = {'cs': 'refs/pr/1', 'de': 'refs/pr/6', 'pl': 'refs/pr/1', 'es': 'refs/pr/2', 'fr': 'main', 'sk': 'refs/pr/1'}[l]
    if 'mt' + l not in _m: n = f'Helsinki-NLP/opus-mt-{l}-en'; from zvuk.verze import at; k = at(n, rev); _m['mt' + l] = (MarianTokenizer.from_pretrained(n, **k), MarianMTModel.from_pretrained(n, use_safetensors=True, attn_implementation='eager', **k))   # eager: the only way that tells which word came from which
    t, m = _m['mt' + l]; m.generation_config.max_length = None; s = [x.strip() for x in re.split(r'(?<=[.!?])\s+|\n+', text) if x.strip()]
    from zvuk import preklad; o = t.batch_decode(m.generate(**t(s, return_tensors='pt', padding=True), max_new_tokens=200, num_beams=4), skip_special_tokens=True); o = ' '.join(preklad.put(a, b, t, m) for a, b in zip(s, o)) if l == 'cs' else ' '.join(o); o = re.sub(r'\b(?:[Tt]he )?White House\b', 'A white house', o); o = re.sub(r'\bbuilding (?=excavator)', '', o); o = re.sub(r'^excavator', 'An excavator', re.sub(r'\bBuilding (?=excavator)', '', o)); o = sure(text, o); return plain(re.sub(r'\b(r)ol(?:let|ler)s?\b(?! blind| shutter)', r'\1oller blinds', o, flags=re.I) if re.search(r'\brolet', text, re.I) else o)
def st_map(p):
    import torch
    T = {'I8': torch.int8, 'BF16': torch.bfloat16, 'F16': torch.float16, 'F32': torch.float32}; f = open(p, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    n = struct.unpack('<Q', m[:8])[0]; h = json.loads(m[8:8 + n]); h.pop('__metadata__', None); o = {}
    for k, v in h.items():
        a, b = v['data_offsets']; d = T[v['dtype']]; o[k] = torch.frombuffer(m, dtype=d, count=(b - a) // torch.empty(0, dtype=d).element_size(), offset=8 + n + a).reshape(v['shape'])
    return o
def encode(texts, say=lambda s: None):                                             # all texts at once in a process of its own, so the card is free again afterwards -> [(embedding, mask)]
    import subprocess, tempfile, shutil; from safetensors.torch import load_file
    d = tempfile.mkdtemp(); py = PY; log = []
    try:
        json.dump(list(texts), open(os.path.join(d, 'in.json'), 'w', encoding='utf-8')); say(t_('Převádím popis na pokyny…'))
        k = subprocess.Popen([py, os.path.abspath(__file__), '--encode', d], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8='1', PYTHONUNBUFFERED='1'), creationflags=0x08000000 if os.name == 'nt' else 0)
        try:
            for l in k.stdout:
                l = l.decode('utf-8', 'replace').strip(); log = (log + [l])[-15:]; m = re.match(r'KROK (\d+)', l); say(t_('Převádím popis na pokyny…') + (' %s %%' % m[1] if m else ''))
            if k.wait(): raise RuntimeError('encode: ' + ' | '.join(x for x in log if x)[-400:])
        finally: k.poll() is None and k.kill()
        o = load_file(os.path.join(d, 'out.safetensors')); return [(o['e%d' % i].clone(), o['m%d' % i].clone()) for i in range(len(texts))]
    finally: shutil.rmtree(d, ignore_errors=True)
def dream(J, say=lambda s: None):                                                  # the small AI writes the scenes in a process of its own (engine/zvuk/mala.py): [[wish, facts, way]] -> [scene]; [] = it did not work, the video is made without it
    import subprocess, tempfile, shutil; d = tempfile.mkdtemp(); a, b = os.path.join(d, 'in.json'), os.path.join(d, 'out.json'); say(t_('Malá AI píše scénu…'))
    try:
        json.dump(J, open(a, 'w', encoding='utf-8')); k = subprocess.Popen([PY, os.path.join(HERE, 'zvuk', 'mala.py'), a, b], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8='1'), creationflags=0x08000000 if os.name == 'nt' else 0); log = []
        try:
            for l in k.stdout: log = (log + [l.decode('utf-8', 'replace').strip()])[-12:]; say(t_('Malá AI píše scénu…'))
            k.wait()
        finally: k.poll() is None and k.kill()
        o = json.load(open(b, encoding='utf-8')) if os.path.exists(b) else []
        if len(o) != len(J): print('mala AI:', ' | '.join(log)[-600:]); return []
        return ['' if STOP.search(x) else x for x in o]
    finally: shutil.rmtree(d, ignore_errors=True)
def ears(mu, heard, say=lambda s: None):                                           # the words for music (from music()) and for sounds (the English scene), written by the small AI for the ears; what it does not answer stays. The user liked them best by ear in every trial
    from zvuk import mala; J = []
    if missing([(mala.REPO, mala.FILES)]): return mu, heard
    if mu: scene = 'matching the scene: '; J.append(['Shot: ' + mu.split(scene, 1)[1] if scene in mu else 'Wish: ' + mu.split(', instrumental background music')[0], '', 'hudba'])
    if heard: J.append([heard, '', 'ruchy'])
    try: o = dream(J, say) if J else []
    except Exception as x: print('ears', repr(x)); o = []
    if len(o) != len(J): return mu, heard
    return mala.tune(o[0]) if mu and o[0] else mu, o[-1] if heard and o[-1] else heard
def redo(text, wrong, say=lambda s: None):                                         # the user says in his own words what is wrong with the video, the small AI rewrites the English description for him -> was it changed?
    e, w = english(text), english(wrong)
    if any(STOP.search(x) for x in (text, wrong, e, w)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
    y = (dream([[e, w, 'prepis']], say) or [''])[0].strip(); same_ = lambda x: re.sub(r'\W+', ' ', x.lower()).strip()
    if not y or len(y) > 400 or same_(y) == same_(e): return False
    _m.setdefault('prepis', {})[text.strip()] = y; return True
def encode_here(d):                                                                # the text model has 9.5 GB: its pieces visit the card one after another; without a free card the processor counts in float32 (bf16 is terribly slow on common processors)
    import torch; from transformers import T5Config, T5EncoderModel, T5Tokenizer; from huggingface_hub import hf_hub_download; from safetensors.torch import save_file
    texts = json.load(open(os.path.join(d, 'in.json'), encoding='utf-8')); R = 'city96/t5-v1_1-xxl-encoder-bf16'; from zvuk.verze import at; w = hf_hub_download(R, 'model.safetensors', **at(R)); c = T5Config.from_json_file(hf_hub_download(R, 'config.json', **at(R)))
    with torch.device('meta'): m = T5EncoderModel(c).requires_grad_(False)
    from zvuk import orez
    if os.environ.get('OO_Q8') and not orez.packed(w): orez.eight(w, w + '.q8'); w += '.q8'
    sd = st_map(w); Q8 = {sd[k[:-2]].data_ptr(): sd.pop(k) for k in list(sd) if k.endswith('#s')}   # tables in 8 bits become bf16 on the card, a piece at a time
    sd.setdefault('encoder.embed_tokens.weight', sd['shared.weight']); m.load_state_dict(sd, strict=False, assign=True); m.eval().requires_grad_(False)
    tk = T5Tokenizer.from_pretrained('Lightricks/LTX-Video', subfolder='tokenizer', **at('Lightricks/LTX-Video')); t = tk(texts, padding='max_length', max_length=256, truncation=True, return_tensors='pt'); B = m.encoder.block; n_ = -(-len(texts) // 8); done = [0]
    def run(dev, dt):
        H = []; mv = lambda x: orez.unpack(x.to(dev), Q8[x.data_ptr()].to(dev)).to(dt) if torch.is_tensor(x) and x.dtype == torch.int8 else x.to(dev, dt if x.is_floating_point() else None) if torch.is_tensor(x) else x; done[0] = 0
        def pre(l, a): l._keep = dict(l._parameters); [l._parameters.__setitem__(k, torch.nn.Parameter(mv(v), requires_grad=False)) for k, v in l._keep.items() if v is not None]; return tuple(mv(x) for x in a)
        def post(l, a, o): l._parameters.update(l._keep)
        def tick(*_): done[0] += 1; print('KROK', round(100 * done[0] / len(B) / n_), flush=True)
        for l in m.modules():
            if l._parameters: H += [l.register_forward_pre_hook(pre), l.register_forward_hook(post)]
        H += [b.register_forward_hook(tick) for b in B]
        try:
            with torch.inference_mode(): return torch.cat([m(input_ids=t.input_ids[i:i + 8].to(dev), attention_mask=t.attention_mask[i:i + 8].to(dev))[0].to('cpu', torch.bfloat16) for i in range(0, len(texts), 8)])
        finally:
            for l in m.modules():
                if '_keep' in l.__dict__: l._parameters.update(l._keep)
            [h.remove() for h in H]
    e = None
    if torch.cuda.is_available():
        try: e = run('cuda', torch.bfloat16)
        except RuntimeError as x: print('karta:', repr(x)[:200], flush=True)
    if e is None: e = run('cpu', torch.float32)
    save_file({**{'e%d' % i: e[i:i + 1].contiguous().clone() for i in range(len(texts))}, **{'m%d' % i: t.attention_mask[i:i + 1].contiguous().clone() for i in range(len(texts))}}, os.path.join(d, 'out.safetensors'))
def has_person(im):
    import torch
    from transformers import YolosForObjectDetection, YolosImageProcessor
    if 'od' not in _m: n = 'hustvl/yolos-small'; from zvuk.verze import at; _m['od'] = (YolosImageProcessor.from_pretrained(n, **at(n)), YolosForObjectDetection.from_pretrained(n, use_safetensors=True, **at(n)))
    p, m = _m['od']
    with torch.no_grad(): o = m(**p(images=im, return_tensors='pt'))
    r = p.post_process_object_detection(o, threshold=.45, target_sizes=[im.size[::-1]])[0]
    return any(m.config.id2label[int(l)] == 'person' for l in r['labels'])
PV = lambda l, n, q='medium': ('rhasspy/piper-voices', f'{l[:2]}/{l}/{n}/{q}/{l}-{n}-{q}.onnx')
BASE = {'j': PV('cs_CZ', 'jirka'), 'k': PV('cs_CZ', 'kasandra'), 'l': PV('sk_SK', 'lili'), 'en1': PV('en_US', 'john'), 'en2': PV('en_GB', 'cori', 'high'), 'en3': PV('en_US', 'joe'), 'en4': PV('en_US', 'kristin')}   # licences: CC0 / public domain, only kasandra is CC BY 4.0
VOICES = {'Jirka': ('j', .82, 1.), 'Kasandra': ('k', 1., 1.), 'Vypravěč': ('j', .92, .94), 'Mladík': ('j', .98, 1.16), 'Strýc': ('j', .72, .88), 'Teta': ('k', .92, .87), 'Holka': ('k', 1.15, 1.18),
          'Náčelník (hluboký)': ('j', .64, .80), 'Obr (hodně hluboký)': ('j', .58, .68), 'Skřítek': ('j', 1.15, 1.42), 'Racek (pisklavý)': ('k', 1.1, 1.45), 'Lili (jen slovensky)': ('l', 1., 1.),
          'John (anglicky)': ('en1', 1., 1.), 'Joe (anglicky)': ('en3', 1., 1.), 'Cori (anglicky, Britka)': ('en2', 1., 1.), 'Kristin (anglicky)': ('en4', 1., 1.), 'Viking (anglicky, hluboký)': ('en1', .8, .78), 'Goblin (anglicky, pisklavý)': ('en3', 1.3, 1.4)}
CREDITS = {'es@k': 'Voice: Sharvard (Piper), University of Edinburgh / Aubanel et al., CC BY 3.0, modified.', 'fr@k': 'Voix: SIWIS (Piper), Honnet et al., University of Edinburgh, CC BY 4.0, modified.'}
CREDIT = 'Hlas: Kasandra (Piper), autor Ondřej Šimek, https://huggingface.co/ondrazarici/Cassandra-Kasandra-piper-cz, licence CC BY 4.0, upraveno.'
CZ = re.compile('[áčďéěíňóřšťúůýž]', re.I)
QUAL = {'Úsporná (640 × 384)': (320, 192, .2), 'Rychlý náhled (896 × 512)': (448, 256, .45), 'Střední (1088 × 640)': (544, 320, .7), 'Nejlepší (1344 × 768)': (672, 384, 1.), 'HD (1280 × 720)': (672, 384, 1.05), 'Full HD (1920 × 1080, zvětšené)': (672, 384, 1.15), 'Ultra HD 4K (3840 × 2160, zvětšené)': (672, 384, 1.35)}
AUTO = 'Automaticky'
MUS = re.compile(r'(?<!\w)(hudb\w*|hudeb\w*|p[íi]s(eň|n[íiě])\w*|melodi\w*|muzik\w*|mus[iy]\w*|m[úu]sica\w*|musique\w*|muzyk\w*|soundtrack|song|canción|chanson|piosenk\w*)', re.I); NOMUS = re.compile(r'(bez|žádn\w*|no|without|ohne|keine|sin|sans|pas de) (hudb|mu[sz])', re.I)
def music(text, en, force, style=''):                                                        # style comes from the sentences that talk about music
    if style: return english(style).rstrip('. ')[:220] + ', instrumental background music, high quality recording'
    b = [x.strip() for x in re.split(r'(?<=[.!?])\s+|\n+|,(?= v pozad[íi])', text) if MUS.search(x) and not NOMUS.search(x)]
    if b: return re.sub(r'^in the background,? ?', '', english(' '.join(b)).rstrip('. '), flags=re.I)[:220] + ', instrumental background music, high quality recording'
    return 'cinematic instrumental background music, matching the scene: ' + en[:200] if force and not NOMUS.search(text) else None
RULES = [(r'rac(ek|k)|pt[áa]k|papou[šs]|vr[áa]n|my[šs]|gull|bird|parrot|mouse', 'Racek (pisklavý)'), (r'\bob(r|ři|ra)\b|trol|drak|medv[ěe]d|p[řr][íi][šs]er|monster|d[ée]mon|giant|dragon|bear', 'Obr (hodně hluboký)'),
         (r'sk[řr][íi]t|trpasl[íi]|goblin|elf|gnom|\bv[íi]l[au]', 'Skřítek'), (r'n[áa][čc]eln[íi]k|kapit[áa]n|v[ůu]dce|kr[áa]l(?!ovn|[íi][kč])|v[áa]le[čc]n[íi]k|viking|pir[áa]t|v[ůu]dc|chief|captain|king|warrior', 'Náčelník (hluboký)'),
         (r'babi[čc]k|bab[čk]|aunt|\bmom\b|\bmum\b|teta|tety|tet[ičk]|star[áa] (žena|paní)|mat[ka]|m[áa]m[ay]|kr[áa]lovn|čaroděj(nic|k)|grandm|old woman|mother|queen|witch', 'Teta'), (r'hol[kčc]|d[íi]v[kč]|d[ěe]v[čc]|princezn|dcer|\bd[íi]t[ěe]\b|girl|princess|child|daughter', 'Holka'),
         (r'klu[kc]|chlap(ec|c)|mlad[íi]k|student|\bsyn|\bboy|young man', 'Mladík'), (r'd[ěe]d|str[ýy]|star[ýe]c|star[ýé]ho mu|staří?k|grandp|granddad|old man|uncle|father|\bdad\b', 'Strýc'), (r'žen[aěuy]|pan[íi]\b|slečn|kamar[áa]dk|u[čc]itelk|woman|lady', 'Kasandra'), (r'vyprav|hlasatel|moder[áa]tor|narrator', 'Vypravěč')]
RULES += [(r'riese|olbrzym|gigante|g[ée]ant|drache|smok|drag[oó]n', 'Obr (hodně hluboký)'), (r'h[äa]uptling|kapit[äa]n|w[óo]dz|jefe|capit[áa]n|\bchef\b|capitaine|k[öo]nig\b|\brey\b|\broi\b', 'Náčelník (hluboký)'), (r'\boma\b|gro[ßs]mutter|babci|abuela|mamie|grand-?m[èe]re|tante|cioci|\bt[íi]a\b|mutter|\bmama', 'Teta'),
          (r'm[äa]dchen|dziewcz|ni[ñn]a|\bfille|tochter|c[óo]rka|\bkind\b', 'Holka'), (r'\bjunge\b|ch[łl]op(iec|ak)|ni[ñn]o\b|gar[çc]on|sohn', 'Mladík'), (r'\bopa\b|gro[ßs]vater|dziad|abuelo|papy|grand-?p[èe]re|onkel|wujek|\bt[íi]o\b|vater|\bpapa', 'Strýc'), (r'\bfrau|kobiet|mujer|femme|\bpani\b|se[ñn]ora|madame', 'Kasandra'), (r'kobold|skrzat|duende|lutin|zwerg', 'Skřítek'), (r'm[öo]we|\bmewa|gaviota|mouette', 'Racek (pisklavý)'), (r'erz[äa]hler|narrador|narrateur', 'Vypravěč')]
RULES = [(re.compile(r'(?<!\w)(' + p + ')', re.I), v) for p, v in RULES]
EN = {'Náčelník (hluboký)': 'Viking (anglicky, hluboký)', 'Obr (hodně hluboký)': 'Viking (anglicky, hluboký)', 'Skřítek': 'Goblin (anglicky, pisklavý)', 'Racek (pisklavý)': 'Goblin (anglicky, pisklavý)', 'Teta': 'Cori (anglicky, Britka)', 'Kasandra': 'Kristin (anglicky)', 'Holka': 'Kristin (anglicky)', 'Mladík': 'Joe (anglicky)', 'Strýc': 'John (anglicky)', 'Vypravěč': 'John (anglicky)', 'Jirka': 'Joe (anglicky)'}
WORDS = {'en': 'the a an is are my your you i we he she it to of and in on at where what who this that not no yes hello help go come have has do does will let please am was were with from', 'cs': 'je to se na v a že jsem jsi ne ano co kde kdo jak tak už ale pro s z do já ty on ona my vy jsou byl byla bude mám máš můj moje tady ahoj', 'sk': 'som si nie áno čo kde kto ako tak už ale pre s z do ja ty on ona my vy sú bol bola bude mám máš môj moje tu sme prečo ďakujem neviem teraz ahoj a je to',
         'de': 'der die das ist sind ich du er sie es wir ihr und nicht kein ein eine wo was wer wie mein meine dein mit auf in im zu zum von ja nein hallo hat haben war wird komm bitte steht', 'es': 'el la los las un una es son yo tú él ella nosotros y no sí dónde qué quién cómo mi mis tu con en de del al por para está están hay soy era hola ven vamos', 'fr': 'le la les un une est sont je tu il elle nous vous et ne pas non oui où que quoi qui comment mon ma mes ton avec dans en de du des au sur est ai as a était bonjour viens dans', 'pl': 'jest są się na w i że nie tak co gdzie kto jak już ale dla z do ja ty on ona my wy był była będzie mam masz mój moja tutaj cześć jestem to'}
import unicodedata; WORDS = {k: set(v.split()) | set(''.join(c for c in unicodedata.normalize('NFD', v) if not unicodedata.combining(c)).split()) for k, v in WORDS.items()}; MARK = {'cs': 'ěřů', 'sk': 'ľĺŕôä', 'de': 'ßäöü', 'es': 'ñ¿¡', 'fr': 'àâçèêëîïœùû', 'pl': 'ąćęłńśźż'}
def lang(t):                                                                       # which of the seven languages a text is written in
    w = re.findall(r"\w+", t.lower()); p = {l: sum(x in WORDS[l] for x in w) + 2 * sum(c in t.lower() for c in MARK.get(l, '')) for l in WORDS}
    if CZ.search(t): p['en'] = 0
    try: from zvuk import opravy; q = opravy.tongue(t); p = {l: p[l] + max(4, 2 * len(w)) * q[l] for l in p}   # the whole vocabulary knows a text without accents, too
    except OSError: pass
    p[UI] = p.get(UI, 0) + .5; return max(p, key=p.get)
LV = {'de': (PV('de_DE', 'thorsten'), PV('de_DE', 'kerstin', 'low')), 'pl': (PV('pl_PL', 'darkman'), PV('pl_PL', 'gosia')), 'es': (PV('es_ES', 'davefx'), PV('es_ES', 'sharvard')), 'fr': (PV('fr_FR', 'gilles', 'low'), PV('fr_FR', 'siwis'))}
def fit(v, t):                                                                     # a character speaks the language of its sentence
    l = lang(t); return v if v not in EN or l == 'cs' else 'Lili (jen slovensky)' if l == 'sk' else EN[v] if l == 'en' else v + '@' + l
def cast(text, scene, voice, mine={}, seen=None):                                                      # -> [(sentence, voice)], picks the voices by speaker, grammar and language
    out, known, names = [], {}, [v.split(' (')[0].lower() for v in VOICES]; keys = list(VOICES)
    def rule(x):
        x = x + ' | ' + english(x) if x.strip() and lang(x) not in ('cs', 'sk', 'en') else x
        h = [(m.start(), v) for p, v in RULES for m in [p.search(x)] if m]; return min(h)[1] if h else None
    def sex(t): return 'Kasandra' if re.search(r'\b(jsem|bych|som)\b[^.!?]{0,25}\w+la\b|\w+la (jsem|bych|som)\b', t, re.I) else 'Jirka' if re.search(r'\b(jsem|bych|som)\b[^.!?]{0,25}\w+l\b|\w+l (jsem|bych|som)\b', t, re.I) else None
    def note(n, v): seen is None or seen.setdefault(n, v)
    for x in (x.strip() for x in text.split('\n') if x.strip()):
        m = re.match(r'([^:.!?]{2,24}):\s*(.+)', x); n = m[1].split(' (')[0].strip().lower() if m else ''
        t = m[2] if m else x
        if mine.get(n) in VOICES and (n or voice == AUTO): v = mine[n]; out.append((t, fit(v, t))); note(n, v); continue
        if n in names and UI == 'cs': out.append((t, keys[names.index(n)])); note(n, out[-1][1]); continue
        if voice != AUTO and not m: out.append((t, voice if UI == 'cs' else fit(voice, t))); note(n, voice); continue
        if n not in known:
            v = (rule(n) if n else None) or sex(t) or (None if n else rule(scene)) or ('Kasandra' if n and re.search('[ae]$', n) else None)
            if n and v in [k for k in known.values()]: v = None                     # every speaker gets a different voice
            if not v: v = next(k for k in (['Kasandra', 'Teta', 'Holka'] if n and re.search('[ae]$', n) else []) + ['Jirka', 'Strýc', 'Mladík', 'Vypravěč', 'Teta', 'Kasandra', 'Skřítek', 'Jirka'] if k not in known.values() or k == 'Jirka' and len(known) > 7)
            if n: known[n] = v
        else: v = known[n]
        out.append((t, fit(v, t))); note(n, v)
    return out
WHO = {'Jirka': 'A man around forty with a clear, friendly voice.', 'Kasandra': 'A woman around thirty with a clear, pleasant voice.', 'Vypravěč': 'A calm male storyteller with a low, warm voice, speaks slowly.', 'Mladík': 'A young man around twenty with a light, lively voice.', 'Strýc': 'An old man with a deep, friendly, slightly hoarse voice.', 'Teta': 'An elderly woman with a warm, kind voice.', 'Holka': 'A teenage girl with a bright, cheerful voice.',
       'Náčelník (hluboký)': 'A big strong man with a very deep, commanding voice.', 'Obr (hodně hluboký)': 'A giant with an extremely deep, slow, rumbling voice.', 'Skřítek': 'A small goblin with a high, quick, funny voice.', 'Racek (pisklavý)': 'A funny cartoon bird with a very high, squeaky voice.'}
SAID = dict(cs=('Czech', 'Dobrý den, dneska je venku opravdu krásně. Pojďte se projít k řece a potom si dáme něco dobrého.'), en=('English', 'Good morning, it is a really beautiful day outside. Let us walk to the river and then have something good to eat.'), de=('German', 'Guten Tag, heute ist es draußen wirklich schön. Gehen wir zum Fluss und essen danach etwas Gutes.'), pl=('Polish', 'Dzień dobry, dzisiaj na dworze jest naprawdę pięknie. Chodźmy nad rzekę, a potem zjemy coś dobrego.'), es=('Spanish', 'Buenos días, hoy hace un tiempo realmente precioso. Vamos a pasear hasta el río y luego comemos algo rico.'), fr=('French', 'Bonjour, il fait vraiment beau dehors aujourd’hui. Allons jusqu’à la rivière, puis nous mangerons quelque chose de bon.'))
def rich():                                                                        # natural voices (engine/zvuk/hlas.py): switched on by the user and the card is big enough
    c = card(); return bool(setting().get('prirozene')) and bool(c) and c[1] >= 10
def told_by(C, d, say):                                                            # the natural voices say the sentences [(text, voice)] -> [wav or None]; a voice is invented once and kept in engine/hlasy, so everybody sounds the same every time
    import subprocess, zlib; from zvuk import verze; O = [None] * len(C)
    if not rich() or missing(verze.REC): return O
    H = os.path.join(HERE, 'hlasy'); os.makedirs(H, exist_ok=True); J, new = [], set()
    for i, (t, v) in enumerate(C):
        n = v.split('@')[0]; l = lang(t); l = l if l in SAID else None
        if n not in WHO or not l: continue                                         # Slovak and the English characters stay with the small voices
        f = os.path.join(H, re.sub(r'\W+', '_', n.split(' (')[0].lower()) + '_' + l + '.npy')
        if not os.path.exists(f) and f not in new: new.add(f); J.append(dict(text=SAID[l][1], jazyk=SAID[l][0], pokyn=WHO[n], seed=zlib.crc32(n.encode()) % 9973, kody=f, out=os.path.join(d, 'novy.wav')))
        O[i] = os.path.join(d, 'r%d.wav' % i); J.append(dict(text=t, jazyk=SAID[l][0], hlas=f, seed=7, out=O[i]))
    if not J: return O
    while up() and pending(): say(t_('Karta počítá jiné video, hlasy na ni počkají…')); time.sleep(3)
    halt_all(); say(t_('Hlasy se připravují, chvíli to trvá…')); f = os.path.join(d, 'rec.json'); json.dump(J, open(f, 'w', encoding='utf-8')); last = []
    k = subprocess.Popen([PY, os.path.join(HERE, 'zvuk', 'hlas.py'), f], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8='1'), creationflags=0x08000000 if os.name == 'nt' else 0)
    try:
        for x in k.stdout: x = x.decode('utf-8', 'replace').strip(); last = (last + [x])[-12:]; m = re.search(r'rec: veta (\d+) z (\d+)', x); say(t_('Hlasy mluví: věta %d z %d') % (int(m[1]), int(m[2])) if m else t_('Hlasy se připravují, chvíli to trvá…'))
        k.wait()
    finally: k.poll() is None and k.kill()
    if k.returncode: print('hlasy:', ' | '.join(last)[-600:]); open(os.path.join(HERE, 'hlasy.txt'), 'w', encoding='utf-8').write('\n'.join(last))
    return [o if o and os.path.exists(o) and os.path.getsize(o) > 5000 else None for o in O]
def speak(text, voice, say=lambda s: None, scene='', got=None, mine={}, seen=None):  # Piper: Czech speech, runs on the processor
    import subprocess, tempfile, wave, imageio_ffmpeg
    from huggingface_hub import hf_hub_download
    ff = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y']; nw = dict(check=True, creationflags=0x08000000 if os.name == 'nt' else 0); d = tempfile.mkdtemp(prefix='openoars_'); P = []; import atexit, shutil; atexit.register(shutil.rmtree, d, True)
    from zvuk import opravy; C = [(opravy.fix(t, lang(t)), v) for t, v in cast(text, scene, voice, mine, seen)]; N_ = told_by(C, d, say)
    for i, (t, v) in enumerate(C):
        if got is not None: got.append(t_(v.split('@')[0]) + (' ' + v.split('@')[1].upper() if '@' in v else ''))
        if N_[i]: P.append(os.path.join(d, 'p%d.wav' % i)); subprocess.run(ff + ['-i', N_[i], '-af', 'silenceremove=start_periods=1:start_threshold=-50dB,aresample=44100,adelay=250:all=1', '-ac', '1', P[-1]], **nw); continue
        if 'PiperVoice' not in locals():
            try: from piper_tts import PiperVoice, SynthesisConfig
            except ImportError:
                if os.name == 'nt' and not _m.get('inst'):
                    _m['inst'] = True; say(t_('Instaluji hlas Piper (jen poprvé)…'))
                    subprocess.run([os.path.join(HERE, 'uv.exe'), 'pip', 'install', '--python', sys.executable, 'piper-tts==1.9.2'], check=True, env=dict(os.environ, UV_CACHE_DIR=os.path.join(HERE, 'cache'), UV_LINK_MODE='copy'), creationflags=0x08000000)
                    import importlib; importlib.invalidate_caches()
                from piper_tts import PiperVoice, SynthesisConfig
        n, speed, pitch = VOICES[v.split('@')[0]]; t = english(t) if n.startswith('en') and CZ.search(t) else t
        sp_ = 0
        if '@' in v: f_ = n == 'k'; l = v.split('@')[1]; speed = speed if f_ else speed / .82; sp_ = int(f_ and l == 'es'); n, R_ = l + n, LV[l][f_]
        else: R_ = BASE[n]
        if n not in _m: say(t_('Načítám hlas ') + t_(v.split('@')[0]) + '…'); R, b = R_; from zvuk.verze import at; c = hf_hub_download(R, b + '.json', **at(R)); _m[n] = PiperVoice.load(hf_hub_download(R, b, **at(R)), config_path=c)
        a = os.path.join(d, 'a.wav'); P.append(os.path.join(d, 'p%d.wav' % i))
        with wave.open(a, 'wb') as w: _m[n].synthesize_wav(t, w, syn_config=SynthesisConfig(length_scale=speed, speaker_id=sp_ or None))
        with wave.open(a) as w: sr = w.getframerate()
        subprocess.run(ff + ['-i', a, '-af', f'asetrate={int(sr * pitch)},aresample=44100' + (',bass=g=6:f=140,acompressor=ratio=4' if pitch < .85 else '') + ',adelay=250:all=1', '-ac', '1', P[-1]], **nw)
    o = os.path.join(d, 'b.wav'); subprocess.run(ff + sum((['-i', p] for p in P), []) + ['-filter_complex', ''.join('[%d:a]' % i for i in range(len(P))) + 'concat=n=%d:v=0:a=1,loudnorm=I=-16:TP=-1.5,aresample=44100[o]' % len(P), '-map', '[o]', '-ac', '1', o], **nw)
    with wave.open(o) as w: sec = w.getnframes() / w.getframerate()
    return o, sec
def split(secs, fps=15):                                                           # parts of about 5 s; every next one starts with 9 frames of the previous one
    n = max(int(round(secs * fps / 8)) * 8 + 1, 25)
    if n <= 89: return [n]
    k = -(-(n - 81) // 72) + 1; r = (n - 9) // 8; return [(r // k + (i < r % k)) * 8 + 9 for i in range(k)]
TIPS = [(r'\b(l[žz][ií]c|vidli[čc]k|jehl|kl[íi][čc]e?\b|prsten|minc|spoon|fork|needle|\bkeys?\b|\bring\b|\bcoin|l[öo]ffel|gabel|cuchara|tenedor|cuill[èe]re|fourchette|[łl]y[żz]k|widelec)', 'Drobný předmět v ruce se často mění a mizí. Raději ho vynech.'),
        (r'\b(h[áa]z[íe]|hod[íi]|vyhod|žongl|throw|toss|juggl|wirf|werfen|lanza|\bjette|rzuca)', 'Věc hozená do vzduchu často zůstane viset. Raději ji nech na zemi nebo na stole.'),
        (r'\b(n[áa]pis|p[íi]smen|map[auy]\b|noviny|sign\b|letters|\bmap\b|newspaper|schrift|landkarte|letrero|mapa|pancarte|carte\b|napis)', 'Nápisy a mapy model sám nenapíše. Dej je na fotku scény.'),
        (r'(pt[áa]k|rac(ek|k)|orel|orl|vr[áa]n|\bbirds?\b|gull|eagle|crow|vogel|m[öo]we|adler|p[áa]jaro|gaviota|oiseau|mouette|ptak|mewa).{0,40}(nese|dr[žz][íi]|carr|holds|tr[äa]gt|lleva|porte|niesie)', 'Co pták nese, ať je malé a tuhé. Velký kus se zkroutí.'),
        (r'\b(energick|zběsil|divoce|šílen|zuřiv|dup(e|ou|á)\b|energetic|frantic|wildly|furious|stomp|wütend|energisch|frenétic|énergique|frénétique|energiczn|szalon)', 'Rychlý a divoký pohyb se rozmaže. Piš raději pomalu a klidně.'),
        (r'\b(potom|poté|nakonec|a pak|and then|afterwards|finally|und dann|danach|luego|después|puis|ensuite|potem|następnie)\b', 'Víc dějů po sobě model vynechává. Dej každý do vlastní scény.')]
TIPS = [(re.compile(r, re.I | re.S), t) for r, t in TIPS]                          # learnt from mistakes in real videos
def tip(text, sec, photo): return next((t_(t) for r, t in TIPS if r.search(text)), t_('Nad 8 vteřin scénu uklidní fotka na konci, nebo ji rozděl na dvě.') if sec > 8 and not photo else '')
def calm(en): return 'The bird glides calmly with open wings. ' if re.search(r'\b(bird|gull|seagull|eagle|crow|raven|owl|hawk|falcon|goose|swan|stork)s?\b', en, re.I) and re.search(r'\b(fl(y|ies|ying|ew)|soar\w*|glid\w*|wings?)\b', en, re.I) else ''   # flapping wings grow extra legs and heads
LONG = 20                                                                          # longest scene in seconds: later the picture would drift away from its beginning
def guess(t):                                                                      # length left to the program: about 4 s for every action it finds in the text
    a = [x for x in re.split(r'(?<=[.!?…])\s+|\n+|,?\s(?=(?:potom|pak|nakonec|then|finally|dann|danach|luego|después|puis|ensuite|potem|następnie)\b)', t.strip(), flags=re.I) if len(x.strip()) > 14]; return min(12, max(5, 4 * len(a)))
def scenes_of(S):                                                                  # an empty line inside a text starts a new scene
    o = []
    for x in S:
        B = [b.strip() for b in re.split(r'\n\s*\n', x['text'].strip()) if b.strip()] or ['']
        for k, b in enumerate(B): o.append(dict(text=b, volby=x.get('volby'), img=x.get('img') if k == 0 else None, end=x.get('end') if k == len(B) - 1 else None, sec=max(2, x['sec'] / len(B)) if x['sec'] else guess(b), join=bool(x.get('join')) and k == 0 and not x.get('img'), raw=x.get('raw') if len(B) == 1 else None))
    if o: o[0]['join'] = False
    return o
def plan(S, fps=15):                                                                     # -> lines, frames of every part, which line it uses, parts that start with a cut, {part: scene whose picture starts it}, the same for the end
    lines, parts, which, cuts, shots, ends = [], [], [], [], {}, {}
    for n, x in enumerate(S):
        b = [y.strip() for y in x['text'].split('\n') if len(y.strip()) > 2] or ['']; q = min(LONG, x['sec']) + (9 / fps if x['join'] else 0); s = split(q, fps); s = s if len(s) >= len(b) else split(4.5 * len(b), fps)
        if not x['join']: cuts.append(len(parts))
        if x['img']: shots[len(parts)] = n
        which += [len(lines) + i * len(b) // len(s) for i in range(len(s))]; parts += s; lines += b
        if x['end']: ends[len(parts) - 1] = n
    return lines, parts, which, cuts, shots, ends
FACE = 'Close view of the same people, natural faces, clear eyes, the same hair, beards and hats, realistic skin, sharp focus.'   # for the second pass over small faces
def make(S, common, tries, tall, say, speech='', voice=AUTO, sounds='', tune=False, style='', quality='Nejlepší (1344 × 768)', faces=True, fluent=False, detail=True, lora=(), pairs=False, watch=True, sketches=2, look=None, photo=False, ai=False, written=None, film=True, neat=True, noise='', lips=False):
    from PIL import Image, ImageOps
    from safetensors.torch import save
    if photo: S = [dict(S[0], img=None, end=None, sec=1)]; speech = sounds = style = ''; tune = pairs = fluent = False   # one picture: only the first scene, nothing to hear
    S = scenes_of(S); road = set(); mid = {}; hole = {}; np_ = lambda i: __import__('numpy').asarray(i); text = '\n'.join(x['text'] for x in S); common = common.strip() if len(S) > 1 else ''; png = {}
    for n, x in enumerate(S):
        if len(x['text']) < 3: raise No((t_('Scéna %d') % (n + 1) + ': ' if len(S) > 1 else '') + t_('Napiš prosím aspoň jednu větu, co se má stát.'))
    if sum(x['sec'] for x in S) > 180.5: raise No(t_('Video může mít nejvýš 3 minuty. Zkrať prosím některé scény.'))
    w, h = QUAL[quality][:2]; w, h = (h, w) if tall else (w, h)
    for n, x, side in ((n, x, side) for n, x in enumerate(S) for side in ('img', 'end') if x[side]):
        say(t_('Kontroluji obrázek…')); im = ImageOps.exif_transpose(Image.open(x[side])).convert('RGB')
        from zvuk import znacka                                                    # a person invented by this program from a text is nobody real; its own invisible mark tells it, a note in the file could be copied to any photo
        if has_person(im) and not znacka.drawn_picture(im): raise No((t_('Scéna %d') % (n + 1) + ': ' if len(S) > 1 else '') + t_('Na obrázku je člověk. Tenhle program umí rozhýbat jen obrázky bez lidí (krajina, zvíře, auto, věc).'))
        from zvuk import kontrola
        if kontrola.bad_picture(im): raise No((t_('Scéna %d') % (n + 1) + ': ' if len(S) > 1 else '') + t_('Na obrázku je nahota. Tu program nedělá, vyber prosím jiný.'))
        b = io.BytesIO(); k_ = 4 if x['img'] and x['end'] and side == 'img' and im.width >= 3 * w else 2; ImageOps.fit(im, (k_ * w, k_ * h), Image.LANCZOS).save(b, 'PNG'); png[side + str(n)] = b.getvalue()
        if side == 'end' and x['img'] and not photo:                               # two photos: is there a door or a window in the first one the camera can go through?
            try: from zvuk import passage; a_ = passage.fit(np_(Image.open(io.BytesIO(png['img%d' % n])).convert('RGB')), 1344 if w >= h else 768, 768 if w >= h else 1344); q_ = passage.opening(a_); q_ and hole.update({n: [q_[0] / a_.shape[1], q_[1] / a_.shape[0], q_[2] / a_.shape[1], q_[3] / a_.shape[0]]})
            except Exception as ex: print('otvor nehledan', repr(ex)[:150])
    if ai and detail and not photo:                                                # two photos: the small AI looks at both and writes how to get from one to the other, in three parts
        for n, x in enumerate(S):
            y = x['text'].strip()
            if x['img'] and x['end'] and '\n' not in y and not (STOP.search(y) or STOP.search(e := english(y))):
                import tempfile, shutil; d_ = tempfile.mkdtemp(); F_ = []
                for side in ('img', 'end'): F_.append(os.path.join(d_, side + '.png')); open(F_[-1], 'wb').write(png[side + str(n)])
                try: z = (dream([[e, F_, 'way']], say) or [''])[0]
                finally: shutil.rmtree(d_, ignore_errors=True)
                if z and n in hole: L = z.split('\n'); z = L[0] + '\nThe camera glides forward through the opening and the place behind it comes nearer, sharp and clear. ' + L[2]; x['text'] = z; x['sec'] = max(x['sec'], 9); road |= {q.strip() for q in z.split('\n')}; continue
                if z: z, mid[n] = z.rsplit('\n', 1); x['text'] = z; x['sec'] = max(x['sec'], 12); road |= {q.strip() for q in z.split('\n')}
    wav = None; seen = {}; L_ = learnt(); vol = {k: L_['hlasitost'].get(k, 100) for k in KINDS}
    if speech.strip():
        if STOP.search(speech) or STOP.search(english(speech)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný text.'))
        used = []; wav, d = speak(speech.strip(), voice, say, text, used, L_['hlasy'], seen)
        if d > 175: raise No(t_('Řeč trvá %.0f vteřin, do videa se vejde nejvýš 175. Zkrať ji prosím.') % d)
        for _ in range(20):                                                        # the scenes get longer when the speech needs it
            miss = d + .4 - sum(x['sec'] for x in S); room = [x for x in S if x['sec'] < LONG]
            if miss <= .01 or not room: break
            for x in room: x['sec'] = min(LONG, x['sec'] + miss / len(room))
        if miss > .1: raise No(t_('Řeč trvá %.0f s, na tolik scén je moc dlouhá. Přidej prosím další scénu.') % d)
    say(t_('Překládám popis…')); lines, parts, which, cuts, shots, ends = plan(S, 24 if fluent else 15); ce = english(common) if common else ''; ens = {x: english(x) for x in dict.fromkeys(lines)}; en = ' '.join(ens.values()) + (' ' + ce if ce else '')
    if STOP.search(text + ' ' + common + ' ' + noise) or STOP.search(en) or style and (STOP.search(style) or STOP.search(english(style))): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
    say_ = {y.strip(): chosen(x) for x in S for y in x['text'].split('\n') if chosen(x)}   # what was chosen in the menus, for every line of its scene
    from zvuk.slovnik import things, main, mover, colours, mood, dark, does, air, asks, comes, alive, steady; veci = {x: [y + ('|' + '/'.join(c) if (c := colours(y, e + ' ' + say_.get(x, ''))) else '') for y in things(e) if not STOP.search(y)] + ['>' + y for y in [mover(e)] if y and not photo and not STOP.search(y)] + ['night'] * dark(e + ' ' + say_.get(x, '')) + ['whole'] * bool(not photo and x not in {q['text'].strip() for q in S if q['img']} and main(e + ' ' + say_.get(x, ''))) + ['size'] * bool(not photo and steady(e + ' ' + say_.get(x, ''))) + (asks(e) if ai else []) for x, e in ens.items()} if watch else {}   # what the worker looks for in the picture
    ens = {x: e.rstrip('. ') + '. ' + say_[x] if say_.get(x) else e for x, e in ens.items()}
    if detail: photo_ = {x['text'].strip() for x in S if x['img']} | road; ens = {x: ' '.join(y for y in (mood(e), e.rstrip('. ') + '.' if does(e) or air(e) else e, does(e), '' if photo else air(e)) if y) if x not in photo_ else e for x, e in ens.items()}
    from zvuk import slovnik as D_, denik; written = {} if written is None else written; tell_ = {}      # {text of a scene: [scene by the small AI, simpler scene for the next sketch]}; the window shows it and the user can change it
    if ai and detail:
        fixes = lambda y: ['fix:' + z for z in [w.split('|')[0] for w in veci.get(y, []) if w[0] not in '>?' and w not in ('night', 'whole', 'size')][:2]]; ways_ = lambda y: ['scena', 'zblizka'] + fixes(y)   # when a thing is missing, a scene written just for it is ready
        L = [y for x in S for y in [x['text'].strip()] if y in ens and not x['img'] and not x['join'] and '\n' not in y and len(ens[y].split()) <= 25]; new = [y for y in dict.fromkeys(L) if y not in written]   # whoever described the scene himself does not need it
        o = dream([[ens[y].rstrip('. ') + '.', D_.facts(ens[y]), k] for y in new for k in ways_(y)], say) if new else []; [written.update({y: [o.pop(0) for _ in ways_(y)]}) for y in new if o]
        for y in L:
            if (written.get(y) or [''])[0] and not STOP.search(' '.join(written[y])) and not STOP.search(english(written[y][0])): e = ' '.join(z for z in (ens[y].rstrip('. ') + '.', D_.frame(ens[y]), D_.look(ens[y])) if z); tell_[y] = [alive((e.strip() + ' ' + z).strip()) for z in written[y] if z]
    ph_ = {}
    if watch:                                                                      # what the text wants and the photo does not show: the model has to be told when and where it comes
        for n, x in enumerate(S):
            y = x['text'].strip(); w_ = [z.split('|')[0] for z in veci.get(y, []) if z[0] not in '>?' and z not in ('night', 'whole', 'size')] if x['img'] and y in ens else []
            if w_:
                try: from zvuk import misto; h_ = misto.look([Image.open(io.BytesIO(png['img%d' % n])).convert('RGB')], w_)[0]; miss = [w for w, m in zip(w_, h_) if float(m.max()) < misto.SEEN]; ph_[y] = miss[:2]; ens[y] = (ens[y].rstrip('. ') + '. ' + comes(ens[y], miss)).strip()
                except Exception as ex: print('fotka neprohlednuta', repr(ex)[:150])
    if detail:                                                                     # the true look of the things from the dictionary; the line of a scene with a photo gets only what moves or appears
        from zvuk.slovnik import enrich
        seen_ = {lines[which[k]] for k in shots} | road; long_ = {x: e.rstrip('. ') + '.' for x, e in ens.items()}; long_ = {x: tell_[x][0] if x in tell_ else enrich(e, x in seen_) for x, e in long_.items()}; short_ = dict(ens); ens.update({x: e for x, e in long_.items() if not STOP.search(e)})
    from zvuk.slovnik import remind; from zvuk import denik; weak_ = {w for w, _, a, b in denik.hard(most=200) if a > 1} if detail else (); know = {x: remind(short_[x]) for x in ens} if watch and detail and sketches else {}   # the look from the library waits for the second sketch; things that were missing twice get it at once
    ens = {x: (e.rstrip('. ') + '. ' + remind(e, weak_)).strip() if weak_ and remind(e, weak_) else e for x, e in ens.items()}; know = {x: k for x, k in know.items() if k and k not in ens[x] and not STOP.search(k)}
    if lora: trig = ' '.join(x['spoustec'] for x in lora if x['spoustec']); ens = {x: (trig + '. ' if trig else '') + e for x, e in ens.items()}
    raw_ = {x['text'].strip(): (trig + '. ' if lora and trig else '') + x['raw'] for x in S if x.get('raw')}; ens.update(raw_)   # a scene with a picture by FLUX: the whole sentence is ready, nothing is added
    ways = {}; more_ = {}                                                          # every text has more descriptions; the check decides after the sketch whether the next one is needed, the diary remembers which one helped
    for x, e in ens.items():
        if x in raw_: ways[x], more_[x] = ['klip'], [e]; continue
        L = [('scena' if x in tell_ else 'slovnik', e)] + ([('knihovna', e.rstrip('. ') + '. ' + know[x])] if x in know else []) + ([('zblizka', tell_[x][1])] if len(tell_.get(x, ())) > 1 and watch else []); X_ = list(zip(fixes(x), tell_[x][2:])) if x in tell_ and watch and sketches else [('fix:' + t, comes(e, [t]) + ' ' + e) for t in ph_.get(x, [])] if sketches else []; o = denik.order([y.split('|')[0] for y in veci.get(x, []) if y[0] != '>'][:1], [k for k, _ in L]); L.sort(key=lambda y: o.index(y[0])); L += X_; ways[x] = [k for k, _ in L]; more_[x] = [z for _, z in L]
    ens = {x: L[0] for x, L in more_.items()}; next_ = [(x, z) for x, L in more_.items() for z in L[1:]]
    if film and not look and not any(x['img'] for x in S): look = 'film'           # warm lights and bluish shadows; the colours of the user's own photo stay
    mu = '' if photo else music(text, en, tune, style); heard = (english(noise) if noise else en) if sounds else ''; mu, h_ = ears(mu, '' if noise else heard, say) if ai else (mu, ''); heard = h_ or heard; enc = encode([x.rstrip('. ') + '. ' + calm(x) + (ce.rstrip('. ') + '. ' if ce else '') + (FILM if film else REAL) for x in list(ens.values()) + [z for _, z in next_]] + ([FACE] if faces else []) + [z.rstrip('. ') + '. ' + (FILM if film else REAL) for z in mid.values()], say); betw = {}; at = [list(ens).index(lines[i]) for i in which]
    if photo: parts, which, cuts, at = [1], which[:1], [0], at[:1]
    fps = 24 if fluent else 15; tag = 'vlastni_' + time.strftime('%m%d_%H%M%S'); J = []
    tmp = os.path.join(IN, tag + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as Z:
        for n, b in png.items(): Z.writestr(n + '.png', b)
        from zvuk.slovnik import things
        for k, n in enumerate(mid):                                                # two photos: the picture between them is drawn first; the part in the middle ends with it and the last part goes on from it
            i = [i for i, y in enumerate(which) if lines[y] == S[n]['text'].split('\n')[1].strip()][-1]; betw[str(i)] = ['b%d.emb' % k, things(mid[n], 2)]; e, m = enc[k - len(mid)]; Z.writestr('b%d.emb' % k, save({'e': e, 'm': m}))
        if mid: enc = enc[:-len(mid)]
        after = {}; [after.setdefault(list(ens).index(x), []).append(enc[len(ens) + n]) for n, (x, _) in enumerate(next_)]; [Z.writestr('a%d.emb' % i, save({'e': e, 'm': m, **{k + str(j): y for j, q in enumerate(after.get(i, []), 2) for k, y in zip('em', q)}})) for i, (e, m) in enumerate(enc)]
        if wav: Z.write(wav, 'a.wav')
        sd = int(time.time()) % 100000; tr = [((sd + i // 2) % 100000, 1 - 2 * (i % 2)) if pairs and (i ^ 1) < tries else None for i in range(tries)]   # a pair differs only in the fine settings, so it can be compared
        for i in range(tries): J.append(dict(id=f'{tag}_{i + 1}', shots={str(k): 'img%d.png' % n for k, n in shots.items()}, ends={str(k): 'end%d.png' % n for k, n in ends.items()}, **({'between': betw} if betw else {}), **({'way': [[next(k for k, m in shots.items() if m == n), next(k for k, m in ends.items() if m == n), q] for n, q in hole.items()]} if hole else {}), emb=['a%d.emb' % i for i in at], frames=parts[0], parts=parts, cuts=cuts, veci=[veci.get(lines[i], []) for i in which], hlidat=sketches, cesty=[ways[lines[i]] for i in which], neat=neat, hd=720 if quality.startswith('HD') else 2160 if quality.startswith('Ultra') else quality.startswith('Full'), fps=fps, seed=sd + (i // 2 if tr[i] else i), w=w, h=h, smooth=not fluent and not photo, vol=vol, **({'foto': True} if photo else {}), **({'obl': 'a%d.emb' % (len(enc) - 1)} if faces else {}), **({'filtr': look} if look else {}), **({'tahla': tr[i]} if tr[i] else {}), **({'lora': [(x['soubor'], x['sila']) for x in lora]} if lora else {}), **({'voice': 'a.wav'} if wav else {}), **({'lips': True} if wav and lips else {}), **({'sfx': heard, 'sfxm': sounds} if sounds else {}), **({'music': mu} if mu else {})))
        Z.writestr('ulohy.json', json.dumps(J))
    for j in J: source(j['id'], koren=j['id'], popis=text.strip(), rec=speech.strip(), hlasy=seen, model=' '.join(ens.values()), hudba=style or (mu and next((x.strip() for x in re.split(r'(?<=[.!?])\s+|\n+', text) if MUS.search(x)), '')) or '', zvuky=text.strip() if sounds else '', druh=sounds, uvest=used if wav else [], vol=vol, **({'tahla': j['tahla']} if j.get('tahla') else {}), **({'scena_ai': True} if tell_ else {}))
    credit(tag, used if wav else [], [t_('POZOR: zvuky (MMAudio) jsou jen pro nekomerční použití.')] if sounds == 'mmaudio' else [])
    os.replace(tmp, os.path.join(IN, '00_' + tag + '.zip')); return ' '.join(ens.values()), [j['id'] + '.mp4' for j in J]
def drawing(P, now):                                                               # P['podil'] = how much of the drawing is done: up to .25 the description is read, then come equal steps -> per cent, seconds left (None before the first step, nobody knows yet)
    s = P['podil']
    if s < .26:
        if s != P.get('cte'): P.update(cte=s, zac=now)                             # the first step begins when the reading stops moving
        return 100 * s, None
    if s > P.setdefault('byl', [.25, 0., now])[0]: P['byl'] = [s, s - P['byl'][0], now]
    s, d, t = P['byl']; v = (s - .25) / max(1, t - P.setdefault('zac', now)); return min(99, 100 * (s + min(.95 * d, (now - t) * v))), max(5, (1 - s) / v - (now - t))   # between two steps it grows with the time, but never over the next one
def memory():
    try: import psutil; return psutil.virtual_memory().total
    except Exception: return 0
def still(text, tries, tall, say, quality, look, filt, c, ai, share=lambda x: None):                    # just a picture, drawn by FLUX here in the window's process; a card only makes it faster, the video model is not needed -> English text, files
    from zvuk import postavy, kontrola, znacka, filtr; from PIL import Image; from PIL.PngImagePlugin import PngInfo; import numpy as np, imageio_ffmpeg, subprocess
    if STOP.search(text) or STOP.search(english(text)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
    small = not c or quality.startswith(('Úsporná', 'Rychlý')); w, h = (640, 384) if not c and memory() < 10e9 else (896, 512) if small else (1344, 768); big = {'Full': (1920, 1080), 'Ultra': (3840, 2160)}.get(quality.split()[0]); w, h, big = (h, w, big and big[::-1]) if tall else (w, h, big)
    tag = 'vlastni_' + time.strftime('%m%d_%H%M%S'); N = ['%s_%d' % (tag, i + 1) for i in range(tries)]; P = [os.path.join(OUT, n + '.png') for n in N]; os.makedirs(OUT, exist_ok=True); done = []
    try:
        en = postavy.still(text, sys.modules[__name__], [p + '.x.png' for p in P], w, h, look, say, ai, lambda n: say(t_('Kreslím obrázky: %d z %d') % (n, tries)), share); say(t_('Kontroluji obrázek…'))
        for n, p in zip(N, P):
            im = Image.open(p + '.x.png').convert('RGB')
            if kontrola.bad_picture(im): continue
            if filt: im = Image.fromarray(filtr.one(np.ascontiguousarray(im), filt)) if filt in filtr.NAMES else im
            if big:
                from zvuk import zvetsi; im = zvetsi.still(im, big, os.path.join(os.environ['HF_HOME'], 'zvetseni'), 'cpu')
            if big or filt: im = Image.fromarray(znacka.picture(np.ascontiguousarray(im)))
            i = PngInfo(); i.add_itxt('XML:com.adobe.xmp', znacka.xmp()); im.save(p + '.y.png', pnginfo=i); m = p[:-4] + '.x.mp4'     # the list in the window, the editing and the join work with videos: a second of still picture
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-loop', '1', '-i', p + '.y.png', '-t', '1', '-r', '15', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-metadata', 'comment=OpenOars ' + n, '-metadata', 'description=AI-generated video (OpenOars)', m], check=True, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0); znacka.mark(m)
            source(n, koren=n, popis=text.strip(), rec='', hlasy={}, model=en, hudba='', zvuky='', druh='', uvest=[], vol={k: 100 for k in KINDS}); os.replace(p + '.y.png', p); os.replace(m, p[:-4] + '.mp4'); done.append(n + '.mp4')
    finally: [os.remove(x) for p in P for x in (p + '.x.png', p + '.y.png', p[:-4] + '.x.mp4') if os.path.exists(x)]
    if not done: raise No(t_('Ve videu vyšla nahota, proto se neuložilo. Zkus prosím jiný popis.'))
    return en, done
BECAUSE = dict(check='Kontrola si není jistá: malá AI to v obraze vidí (%s).', word='Tohle slovo neznám, možná se špatně přeložilo (%s).', look='Nevím, jak to vypadá, chybí mi popis (%s).', model='Model to neumí, nenakreslil to ani dřív (%s).', scene='Vím, jak to vypadá, ale v téhle scéně to nevyšlo (%s).')   # where the mistake was
KINDS = ('hlas', 'hudba', 'ruchy'); SRC = os.path.join(HERE, 'zdroje'); LEARN = os.path.join(HERE, 'pouceni.json')
def source(name, **k):                                                             # what a video was made from: text, voices, volumes; speech, music and sounds are saved next to it by the worker
    d = os.path.join(SRC, name); f = os.path.join(d, 'info.json')
    if k: os.makedirs(d, exist_ok=True); write(f, k); return k
    try: return json.load(open(f, encoding='utf-8'))
    except Exception: return None
def asked():                                                                       # texts of the last videos made here, the newest first; changes of finished videos do not count
    L = [(os.path.getmtime(os.path.join(SRC, n, 'info.json')), n) for n in (os.listdir(SRC) if os.path.isdir(SRC) else ()) if n.startswith('vlastni_') and n.endswith('_1') and os.path.exists(os.path.join(SRC, n, 'info.json'))]
    return [i['popis'] for _, n in sorted(L, reverse=True)[:20] for i in [source(n)] if i and i.get('popis') and i.get('koren') == n][:10]
ADD = os.path.join(ROOT, 'doplnky')
def size_of(c): from zvuk import pamet; return '13b' if c and pamet.large(c[1] * 1.0737) else '2b'   # which of the two models this card gets, the same rule as in the worker
def addons(c=None, only=False):                                                    # add-ons in the folder; only = just those switched on that fit the model of this card
    from zvuk import doplnky as D; on_ = setting().get('doplnky') or {}; o = []
    for f in sorted(os.listdir(ADD)) if os.path.isdir(ADD) else []:
        if not f.lower().endswith('.safetensors'): continue
        try: i = D.read(os.path.join(ADD, f))
        except D.Bad: continue
        o.append(dict(i, soubor=f, sila=on_.get(f, 1.), zap=f in on_, sedi=i['model'] == size_of(c)))
    return [x for x in o if x['zap'] and x['sedi']] if only else o
def add_addon(p):                                                                  # checks the file and copies it to the folder of the program
    import shutil; from zvuk import doplnky as D
    try: i = D.read(p)
    except D.Bad as x: raise No(t_(str(x)))
    if STOP.search(os.path.basename(p).replace('_', ' ').replace('-', ' ')) or STOP.search(i['jmeno'] + ' ' + i['spoustec']) or STOP.search(i['udaje']): raise No(t_('Tenhle doplněk program nepřijme, podle názvu je na nahotu nebo sexuální obsah.'))
    if os.path.getsize(p) > 4e9: raise No(t_('Soubor je na doplněk moc velký.'))
    f = re.sub(r'[^\w. -]', '_', os.path.basename(p)); os.makedirs(ADD, exist_ok=True); q = os.path.join(ADD, f)
    if os.path.abspath(p) != os.path.abspath(q): shutil.copyfile(p, q + '.part'); os.replace(q + '.part', q)
    setting(doplnky={**(setting().get('doplnky') or {}), f: 1.}); return f
def learnt(): return lessons() if setting().get('ucit', True) else dict(hlasitost={}, hlasy={}, zmeny=[])   # switched off = everything as by default; what was learnt is kept
def lessons(d=None):                                                               # the personal "skill" of this user; stays on this computer, a readable file
    if d is not None: write(LEARN, d); return d
    try: d = json.load(open(LEARN, encoding='utf-8'))
    except Exception: d = {}
    d = d if isinstance(d, dict) else {}; o = {k: d[k] if isinstance(d.get(k), t) else t() for k, t in (('hlasitost', dict), ('hlasy', dict), ('zmeny', list))}
    o['hlasitost'] = {k: min(200, max(0, v)) for k, v in o['hlasitost'].items() if k in KINDS and isinstance(v, (int, float))}; o['hlasy'] = {k: v for k, v in o['hlasy'].items() if v in VOICES}; return o
def watch(root, old, new):                                                         # remembers the changes of one edit and returns what is worth asking about: the same change on two different videos
    if not setting().get('ucit', True): return []
    L = lessons(); Z = L['zmeny']; now = []
    for k in KINDS:
        a, b = old['vol'].get(k, 100), new['vol'].get(k, 100)
        if new['mel'].get(k) and b > 0 and abs(a - b) >= 10: now.append(['hlasitost', k, b, 1 if b > a else -1])
    for n, v in new['hlasy'].items():
        if n in old['hlasy'] and old['hlasy'][n] != v: now.append(['hlasy', n, v, 0])
    ask = []
    for t, k, v, s in now:
        Z[:] = [z for z in Z if not (z[:3] == [root, t, k])]; Z.append([root, t, k, v, s]); same = [z for z in Z if z[1:3] == [t, k]][-2:]
        if len(same) == 2 and same[0][4] == same[1][4]:
            if t == 'hlasitost': w = int(round(sum(z[3] for z in same) / 10) * 5); w != L[t].get(k, 100) and ask.append((t, k, w))
            elif same[0][3] == same[1][3] and L[t].get(k) != v: ask.append((t, k, v))
    L['zmeny'] = Z[-60:]; lessons(L); return ask
def learn(t, k, v, yes):                                                           # the user answered; either way the evidence is used up
    L = lessons(); L['zmeny'] = [z for z in L['zmeny'] if z[1:3] != [t, k]]
    if yes: L[t][k] = v
    lessons(L)
def forget(t, k): L = lessons(); L[t].pop(k, None); lessons(L)
def kind(k): return {'hlas': t_('Řeč'), 'hudba': t_('Hudba'), 'ruchy': t_('Zvuky')}[k]
def who(n): return n[:1].upper() + n[1:] if n else t_('Vypravěč')
def told(t, k, v): return '%s: %d %%' % (kind(k), v) if t == 'hlasitost' else '%s: %s' % (who(k), t_(v))
def probe(p):                                                                      # -> length, has sound, name of our video (None for a foreign one)
    import subprocess, imageio_ffmpeg
    x = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-i', p], capture_output=True, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0).stderr.decode('utf-8', 'replace')
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', x); n = re.search(r'comment\s*: OpenOars ([\w-]+)', x)
    if not d or not re.search(r'Stream #.*Video:', x): raise No(t_('Tohle video neumím otevřít.'))
    return int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), bool(re.search(r'Stream #.*Audio:', x)), n and n[1]
def frame(p, at, size):
    import subprocess, imageio_ffmpeg; from PIL import Image
    x = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-ss', '%.2f' % at, '-i', p, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0).stdout
    i = Image.open(io.BytesIO(x)).convert('RGB'); i.thumbnail(size); return i
def opened(p):                                                                     # everything the editing window needs to know about a video
    sec, snd, name = probe(p); i = source(name) if name else None; tr = {}
    if i: d = os.path.join(SRC, name); tr = {k: os.path.join(d, k + '.flac') for k in KINDS + ('puvodni',) if os.path.exists(os.path.join(d, k + '.flac'))}
    ours_ = bool(i and (tr or not snd)); i = i if ours_ else {}
    if not ours_ or i.get('cizi'):                                                 # no notes about it here (another computer, moved files): the invisible mark tells it as well
        from zvuk import znacka
        if znacka.drawn(p) > znacka.SURE: name = name or re.sub(r'[^A-Za-z0-9_-]', '_', os.path.splitext(os.path.basename(p))[0])[:40] or 'video'; i = {**i, 'cizi': False, 'koren': i.get('koren') or name}; ours_ = True
    if not tr and snd: tr = {'puvodni': p}
    return dict(path=p, sec=sec, ours=ours_, name=name if ours_ else None, tr=tr, info={**dict(koren='', popis='', rec='', hlasy={}, hudba='', zvuky='', druh='', uvest=[], cizi=False, vol={}), **i})
def change_video(O, od, do, speech, voices, style, sounds, vol, again, say):       # -> name of the new video, questions about what to remember; the original file is never touched
    from random import randrange
    i = O['info']; do = min(do, O['sec']); od = max(0, od)
    if do - od < .5: raise No(t_('Z videa by skoro nic nezbylo. Oprav prosím začátek a konec.'))
    if do - od > 600: raise No(t_('Upravovat jde nejvýš 10 minut videa.'))
    for x in (speech, style, sounds):
        if x and (STOP.search(x) or STOP.search(english(x))): raise No(t_('Tohle téma program nedělá, zkus prosím jiný text.'))
    has = {k: k in O['tr'] for k in KINDS}; tr = dict(O['tr']); job = {}; wav = None; seen = {}; used = []
    if not speech: tr.pop('hlas', None)
    elif speech != i['rec'] or not has['hlas'] or any(i['hlasy'].get(n) != v for n, v in voices.items()):
        wav, d = speak(speech, AUTO, say, i['popis'], used, voices, seen); tr.pop('hlas', None)
        if d > do - od + .3: raise No(t_('Řeč trvá %.1f s, ale video jen %.1f s. Zkrať ji prosím.') % (d, do - od))
    else: seen = dict(i['hlasy'])
    if not style: tr.pop('hudba', None)
    elif style != i['hudba'] or not has['hudba'] or again: tr.pop('hudba', None); job['music'] = ears(music('', '', True, style), '', say)[0]
    if not sounds: tr.pop('ruchy', None)
    elif sounds != i['zvuky'] or not has['ruchy']: tr.pop('ruchy', None); job.update(sfx=english(sounds), sfxm='moss')
    whole = od < .05 and do > O['sec'] - .05; root = i['koren'] if O['ours'] else 'video'; name = re.sub(r'_[uo]\d+(_\d)?$', '', O['name'] or 'video') + '_u' + time.strftime('%m%d%H%M%S')
    if whole and not wav and not job and tr == O['tr'] and all(vol.get(k, 100) == i['vol'].get(k, 100) for k in tr): raise No(t_('Nic jsi nezměnil.'))
    job.update(id=name, seed=randrange(100000), vol=vol, edit=dict(src=os.path.abspath(O['path']), od=od, do=do, copy=bool(whole and O['ours']), keep=tr, cizi=bool(not O['ours'] or i['cizi']))); tmp = os.path.join(IN, name + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as Z:
        if wav: Z.write(wav, 'a.wav'); job['voice'] = 'a.wav'
        Z.writestr('ulohy.json', json.dumps([job]))
    if O['ours'] or speech or style or sounds: source(name, koren=root if O['ours'] else name, popis=i['popis'], rec=speech, hlasy=seen, hudba=style, zvuky=sounds, druh=i['druh'] if 'ruchy' in tr else 'moss', uvest=used if wav else i['uvest'] if 'hlas' in tr else [], cizi=not O['ours'] or i['cizi'], vol=vol)
    credit(name, used if wav else i['uvest'] if 'hlas' in tr else [], [t_('POZOR: zvuky (MMAudio) jsou jen pro nekomerční použití.')] if 'ruchy' in tr and i['druh'] == 'mmaudio' else []); os.replace(tmp, os.path.join(IN, '10_' + name + '.zip'))
    return name, watch(root, i, dict(vol=vol, hlasy=seen, mel=has)) if O['ours'] and not i['cizi'] else []
def repair(O, box, od, do, at, what, again, hold, tries, say, wish=None):           # -> names of new videos with one place computed again; wish = from place(): something is added, changed or removed
    new = again == 'zmenit' or bool(wish); again = again is True
    from random import randrange; from safetensors.torch import save
    i = O['info']; do = min(do, O['sec']); od = max(0, od); x, y, w, h = box
    if not O['ours'] or i['cizi']: raise No(t_('Opravit místo jde jen u videí vytvořených v OpenOars.'))
    if len(what) < (4 if new else 8): raise No(t_('Napiš prosím, co na tom místě má být.'))
    if not wish and (w < .05 or h < .05): raise No(t_('Označ prosím větší místo.'))
    if do - od < .5 or do - od > (5.9 if again else 20): raise No(t_('Vymyslet znovu jde nejvýš 5,9 s, zostřit nejvýš 20 s. Zkrať prosím úsek.'))
    say(t_('Překládám popis…')); from zvuk import misto; en = '' if wish else english(what); z = wish or new and (misto.wish(en) or dict(co=en, kde='', veta=en))
    if STOP.search(what) or STOP.search(en): raise No(t_('Tohle téma program nedělá, zkus prosím jiný text.'))
    if wish and wish.get('box'): x, y, w, h = wish['box']
    mx, my = (0, 0) if new else (w * .15, h * .15); x, y, x2, y2 = max(0, x - mx), max(0, y - my), min(1, x + w + mx), min(1, y + h + my)   # some room around, so the whole movement fits in
    e, m = encode([scene(O, z) if new else en.rstrip('. ') + '. ' + calm(en) + 'Static camera, locked shot. Realistic natural motion, sharp fine detail.'], say)[0]
    base = re.sub(r'_[uo]\d+(_\d)?$', '', O['name']) + '_o' + time.strftime('%m%d%H%M%S'); J = []
    for k in range(tries): J.append(dict(id='%s_%d' % (base, k + 1), seed=randrange(100000), vol=i['vol'], fix=dict(box=[x, y, x2 - x, y2 - y], od=od, do=do, cele=od < .05 and do > O['sec'] - .05, vzor=min(at, O['sec'] - .1), znovu=again, drzet=hold, **(dict(zmena=True, slovo=wish['kde'] if wish else '', co=z['co'], pryc=not z['co'], znam=known(O, z)) if new else {})), edit=dict(src=os.path.abspath(O['path']), od=0, do=O['sec'], copy=True, keep=O['tr'])))
    tmp = os.path.join(IN, base + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as Z: Z.writestr('a0.emb', save({'e': e, 'm': m})); Z.writestr('ulohy.json', json.dumps(J))
    for j in J: source(j['id'], **i)
    credit(base, i['uvest'] if 'hlas' in O['tr'] else [], [t_('POZOR: zvuky (MMAudio) jsou jen pro nekomerční použití.')] if i['druh'] == 'mmaudio' and 'ruchy' in O['tr'] else [])
    os.replace(tmp, os.path.join(IN, '10_' + base + '.zip')); return [j['id'] for j in J]
EYES = [('CIDAS/clipseg-rd64-refined', ['*.json', 'merges.txt', 'model.safetensors'])]
def eyes(tell, P_):                                                                # the small model for the check; without it (no internet) videos are made as before
    try: fetch_models(EYES, tell, P_); return True
    except Cancel: raise
    except Exception as x: print('eyes', repr(x)); return False
def brain(tell, P_):                                                               # the small AI that writes the scene; without it videos are made as before
    from zvuk import mala
    try: fetch_models([(mala.REPO, mala.FILES)], tell, P_); return True
    except Cancel: raise
    except Exception as x: print('brain', repr(x)); return False
def voices_ready(tell, P_):                                                         # the model of the natural voices; without it the small voices speak as before
    from zvuk import verze
    if not rich(): return False
    try: fetch_models(verze.REC, tell, P_); return True
    except Cancel: raise
    except Exception as x: print('voices', repr(x)); return False
def night_ready(c, tell, P_):                                                      # everything night learning needs: the models and the texts of its ideas turned into numbers
    from zvuk import noc; fetch_models(needed(c) + EYES, tell, P_)
    if os.path.exists(noc.EMB): return
    from safetensors.torch import save_file; X = encode([s + ' Realistic photo, high detail.' for s, _ in noc.ideas()], tell); save_file({k + str(i): y for i, x in enumerate(X) for k, y in zip('em', x)}, noc.EMB + '.x'); os.replace(noc.EMB + '.x', noc.EMB)
def place(O, what, say):                                                           # a request such as "add clouds to the sky" -> what misto.wish understood, with the text for the model
    from zvuk import misto; say(t_('Překládám popis…')); l = lang(what); en = english(what, UI if l == 'en' and not misto.wish(what) else l); z = misto.wish(en)
    if STOP.search(what) or STOP.search(en): raise No(t_('Tohle téma program nedělá, zkus prosím jiný text.'))
    if not z: raise No(t_('Tomuhle nerozumím: %s') % what[:120] + '\n' + t_('Zkus to napsat třeba takhle: přidej mraky na oblohu, změň trávník na sníh, odstraň stůl.'))
    if not z['kde'] and z['co']:                                                   # the program finds a free place on the ground by itself
        say(t_('Hledám místo v obraze…')); z['box'] = misto.spot(frame(O['path'], O['sec'] * .5, (704, 704)), z['co'], known(O, z))
        if z['box']: return z
    if not z['kde']: raise No(t_('Nevím, kam to dát. Napiš místo (třeba „na trávník“), nebo ho označ ručně přes „Řeč, hudba, zvuky, oprava místa“ a tam „Opravit místo“.'))
    if z.pop('navic', False):                                                      # "add a boat to the lake": a free place on the lake, the rest of the lake stays
        say(t_('Hledám místo v obraze…')); b = misto.spot(frame(O['path'], O['sec'] * .5, (704, 704)), z['co'], known(O, z), (z['kde'],))
        if b: return dict(z, kde='', box=b)
    say(t_('Hledám místo v obraze…')); c = max(misto.found(frame(O['path'], O['sec'] * k, (704, 704)), z['kde'])[0] for k in (.05, .5, .95))
    if c < misto.SEEN: raise No(t_('Tohle místo jsem v obraze nenašel: %s. Označ ho ručně přes „Řeč, hudba, zvuky, oprava místa“ a tam „Opravit místo“.') % z['kde'])
    return z
def known(O, z):                                                                   # things that were in the video; after a change they must not turn up at the changed place
    from zvuk.slovnik import things; w = things(english(O['info']['popis'].strip()), 5) if O['info']['popis'].strip() else []; own = set((z['co'] + ' ' + z['kde']).lower().split()); t = z['co'] + ' ' + z['kde']; from zvuk import misto; sure = [n for n, r in (('house', misto.HOME), ('tree', misto.TREE)) if not re.search(r'\b(?:%s)\b' % r, t, re.I)]; return [x for x in dict.fromkeys(w + sure) if not own & set(x.split()) and not (re.search(r'\b(?:%s)\b' % misto.TREE, t, re.I) and re.search(r'\b(?:%s|garden)\b' % misto.TREE, x))][:5]   # a new spruce is a tree and belongs to the garden
def scene(O, z):                                                                   # the sentence for the model: what was in the video before, without the thing that goes away, and what is new
    from zvuk.slovnik import enrich; old = english(O['info']['popis'].strip()) if O['info']['popis'].strip() else ''
    if z['kde'] and z['kde'] != 'sky': old = ' '.join(re.sub(r'\b(?:the |a |an )?%s\b' % re.escape(z['kde']), z['co'] or 'an empty place', x, flags=re.I) for x in re.split(r'(?<=[.!?])\s+', old))
    new = 'The wide open sky is filled with %s, large and clearly visible. ' % z['co'] if z['kde'] == 'sky' and z['co'] and 'sky' not in z['co'] else ''   # said twice, otherwise the model continues the house into the sky
    return ('%s %s' % (' '.join(old.split()[:50]), new + enrich(z['veta'], True) if z['veta'] else 'Empty clean place, nothing there.')).strip().rstrip('.') + '. Static camera. Realistic natural motion, sharp fine detail.'
def credit(name, used, more=()):                                                   # some voices ask for a mention of the author
    note = [c for x, c in CREDITS.items() if any(t_(n) + ' ' + x[:2].upper() in used for n, v in VOICES.items() if v[0] == 'k')] + ([CREDIT] if any(v[0] == 'k' and t_(n) in used for n, v in VOICES.items()) else []) + list(more)
    if note: open(os.path.join(OUT, name + ' - ' + t_('co uvest') + '.txt'), 'w', encoding='utf-8').write('\n'.join(note) + '\n')
def alive():
    try: socket.create_connection(('127.0.0.1', PORT), .3).close(); return True
    except OSError: return False
def start():
    if alive() or _m.get('bg') and _m['bg'].poll() is None: return                 # running, or still loading
    import subprocess; nt = os.name == 'nt'; py = PY; log = os.path.join(HERE, 'pozadi.txt'); os.path.exists(log) and os.replace(log, log[:-4] + '_minule.txt'); say = open(log, 'w')
    _m['bg'] = subprocess.Popen([py, os.path.join(HERE, 'worker.py'), '--hlidac'], cwd=ROOT, **(dict(creationflags=0x08000000 | 0x200) if nt else dict(start_new_session=True)), stdin=subprocess.DEVNULL, stdout=say, stderr=say, env=dict(os.environ, PYTHONUTF8='1'))
def up(): return bool(_m.get('up'))                                                # last known answer of alive(); asking directly takes up to 0.3 s on Windows, that would make the window stutter
def starting(): return bool(_m.get('bg')) and _m['bg'].poll() is None              # the background process was started and has not ended
def halt_all():                                                                    # stops the work even while it is loading or stuck, and waits until it is really gone
    if alive(): stop()
    for k in range(60):
        if not alive() and not starting(): break
        if starting() and (k > 10 or not alive()):
            try:
                import psutil; P = psutil.Process(_m['bg'].pid); [x.kill() for x in [P] + P.children(recursive=True)]
            except Exception: _m['bg'].kill()
        time.sleep(.2)
    _m['up'] = False
def cancel(ids):                                                                   # throws a job away with everything unfinished; other jobs in the queue go on
    halt_all(); import shutil
    for z in os.listdir(IN):
        if z.endswith('.zip') and set(jobs(z)) & set(ids):
            for _ in range(20):
                try: os.remove(os.path.join(IN, z)); break
                except OSError: time.sleep(.25)
    for i in ids:
        if os.path.exists(os.path.join(OUT, i + '.mp4')): continue                 # an attempt that is already finished stays
        shutil.rmtree(os.path.join(SRC, i), ignore_errors=True)
        for f in os.listdir(OUT):
            if f.startswith(i + '.mp4.'):
                try: os.remove(os.path.join(OUT, f))
                except OSError: pass
    try: os.remove(os.path.join(HERE, 'postup.json'))
    except OSError: pass
    if pending(): start()
def jobs(z):
    if z not in _m:
        try: _m[z] = [j['id'] for j in json.loads(zipfile.ZipFile(os.path.join(IN, z)).read('ulohy.json'))]
        except Exception: return []
    return _m[z]
def needed(c, tune=False, moss=False):                                             # -> [(place, files)] of the big models for this card; small ones (translation, voices) come by themselves
    v = c[1] * 1.0737 if c else 0; big = size_of(c) == '13b' and not os.environ.get('VR_TEST'); L = [('city96/t5-v1_1-xxl-encoder-bf16', ['model.safetensors', 'config.json']), ('Lightricks/LTX-Video', ['tokenizer/*'] + ([] if big else ['ltxv-2b-0.9.8-distilled.safetensors'])), ('Lightricks/ltxv-spatial-upscaler-0.9.7', ['latent_upsampler/*']), ('Falconsai/nsfw_image_detection', ['model.safetensors', 'config.json'])]
    if big: L += [('QuantStack/LTXV-13B-0.9.8-distilled-GGUF', ['LTXV-13B-0.9.8-distilled-%s.gguf' % ('Q8_0' if v > 22 else 'Q6_K' if v > 15 else 'Q4_K_S')]), ('Lightricks/LTX-Video-0.9.8-13B-distilled', ['transformer/config.json', 'vae/config.json', 'vae/diffusion_pytorch_model.safetensors'])]
    return L + ([('ACE-Step/acestep-v15-xl-turbo-diffusers', ['*'])] if tune else []) + ([('OpenMOSS-Team/MOSS-SoundEffect-v2.0', ['text_encoder/*', 'tokenizer/*', '*/config.json', 'transformer/*', 'vae/vae_128d_48k.pth'])] if moss else [])
def label(r): return t_('model pro kreslení postav') if 'FLUX' in r or 'Qwen3-4B' in r else t_('kontrola obsahu') if 'nsfw' in r else t_('malá AI') if 'Qwen' in r else t_('kontrola obrazu') if 'clipseg' in r else t_('model pro hudbu') if 'ACE' in r else t_('model pro zvuky') if 'MOSS' in r else t_('model pro porozumění textu') if 't5' in r else t_('model pro video')
def mark(r, p): return os.path.join(os.environ['HF_HOME'], 'mam_' + hashlib.md5((r + '|'.join(p)).encode()).hexdigest()[:12])
def missing(L): return [x for x in L if not os.path.exists(mark(*x))]
def pull(url, dst, size, sha, seen, tell, text):                                   # one file; continues where it stopped, after a lost connection and after closing the program too
    import urllib.request, urllib.error; q = dst + '.part'; bad = 0; os.makedirs(os.path.dirname(dst), exist_ok=True)
    while True:
        n = os.path.getsize(q) if os.path.exists(q) else 0
        if n > size: os.remove(q); n = 0
        seen(n)
        if n == size: break
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'openoars', **({'Range': 'bytes=%d-' % n} if n else {})}), timeout=30) as f, open(q, 'ab' if n and f.status == 206 else 'wb') as o:
                n = n if f.status == 206 else 0
                while True:
                    tell(text); d = f.read(1 << 20)
                    if not d: break
                    o.write(d); n += len(d); seen(n); bad = 0
        except urllib.error.HTTPError as x:
            if x.code not in (408, 416, 429, 500, 502, 503, 504): raise
            if x.code == 416: os.remove(q)
        except OSError: pass
        if n < size:
            bad += 1
            if bad > 40: raise No(t_('Spojení se serverem pořád padá. Zkus to později, stahování naváže tam, kde skončilo.'))
            for _ in range(min(20, 2 * bad)): tell(t_('Spojení vypadlo, zkouším to znovu…')); time.sleep(1)
    if sha:
        h = hashlib.sha256()
        with open(q, 'rb') as f:
            while True:
                tell(t_('Kontroluji stažený soubor…')); d = f.read(1 << 24)
                if not d: break
                h.update(d)
        if h.hexdigest() != sha: os.remove(q); raise No(t_('Stažený soubor byl poškozený. Spusť to prosím znovu.'))
    os.replace(q, dst)
def whereabouts(api, r, c):                                                        # -> (place, version) to download from and [(file, its name)]; our copy only when the original does not exist any more
    from huggingface_hub.errors import RepositoryNotFoundError, RevisionNotFoundError, GatedRepoError; from zvuk import verze
    try: return (r, c), [(x, x.rfilename) for x in api.model_info(r, revision=c, files_metadata=True).siblings]
    except (RepositoryNotFoundError, RevisionNotFoundError, GatedRepoError):
        if not verze.MIRROR: raise
        q = r.replace('/', '--') + '/'; F = [(x, x.rfilename[len(q):]) for x in api.model_info(verze.MIRROR, files_metadata=True).siblings if x.rfilename.startswith(q)]
        if not F: raise                                                            # not in our copy
        return (verze.MIRROR, 'main'), F
def fetch_models(L, tell, P_):                                                   # downloads what is missing and keeps P_['dl'] = [done, all, since, done at that time, next since, next done] for the window
    import fnmatch, shutil; from huggingface_hub import HfApi, try_to_load_from_cache; from zvuk import verze
    L = missing(L)
    if not L: return
    tell(t_('Zjišťuji, co je potřeba stáhnout…')); todo = []; H = os.path.join(os.environ['HF_HOME'], 'hub')
    for r, p in L:
        d = os.path.join(H, 'models--' + r.replace('/', '--')); ref = os.path.join(d, 'refs', 'main'); c = verze.at(r)['revision']; home, F_ = whereabouts(HfApi(), r, c)
        for x, name in F_:
            if not any(fnmatch.fnmatch(name, q) for q in p) or isinstance(try_to_load_from_cache(r, name, revision=c), str): continue
            sha = getattr(x.lfs, 'sha256', None) if x.lfs else None; dst = os.path.join(d, 'snapshots', c, *name.split('/')); B = os.path.join(d, 'blobs'); old = sorted((os.path.join(B, f) for f in (os.listdir(B) if sha and os.path.isdir(B) else ()) if f.startswith(sha) and f.endswith('.incomplete')), key=os.path.getsize)
            if old and not os.path.exists(dst + '.part'):                          # a piece left by an older version is used, too
                try: os.makedirs(os.path.dirname(dst), exist_ok=True); os.replace(old[-1], dst + '.part')
                except OSError: pass
            todo.append((r, c, ref, (home, x.rfilename), x.size or 0, sha, dst))
    have = sum(os.path.getsize(x[6] + '.part') for x in todo if os.path.exists(x[6] + '.part')); D = [have, sum(x[4] for x in todo), time.time(), have, time.time(), have]; os.makedirs(H, exist_ok=True); free = shutil.disk_usage(H).free
    if D[1] - have > free - 2e9: raise No(t_('Na disku je málo místa: modely potřebují ještě %.0f GB a volných je jen %.0f GB.') % ((D[1] - have) / 1e9 + 2, free / 1e9))
    P_['dl'] = D; part = {x[6]: os.path.getsize(x[6] + '.part') if os.path.exists(x[6] + '.part') else 0 for x in todo}
    for nr, (r, c, ref, f, z, sha, dst) in enumerate(sorted(todo, key=lambda x: x[4] > 5e7)):
        def seen(n):
            part[dst] = n; D[0] = sum(part.values())
            if time.time() - D[4] > 15: D[2:4] = D[4:6]; D[4:6] = [time.time(), D[0]]
        os.makedirs(os.path.dirname(ref), exist_ok=True); os.path.exists(ref) or open(ref, 'w').write(c); pull('https://huggingface.co/%s/resolve/%s/%s' % (*f[0], f[1]), dst, z, sha, seen, tell, label(r)[:1].upper() + label(r)[1:] + '   ·   ' + t_('soubor %d z %d') % (nr + 1, len(todo)))
    P_.pop('dl', None); [open(mark(*x), 'w').close() for x in L]
def gb(D):                                                                         # -> percent and a line such as "8.2 of 20.6 GB, 34 MB/s, about 6 min left"
    v = (D[0] - D[3]) / max(1, time.time() - D[2]); x = t_('%.1f z %.1f GB') % (D[0] / 1e9, D[1] / 1e9)
    if v > 1e4 and time.time() - D[2] > 4: q = (D[1] - D[0]) / v; x += '  –  %.1f MB/s' % (v / 1e6) + t_('  –  zbývá asi ') + ('%d h %d min' % (q // 3600, q % 3600 // 60) if q > 5400 else '%d min' % round(q / 60) if q > 90 else '%d s' % q) + (' left' if UI == 'en' else ' übrig' if UI == 'de' else '')
    return 100 * D[0] / max(1, D[1]), x
def num(v): return tuple(int(x) for x in re.findall(r'\d+', v)[:3])
def fetch(url, limit):
    import urllib.request
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'openoars'}), timeout=30) as f:
        d = f.read(limit + 1)
    if len(d) > limit: raise ValueError('too big')
    return d
# updates come from the branch 'stable': .github/workflows/windows.yml moves it to main only after all tests pass
def newest(): return re.search(rb"^VERSION = '([\d.]+)'", fetch(f'https://raw.githubusercontent.com/{REPO}/stable/engine/vlastni.py', 2 << 20), re.M)[1].decode()
FILES = ('engine/vlastni.py', 'engine/worker.py', 'engine/jazyky.json', 'engine/requirements.txt', 'START.bat', 'start.sh', 'README.md', 'README.cs.md', 'LICENSE', 'LICENCES.md')   # only these and engine/zvuk/ are ever replaced; settings, models and videos stay
def install(v):                                                                    # everything is checked first, then swapped; the old files stay in engine/zaloha
    Z = zipfile.ZipFile(io.BytesIO(fetch(f'https://codeload.github.com/{REPO}/zip/refs/heads/stable', 100 << 20))); top = Z.namelist()[0].split('/')[0] + '/'
    if Z.testzip(): raise ValueError('damaged download')
    rq = os.path.join(HERE, 'requirements.txt'); old = open(rq, 'rb').read() if os.path.exists(rq) else b''
    new = {n[len(top):]: Z.read(n) for n in Z.namelist() if not n.endswith('/') and '..' not in n and '\\' not in n and (n[len(top):] in FILES or n[len(top):].startswith('engine/zvuk/'))}
    for f in new:
        if f.endswith('.py'): compile(new[f], f, 'exec')
    json.loads(new['engine/jazyky.json'])
    if f"VERSION = '{v}'".encode() not in new[FILES[0]]: raise ValueError('damaged download')
    uv = os.path.join(HERE, 'uv.exe' if os.name == 'nt' else 'uv')
    if new.get('engine/requirements.txt', old).split() != old.split() and os.path.exists(uv):   # the new version needs other libraries
        import subprocess; halt_all(); open(rq + '.new', 'wb').write(new['engine/requirements.txt']); subprocess.run([uv, 'pip', 'install', '--python', sys.executable, '-r', rq + '.new'], check=True, env=dict(os.environ, UV_CACHE_DIR=os.path.join(HERE, 'cache'), UV_LINK_MODE='copy'), creationflags=0x08000000 if os.name == 'nt' else 0)
    P = {f: [os.path.join(b, *f.split('/')) for b in (ROOT, os.path.join(HERE, 'zaloha'))] for f in new}; had = [f for f in new if os.path.exists(P[f][0])]
    for f, d in new.items():                                                       # first everything is written next to the old files, a full disk stops it here and nothing has changed
        p, q = P[f]; [os.makedirs(os.path.dirname(x), exist_ok=True) for x in (p, q)]
        if f in had: open(q, 'wb').write(open(p, 'rb').read())
        open(p + '.new', 'wb').write(d); f.endswith('.sh') and os.chmod(p + '.new', 0o755)
    open(HALF + '.new', 'w', encoding='utf-8').write(json.dumps(had)); os.replace(HALF + '.new', HALF)
    try:
        for f in sorted(new, key=lambda f: f == FILES[0]): os.replace(P[f][0] + '.new', P[f][0])   # this file goes last: until then the old one starts and puts everything back
    except BaseException: undo_update(); raise
    os.remove(HALF)
def stop():
    try: c = socket.create_connection(('127.0.0.1', PORT), 1); c.sendall(b'STOP'); c.close()
    except OSError: pass
def card():                                                                        # -> name, GB of the card, NVIDIA or AMD (None when there is none: the video then runs on the processor)
    import subprocess; from zvuk import pamet
    try:
        o = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=15, creationflags=0x08000000 if os.name == 'nt' else 0).stdout.strip().split('\n')
        n, m = max((x.rsplit(',', 1) for x in o if ',' in x), key=lambda x: float(x[1])); return n.strip(), pamet.limited(float(m) / 1024 * 1.0737) / 1.0737
    except Exception: pass
    try:
        import torch
        if torch.cuda.is_available(): p = torch.cuda.get_device_properties(0); return p.name, pamet.limited(p.total_memory / 1e9) / 1.0737
    except Exception: pass
    return None
def usage():                                                                       # -> [(what, percent, detail)] for the small meters; the card is asked through its driver
    import subprocess; o = []; G = lambda b: '%.1f' % (b / 2 ** 30)
    try:
        import psutil; m = psutil.virtual_memory(); o += [('cpu', psutil.cpu_percent(), ''), ('ram', m.percent, G(m.total - m.available) + ' / ' + G(m.total) + ' GB')]
    except Exception: pass
    try:
        x = subprocess.run(['nvidia-smi', '--query-gpu=memory.total,memory.used,utilization.gpu,temperature.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0).stdout.strip().split('\n')
        t, u, g, c = max(([y.strip() for y in l.split(',')] for l in x), key=lambda y: float(y[0])); t, u = float(t) * 2 ** 20, float(u) * 2 ** 20
        if g.replace('.', '').isdigit(): o.append(('gpu', float(g), c + ' °C' if c.isdigit() else ''))
        o.append(('vram', 100 * u / t, G(u) + ' / ' + G(t) + ' GB'))
    except Exception:                                                              # AMD on Linux tells it in files; small cards inside processors are not used for computing
        import glob
        for d in glob.glob('/sys/class/drm/card*/device'):
            try: g, t, u = [int(open(os.path.join(d, f)).read()) for f in ('gpu_busy_percent', 'mem_info_vram_total', 'mem_info_vram_used')]
            except (OSError, ValueError): continue
            if t > 5.5e9: o += [('gpu', g, ''), ('vram', 100 * u / t, G(u) + ' / ' + G(t) + ' GB')]; break
    return o
def advice(c):                                                                     # -> text for the window, recommended quality, minutes for one part in the best quality before anything is measured
    k = list(QUAL)
    if not c: return t_('Grafickou kartu jsem nenašel. Video spočítá procesor: jde to, ale pomalu. Program proto volí úspornou kvalitu a vynechá náročné kroky.'), k[0], 40
    n, g = c; k = k[1:]
    if g < 5.5: return t_('Karta %s má jen %d GB paměti. Program proto volí úspornou kvalitu a vynechá náročné kroky.') % (n, round(g)), list(QUAL)[0], 9
    big = size_of(c) == '13b'; q = k[3] if g > 10.5 else k[2] if g > 9 else k[1] if g > 7 else k[0]
    return t_('Karta: %s, %d GB  –  model %s, doporučená kvalita: %s') % (n, round(g), '13B' if big else '2B', t_(q)), q, (2.5 if g > 9 else 4) if big else 1.5
def weak(c): return not c or c[1] < 5.5                                             # a computer for the saving mode: small picture, one more sketch at most, no refining of faces
def pace(d):                                                                       # measured by the worker on this very card
    try: return json.load(open(os.path.join(HERE, 'rychlost.json')))['min']
    except Exception: return d
def back(x, D): return next((k for k in [AUTO] + list(D) if t_(k) == x), x)
def play(f):                                                                       # Windows plays it itself, Linux uses whichever player is installed
    if os.name == 'nt': import winsound; winsound.PlaySound(f, winsound.SND_FILENAME); return
    import shutil, subprocess
    p = next((x for x in ('pw-play', 'paplay', 'aplay') if shutil.which(x)), None)
    if not p: raise RuntimeError('pw-play / paplay / aplay not found')
    subprocess.run([p, f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def reveal(p):                                                                     # opens a video or a folder in the usual program
    if os.name == 'nt': os.startfile(p); return
    import subprocess; subprocess.Popen(['xdg-open', p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
def web(u):                                                                        # opens a page in the browser -> did it work? On Linux several ways are tried, the browser is often a Flatpak there
    if os.name == 'nt': import webbrowser; return webbrowser.open(u)
    import subprocess, shutil
    for c in (['xdg-open'], ['gio', 'open'], ['flatpak', 'run', 'org.mozilla.firefox'], ['flatpak', 'run', 'com.google.Chrome']):
        if not shutil.which(c[0]): continue
        p = subprocess.Popen(c + [u], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try: ok = p.wait(4) == 0
        except subprocess.TimeoutExpired: ok = True                                # still running: this is the browser itself
        if ok: return True
    return False
NAMES = os.path.join(HERE, 'nazvy.json')
def names(**k):                                                                    # titles of the videos for the list in the window, taken from the description
    try: d = json.load(open(NAMES, encoding='utf-8'))
    except Exception: d = {}
    if k: d = dict(list(d.items())[-400:], **k); write(NAMES, d)
    return d
def finished(n):                                                                   # -> newest finished videos [(path, title, time)]
    d = names(); o = []
    for f in os.listdir(OUT):
        if f.endswith('.mp4') and f.count('.') == 1: p = os.path.join(OUT, f); o.append((os.path.getmtime(p), p, d.get(f[:-4], f[:-4])))
    return [(p, t, time.strftime('%H:%M' if time.strftime('%j%Y') == time.strftime('%j%Y', time.localtime(m)) else '%d.%m.', time.localtime(m))) for m, p, t in sorted(o, reverse=True)[:n]]
def done_jobs(gone=None):                                                          # throws away jobs that have all their results; gone = a video deleted by the user
    for z in os.listdir(IN):
        I = jobs(z) if z.endswith('.zip') else []
        if I and all(i == gone or os.path.exists(os.path.join(OUT, i + '.mp4')) or os.path.exists(os.path.join(OUT, i + '.mp4.chyba')) for i in I):
            try: os.remove(os.path.join(IN, z))
            except OSError: pass
def pending():                                                                     # jobs without a result
    return [i for z in sorted(os.listdir(IN)) if z.endswith('.zip') for i in jobs(z) if not os.path.exists(os.path.join(OUT, i + '.mp4')) and not os.path.exists(os.path.join(OUT, i + '.mp4.chyba'))]
INK, SOFT, BG, WHITE, LINE, SEA, GO, GO2, BTN, DARK, SIDE = '#f2f6fb', '#a9b6c6', '#0b111d', '#151e2f', '#66799a', '#1d5f83', '#35b6f2', '#6fcaf5', '#24314a', '#08111f', '#24314a'   # WHITE = panels and fields
CHOICES = (('den', 'Doba', (('Ráno', 'Early morning, soft low sunlight, long shadows.'), ('Poledne', 'Bright midday sunlight.'), ('Západ slunce', 'Sunset, warm orange sunlight, glowing sky.'), ('Noc', 'Night, dark sky, soft moonlight.'))),
    ('rok', 'Období', (('Jaro', 'Spring, blossoming trees, fresh green grass.'), ('Léto', 'Summer, lush green trees and grass.'), ('Podzim', 'Autumn, orange and yellow leaves on the trees and on the ground.'), ('Zima', 'Winter, deep snow on the ground and on the trees.'))),
    ('pocasi', 'Počasí', (('Jasno', 'Clear blue sky.'), ('Zataženo', 'Overcast grey sky.'), ('Déšť', 'Heavy rain is falling, wet ground, puddles.'), ('Sněžení', 'Snowflakes are falling.'), ('Mlha', 'Thick fog.'), ('Vítr', 'Strong wind bends the grass and the trees.'))),
    ('kamera', 'Kamera', (('Stojí', 'The camera stays still.'), ('Přibližuje se', 'The camera slowly moves closer.'), ('Oddaluje se', 'The camera slowly moves back.'), ('Krouží kolem', 'The camera slowly circles around.'), ('Z výšky', 'Aerial view from high above, the camera looks down.'), ('Zblízka', 'Close-up, the camera is very near.'))),
    ('styl', 'Styl', (('Kreslený', 'Colourful hand-drawn cartoon animation.'), ('Plastelína', 'Stop-motion animation, everything is made of modelling clay.'), ('Akvarel', 'Moving watercolour painting on paper.'))))   # one from each, so that they cannot fight with each other; the model gets the English text, the translator would spoil it
FILTERS = (('Černobílý', 'cernobily'), ('Starý film', 'sepie'), ('Teplý', 'teply'), ('Studený', 'studeny'), ('Filmový', 'film'), ('Snový', 'snovy'))
FILM, REAL = 'Cinematic film shot, dramatic soft light, rich colours, shallow depth of field, realistic natural motion, high detail.', 'Real documentary footage from an ordinary camera, natural daylight colours, everything sharp, realistic natural motion, high detail.'   # the user chooses
def chosen(x): v = x.get('volby') or {}; return ' '.join(e for k, _, ys in CHOICES for n, e in ys if v.get(k) == n)
def scrolled(p, bg, pad=0):                                                        # -> frame that scrolls when it does not fit; the bar shows only when needed
    import tkinter as tk; from tkinter import ttk
    c = tk.Canvas(p, bg=bg, highlightthickness=0, bd=0, yscrollincrement=30); b = ttk.Scrollbar(p, command=c.yview); c.config(yscrollcommand=b.set); c.pack(side='left', fill='both', expand=True); f = tk.Frame(c, bg=bg, padx=pad); w = c.create_window(0, 0, window=f, anchor='nw')
    def fit_(*_):
        c.config(scrollregion=(0, 0, 1, f.winfo_reqheight())); need = f.winfo_reqheight() > c.winfo_height() + 2
        if need and not b.winfo_ismapped(): b.pack(side='right', fill='y', before=c)
        elif not need and b.winfo_ismapped(): b.pack_forget(); c.yview_moveto(0)
    plan_ = [None]
    def soon(*_):                                                                  # after drawing and only once, so that two sizes can never chase each other
        if plan_[0] is None: plan_[0] = c.after(40, now)
    def now():
        plan_[0] = None
        if c.winfo_exists(): c.itemconfig(w, width=c.winfo_width()); fit_()
    c.bind('<Configure>', soon); f.bind('<Configure>', soon); f._bar = b; f._cv = c; return f
THUMBS = os.path.join(HERE, 'nahledy')
def thumb(p):                                                                      # small picture of a video, kept in a folder
    f = os.path.join(THUMBS, os.path.basename(p)[:-4] + '.jpg')
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(p): os.makedirs(THUMBS, exist_ok=True); frame(p, .9, (720, 720)).save(f + '.x.jpg', quality=88); os.replace(f + '.x.jpg', f)
    return f
def report(kind_, what, tech):                                                     # -> title and text of a report; nothing is sent from here, the user sees it first and sends it himself
    import platform; home = os.path.expanduser('~'); L = []
    if tech:
        c = card(); L = ['', '---', 'OpenOars %s, %s %s, %s' % (VERSION, platform.system(), platform.version(), '%s %d GB' % (c[0], round(c[1])) if c else 'no GPU, CPU only')]
        for f, n in ((sorted((os.path.join(OUT, x) for x in os.listdir(OUT) if x.endswith('.chyba')), key=os.path.getmtime)[-1:], 900), ([os.path.join(OUT, 'stav.txt')], 900)):
            for x in f:
                if os.path.exists(x): L += ['', '```', open(x, encoding='utf-8', errors='replace').read().strip()[-n:], '```']
        f = os.path.join(HERE, 'pozadi.txt'); x = open(f, encoding='utf-8', errors='replace').read() if os.path.exists(f) else ''
        if 'Traceback' in x: L += ['', '```', x[x.rindex('Traceback'):].strip()[-900:], '```']   # why the computing did not even start
        if _m.get('bad'): L.insert(3, _m['bad'][:300])
    return ('[%s] ' % kind_) + (what.strip() or tech and _m.get('bad') or '').split('\n')[0][:70], (what.strip() + '\n' + '\n'.join(L)).replace(home, '~').replace(home.replace('\\', '\\\\'), '~')
def show_file(p):
    if os.name == 'nt': import subprocess; subprocess.Popen('explorer /select,"%s"' % os.path.normpath(p))
    else: reveal(os.path.dirname(p))
def gui():                                                                         # one thing at a time: assignment -> making -> done; the pages are drawn from S, the assignment
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, font
    from PIL import Image, ImageTk, ImageDraw, ImageOps
    LOCK = _m.setdefault('lock', threading.Lock()); APP = 'OpenOars – AI Video Creator'
    if os.name == 'nt':                                                            # own icon on the taskbar instead of the one of Python
        try: import ctypes; ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('OpenOars.AIVideoCreator')
        except Exception: pass
    R = tk.Tk(className='openoars'); R.title(APP + ' ' + VERSION); R.configure(bg=BG); SW, SH_ = R.winfo_screenwidth(), R.winfo_screenheight(); R.geometry('%dx%d' % (min(1060, SW - 20), min(800, SH_ - 90))); R.minsize(860, 560)
    have = set(font.families(R)); FF = next((x for x in ('Segoe UI', 'Noto Sans', 'Ubuntu', 'Cantarell', 'Inter', 'Open Sans', 'DejaVu Sans') if x in have), 'TkDefaultFont'); F = lambda size=12, *w: (FF, size, *w)
    s = ttk.Style(R); s.theme_use('clam'); [R.option_add('*TCombobox*Listbox.' + k, v) for k, v in dict(font=F(), background=WHITE, foreground=INK, selectBackground=SEA, selectForeground=INK).items()]
    for x in ('TCombobox', 'TSpinbox'):
        s.configure(x, fieldbackground=WHITE, background=BTN, foreground=INK, bordercolor=LINE, lightcolor=WHITE, darkcolor=WHITE, arrowcolor=INK, insertcolor=INK, arrowsize=15, padding=8)
        s.map(x, fieldbackground=[('readonly', WHITE)], foreground=[('readonly', INK)], background=[('active', SEA)], selectbackground=[('readonly', WHITE)], selectforeground=[('readonly', INK)], bordercolor=[('focus', GO)])
    s.configure('Horizontal.TScale', background=GO, troughcolor=BTN, bordercolor=BTN, lightcolor=GO, darkcolor=GO, sliderlength=18); s.map('Horizontal.TScale', background=[('active', GO2), ('focus', INK)])
    s.configure('Vertical.TScrollbar', background=BTN, troughcolor=BG, bordercolor=BG, lightcolor=BTN, darkcolor=BTN, arrowcolor=SOFT); s.map('Vertical.TScrollbar', background=[('active', SEA), ('disabled', BG)])
    def text(p, s='', size=12, bold=False, fg=INK, **k): return tk.Label(p, text=s, font=F(size, 'bold') if bold else F(size), fg=fg, bg=p['bg'], anchor='w', justify='left', **k)
    def button(p, s, cmd, **k): return tk.Button(p, text=s, command=cmd, **{**dict(font=F(), fg=INK, bg=BTN, activebackground=SEA, activeforeground=INK, disabledforeground='#93a3ba', relief='flat', bd=0, highlightthickness=2, highlightbackground=p['bg'], highlightcolor=GO, padx=16, pady=7, cursor='hand2'), **k})
    def main_button(p, s, cmd, **k): return button(p, s, cmd, **{**dict(font=F(15, 'bold'), fg=DARK, bg=GO, activebackground=GO2, activeforeground=DARK, disabledforeground=SEA, padx=34, pady=12), **k})
    def link(p, s, cmd, **k): return button(p, s, cmd, **{**dict(fg='#7fcdf5', bg=p['bg'], activebackground=p['bg'], activeforeground=INK, padx=4, pady=4), **k})
    def area(p, h, size=12): return tk.Text(p, height=h, width=10, wrap='word', font=F(size), bg=WHITE, fg=INK, insertbackground=INK, selectbackground=SEA, relief='flat', bd=0, padx=14, pady=10, highlightthickness=1, highlightbackground=LINE, highlightcolor=GO, undo=True)
    def entry(p, var): return tk.Entry(p, textvariable=var, font=F(), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', highlightthickness=1, highlightbackground=LINE, highlightcolor=GO)
    def combo(p, var, vals, w): return ttk.Combobox(p, textvariable=var, values=vals, state='readonly', width=w, font=F(), height=14)
    def tickbox(p, s, var, cmd, **k): return tk.Checkbutton(p, text=s, variable=var, command=cmd, **{**dict(font=F(), bg=p['bg'], fg=INK, activebackground=p['bg'], activeforeground=INK, selectcolor=BTN, highlightthickness=2, highlightbackground=p['bg'], highlightcolor=GO, bd=0, anchor='w'), **k})
    def wrap(l, w=700):                                                            # the text follows the width of its place, not its own
        l.config(wraplength=w); t = [None]
        def now():
            t[0] = None
            if l.winfo_exists() and l.master.winfo_width() > 60:
                n = max(120, l.winfo_width() - 4)
                if abs(n - int(str(l.cget('wraplength')))) > 8: l.config(wraplength=n)
        def soon(e):
            if t[0] is None: t[0] = l.after(40, now)
        l.bind('<Configure>', soon); return l
    def gauge(p, h=16, **k):                                                       # own flat progress bar
        c = tk.Canvas(p, height=h, bg=BTN, highlightthickness=0, bd=0, **k); r = c.create_rectangle(0, 0, 0, h, fill=GO, width=0); c._v = 0
        def put(v=None, e=None): c._v = c._v if v is None else v; c.coords(r, 0, 0, c.winfo_width() * min(100, max(0, c._v)) / 100, h)
        c.put = put; c.bind('<Configure>', lambda e: put()); return c
    def later(f, *a):                                                              # from a thread to the window; the window may be closed meanwhile
        try: R.after(0, f, *a)
        except (tk.TclError, RuntimeError): pass
    pics = {}
    def pic(p, w, h, play=False):                                                  # picture cut to a size, remembered
        k = (p, w, h, play)
        if k not in pics:
            i = ImageOps.exif_transpose(Image.open(p)).convert('RGB'); i = ImageOps.fit(i, (w, h), Image.LANCZOS) if not play else ImageOps.pad(i, (w, h), Image.LANCZOS, color=WHITE)
            if play: d = ImageDraw.Draw(i); x, y = w // 2, h // 2; d.ellipse((x - 44, y - 44, x + 44, y + 44), fill=BG); d.polygon([(x - 14, y - 24), (x - 14, y + 24), (x + 26, y)], fill=GO)
            pics[k] = ImageTk.PhotoImage(i)
        return pics[k]
    # --- the assignment
    win = types.SimpleNamespace()                                                    # what the parts of the window in zvuk/window share; ct, best, mins = advice for this card, Settings can change them
    C = card(); strong = bool(C and C[1] >= 9.5); win.ct, win.best, win.mins = advice(C); NEW = dict(text='', img=None, end=None, sec=None, join=True, volby={})
    S = dict(sceny=[dict(NEW)], spolecne='', rec=False, rec_text='', hlas=AUTO, hudba=False, styl='', zvuky=False, druh='moss', kvalita=win.best, obliceje=True, plynule=False, film=True, neat=True, vzhled=True, hlidat=True, filtr=None, tall=False, pokusu=2 if strong else 1, podrobne=False, foto=False, ai=True, dopsano={}, custom=False, zvuk_text='', pusa=False, postavy=[], flux=True)
    if weak(C): S['obliceje'] = False
    from zvuk import mala
    try: k = dict(setting().get('zadani') or {}); 'flux' in k or k.pop('pokusu', None); S.update({x: k[x] for x in S if x in k}); S['sceny'] = [{**NEW, **{a: b for a, b in x.items() if a in NEW}} for x in S['sceny']] or [dict(NEW)]; [x.update({a: None for a in ('img', 'end') if x[a] and not os.path.exists(x[a])}) for x in S['sceny']]
    except Exception as x: print('zadani', repr(x))
    if S['kvalita'] not in QUAL: S['kvalita'] = win.best
    cur = dict(page='', tab='sceny', at=0, video=None, keep=None)                  # keep = writes the widgets of the page into S
    def store():
        if cur['keep']:
            try: cur['keep']()
            except tk.TclError: pass
        while len(S['dopsano']) > 30: S['dopsano'].pop(next(iter(S['dopsano'])))
        try: setting(zadani=S)
        except Exception: pass
    def job():                                                                     # what is really going to be made
        if S['podrobne']: return S['sceny'], S['spolecne'], S['pokusu'], S['kvalita'], S['druh'], S['styl'], S['hlas']
        return [dict(S['sceny'][0], end=None, sec=None, volby={})], '', 2 if strong and S['flux'] and not S['foto'] else 1, 'HD (1280 × 720)' if win.best.startswith('Nejlepší') else win.best, 'moss', '', AUTO
    def flux_photo():                                                              # is the picture drawn by FLUX? Without a card it needs 8 GB of the ordinary memory
        return S['foto'] and not (S['podrobne'] and S['sceny'][0]['img']) and (S['flux'] if strong else mala.able(None, 7e9))
    def minutes():
        q, _, n, k, *_ = job(); q = scenes_of(q[:1] if S['foto'] else q)
        if S['foto']: return n if C or not flux_photo() else 4 + 4 * n, q                 # measured on 2 processor cores: 43 s for one of the 4 steps at 896 x 512
        return max(1, round((len(plan(q, 24 if S['plynule'] and S['podrobne'] else 15)[1]) * pace(win.mins) * QUAL[k][2] + (2 if S['zvuky'] else 0) + (1 if S['hudba'] or MUS.search(' '.join(x['text'] for x in q)) else 0)) * n + (2 if strong and S['flux'] else 0))), q
    # --- frame of the window
    H = tk.Frame(R, bg=BG, padx=22, pady=8); H.pack(fill='x')
    try:
        ic = Image.open(os.path.join(HERE, 'zvuk', 'ikona.png')); R._l = [ImageTk.PhotoImage(ic), ImageTk.PhotoImage(ic.resize((44, 44), Image.LANCZOS))]; R.iconphoto(True, R._l[0]); tk.Label(H, image=R._l[1], bg=BG, bd=0).pack(side='left', padx=(0, 8))
        if os.name == 'nt': R.iconbitmap(default=os.path.join(HERE, 'zvuk', 'ikona.ico')); import ctypes; R.update_idletasks(); ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.windll.user32.GetParent(R.winfo_id()), 20, ctypes.byref(ctypes.c_int(1)), 4)
    except Exception as x: print('ikona', repr(x))
    text(H, 'Open', 16, padx=0, bd=0).pack(side='left'); text(H, 'Oars', 16, True, GO, padx=0, bd=0).pack(side='left')
    nav = {}
    for k, n in (('help', t_('Poradna')), ('set', t_('Nastavení')), ('mine', t_('Moje videa')), ('edit', t_('Úpravy videa')), ('new', t_('Nové video'))): nav[k] = button(H, n, lambda k=k: page(k), bg=BTN, highlightbackground=LINE, highlightthickness=2, padx=10); nav[k].pack(side='right', padx=(6, 0))
    [nav[k].lift() for k in ('new', 'edit', 'mine', 'set', 'help')]                        # Tab goes from left to right
    BR = tk.Frame(R, bg=BG); BR.pack(fill='x'); B = tk.Frame(R, bg=BG); B.pack(fill='both', expand=True)
    def strip(k, s, *btn):                                                         # quiet question under the header; btn = (text, action)
        unstrip(k); f = tk.Frame(BR, bg=SEA, padx=22, pady=6); f.pack(fill='x'); f._k = k; wrap(text(f, s)).pack(side='left', fill='x', expand=True)
        for n, (t, c) in enumerate(btn): button(f, t, lambda c=c: (unstrip(k), c()), **(dict(bg=GO, fg=DARK, activebackground=GO2, activeforeground=DARK) if n == 0 else dict(bg=BTN)), pady=4).pack(side='left', padx=(8, 0))
    def unstrip(k): [x.destroy() for x in BR.winfo_children() if x._k == k]; BR.config(height=1)
    def busy(): return bool(_m.get('prep')) or (up() or starting()) and bool(pending())
    def agreed(): x = setting().get('pravidla'); return isinstance(x, dict) and x.get('verze', 0) >= TERMS
    def inside(w): return [y for x in w.winfo_children() for y in [x, *inside(x)]]
    def bare(b): return b.cget('text').split('\n')[0].strip(' ✓✕+')
    def page(k, *a):
        if not agreed(): k, a = 'rules', ()
        if k == 'new' and busy(): k = 'work'
        o = R.focus_get() if k == cur['page'] else None; was = bare(o) if o and o.winfo_class() == 'Button' and str(o).startswith(str(B)) else ''
        store(); cur.update(page=k, keep=None); R.focus_set(); [x.destroy() for x in B.winfo_children()]; now_ = 'new' if k in ('work', 'fail', 'who') else 'mine' if k == 'done' else k; [x.config(bg=BTN if n == now_ else BG, font=F(12, 'bold') if n == now_ else F()) for n, x in nav.items()]; PAGES[k](*a); tick(False)
        same = [x for x in inside(B) if x.winfo_class() == 'Button' and bare(x) == was] if was else []; len(same) == 1 and same[0].focus_set()   # the keyboard stays on the button that was pressed
    def column(w=760):                                                             # content in the middle, scrolls when the window is small
        f = scrolled(B, BG); f.columnconfigure(0, weight=1); m = tk.Frame(f, bg=BG, padx=20, pady=14); m.grid(row=0, column=0); tk.Frame(m, bg=BG, width=w, height=1).pack(); R._f = f; return m
    def modes(p, tall=False):
        f = tk.Frame(p, bg=BG)
        now = 'pro' if S['podrobne'] and not S['custom'] else 'custom' if S['podrobne'] else 'simple'
        for v, n in (('simple', t_('Jednoduchý')), ('custom', t_('Vlastní')), ('pro', t_('Profi'))): button(f, ('✓ ' if now == v else '') + n, lambda v=v: (store(), S.update(podrobne=v != 'simple', custom=v == 'custom'), page('new')), bg=SEA if now == v else BTN, padx=8, pady=5, **(dict(anchor='w') if tall else {})).pack(**(dict(fill='x', pady=(0, 3)) if tall else dict(side='left')))
        return f
    def heavy(k):                                                                  # music and sounds bring another big download: ask before, not after
        L = missing(needed(None, k == 'hudba', k == 'zvuky')[4:]); return not L or messagebox.askyesno(APP, t_('Tahle volba potřebuje jednou stáhnout asi 11 GB. Stáhne se při tvorbě videa. Zapnout?'))
    def choose(x, side):
        p = filedialog.askopenfilename(parent=R, initialdir=setting().get('obrazky') or os.path.expanduser('~'), filetypes=[(t_('Obrázky'), '*.jpg *.jpeg *.png *.webp *.bmp'), ('*', '*')])
        if p:
            try: pic(p, 128, 74)
            except Exception: messagebox.showinfo(APP, t_('Tenhle obrázek neumím otevřít.')); return
            setting(obrazky=os.path.dirname(p)); store(); x[side] = p; page('new')
    def cast(g, **k):                                                              # the button for characters that stay the same
        n = len(S['postavy']); button(g, ('✓ ' + ', '.join(S['postavy']) if n else '+ ' + t_('Postavy')), lambda: page('who'), bg=SEA if n else BTN, **k).pack(side='left', padx=(0, 8))
    def p_who():
        from zvuk import postavy as P; L = P.load(); S['postavy'] = [n for n in S['postavy'] if n in L]; m = column(); W_ = _m.setdefault('who', dict(run=None, pics=[], name='', popis='', en='', text=''))
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 4)); text(h, t_('Postavy'), 24, True).pack(side='left'); button(h, '← ' + t_('Zpět k zadání'), lambda: page('new')).pack(side='right')
        wrap(text(m, t_('Vybraná postava zůstane stejná v celém videu. V popisu scény ji piš jejím jménem, třeba: Karel kosí trávu.'), fg=SOFT)).pack(fill='x', pady=(0, 10))
        g = tk.Frame(m, bg=BG); g.pack(fill='x')
        def pick(n):
            if n in S['postavy']: S['postavy'].remove(n)
            elif len(S['postavy']) >= P.MOST: messagebox.showinfo(APP, t_('V jednom videu můžou být nejvýš tři postavy.')); return
            else: S['postavy'].append(n)
            page('who')
        def away(n):
            if messagebox.askyesno(APP, t_('Smazat postavu %s?') % n): P.drop(n); page('who')
        for k, (n, x) in enumerate(L.items()):
            on = n in S['postavy']; c = tk.Frame(g, bg=GO if on else BG, padx=3, pady=3); c.grid(row=k // 4, column=k % 4, padx=(0, 10), pady=(0, 10)); button(c, ('✓ ' if on else '') + n, lambda n=n: pick(n), image=pic(x['file'], 168, 96), compound='top', padx=0, pady=2, bg=SEA if on else BTN).pack(); link(c, t_('Smazat'), lambda n=n: away(n), font=F(10), fg=DARK if on else '#7fcdf5').pack()
        text(m, t_('Nová postava'), 15, True).pack(anchor='w', pady=(14, 6))
        if not (C and C[1] >= 9.5): wrap(text(m, t_('Kreslení postav potřebuje grafickou kartu s 10 GB paměti nebo víc.'), fg=SOFT)).pack(fill='x'); return
        if W_['run']: bar = text(m, W_['text'], fg=GO); bar.pack(anchor='w', pady=8); R._who = bar; button(m, t_('Zrušit'), lambda: W_['run'].update(stop=True)).pack(anchor='w'); return
        if W_['pics']:
            wrap(text(m, t_('Klepni na tu, která se ti líbí: %s') % W_['name'])).pack(fill='x', pady=(0, 6)); f = tk.Frame(m, bg=BG); f.pack(fill='x')
            def take(p): P.save(W_['name'], W_['popis'], W_['en'], p); W_['name'] in S['postavy'] or len(S['postavy']) >= P.MOST or S['postavy'].append(W_['name']); W_.update(pics=[], name='', popis=''); page('who')
            for p in W_['pics']: button(f, '', lambda p=p: take(p), image=pic(p, 236, 135), padx=0, pady=0).pack(side='left', padx=(0, 8))
            f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=10); button(f, t_('Nakreslit jiné'), lambda: sketch()).pack(side='left', padx=(0, 8)); button(f, t_('Zrušit'), lambda: (W_.update(pics=[]), page('who'))).pack(side='left')
        else:
            nv = tk.StringVar(value=W_['name']); f = tk.Frame(m, bg=BG); f.pack(fill='x'); text(f, t_('Jméno'), 11, fg=SOFT).pack(side='left', padx=(0, 10)); entry(f, nv).pack(side='left', fill='x', expand=True, ipady=6); text(m, t_('Jak vypadá (věk, vlasy, oblečení, zvíře nebo robot)'), 11, fg=SOFT).pack(anchor='w', pady=(10, 4)); tx = area(m, 3, 13); tx.pack(fill='x'); tx.insert('1.0', W_['popis'])
            def ready():
                W_.update(name=nv.get().strip(), popis=tx.get('1.0', 'end').strip()); sketch()
            main_button(m, t_('Nakreslit tři návrhy'), ready).pack(anchor='w', pady=12); wrap(text(m, t_('Postavu si vymysli. Skutečné lidi a známé postavy program nekreslí.'), 11, fg=SOFT)).pack(fill='x'); R._api.update(nv=nv, wx=tx)
        def sketch():
            n, d = W_['name'], W_['popis']
            if len(n) < 3 or not n[0].isupper() or ' ' in n: messagebox.showinfo(APP, t_('Napiš jméno jedním slovem s velkým písmenem, aspoň tři písmena.')); return
            if len(d) < 8: messagebox.showinfo(APP, t_('Napiš prosím, jak postava vypadá.')); return
            if P.named(d): messagebox.showinfo(APP, t_('Popiš vzhled vlastními slovy, bez jmen skutečných lidí a známých postav.')); return
            if busy(): messagebox.showinfo(APP, t_('Počkej prosím, až se dokončí video.')); return
            from zvuk import kresba; L_ = missing(kresba.NEED)
            if L_ and not messagebox.askyesno(APP, t_('Kreslení postav potřebuje jednou stáhnout asi 9 GB. Stáhnout?')): return
            T_ = dict(text='', stop=False); W_.update(run=T_, pics=[], text=t_('Připravuji…')); page('who')
            def tell(x):
                if T_['stop']: raise Cancel()
                x = t_('Kreslím návrhy: %d ze 3') % x if isinstance(x, int) else x; D_ = T_.get('dl'); W_['text'] = x + ('   %d %%  –  %s' % gb(D_) if D_ else ''); later(lambda: getattr(R, '_who', None) and R._who.winfo_exists() and R._who.config(text=W_['text']))
            def w():
                bad = None
                with LOCK:
                    try:
                        en = english(d)
                        if STOP.search(d + ' ' + n) or STOP.search(en): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
                        halt_all(); fetch_models(kresba.NEED, tell, T_); T_.pop('dl', None); o = os.path.join(P.D, 'navrhy'); __import__('shutil').rmtree(o, ignore_errors=True); os.makedirs(o); from zvuk import kontrola
                        A = [p for p in P.tries(en, o, tell) if not kontrola.bad_picture(Image.open(p).convert('RGB'))]
                        if not A: raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
                        W_.update(pics=A, en=en)
                    except Cancel: pass
                    except No as x: bad = str(x)
                    except Exception as x: print('postavy', repr(x)); bad = t_('Chyba: ') + repr(x)[:300]
                    W_['run'] = None
                later(lambda: (cur['page'] == 'who' and page('who'), bad and messagebox.showinfo(APP, bad)))
            threading.Thread(target=w, daemon=True).start()
    def flip(k):
        store()
        if S[k] or k == 'rec' or heavy(k): S[k] = not S[k]; page('new')
        if k == 'rec' and S[k] and R._api.get('sp'): R._api['sp'].focus_set()
    # --- 1. assignment, simple
    def by_ai(m, x):                                                               # what the small AI added to this scene: visible, can be changed, erased or written again -> keeps the change
        k = x['text'].strip(); o = S['dopsano'].get(k)
        if not o or not S['ai']: return lambda: None
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 4)); text(h, t_('Scénu dopsala malá AI (anglicky). Můžeš ji změnit nebo smazat.'), 11, fg=SOFT).pack(side='left'); link(h, t_('Napsat znovu'), lambda: (store(), S['dopsano'].pop(k, None), cur.update(keep=None), page('new'))).pack(side='right'); a = area(m, 2, 12); a.pack(fill='x', pady=(0, 6)); a.insert('1.0', o[0]); R._api['by'] = a
        def keep():
            z = a.get('1.0', 'end').strip()
            if k in S['dopsano'] and z != o[0]: S['dopsano'][k] = [z] + (o[1:] if z else [])
        return keep
    def p_new():
        if S['podrobne']: return p_adv()
        x = S['sceny'][0]; m = column(); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 14)); text(h, t_('Co má být na obrázku?') if S['foto'] else t_('Co má být ve videu?'), 24, True).pack(side='left'); modes(h).pack(side='right')
        tx = area(m, 5, 15); tx.pack(fill='x'); tx.insert('1.0', x['text'])
        if not x['text']: link(m, t_('Nevíš? Vlož si příklad'), lambda: (x.update(text=t_('Stará dřevěná loď pluje po klidném moři při západu slunce. Kamera se pomalu přibližuje.')), cur.update(keep=None), page('new'))).pack(anchor='w')
        by = by_ai(m, x); g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=14)
        button(g, ('✓ ' if S['foto'] else '+ ') + t_('Jen obrázek'), lambda: flip('foto'), bg=SEA if S['foto'] else BTN).pack(side='left', padx=(0, 8))
        if S['foto']: pass                                                         # no beginning, speech or music for a picture
        elif x['img']: tk.Label(g, image=pic(x['img'], 74, 42), bg=BG, bd=0).pack(side='left', padx=(0, 6)); button(g, '✕ ' + t_('Fotka'), lambda: (store(), x.update(img=None), page('new')), bg=SEA).pack(side='left', padx=(0, 8))
        else: button(g, '+ ' + t_('Fotka'), lambda: choose(x, 'img')).pack(side='left', padx=(0, 8))
        if x['img'] and not S['foto']:                                             # a second photo: the video goes from the first one to it
            if x['end']: tk.Label(g, image=pic(x['end'], 74, 42), bg=BG, bd=0).pack(side='left', padx=(0, 6))
            button(g, ('✕ ' if x['end'] else '→ ') + t_('Přechod na druhou fotku'), lambda: (store(), x.update(end=None), page('new')) if x['end'] else choose(x, 'end'), bg=SEA if x['end'] else BTN).pack(side='left', padx=(0, 8))
        for k, n in () if S['foto'] else (('hudba', t_('Hudba')), ('zvuky', t_('Zvuky'))): button(g, ('✓ ' if S[k] else '+ ') + n, lambda k=k: flip(k), bg=SEA if S[k] else BTN).pack(side='left', padx=(0, 8))
        button(g, t_('Filmový') if S['film'] else t_('Realistický'), lambda: flip('film'), bg=BTN).pack(side='left', padx=(0, 8))   # a click changes it
        S['foto'] or cast(g)
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(8, 0)); main_button(f, t_('Vytvořit obrázek') if S['foto'] else t_('Vytvořit video'), go).pack(side='left'); es = text(f, '', fg=SOFT); es.pack(side='left', padx=18)
        def keep(): by(); x['text'] = tx.get('1.0', 'end').strip()
        def est(*_): keep(); es.config(text=t_('Bude to trvat asi %d min') % minutes()[0])
        cur['keep'] = keep; tx.bind('<KeyRelease>', est); est(); tx.focus_set(); R._api.update(tx=tx, sp=None)
    # --- 1. assignment, detailed: three parts, one of them visible
    def p_adv():
        foot = tk.Frame(B, bg=WHITE, padx=22, pady=12); foot.pack(side='bottom', fill='x'); L = tk.Frame(B, bg=BG, padx=16, pady=18, width=258); L.pack(side='left', fill='y'); L.pack_propagate(False); O = tk.Frame(B, bg=BG); O.pack(side='left', fill='both', expand=True); m = scrolled(O, BG); R._f = m; m = tk.Frame(m, bg=BG, padx=16, pady=18); m.pack(fill='x'); modes(L, True).pack(fill='x', pady=(0, 18))
        def tab(k): store(); cur['tab'] = k; page('new')
        w_ = [t_('Řeč') if S['rec'] else '', t_('Hudba') if S['hudba'] else '', t_('Zvuky') if S['zvuky'] else '']
        for n, (k, a, b) in enumerate((('sceny', t_('Scény'), str(len(S['sceny']))), ('zvuk', t_('Zvuk'), ', '.join(x for x in w_ if x) or t_('bez zvuku')), ('obraz', t_('Obraz'), t_(S['kvalita']).split(' (')[0]))): button(L, '%d.  %s\n      %s' % (n + 1, a, b), lambda k=k: tab(k), bg=SEA if cur['tab'] == k else BG, font=F(12, 'bold') if cur['tab'] == k else F(), anchor='w', justify='left', padx=12, pady=9).pack(fill='x', pady=2)
        su = text(foot, '', fg=SOFT); main_button(foot, t_('Vytvořit obrázek') if S['foto'] else t_('Vytvořit video'), go, pady=9).pack(side='right'); su.pack(side='left'); foot.lift()                # Tab comes to it last
        def est(*_):
            cur['keep'] and cur['keep']()
            try: n, q = minutes(); su.config(text=t_('Scén: %d, celkem %d s') % (len(q), round(sum(x['sec'] for x in q))) + '   ·   ' + t_('Bude to trvat asi %d min') % n)
            except Exception: su.config(text='')
        dict(sceny=a_scenes, zvuk=a_sound, obraz=a_picture)[cur['tab']](m, est); est()
    def a_scenes(m, est):
        Z = S['sceny']; cur['at'] = i = min(cur['at'], len(Z) - 1); x = Z[i]; st = tk.Frame(m, bg=BG); st.pack(fill='x')
        def pick(k): store(); cur['at'] = k; page('new')
        def add(): store(); Z.insert(i + 1, dict(NEW)); cur['at'] = i + 1; page('new')
        def move(d): store(); Z.insert(i + d, Z.pop(i)); cur['at'] = i + d; page('new')
        def drop():
            if (x['text'] or x['img']) and not messagebox.askyesno(APP, t_('Smazat scénu %d?') % (i + 1)): return
            cur['keep'] = None; Z.pop(i); cur['at'] = max(0, i - 1); page('new')
        for k, z in enumerate(Z):                                                  # film strip
            c = tk.Frame(st, bg=GO if k == i else BG, padx=2, pady=2); c.grid(row=k // 6, column=k % 6, padx=(0, 6), pady=(0, 6)); kw = dict(image=pic(z['img'], 96, 54), compound='center') if z['img'] else dict(image=R._e, compound='center'); button(c, str(k + 1), lambda k=k: pick(k), font=F(14, 'bold'), padx=0, pady=0, highlightcolor=INK, bg=BTN, **kw).pack()
        if len(Z) < 36: c = tk.Frame(st, bg=BG, padx=2, pady=2); c.grid(row=len(Z) // 6, column=len(Z) % 6, pady=(0, 6)); button(c, '+ ' + t_('Scéna'), add, image=R._e, compound='center', padx=0, pady=0, bg=BG, fg='#7fcdf5').pack()
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(12, 6)); text(h, t_('Scéna %d: co se děje?') % (i + 1), 15, True).pack(side='left', padx=(0, 14)); S['foto'] or cast(h, pady=3)
        if len(Z) > 1:
            link(h, t_('Smazat'), drop).pack(side='right')
            if i < len(Z) - 1: link(h, '→', lambda: move(1)).pack(side='right')
            if i: link(h, '←', lambda: move(-1)).pack(side='right')
        tx = area(m, 4, 13); tx.pack(fill='x'); tx.insert('1.0', x['text']); ti = wrap(text(m, '', 11, fg='#f0c26a')); ti.pack(fill='x'); by = by_ai(m, x); g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=(6, 0), before=ti); vo_ = {}; ch = dict(x.get('volby') or {})
        def flow(e=None, g=g):                                                     # what does not fit goes to the next line
            X = Y = 0; W = max(g.winfo_width(), 200); g.update_idletasks()
            for b in g.winfo_children():
                w, h = b.winfo_reqwidth(), b.winfo_reqheight(); X, Y = (0, Y + h + 6) if X and X + w > W else (X, Y); b.place(x=X, y=Y); X += w + 8
            g.config(height=Y + h)
        def chip(k, a, ys, get, put):                                              # a small menu that shows what is chosen
            b = tk.Menubutton(g, font=F(11), activebackground=SEA, activeforeground=INK, relief='flat', padx=12, pady=7, cursor='hand2', takefocus=True, highlightthickness=2, highlightbackground=BG, highlightcolor=GO); mm = tk.Menu(b, tearoff=0, font=F(), bg=WHITE, fg=INK, activebackground=SEA, activeforeground=INK); b.config(menu=mm)
            def show_(): y = get(); b.config(text=(t_(next(n for n, v in ys if v == y)) if y else a) + ' ▾', bg=SEA if y else BTN, fg=INK)
            def take(v): put(v); show_(); flow(); est()
            for n, v in ((t_('nevybráno'), None), *((t_(n), v) for n, v in ys)): mm.add_command(label=n, command=lambda v=v: take(v))
            show_(); vo_[k] = take
        for k, a, ys in CHOICES: chip(k, t_(a), [(y, y) for y, _ in ys], lambda k=k: ch.get(k), lambda v, k=k: ch.update({k: v}))
        chip('filtr', t_('Filtr') if len(Z) == 1 else t_('Filtr videa'), FILTERS, lambda: S['filtr'], lambda v: S.update(filtr=v)); g.bind('<Configure>', flow); flow()
        g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=(12, 0))
        for n, (side, t) in enumerate((('img', t_('Fotka na začátku')), ('end', t_('Fotka na konci')))):
            c = tk.Frame(g, bg=BG); c.grid(row=0, column=n, sticky='nw', padx=(0, 18)); text(c, t, 11, fg=SOFT).pack(anchor='w', pady=(0, 4)); r = tk.Frame(c, bg=BG); r.pack(anchor='w'); button(r, '' if x[side] else '+', lambda s_=side: choose(x, s_), image=pic(x[side], 128, 74) if x[side] else R._e2, compound='center', font=F(18), padx=0, pady=0).pack(side='left')
            if x[side]: link(r, '✕', lambda s_=side: (store(), x.update({s_: None}), page('new'))).pack(side='left', anchor='n')
        c = tk.Frame(g, bg=BG); c.grid(row=0, column=2, sticky='nw'); text(c, t_('Délka'), 11, fg=SOFT).pack(anchor='w', pady=(0, 4)); LE = {t_('sama podle popisu'): None, **{'%d s' % n: n for n in (3, 5, 8, 10, 15, 20)}}; le = tk.StringVar(value=next((a for a, b in LE.items() if b == x['sec']), '%d s' % (x['sec'] or 5))); LE.setdefault(le.get(), x['sec']); combo(c, le, list(LE), 18).pack(anchor='w'); JO = {t_('navazuje na předchozí'): True, t_('nový záběr'): False}; jo = tk.StringVar(value=[a for a, b in JO.items() if b == x['join']][0])
        if i and not x['img']: text(c, t_('Začátek scény'), 11, fg=SOFT).pack(anchor='w', pady=(8, 4)); combo(c, jo, list(JO), 18).pack(anchor='w')
        cm = tk.StringVar(value=S['spolecne'])
        if len(Z) > 1: text(m, t_('Co platí pro všechny scény (hrdina, místo, styl)'), 11, fg=SOFT).pack(anchor='w', pady=(16, 4)); entry(m, cm).pack(fill='x', ipady=7)
        def keep(): by(); x.update(text=tx.get('1.0', 'end').strip(), sec=LE[le.get()], join=JO[jo.get()], volby={k: v for k, v in ch.items() if v}); S['spolecne'] = cm.get().strip()
        def hint(*_): keep(); ti.config(text=tip(x['text'], x['sec'] or 0, x['end'])); est()
        def spread():                                                              # a pasted story with empty lines becomes several scenes
            Q_ = [b.strip() for b in re.split(r'\n\s*\n', tx.get('1.0', 'end').strip()) if b.strip()]
            if len(Q_) > 1: keep(); x['text'] = Q_[0]; cur['keep'] = None; Z[i + 1:i + 1] = [dict(NEW, text=b, join=False) for b in Q_[1:36]]; page('new')
        cur['keep'] = keep; tx.bind('<KeyRelease>', hint); tx.bind('<<Paste>>', lambda e: R.after(50, spread)); [v.trace_add('write', hint) for v in (le, jo)]; hint(); tx.focus_set(); R._api.update(tx=tx, add=add, spread=spread, le=le, volby=vo_)
    def a_sound(m, est):
        def block(k, n, d): f = tk.Frame(m, bg=WHITE, padx=16, pady=14); f.pack(fill='x', pady=(0, 12)); h = tk.Frame(f, bg=WHITE); h.pack(fill='x'); text(h, n, 14, True).pack(side='left'); button(h, t_('Zapnuto') if S[k] else t_('Vypnuto'), lambda: flip(k), bg=SEA if S[k] else BTN, pady=4).pack(side='right'); S[k] or wrap(text(f, d, 11, fg=SOFT)).pack(fill='x', pady=(4, 0)); return f
        sp = None; vo, mu, sn = tk.StringVar(value=t_(S['hlas'])), tk.StringVar(value=S['styl']), tk.StringVar(); f = block('rec', t_('Řeč'), t_('Někdo ve videu mluví nebo vypráví.'))
        if S['rec']:
            sp = area(f, 3); sp.pack(fill='x', pady=(10, 4)); sp.insert('1.0', S['rec_text']); wrap(text(f, t_('Rozhovor: každou větu na nový řádek, třeba  Babička: Pojďte jíst!'), 11, fg=SOFT)).pack(fill='x'); q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=(10, 0)); text(q, t_('Hlas')).pack(side='left'); combo(q, vo, [t_(AUTO)] + [t_(v) for v in (VOICES if UI == 'cs' else EN)], 24).pack(side='left', padx=10); hi = wrap(text(f, '', 11, fg=SOFT))
            def hear():
                store(); hb.config(state='disabled'); hi.pack(fill='x', pady=(6, 0)); say = lambda x: later(hi.config, dict(text=x))
                def w():
                    try:
                        if S['rec_text']: voices_ready(say, {}); g_ = []; o, d = speak(S['rec_text'], S['hlas'], say, '\n'.join(x['text'] for x in S['sceny']), g_, learnt()['hlasy']); say(t_('Řeč trvá %.1f s. Mluví: %s') % (d, ', '.join(dict.fromkeys(g_)))); play(o)
                        else: say(t_('Nejdřív napiš, co má zaznít.'))
                    except Exception as x: say(t_('Chyba hlasu: ') + repr(x)[:250])
                    later(lambda: hb.winfo_exists() and hb.config(state='normal'))
                threading.Thread(target=w, daemon=True).start()
            hb = button(q, t_('Poslechnout'), hear); hb.pack(side='left')
            if C and C[1] >= 10:
                nv = tk.BooleanVar(value=bool(setting().get('prirozene')))
                def natural():
                    from zvuk import verze
                    if nv.get() and missing(verze.REC) and not messagebox.askyesno(APP, t_('Přirozené hlasy potřebují jednou stáhnout asi 13,6 GB. Stáhnou se při prvním použití. Zapnout?')): nv.set(False); return
                    setting(prirozene=nv.get())
                tickbox(f, t_('Přirozené hlasy (připravují se déle)'), nv, natural).pack(anchor='w', pady=(10, 0))
            pu = tk.BooleanVar(value=S['pusa']); f.u = pu; tickbox(f, t_('Postava ve videu mluví: otevírá pusu podle řeči (musí být vidět zepředu)'), pu, lambda: S.update(pusa=pu.get())).pack(anchor='w', pady=(6, 0))
        f = block('hudba', t_('Hudba'), t_('Hudba na pozadí.'))
        if S['hudba']: text(f, t_('Jaká má být? Prázdné = podle děje'), 11, fg=SOFT).pack(anchor='w', pady=(10, 4)); entry(f, mu).pack(fill='x', ipady=7)
        f = block('zvuky', t_('Zvuky'), t_('Vlny, kroky, vítr a jiné zvuky děje.')); SN = {t_('Podle popisu'): 'moss', t_('Podle obrazu (jen nekomerčně)'): 'mmaudio'}; sn.set(next(a for a, b in SN.items() if b == S['druh']))
        zt = tk.StringVar(value=S['zvuk_text'])
        if S['zvuky']: text(f, t_('Co má být slyšet? Třeba pískot gum. Prázdné = podle děje'), 11, fg=SOFT).pack(anchor='w', pady=(10, 4)); entry(f, zt).pack(fill='x', ipady=7); S['custom'] or combo(f, sn, list(SN), 32).pack(anchor='w', pady=(10, 0))
        def keep(): S.update(hlas=back(vo.get(), VOICES), styl=mu.get().strip(), druh=SN[sn.get()], zvuk_text=zt.get().strip()); sp and S.update(rec_text=sp.get('1.0', 'end').strip())
        cur['keep'] = keep; R._api.update(sp=sp)
    def a_picture(m, est):
        def opts(t, k, V_):                                                        # every choice is visible with a short explanation
            text(m, t, 14, True).pack(anchor='w', pady=(0, 6)); g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=(0, 18))
            for n, (v, a, b) in enumerate(V_): button(g, a + ('  ✓' if S[k] == v else '') + ('\n' + b if b else ''), lambda v=v: (store(), S.update({k: v}), page('new')), bg=SEA if S[k] == v else BTN, justify='left', anchor='w', padx=14, pady=10).grid(row=n // 2, column=n % 2, sticky='nsew', padx=(0, 8), pady=(0, 8)); g.columnconfigure(n % 2, weight=1, uniform='o')
        opts(t_('Co má vzniknout'), 'foto', [(False, t_('Video'), ''), (True, t_('Jen obrázek'), t_('z první scény, bez zvuku'))])
        opts(t_('Kvalita'), 'kvalita', [(q, t_(q).split(' (')[0], '%s   ·   %s' % (t_(q).split(' (')[1].rstrip(')'), t_('asi %d min na 5 s') % max(1, round(pace(win.mins) * QUAL[q][2])))) for q in QUAL])
        opts(t_('Vzhled'), 'film', [(True, t_('Filmový'), t_('barvy a světlo jako z kina')), (False, t_('Realistický'), t_('jako natočené obyčejnou kamerou'))])
        if S['custom']:                                                            # format, quality, look and movement; the rest is up to the program
            opts(t_('Tvar'), 'tall', [(False, t_('Na šířku'), t_('počítač, televize')), (True, t_('Na výšku'), t_('telefon'))]); opts(t_('Plynulost'), 'plynule', [(False, t_('Běžná'), t_('rychlejší')), (True, t_('24 snímků za vteřinu'), t_('ostřejší obraz, klidnější pohyb, trvá déle'))])
            link(m, t_('Nastavit všechno ručně'), lambda: (store(), S.update(custom=False), page('new'))).pack(anchor='w'); return
        opts(t_('Hlídat zadání'), 'hlidat', [(True, t_('Kontrolovat obraz'), t_('když něco z popisu chybí, zkusí jiný náčrt')), (False, t_('Nekontrolovat'), t_('rychlejší'))])
        opts(t_('Popis scény'), 'vzhled', [(True, t_('Doplnit vzhled'), t_('program přidá, jak věci vypadají')), (False, t_('Jen můj text'), t_('přesně jak jsem ho napsal'))])
        mala.able(C) and opts(t_('Scéna'), 'ai', [(True, t_('Dopíše malá AI'), t_('místo, světlo a pohyb; poprvé stáhne 4,5 GB')), (False, t_('Nechat na mně'), t_('nic se nevymýšlí'))])
        strong and opts(t_('První obrázek'), 'flux', [(True, t_('Nakreslí FLUX'), t_('přesnější a hezčí scéna; poprvé stáhne 5 GB')), (False, t_('Rovnou video'), t_('o minutu až dvě rychlejší'))])
        opts(t_('Hrany'), 'neat', [(True, t_('Vyhladit a doostřit'), t_('čistší vlasy, lana a okraje, asi o půl minuty déle')), (False, t_('Nechat, jak vyjdou'), t_('rychlejší'))])
        opts(t_('Plynulost'), 'plynule', [(False, t_('Běžná'), t_('rychlejší')), (True, t_('24 snímků za vteřinu'), t_('ostřejší obraz, klidnější pohyb, trvá déle'))])
        opts(t_('Obličeje lidí'), 'obliceje', [(True, t_('Zpřesnit'), t_('malé obličeje se dopočítají, trvá to déle')), (False, t_('Nechat, jak vyjdou'), t_('rychlejší'))])
        opts(t_('Tvar'), 'tall', [(False, t_('Na šířku'), t_('počítač, televize')), (True, t_('Na výšku'), t_('telefon'))]); opts(t_('Kolik pokusů'), 'pokusu', [(1, '1', ''), (2, '2', t_('vybereš si lepší')), (3, '3', ''), (4, '4', '')])
    # --- 2. making
    def go():
        import tempfile, shutil
        store(); Z, common, tries, q, kind_, style, voice = job(); Z = [dict(x) for x in Z]
        if any(len(x['text']) < 3 for x in Z): n = next(k for k, x in enumerate(Z) if len(x['text']) < 3); S['podrobne'] and (cur.update(tab='sceny', at=n), page('new')); messagebox.showinfo(APP, t_('Napiš prosím aspoň jednu větu, co se má stát.')); return
        from zvuk import opravy
        for x in Z:                                                                # ten times a fox in the forest and now a boat in the forest: asks once, the answer is remembered
            l = lang(x['text']); t = opravy.fix(x['text'], l); s = opravy.slip(t, [opravy.fix(y, lang(y)) for y in asked()]); keep_ = setting().get('nechat') or []
            if not s or s[0] in keep_ or re.sub(r'^(?:the|an?) ', '', english(s[1], l).lower().strip(' .')) not in opravy.library(): continue   # a thing was changed, not "runs" for "jumps"
            if messagebox.askyesno(APP, t_('V posledních videích bylo „%s“. Nemyslel jsi ho i teď, místo „%s“?') % (s[1], s[0])): x['text'] = re.sub(r'(?i)\b%s\b' % re.escape(s[0]), s[1], t)
            else: setting(nechat=(keep_ + [s[0]])[-50:])
        k = dict(speech=S['rec_text'] if S['rec'] and S['podrobne'] else '', voice=voice, sounds=kind_ if S['zvuky'] else '', tune=S['hudba'], style=style if S['hudba'] else '', quality=q, look=S['filtr'] if S['podrobne'] else None, faces=S['obliceje'] and (S['podrobne'] or not weak(C)), sketches=1 if weak(C) else 2, fluent=S['plynule'] and S['podrobne'], detail=S['vzhled'] or not S['podrobne'], watch=S['hlidat'] or not S['podrobne'], lora=addons(C, True), pairs=bool(setting().get('pomoc')), photo=S['foto'], ai=S['ai'] and mala.able(C), written=S['dopsano'], film=S['film'], neat=S['neat'] or not S['podrobne'], noise=S['zvuk_text'] if S['podrobne'] else '', lips=S['pusa']); S['foto'] and k.update(speech='', sounds='', tune=False); mu_ = not S['foto'] and (S['hudba'] or MUS.search(' '.join(x['text'] for x in Z))); title = Z[0]['text'].split('\n')[0].strip(); T_ = dict(text='', od=time.time(), stop=False, celkem=minutes()[0]); _m['prep'] = T_; _m['odhad'] = T_['celkem']; page('work')
        def tell(x):                                                               # every message is also the place where a cancelled job ends
            if T_['stop']: raise Cancel()
            T_['text'] = x
        tmp_ = tempfile.mkdtemp()
        def people_in(Z, tell, T_, d):                                             # the scenes with chosen characters get their first picture
            from zvuk import postavy as P, kresba; N_ = [n for n in S['postavy'] if n in P.load()]
            if not N_ or S['foto'] or not strong: return Z
            t = ' '.join(x['text'] for x in Z)
            if STOP.search(t) or STOP.search(english(t)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
            fetch_models(kresba.NEED, tell, T_); T_.pop('dl', None); halt_all(); return P.scenes(scenes_of(Z), N_, english, d, S['tall'], lambda a, b: tell(t_('Kreslím postavy: %d z %d') % (a, b)))
        def drawn(Z, tell, T_, d):                                                 # every other scene gets its first picture from FLUX and a sentence that says only what moves
            if not S['flux'] or S['foto'] or not k['ai'] or not strong: return Z
            from zvuk import postavy as P, kresba; Z = scenes_of(Z); t = ' '.join(x['text'] for x in Z)
            if STOP.search(t) or STOP.search(english(t)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
            fetch_models(kresba.NEED, tell, T_); T_.pop('dl', None); halt_all(); return P.first(Z, __import__('sys').modules[__name__], d, S['tall'], tell, lambda a, b: tell(t_('Kreslím obrázky: %d z %d') % (a, b)))
        def paint():                                                               # just a picture: FLUX draws it, the video model stays asleep and does not even have to be downloaded
            from zvuk import kresba, kontrola; use = strong and k['ai'] and k['detail'] and brain(tell, T_); fetch_models(kresba.NEED + [(kontrola.REPO, kontrola.FILES_)], tell, T_); T_.pop('dl', None); halt_all()
            en, fs = still(' '.join(x.strip() for x in (Z[0]['text'], common) if x.strip()), tries, S['tall'], tell, q, chosen(Z[0]), k['look'] or ('film' if k['film'] else ''), C, use, lambda x: T_.update(podil=x)); names(**{f[:-4]: title + (' (%d)' % (i + 1) if len(fs) > 1 else '') for i, f in enumerate(fs)}); _m['en'] = en
            if _m.get('prep') is T_: later(page, 'done', os.path.join(OUT, fs[0]))
        def w():
            with LOCK:
                bad = None
                try:
                    if flux_photo(): paint()
                    else:
                        tell(''); fetch_models(needed(C, mu_, k['sounds'] == 'moss'), tell, T_); k['speech'] and voices_ready(tell, T_); k['watch'] = k['watch'] and eyes(tell, T_); k['ai'] = k['ai'] and k['detail'] and brain(tell, T_); Y = drawn(people_in(Z, tell, T_, tmp_), tell, T_, tmp_); en, fs = make(Y, common, tries, S['tall'], tell, **k); names(**{f[:-4]: title + (' (%d)' % (i + 1) if len(fs) > 1 else '') for i, f in enumerate(fs)}); 
                        if T_['stop']: cancel([f[:-4] for f in fs]); raise Cancel()
                        _m['mine'] = [f[:-4] for f in fs]; _m['en'] = en; start()
                except Cancel: pass
                except No as x: bad = str(x)
                except MemoryError: bad = t_('Došla paměť počítače (RAM). Zavři prosím prohlížeč a další programy a zkus to znovu.')
                except Exception as x: bad = t_('Chyba: ') + repr(x)[:300]
                shutil.rmtree(tmp_, ignore_errors=True)
                if _m.get('prep') is T_: _m['prep'] = None
                if bad and not T_['stop']: later(page, 'fail', bad)
        threading.Thread(target=w, daemon=True).start()
    def p_work():
        m = column(720); f = tk.Frame(m, bg=WHITE, width=720, height=380); f.pack(); f.pack_propagate(False); big = tk.Label(f, bg=WHITE, fg=SOFT, font=F(13), text=t_('Obrázek se ukáže, až bude hotový.') if S['foto'] else t_('První náhled se ukáže za chvíli.')); big.pack(expand=True)
        q = tk.Frame(m, bg=BG); q.pack(fill='x', pady=(12, 0)); st = []
        for n in range(5): q.columnconfigure(n, weight=1, uniform='k'); l = tk.Label(q, font=F(11), bg=BG, fg=SOFT, anchor='w'); l.grid(row=0, column=n, sticky='ew'); st.append(l)
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 6)); pc = text(h, '', 26, True, fg=GO); pc.pack(side='left'); a = text(h, '', 15); a.pack(side='left', padx=12); b = text(h, '', 18, True); b.pack(side='right'); bar = gauge(m, 20); bar.pack(fill='x'); f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 0)); c = button(f, t_('Zrušit'), stop_it); c.pack(side='right'); d = text(f, '', 12, fg=SOFT, wraplength=560); d.pack(side='left', fill='x', expand=True); u = text(m, '', 11, fg=SOFT); u.pack(anchor='w', pady=(10, 0)); R._work = dict(u=u, big=big, a=a, b=b, bar=bar, d=d, c=c, st=st, pc=pc, t=0, k=0)
    def stop_it():
        P_ = _m.get('prep')
        if P_: P_['stop'] = True; _m['prep'] = None; page('new'); return
        if not messagebox.askyesno(APP, t_('Zrušit video? Co se už spočítalo, se zahodí.')): return
        I_ = _m.get('mine') or pending(); _m['mine'] = []; _m['prep'] = dict(text='', od=time.time(), stop=False, rusim=True)
        def w():
            try: cancel(I_)
            except Exception as x: print(repr(x))
            _m['prep'] = None; later(page, 'new')
        threading.Thread(target=w, daemon=True).start()
    def p_rules():                                                                 # once, and again when the rules change
        m = column(720); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 14)); text(h, t_('Než začneš'), 24, True).pack(side='left'); language(h).pack(side='right')
        for x in (t_('Za to, co vložíš a co s videem uděláš, odpovídáš ty. Používej jen obrázky, texty a zvuky, na které máš právo.'), t_('Nenapodobuj skutečné lidi bez jejich souhlasu a nikomu videem neubližuj.'), t_('Nahotu, sexuální obsah a obrázky s lidmi program odmítá. Kontroly se ale můžou splést.'), t_('Když video zveřejníš, napiš, že ho vytvořila AI. Nevydávej ho za skutečný záznam.'), t_('Program je zdarma a bez záruky.')):
            q = tk.Frame(m, bg=WHITE, padx=16, pady=11); q.pack(fill='x', pady=(0, 8)); wrap(text(q, x, 12)).pack(fill='x')
        y = tk.BooleanVar(value=False); f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 0))
        def go():
            if y.get(): setting(pravidla=dict(verze=TERMS, program=VERSION, kdy=time.strftime('%Y-%m-%d %H:%M'))); page('new')
        def full(): web('https://github.com/%s/blob/main/%sACCEPTABLE-USE.md' % (REPO, 'docs/cs/' if UI == 'cs' else ''))
        b = main_button(f, t_('Začít'), go); b.config(state='disabled', bg=BTN, disabledforeground=SOFT); tickbox(m, t_('Rozumím a budu se tím řídit'), y, lambda: b.config(state='normal' if y.get() else 'disabled', bg=GO if y.get() else BTN)).pack(anchor='w', before=f); b.pack(side='left'); button(f, t_('Celá pravidla'), full, pady=14).pack(side='left', padx=10)
        wrap(text(m, t_('Uloží se jen v tomhle počítači: verze pravidel, verze programu, datum a čas.'), 10, fg=SOFT)).pack(fill='x', pady=(14, 0)); R._ru = (y, go)
    def p_fail(why):
        why = t_(why); m = column(); text(m, t_('Tentokrát to nevyšlo'), 24, True).pack(anchor='w', pady=(60, 12)); wrap(text(m, why, 13)).pack(fill='x', pady=(0, 24)); _m['bad'] = why; f = tk.Frame(m, bg=BG); f.pack(anchor='w'); main_button(f, t_('Zpátky k zadání'), lambda: page('new')).pack(side='left'); button(f, t_('Nahlásit problém'), tell_us, pady=14).pack(side='left', padx=10)
    # --- 3. done
    def p_done(p):
        cur['video'] = v = p; n = os.path.basename(p)[:-4]; ph = p[:-4] + '.png'; ph = ph if os.path.exists(ph) else ''; p = ph or p; m = column(720); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 12)); text(h, t_('Neprošlo kontrolou') if (source(n) or {}).get('chybi') else t_('Hotovo') if n in (_m.get('last') or []) else t_('Video'), 24, True).pack(side='left'); t = names().get(n, n); text(h, t if len(t) < 52 else t[:50] + '…', fg=SOFT).pack(side='right')
        try: button(m, '', lambda: reveal(p), image=pic(thumb(v), 720, 412, not ph), padx=0, pady=0, bg=WHITE).pack()
        except Exception as x: print(repr(x)); button(m, t_('Přehrát'), lambda: reveal(p)).pack()
        L_ = [x for x in (_m.get('last') or []) if os.path.exists(os.path.join(OUT, x + '.mp4'))]
        if n in L_ and len(L_) > 1:                                                # more attempts: pick the better one
            f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 0)); text(f, t_('Pokusy:'), fg=SOFT).pack(side='left', padx=(0, 8)); [button(f, str(k + 1), lambda x=x: page('done', os.path.join(OUT, x + '.mp4')), bg=SEA if x == n else BTN, pady=4).pack(side='left', padx=(0, 6)) for k, x in enumerate(L_)]
            choice(m, L_, n)
        ch = (source(n) or {}).get('chybi') or []; P_ = (source(n) or {}).get('why') or {}
        if ch: wrap(text(m, t_('Kontrola: v obraze jsem nenašel %s') % '; '.join('%s (%s)' % (', '.join(re.sub('^size ', t_('mění velikost:') + ' ', re.sub('^whole ', t_('celé:') + ' ', re.sub('^movement: ', t_('pohyb:') + ' ', x))) for x in w), t_('od %.0f s') % s) for s, w in ch[:4]) + '. ' + ' '.join(t_(BECAUSE[c]) % ', '.join(x for x, y in P_.items() if y == c) for c in BECAUSE if c in P_.values()) + ' ' + t_('Zkus to popsat jinak, nebo to doplň přes Úpravy videa.'), 11, fg=SOFT)).pack(fill='x', pady=(10, 0))
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(14, 0))
        def again():
            if busy(): page('work')
            else: go()
        def remove():
            if messagebox.askyesno(APP, t_('Smazat tenhle obrázek z počítače?') if ph else t_('Smazat tohle video z počítače?')):
                import shutil; 
                try: os.remove(v); ph and os.remove(ph)
                except OSError: messagebox.showinfo(APP, t_('Video je právě otevřené v jiném programu. Zavři ho a zkus to znovu.')); return
                shutil.rmtree(os.path.join(SRC, n), ignore_errors=True); done_jobs(n)
                for x in (os.path.join(THUMBS, n + '.jpg'),): os.path.exists(x) and os.remove(x)
                page('mine')
        def move(): S.update(foto=False); S['sceny'][0].update(text='', img=ph, end=None); cur.update(keep=None, at=0, tab='sceny'); page('new')   # the picture becomes the beginning of a new video
        B_ = [main_button(f, t_('Otevřít') if ph else t_('Přehrát'), lambda: reveal(p), font=F(13, 'bold'), padx=26, pady=9)] + ([button(f, t_('Zkusit znovu'), again, pady=10)] if n in L_ else []) + [button(f, t_('Upravit obrázek'), lambda: page('edit', v), pady=10)] * bool(ph) + [button(f, t_('Rozhýbat'), move, pady=10) if ph else button(f, t_('Úpravy videa'), lambda: page('edit', p), pady=10), button(f, t_('Ukázat soubor'), lambda: show_file(p), pady=10)]; [x.pack(side='left', padx=(0, 8)) for x in B_]; link(f, t_('Smazat'), remove).pack(side='right'); link(f, t_('Nahlásit'), tell_us).pack(side='right', padx=8)
        link(m, t_('Něco není, jak jsi chtěl? Zeptej se v poradně'), lambda: page('help', '', 'vse')).pack(anchor='w', pady=(6, 0))
        if n in L_ and _m.get('en'): text(m, t_('Model dostal: ') + _m['en'][:600], 10, fg=SOFT, wraplength=700).pack(anchor='w', pady=(12, 0))
    def choice(m, L_, n):                                                          # which of the pair is better; only when the user helps with tuning
        from zvuk import poznatky as K; I_ = {x: (source(x) or {}).get('tahla') for x in L_}; me = I_.get(n); two = [x for x in L_ if me and I_[x] and I_[x][0] == me[0]]
        if len(two) != 2: return
        won = K.voted(size_of(C), me[0]); f = tk.Frame(m, bg=WHITE, padx=14, pady=10); f.pack(fill='x', pady=(10, 0)); text(f, t_('Který z pokusů %d a %d je lepší?') % tuple(L_.index(x) + 1 for x in two)).pack(side='left')
        def pick(x): K.vote(size_of(C), me[0], I_[x][1]); page('done', os.path.join(OUT, n + '.mp4'))
        for x in two[::-1]: button(f, ('✓ ' if won == I_[x][1] else '') + t_('Pokus %d') % (L_.index(x) + 1), lambda x=x: pick(x), bg=SEA if won == I_[x][1] else BTN, pady=4).pack(side='right', padx=(6, 0))
    def p_mine():
        m = column(900); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 14)); text(h, t_('Moje videa'), 24, True).pack(side='left'); button(h, t_('Otevřít složku'), lambda: reveal(OUT)).pack(side='right'); button(h, t_('Upravit jiné video'), other).pack(side='right', padx=8); button(h, t_('Spojit do klipu'), lambda: page('join')).pack(side='right'); V = finished(60); g = tk.Frame(m, bg=BG); g.pack(fill='x'); lab = {}
        if not V: wrap(text(g, t_('Zatím tu nic není.') , 13, fg=SOFT)).pack(anchor='w', pady=(0, 16)); main_button(g, t_('Vytvořit první video'), lambda: page('new')).pack(anchor='w'); return
        for i, (p, t, w) in enumerate(V):
            c = tk.Frame(g, bg=BG); c.grid(row=i // 3, column=i % 3, padx=(0, 14), pady=(0, 16), sticky='nw'); lab[p] = button(c, '', lambda p=p: page('done', p), image=R._e3, padx=0, pady=0); lab[p].pack(); text(c, (t if len(t) < 30 else t[:28] + '…'), 11).pack(anchor='w'); text(c, w, 10, fg=SOFT).pack(anchor='w')
        def put(p, f):
            if lab[p].winfo_exists(): lab[p].config(image=pic(f, 280, 160))
        def w():
            for p in lab:
                if cur['page'] != 'mine': return
                try: later(put, p, thumb(p))
                except Exception as x: print(repr(x))
        threading.Thread(target=w, daemon=True).start()
    # --- shots joined into one clip; it runs on the processor, so it works while the card computes
    def p_join():
        from zvuk import join as J_; M = _m.setdefault('join', dict(L=[], song='', own=True, tone=True, run=None)); L = M['L']; L[:] = [x for x in L if os.path.exists(x['p'])]; m = column(900); K_ = dict(cut=t_('Střih'), fade=t_('Prolnutí'), black=t_('Přes černou'), slide=t_('Posun')); again = lambda: page('join')
        def add(P):
            for p in P:
                try: sec, snd, name = probe(p); L.append(dict(p=p, sec=sec, snd=snd, ours=bool(name), kind='fade', t=names().get(os.path.basename(p)[:-4]) or os.path.basename(p)))
                except No as x: messagebox.showinfo(APP, os.path.basename(p) + ': ' + str(x))
            again()
        def pick():
            P = filedialog.askopenfilenames(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
            if P: setting(videa=os.path.dirname(P[0])); add(sorted(P))
        def move(i, d):
            if 0 <= i + d < len(L): L[i], L[i + d] = L[i + d], L[i]; again()
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 6)); text(h, t_('Spojit do klipu'), 24, True).pack(side='left'); button(h, '+ ' + t_('Přidat záběry'), pick).pack(side='right')
        wrap(text(m, t_('Vyber záběry a seřaď je. Kliknutím na přechod mezi nimi ho změníš. Původní videa zůstanou.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 14))
        for i, x in enumerate(L):
            if i:                                                                  # the transition from the shot before
                y = L[i - 1]; k = list(K_); button(m, '↓  ' + K_[y['kind']], lambda y=y, k=k: (y.update(kind=k[(k.index(y['kind']) + 1) % len(k)]), again()), pady=3, font=F(11)).pack(anchor='w', padx=(56, 0), pady=3)
            f = tk.Frame(m, bg=WHITE, padx=10, pady=6); f.pack(fill='x'); text(f, '%d.' % (i + 1), 13, True, width=3).pack(side='left')
            try: tk.Label(f, image=pic(thumb(x['p']), 96, 54), bg=WHITE, bd=0).pack(side='left', padx=(0, 10))
            except Exception as q: print(repr(q))
            text(f, x['t'][:44] + ('…' if len(x['t']) > 44 else ''), 12).pack(side='left'); text(f, '   %.1f s' % x['sec'], 11, fg=SOFT).pack(side='left')
            for s, c in (('✕', lambda i=i: (L.pop(i), again())), ('↓', lambda i=i: move(i, 1)), ('↑', lambda i=i: move(i, -1))): button(f, s, c, pady=3, padx=10).pack(side='right', padx=(4, 0))
        if len(L) > 1:
            q = tk.Frame(m, bg=BG); q.pack(fill='x', pady=(12, 0)); text(q, t_('Všechny přechody:'), 11, fg=SOFT).pack(side='left', padx=(0, 8)); [button(q, K_[k], lambda k=k: ([y.update(kind=k) for y in L], again()), pady=3, font=F(11)).pack(side='left', padx=(0, 6)) for k in K_]
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(16, 0))
        def song():
            p = filedialog.askopenfilename(parent=R, filetypes=[(t_('Hudba'), '*.mp3 *.wav *.flac *.m4a *.ogg *.opus'), ('*', '*')])
            if p: M.update(song=p); again()
        if M['song']: button(f, '✕ ' + os.path.basename(M['song'])[:40], lambda: (M.update(song=''), again()), bg=SEA).pack(side='left')
        else: button(f, '+ ' + t_('Písnička'), song).pack(side='left')
        ow = tk.BooleanVar(value=M['own']); f.v = ow; tickbox(f, t_('Nechat i zvuk záběrů'), ow, lambda: M.update(own=ow.get())).pack(side='left', padx=14)
        to = tk.BooleanVar(value=M['tone']); f.w = to; tickbox(f, t_('Sladit barvy záběrů'), to, lambda: M.update(tone=to.get())).pack(side='left')
        V = [x for x in finished(60) if x[0] not in {y['p'] for y in L}][:18]
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(18, 0)); go_ = main_button(f, t_('Spojit'), lambda: None); go_.pack(side='left'); st = text(f, t_('Délka klipu: %d:%02d') % divmod(round(J_.total([x['sec'] for x in L], [x['kind'] for x in L[:-1]])), 60) if len(L) > 1 else t_('Přidej aspoň dva záběry.'), fg=SOFT); st.pack(side='left', padx=16)
        if V: text(m, t_('Moje videa'), 14, True).pack(anchor='w', pady=(22, 8)); g = tk.Frame(m, bg=BG); g.pack(fill='x')
        for i, (p, t, w) in enumerate(V):
            c = tk.Frame(g, bg=BG); c.grid(row=i // 6, column=i % 6, padx=(0, 8), pady=(0, 10), sticky='nw')
            try: button(c, '', lambda p=p: add([p]), image=pic(thumb(p), 134, 76), padx=0, pady=0).pack()
            except Exception as q: print(repr(q)); continue
            text(c, t[:18] + ('…' if len(t) > 18 else ''), 10, fg=SOFT).pack(anchor='w')
        def make_():
            n = 'klip_' + time.strftime('%m%d_%H%M%S'); out = os.path.join(OUT, n + '.mp4'); X = [dict(x) for x in L]; so, own, tone_ = M['song'], M['own'], M['tone']; ai = 'trainedAlgorithmicMedia' if all(x['ours'] for x in X) else 'compositeWithTrainedAlgorithmicMedia' if any(x['ours'] for x in X) else ''
            def tell(c): M['run'] = c; later(lambda: st.winfo_exists() and st.config(text=t_('Spojuji %d %%') % c))
            def w():
                import imageio_ffmpeg; from zvuk import znacka; bad = ''
                try: J_.join(imageio_ffmpeg.get_ffmpeg_exe(), [x['p'] for x in X], [x['sec'] for x in X], [x['snd'] for x in X], [x['kind'] for x in X[:-1]], out, so, own and any(x['snd'] for x in X), tell, ('AI-generated video' if ai.startswith('trained') else 'Contains AI-generated parts') + ' (OpenOars)' if ai else '', 'OpenOars ' + n if ai.startswith('trained') else '', tone_); ai and znacka.mark(out, ai); names(**{n: t_('Klip') + ' ' + time.strftime('%d.%m. %H:%M')})
                except Exception as x: bad = repr(x)[:300]
                M['run'] = None; later(lambda: messagebox.showinfo(APP, t_('Chyba: ') + bad) if bad else page('done', out)); bad and later(lambda: cur['page'] == 'join' and again())
            tell(0); go_.config(state='disabled'); threading.Thread(target=w, daemon=True).start()
        go_.config(command=make_, state='normal' if len(L) > 1 and M['run'] is None else 'disabled')
        if M['run'] is not None: st.config(text=t_('Spojuji %d %%') % M['run'])
    # --- settings: everything that is not needed every day
    def language(f):
        LN = {'Čeština': 'cs', **{v.get('_name', k): k for k, v in TX.items()}}; lv = tk.StringVar(value=next((k for k, v in LN.items() if v == UI), 'English')); lc = combo(f, lv, list(LN), 16); lc.v = lv
        def change(e):
            global UI
            if LN[lv.get()] != UI: store(); UI = LN[lv.get()]; setting(jazyk=UI); _m['page'] = 'set'; R._again = True; R._end = True; R.destroy()
        lc.bind('<<ComboboxSelected>>', change); return lc
    def p_set():
        m = column(); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 8)); text(h, t_('Nastavení'), 24, True).pack(side='left'); button(h, t_('Nahlásit problém nebo nápad'), tell_us).pack(side='right')
        def part(t): f = tk.Frame(m, bg=WHITE, padx=16, pady=14); f.pack(fill='x', pady=(0, 12)); text(f, t, 14, True).pack(anchor='w', pady=(0, 8)); return f
        language(part(t_('Jazyk'))).pack(anchor='w'); f = part(t_('Aktualizace') + '   ' + VERSION); q = tk.Frame(f, bg=WHITE); q.pack(fill='x'); button(q, t_('Zkontrolovat novou verzi'), upd).pack(side='left'); au = tk.BooleanVar(value=setting().get('kontrola', True)); q.v = au; tickbox(q, t_('Kontrolovat při spuštění'), au, lambda: setting(kontrola=au.get())).pack(side='left', padx=16); R._u = wrap(text(f, '', 11, fg=SOFT)); R._u.pack(fill='x', pady=(6, 0))
        f = part(t_('Učení z úprav')); lr = tk.BooleanVar(value=setting().get('ucit', True)); f.v = lr; tickbox(f, t_('Učit se z mých úprav'), lr, lambda: (setting(ucit=lr.get()), page('set'))).pack(anchor='w'); L_ = lessons(); I_ = [(t, k, v) for t in ('hlasitost', 'hlasy') for k, v in L_[t].items()]
        if lr.get(): q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=(6, 0)); I_ or text(q, t_('Zatím jsem se nic nenaučil.'), 11, fg=SOFT).pack(anchor='w'); [button(q, told(t, k, v) + '   ✕', lambda t=t, k=k: (forget(t, k), page('set')), font=F(11), pady=3).grid(row=n // 3, column=n % 3, padx=(0, 6), pady=(0, 6), sticky='w') for n, (t, k, v) in enumerate(I_[:12])]
        f = part(t_('Doplňky (LoRA)')); wrap(text(f, t_('Doplněk naučí model něco nového, třeba určitou věc nebo styl. Používej jen doplňky, které smíš použít, a žádné skutečné lidi.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); A_ = addons(C); on_ = dict(setting().get('doplnky') or {}); f.v = []
        for x in A_:
            q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=2); b = tk.BooleanVar(value=x['zap'] and x['sedi']); f.v.append(b)
            def flip_(x=x, b=b): on_.pop(x['soubor'], None); b.get() and on_.update({x['soubor']: x['sila']}); setting(doplnky=on_)
            y = tickbox(q, x['jmeno'], b, flip_); y.pack(side='left'); x['sedi'] or (y.config(state='disabled'), text(q, t_('je pro jinou velikost modelu'), 11, fg=SOFT).pack(side='left', padx=8)); link(q, t_('Smazat'), lambda x=x: messagebox.askyesno(APP, t_('Smazat doplněk %s?') % x['jmeno']) and (os.remove(os.path.join(ADD, x['soubor'])), on_.pop(x['soubor'], None), setting(doplnky=on_), page('set'))).pack(side='right')
            if x['sedi']:
                w = tk.StringVar(value='%d %%' % round(100 * x['sila'])); z = combo(q, w, ['50 %', '75 %', '100 %', '125 %'], 6); z.v = w; z.pack(side='right', padx=8); text(q, t_('Síla'), 11, fg=SOFT).pack(side='right')
                def power(e, x=x, w=w, b=b): x['sila'] = int(w.get().split()[0]) / 100; b.get() and (on_.update({x['soubor']: x['sila']}), setting(doplnky=on_))
                z.bind('<<ComboboxSelected>>', power)
        def new_addon():
            p = filedialog.askopenfilename(parent=R, filetypes=[(t_('Doplňky (LoRA)'), '*.safetensors')])
            if p:
                try: add_addon(p); page('set')
                except No as e: messagebox.showinfo(APP, str(e))
        button(f, '+ ' + t_('Přidat doplněk'), new_addon).pack(anchor='w', pady=(8, 0))
        from zvuk import poznatky as K
        f = part(t_('Pomoct s vývojem')); wrap(text(f, t_('Když uděláš dva pokusy, budou se lišit jen jemným nastavením modelu a ty vybereš lepší. Když zapneš i noční učení, tvůj počítač nejdřív nakreslí asi 1000 obrázků pro společný test. Výsledky zůstanou v tomhle počítači, dokud je sám nepošleš.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); hp = tk.BooleanVar(value=bool(setting().get('pomoc'))); f.v = hp; tickbox(f, t_('Porovnávat pokusy a pomáhat ladit model'), hp, lambda: setting(pomoc=hp.get())).pack(anchor='w'); c_ = K.count()
        if K.SCHRANKA: ps = tk.BooleanVar(value=bool(setting().get('posilat'))); f.w = ps; tickbox(f, t_('Výsledky společného testu posílat samy (jen čísla, žádné osobní údaje)'), ps, lambda: setting(posilat=ps.get())).pack(anchor='w', pady=(4, 0))
        text(f, t_('Volby: %d, nových: %d') % tuple(c_), 11, fg=SOFT).pack(anchor='w', pady=(6, 0)); q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=(8, 0)); button(q, t_('Poslat, co jsem zjistil'), share).pack(side='left'); button(q, t_('Navrhnout, co model neumí'), lambda: tell_us('neumi')).pack(side='left', padx=8)
        from zvuk import noc; f = part(t_('Noční učení')); wrap(text(f, t_('Když nic netvoříš, program kreslí malé fotky náhodných věcí, sám kontroluje, jestli sedí s popisem, a podle toho ladí model. Nech okno otevřené, nejlíp přes noc. Změna se použije, jen když projde zkouškou na 96 obrázcích a nezhorší ostrost.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); nv = tk.BooleanVar(value=bool(setting().get('noc'))); f.v = nv; ns = noc.state(size_of(C)); nm = tk.StringVar(value=t_('Kroků: %d   ·   zlepšení ve zkoušce: %.1f %%') % (ns['n'], 100 * ns['zisk']))
        def nightly():
            if not nv.get(): setting(noc=False); return
            T_ = dict(text='', stop=False)
            def tell(x): D = T_.get('dl'); later(nm.set, x + ('   %d %%' % gb(D)[0] if D else ''))
            def w():
                with LOCK:
                    try: night_ready(C, tell, T_); setting(noc=True); start(); later(nm.set, t_('Zapnuto, učí se, když nic netvoříš.'))
                    except Exception as x: later(lambda x=x: (nv.set(False), nm.set(t_('Chyba: ') + repr(x)[:200])))
            threading.Thread(target=w, daemon=True).start()
        if C: tickbox(f, t_('Učit se, když je karta volná'), nv, nightly).pack(anchor='w')
        wrap(tk.Label(f, textvariable=nm, font=F(11), bg=WHITE, fg=SOFT, anchor='w', justify='left')).pack(fill='x', pady=(6, 0)); R._noc = nv, nightly, nm
        from zvuk import pamet
        if C and pamet.choice(C[1] * 1.0737):                                      # only cards that can run both
            f = part(t_('Model pro video')); bg_ = tk.BooleanVar(value=pamet.large(C[1] * 1.0737)); f.v = bg_; wrap(text(f, t_('Velký model kreslí lepší obraz, ale na téhle kartě počítá po částech a trvá to několikrát déle. Poprvé se stáhne asi 11 GB. Změna platí od dalšího videa.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8))
            def bigger(): setting(velky=bg_.get()); pc = os.path.join(HERE, 'rychlost.json'); os.path.exists(pc) and os.remove(pc); win.ct, win.best, win.mins = advice(C)
            tickbox(f, t_('Používat velký model'), bg_, bigger).pack(anchor='w'); R._vm = bg_, bigger
        f = part(t_('Značka AI')); wrap(text(f, t_('Každé video z OpenOars nese neviditelnou značku, že ho vytvořila AI. Tady ji můžeš v jakémkoli videu vyhledat.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); q = tk.Frame(f, bg=WHITE); q.pack(fill='x'); R._zn = zl = wrap(text(f, '', 11, fg=INK)); zl.pack(fill='x', pady=(6, 0)); button(q, t_('Zkontrolovat video'), lambda: check_mark(zl)).pack(side='left')
        f = part(t_('Počítač')); wrap(text(f, win.ct, 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); R._mt = {}
        for k, n in (('cpu', t_('Procesor')), ('ram', 'RAM'), ('gpu', t_('Karta')), ('vram', t_('Paměť karty'))): q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=2); text(q, n, 11, width=14).pack(side='left'); y = gauge(q, 10, width=280); y.pack(side='left'); l = text(q, '', 11, fg=SOFT); l.pack(side='left', padx=12); R._mt[k] = (y, l)
    def share():                                                                   # shows the exact text first, then opens GitHub, where the user sends it
        from zvuk import poznatky as K; b = K.parcel()
        if not b: messagebox.showinfo(APP, t_('Zatím není co poslat. Porovnej dva pokusy nebo zapni noční učení.')); return
        X = tk.Toplevel(R, bg=BG, padx=22, pady=18); X.title(t_('Poslat, co jsem zjistil')); X.transient(R); X.geometry('680x520'); wrap(text(X, t_('Odejde přesně tenhle text a nic jiného. Bude na GitHubu veřejný pod tvým účtem.'), 12), 620).pack(fill='x', pady=(0, 10)); foot = tk.Frame(X, bg=BG); foot.pack(side='bottom', fill='x', pady=(12, 0)); v = tk.Text(X, height=10, width=10, wrap='word', font=F(10), bg=WHITE, fg=INK, relief='flat', bd=0, padx=10, pady=8); v.insert('1.0', b); v.config(state='disabled'); v.pack(fill='both', expand=True)
        def send(): import urllib.parse; web('https://github.com/%s/issues/new?' % REPO + urllib.parse.urlencode(dict(title='[poznatky] ' + VERSION, body='```\n%s\n```' % b))); K.sent(); X.destroy(); cur['page'] == 'set' and page('set')
        main_button(foot, t_('Pokračovat na GitHub'), send, font=F(13, 'bold'), padx=24, pady=9).pack(side='left'); button(foot, t_('Zrušit'), X.destroy, pady=10).pack(side='left', padx=10); X.bind('<Escape>', lambda e: X.destroy()); R._sh = dict(win=X, body=b)
    def check_mark(l, p=None):
        p = p or filedialog.askopenfilename(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
        if not p: return
        l.config(text=t_('Hledám značku…'))
        def w():
            try: from zvuk import znacka; k = znacka.check(p); x = (t_('Ano, značka OpenOars tu je') + ': ' + ', '.join(t_(dict(udaj='v údajích souboru', obraz='v obraze', zvuk='ve zvuku')[y]) for y in k) + '.') if k else t_('Značku jsem nenašel. Neznamená to, že video není z AI, jen že není z OpenOars nebo se značka ztratila.')
            except Exception as e: x = t_('Chyba: ') + repr(e)[:200]
            later(lambda: l.winfo_exists() and l.config(text=x))
        threading.Thread(target=w, daemon=True).start()
    def meters(o):
        w = getattr(R, '_work', None)
        if w and w['u'].winfo_exists(): N = dict(cpu=t_('Procesor'), ram='RAM', gpu=t_('Karta'), vram=t_('Paměť karty')); w['u'].config(text='   ·   '.join('%s %s' % (N[k], d if k in ('ram', 'vram') else '%d %%' % round(v) + (', ' + d if d else '')) for k, v, d in o))
        for k, v, d in o:
            y, l = getattr(R, '_mt', {}).get(k, (None, None))
            if y is not None and y.winfo_exists(): y.put(v); l.config(text='%d %%' % round(v) + ('   ' + d if d else ''))
    # --- updates
    def told_(x): later(lambda: hasattr(R, '_u') and R._u.winfo_exists() and R._u.config(text=x))
    def update(v):
        strip('up', t_('Stahuji novou verzi…'))
        def w():
            try: install(v); later(restart)
            except Exception as x: later(strip, 'up', t_('Aktualizace se nepovedla: ') + repr(x)[:200], (t_('Zavřít'), lambda: None))
        threading.Thread(target=w, daemon=True).start()
    def restart(): import subprocess; store(); halt_all(); subprocess.Popen([sys.executable, os.path.abspath(__file__), '--po'], cwd=ROOT); R._end = True; R.destroy()
    def offer(v): strip('up', t_('Je tu nová verze %s.') % v, (t_('Aktualizovat'), lambda: update(v) if not busy() or messagebox.askyesno(APP, t_('Právě se tvoří video. Aktualizace ho přeruší a pak se bude pokračovat. Aktualizovat?')) else offer(v)), (t_('Teď ne'), lambda: setting(preskocit=v)))
    def upd(quiet=False):                                                          # quiet = the check at start: says nothing when there is no news or no internet
        quiet or told_(t_('Hledám novou verzi…'))
        def w():
            try:
                v = newest()
                if num(v) > num(VERSION):
                    quiet or told_('')
                    if not quiet or setting().get('preskocit') != v: later(offer, v)
                elif not quiet: told_(t_('Máš nejnovější verzi (%s).') % VERSION)
            except Exception as x: quiet or told_(t_('Kontrola se nepovedla: ') + repr(x)[:200])
        threading.Thread(target=w, daemon=True).start()
    todo = []
    def ask_next():                                                                # should a repeated change become a habit?
        unstrip('ask')
        if not todo: return
        t, k, v = todo[0]; f = lambda y: (learn(t, k, v, y), todo.pop(0), ask_next()); strip('ask', (t_('%s děláš vždycky jinak hlasitě. Nastavit příště na %d %%?') % (kind(k), v)) if t == 'hlasitost' else t_('%s: má příště mluvit hlasem %s?') % (who(k), t_(v)), (t_('Ano, zapamatovat'), lambda: f(True)), (t_('Ne'), lambda: f(False)))
    # --- editing of a finished video
    def other():
        p = filedialog.askopenfilename(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
        if p: setting(videa=os.path.dirname(p)); editor(p)
    def editor(p):
        if busy(): messagebox.showinfo(APP, t_('Počkej prosím, až se dodělá video, které se právě tvoří.')); return
        R.config(cursor='watch'); R.update_idletasks()                             # a video without notes is searched for the mark, a few seconds
        try: O = opened(p); im = frame(p, O['sec'] / 2, (230, 150))
        except No as x: messagebox.showinfo(APP, str(x)); return
        except Exception as x: messagebox.showinfo(APP, t_('Tohle video neumím otevřít.')); print(repr(x)); return
        finally: R.config(cursor='')
        i, tr = O['info'], O['tr']; E = tk.Toplevel(R, bg=BG); E.title(t_('Upravit video')); E.transient(R); E.geometry('760x%d' % min(740, R.winfo_screenheight() - 90)); E.minsize(620, 420)
        foot = tk.Frame(E, bg=BG, padx=20, pady=12); foot.pack(side='bottom', fill='x'); c = tk.Canvas(E, bg=BG, highlightthickness=0, bd=0); s_ = ttk.Scrollbar(E, command=c.yview); c.config(yscrollcommand=s_.set, yscrollincrement=30); s_.pack(side='right', fill='y'); c.pack(fill='both', expand=True)
        M = tk.Frame(c, bg=BG, padx=20, pady=16); mw = c.create_window(0, 0, window=M, anchor='nw'); c.bind('<Configure>', lambda e: c.itemconfig(mw, width=e.width)); M.bind('<Configure>', lambda e: c.config(scrollregion=(0, 0, 1, M.winfo_reqheight())))
        M._cv, M._bar, E._f = c, s_, M; h = tk.Frame(M, bg=BG); h.pack(fill='x'); E._i = ImageTk.PhotoImage(im); tk.Label(h, image=E._i, bg=BG, bd=0).pack(side='left', padx=(0, 16)); h2 = tk.Frame(h, bg=BG); h2.pack(side='left', fill='both', expand=True)
        wrap(text(h2, names().get(os.path.basename(p)[:-4]) or os.path.basename(p), 13, True)).pack(fill='x'); wrap(text(h2, t_('Naše video. Z tvých úprav se můžu něco naučit.') if O['ours'] and not i['cizi'] else t_('Tohle video nevzniklo tady nebo k němu nemám podklady. Upravit jde, učit se z něj nebudu.'), 10, fg=SOFT)).pack(fill='x', pady=4)
        q = tk.Frame(h2, bg=BG); q.pack(anchor='w', pady=(4, 0)); a, b_ = tk.StringVar(value='0'), tk.StringVar(value='%.1f' % O['sec']); 
        for n, v in ((t_('Od (s)'), a), (t_('Do (s)'), b_)): text(q, n, 10).pack(side='left', padx=(0, 6)); ttk.Spinbox(q, from_=0, to=round(O['sec'], 1), increment=.5, textvariable=v, width=6, font=F()).pack(side='left', padx=(0, 14))
        vols = {}
        def box(t, k):
            f = tk.Frame(M, bg=WHITE, padx=14, pady=10); f.pack(fill='x', pady=(12, 0)); g = tk.Frame(f, bg=WHITE); g.pack(fill='x'); text(g, t, 11, True).pack(side='left'); vols[k] = tk.IntVar(value=i['vol'].get(k, 100))
            l = text(g, '%d %%' % vols[k].get(), 10, width=6); l.pack(side='right', padx=(8, 0)); ttk.Scale(g, from_=0, to=200, orient='horizontal', length=190, value=vols[k].get(), command=lambda x: (vols[k].set(round(float(x) / 5) * 5), l.config(text='%d %%' % vols[k].get()))).pack(side='right'); text(g, t_('Hlasitost'), 10, fg=SOFT).pack(side='right', padx=8); return f
        def line(f, v): x = tk.Entry(f, font=F(), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', highlightthickness=1, highlightbackground=LINE, highlightcolor=GO); x.insert(0, v); x.pack(fill='x', pady=(6, 0), ipady=5); return x
        if 'puvodni' in tr: box(t_('Původní zvuk'), 'puvodni')
        f = box(t_('Řeč'), 'hlas'); sp2 = area(f, 2); sp2.insert('1.0', i['rec']); sp2.pack(fill='x', pady=(6, 0)); vr = tk.Frame(f, bg=WHITE); vr.pack(fill='x'); vs = {}; LV_ = [t_(AUTO)] + [t_(v) for v in (VOICES if UI == 'cs' else EN)]; made = [None]
        def people(*_):                                                            # one voice for every speaker found in the text
            N_ = list(dict.fromkeys(m[1].split(' (')[0].strip().lower() if m else '' for m in (re.match(r'([^:.!?]{2,24}):\s*(.+)', x.strip()) for x in sp2.get('1.0', 'end').split('\n') if x.strip())))[:6]
            if N_ == made[0]: return
            made[0] = N_; [x.destroy() for x in vr.winfo_children()]
            for n in N_: vs.setdefault(n, tk.StringVar(value=t_(i['hlasy'].get(n) or learnt()['hlasy'].get(n) or AUTO))); r = tk.Frame(vr, bg=WHITE); r.pack(fill='x', pady=(6, 0)); text(r, who(n) if n else t_('Hlas'), width=16).pack(side='left'); combo(r, vs[n], LV_, 26).pack(side='left')
        sp2.bind('<KeyRelease>', people); people()
        f = box(t_('Hudba'), 'hudba'); m2 = line(f, i['hudba'] or (t_('podle děje') if 'hudba' in tr else '')); i['hudba'] = m2.get(); again = tk.BooleanVar()
        if 'hudba' in tr: tk.Checkbutton(f, text=t_('Složit jinou melodii'), variable=again, font=F(10), bg=WHITE, fg=INK, activebackground=WHITE, activeforeground=INK, selectcolor=WHITE, highlightthickness=2, highlightbackground=WHITE, highlightcolor=GO, bd=0).pack(anchor='w', pady=(6, 0))
        f = box(t_('Zvuky'), 'ruchy'); z2 = line(f, i['zvuky']); wrap(text(f, t_('Prázdné políčko = bez zvuku. Obraz se nepočítá znovu, takže je úprava rychlá.'), 10, fg=SOFT)).pack(fill='x', pady=(6, 0))
        ei = tk.StringVar(); es = lambda s: later(ei.set, s)
        def save():
            try: od, do = [float(x.get().replace(',', '.')) for x in (a, b_)]
            except ValueError: ei.set(t_('Začátek a konec musí být čísla.')); return
            sb2.config(state='disabled'); do = O['sec'] if abs(do - O['sec']) < .06 else do; A = (sp2.get('1.0', 'end').strip(), {n: back(v.get(), VOICES) for n, v in vs.items() if n in (made[0] or []) and back(v.get(), VOICES) != AUTO}, m2.get().strip(), z2.get().strip(), {k: v.get() for k, v in vols.items()}, again.get())
            def done(n, Q_): E.destroy(); todo.extend(x for x in Q_ if x not in todo); ask_next(); page('work')
            def w():
                T_ = dict(text='', stop=False)
                def tell(x): T_['text'] = x; D = T_.get('dl'); es(x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else ''))
                try:
                    q_ = i['hudba'] != A[2] and A[2] or A[5], i['zvuky'] != A[3] and A[3]; fetch_models(needed(None, *q_)[4:], tell, T_); n, Q_ = change_video(O, od, do, *A, es); t = names().get(os.path.basename(p)[:-4], os.path.basename(p)[:-4]); E_ = ' (' + t_('upraveno') + ')'; names(**{n: t if t.endswith(E_) else t + E_}); _m['mine'] = [n]; _m['odhad'] = 2; start(); later(done, n, Q_)
                except No as x: es(str(x)); later(lambda: sb2.config(state='normal'))
                except Exception as x: es(t_('Chyba: ') + repr(x)[:200]); later(lambda: sb2.config(state='normal'))
            threading.Thread(target=w, daemon=True).start()
        sb2 = button(foot, t_('Uložit jako nové video'), save, font=F(12, 'bold'), fg=DARK, bg=GO, activebackground=GO2, activeforeground=DARK, disabledforeground=SEA, padx=22, pady=8); sb2.pack(side='left'); button(foot, t_('Přehrát'), lambda: reveal(p)).pack(side='left', padx=10); O['ours'] and not i['cizi'] and button(foot, t_('Opravit místo'), lambda: place(p, O, E)).pack(side='left'); wrap(tk.Label(foot, textvariable=ei, font=F(10), bg=BG, fg=INK, anchor='w', justify='left')).pack(side='left', fill='x', expand=True)
        E.bind('<Escape>', lambda e: E.destroy()); R._ed = dict(place=lambda: place(p, O, E), win=E, save=save, sp=sp2, vs=vs, mus=m2, snd=z2, vols=vols, a=a, b=b_, again=again, people=people, msg=ei)
    def place(p, O, E):
        X = tk.Toplevel(R, bg=BG, padx=20, pady=16); X.title(t_('Opravit místo')); X.transient(R); sh = R.winfo_screenheight(); im = frame(p, 0, (860, min(480, sh - 540))); CW, CH = im.size; S_ = dict(box=None, at=0., job=None, pic=None)
        wrap(text(X, t_('Najdi vteřinu, kde je místo v pořádku nebo aspoň dobře vidět, a myší ho označ.'), 11)).pack(fill='x', pady=(0, 8)); CB = tk.Frame(X, bg=BG, padx=2, pady=2); C_ = tk.Canvas(CB, width=CW, height=CH, bg=WHITE, highlightthickness=0, cursor='crosshair', takefocus=True); CB.pack(anchor='w'); C_.pack(); wrap(text(X, t_('Bez myši: Tab na obrázek, šipky místo posouvají, Shift + šipky mění velikost.'), 10, fg=SOFT)).pack(fill='x')
        def draw(i): S_['pic'] = ImageTk.PhotoImage(i); C_.delete('pic'); C_.create_image(0, 0, image=S_['pic'], anchor='nw', tags='pic'); C_.tag_lower('pic')
        draw(im); tl = tk.StringVar(value='0.0 s')
        def seek():
            S_['job'] = None
            try: draw(frame(p, min(S_['at'], O['sec'] - .1), (860, min(480, sh - 540))))
            except Exception as x: print(repr(x))
        def slide(v): S_['at'] = float(v); tl.set('%.1f s' % S_['at']); S_['job'] and X.after_cancel(S_['job']); S_['job'] = X.after(180, seek)
        q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=6); ttk.Scale(q, from_=0, to=O['sec'], orient='horizontal', length=CW - 70, command=slide).pack(side='left'); tk.Label(q, textvariable=tl, font=F(10), bg=BG, fg=INK, width=7).pack(side='left')
        def down(e): S_['a'] = (e.x, e.y); C_.delete('box')
        def move(e):
            a, b = S_['a'], (min(CW, max(0, e.x)), min(CH, max(0, e.y))); x, y, x2, y2 = min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]); S_['box'] = (x / CW, y / CH, (x2 - x) / CW, (y2 - y) / CH); C_.delete('box'); C_.create_rectangle(x, y, x2, y2, outline=WHITE, width=4, tags='box'); C_.create_rectangle(x, y, x2, y2, outline=GO, width=2, tags='box')
        def key(dx, dy, size):
            x, y, w, h = S_['box'] or (.35, .35, .3, .3)
            if S_['box']: x, y, w, h = (x, y, min(1 - x, max(.04, w + dx)), min(1 - y, max(.04, h + dy))) if size else (min(1 - w, max(0, x + dx)), min(1 - h, max(0, y + dy)), w, h)
            P = lambda a, b: type('E', (), dict(x=round(a * CW), y=round(b * CH))); down(P(x, y)); move(P(x + w, y + h)); return 'break'
        [C_.bind('<%s%s>' % (m, k), lambda e, a=dx, b=dy, z=bool(m): key(a, b, z)) for m in ('', 'Shift-') for k, dx, dy in (('Left', -.02, 0), ('Right', .02, 0), ('Up', 0, -.02), ('Down', 0, .02))]
        C_.bind('<FocusIn>', lambda e: CB.config(bg=GO)); C_.bind('<FocusOut>', lambda e: CB.config(bg=BG)); C_.bind('<Button-1>', lambda e: (C_.focus_set(), down(e))); C_.bind('<B1-Motion>', move); text(X, t_('Co na tom místě má být'), 11, True).pack(anchor='w'); w_ = area(X, 2); w_.pack(fill='x', pady=(4, 8))
        md = tk.StringVar(value='zostrit'); ho = tk.BooleanVar(value=True); rk = dict(font=F(), bg=BG, fg=INK, activebackground=BG, activeforeground=INK, selectcolor=WHITE, highlightthickness=2, highlightbackground=BG, highlightcolor=GO, bd=0, anchor='w')
        for v, n in (('zostrit', t_('Zostřit detaily (tvar a pohyb zůstanou)')), ('znovu', t_('Vymyslet znovu podle tohoto snímku a popisu (nejvýš 5,9 s)')), ('zmenit', t_('Přidat nebo změnit, co popíšu (okolí zůstane beze změny)'))): tk.Radiobutton(X, text=n, value=v, variable=md, **rk).pack(anchor='w')
        tk.Checkbutton(X, text=t_('Vrátit se na konci k tomuto snímku (drží tvar, vhodné pro klidné věci)'), variable=ho, **rk).pack(anchor='w', padx=(22, 0)); wrap(text(X, t_('Popiš všechny lidi v označeném místě, popis platí pro každého z nich. U skupiny lidí zvol Zostřit, vymyšlení znovu je deformuje.'), 10, fg=SOFT), 640).pack(anchor='w', pady=(4, 0))
        q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=(8, 0)); a, b_, tn = tk.StringVar(value='0'), tk.StringVar(value='%.1f' % O['sec']), tk.StringVar(value='2')
        for n, v, m in ((t_('Od (s)'), a, O['sec']), (t_('Do (s)'), b_, O['sec']), (t_('Počet pokusů'), tn, 4)): text(q, n, 10).pack(side='left', padx=(0, 6)); ttk.Spinbox(q, from_=0 if m != 4 else 1, to=round(m, 1), increment=.5 if m != 4 else 1, textvariable=v, width=5, font=F()).pack(side='left', padx=(0, 14))
        ei = tk.StringVar(); q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=(12, 0))
        def run():
            try: od, do = [float(x.get().replace(',', '.')) for x in (a, b_)]; nt_ = min(4, max(1, int(tn.get())))
            except ValueError: ei.set(t_('Začátek a konec musí být čísla.')); return
            if not S_['box']: ei.set(t_('Označ prosím větší místo.')); return
            sb3.config(state='disabled'); T_ = dict(text='', stop=False); A = (S_['box'], od, do, S_['at'], w_.get('1.0', 'end').strip(), md.get() if md.get() == 'zmenit' else md.get() == 'znovu', ho.get(), nt_)
            def tell(x): T_['text'] = x; D = T_.get('dl'); later(ei.set, x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else ''))
            def done(): X.destroy(); E.destroy(); page('work')
            def w():
                with LOCK:
                    try: fetch_models(needed(C), tell, T_); n = repair(O, *A, tell); t = names().get(os.path.basename(p)[:-4], os.path.basename(p)[:-4]); names(**{y: '%s (%s %d)' % (t, t_('oprava'), z + 1) for z, y in enumerate(n)}); _m['mine'] = n; _m['odhad'] = 3 * len(n); start(); later(done)
                    except No as x: tell(str(x)); later(lambda: sb3.config(state='normal'))
                    except Exception as x: tell(t_('Chyba: ') + repr(x)[:200]); later(lambda: sb3.config(state='normal'))
            threading.Thread(target=w, daemon=True).start()
        sb3 = button(q, t_('Opravit'), run, font=F(12, 'bold'), fg=DARK, bg=GO, activebackground=GO2, activeforeground=DARK, disabledforeground=SEA, padx=22, pady=8); sb3.pack(side='left'); wrap(tk.Label(q, textvariable=ei, font=F(10), bg=BG, fg=INK, anchor='w', justify='left')).pack(side='left', fill='x', expand=True, padx=12)
        X.bind('<Escape>', lambda e: X.destroy()); X.lift(); X.focus_set(); R._pl = dict(win=X, cv=C_, key=key, S=S_, what=w_, run=run, down=down, move=move, md=md, msg=ei, a=a, b=b_, tn=tn, slide=slide)
    def p_help(q='', n=None):                                                      # help desk: what is wrong with a video and what to do about it (zvuk/poradna.py)
        from zvuk import poradna as Q; v = cur.get('video'); v = v if v and os.path.exists(v) else next((x[0] for x in finished(1)), None); m = column(720); text(m, t_('Poradna'), 24, True).pack(anchor='w'); nm = os.path.basename(v)[:-4] if v else ''
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(6, 12)); wrap(text(f, t_('Mluvíme o videu: %s') % names().get(nm, nm)[:70] if v else t_('Zatím tu není žádné hotové video.'), 12, fg=SOFT)).pack(side='left', fill='x', expand=True); v and button(f, t_('Vybrat jiné video'), lambda: page('mine'), pady=4).pack(side='right')
        e = tk.StringVar(value=q); text(m, t_('Napiš, co je špatně nebo co má být jinak'), 13).pack(anchor='w', pady=(0, 4)); f = tk.Frame(m, bg=BG); f.pack(fill='x'); w = entry(f, e); w.pack(side='left', fill='x', expand=True, ipady=8, padx=(0, 8)); box = tk.Frame(m, bg=BG)
        def show_(n, said=''):
            if not box.winfo_exists(): return
            [x.destroy() for x in box.winfo_children()]; b = sorted((os.path.join(OUT, x) for x in os.listdir(OUT) if x.endswith('.chyba')), key=os.path.getmtime)[-1:]; bad = t_(re.split(r'\b(?:Nudity|Nejde): ', open(b[0], encoding='utf-8', errors='replace').read().strip().split('\n')[-1][:300])[-1]) if b and (not v or os.path.getmtime(b[0]) > os.path.getmtime(v)) else ''
            i = source(nm) if nm else None; d = os.path.join(SRC, nm); tr = [k for k in KINDS if nm and os.path.exists(os.path.join(d, k + '.flac'))]; go_ = dict(edit=(t_('Úpravy videa'), lambda: page('edit', v)), new=(t_('Nové video'), lambda: page('new')), mine=(t_('Moje videa'), lambda: page('mine')), report=(t_('Nahlásit problém'), tell_us), file=(t_('Ukázat soubor'), lambda: show_file(v))); used = set()
            for s_, x, a in Q.answer(n, i, tr, bad, LONG, BECAUSE):
                x = ', '.join(kind(k) for k in x) if isinstance(x, list) else x; c = tk.Frame(box, bg=WHITE, padx=16, pady=11); c.pack(fill='x', pady=(0, 8)); wrap(text(c, t_(s_) % x if '%s' in s_ else t_(s_), 12)).pack(fill='x')
                if a in go_ and a not in used and (v or a not in ('edit', 'file')): used.add(a); button(c, *go_[a], pady=4).pack(anchor='w', pady=(8, 0))
            i = i or {}; t0 = (i.get('popis') or '').strip()
            if said and v and t0 and '\n' not in t0 and n in ('', 'chybi', 'rozmazane') and not Q.asks(said):   # not a question but a complaint: the description is rewritten for the user, he never has to see it
                [x.destroy() for x in box.winfo_children()] if not n else None; c = tk.Frame(box, bg=SEA, padx=16, pady=12); c.pack(fill='x', pady=(4, 8)); wrap(text(c, t_('Tohle umím opravit za tebe. Zadání přepíšu tak, aby platilo: „%s“, a udělám video znovu.') % said[:160], 12)).pack(fill='x'); z = text(c, '', 11); bt = main_button(c, t_('Opravit a udělat znovu'), lambda: fix(), font=F(13, 'bold'), padx=22, pady=8); bt.pack(anchor='w', pady=(10, 0)); z.pack(anchor='w', pady=(6, 0))
                def fix():
                    if busy(): return z.config(text=t_('Teď se počítá jiné video. Zkus to, až doběhne.'))
                    bt.config(state='disabled'); z.config(text=t_('Přepisuju zadání…'))
                    def work():
                        try: ok_, x = redo(t0, said), ''
                        except No as ex: ok_, x = False, str(ex)
                        except Exception as ex: print('prepis', repr(ex)[:200]); ok_, x = False, ''
                        later(end, ok_, x)
                    def end(ok_, x):
                        if x: bt.winfo_exists() and (bt.config(state='normal'), z.config(text=x)); return
                        S['foto'] = os.path.exists(v[:-4] + '.png')
                        if S['sceny'][0]['text'].strip() != t0 or len(S['sceny']) > 1: S['sceny'] = [dict(NEW, volby={}, text=t0)]
                        cur.update(keep=None, at=0); go()                          # not rewritten = another try of the same, that often helps too
                    threading.Thread(target=work, daemon=True).start()
                R._hf = fix
            R._he = box
        def ask(n=None):
            s_ = e.get().strip()
            if n or len(s_) < 3: n and show_(n); return w.focus_set()
            n = Q.subject(s_)
            if n: return show_(n, s_)
            [x.destroy() for x in box.winfo_children()]; text(box, t_('Přemýšlím…'), fg=SOFT).pack(anchor='w')
            def work():                                                            # other words: the question in English, then the small AI, when the card is free
                n = ''
                try:
                    y = english(s_); n = Q.subject(y)
                    if not n and not busy() and not missing([(mala_.REPO, mala_.FILES)]): x = re.search(r'\d+', (dream([[y, '', 'pomoc']]) or [''])[0]); n = Q.SUBJECTS[int(x[0]) - 1][0] if x and 0 < int(x[0]) <= len(Q.SUBJECTS) else ''
                except Exception as x: print('poradna', repr(x)[:200])
                later(show_, n, s_)
            from zvuk import mala as mala_; threading.Thread(target=work, daemon=True).start()
        main_button(f, t_('Zeptat se'), ask, font=F(13, 'bold'), padx=22, pady=8).pack(side='left'); w.bind('<Return>', lambda _: ask()); f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 14))
        for k, (n_, s_) in enumerate((('vse', t_('Co je špatně?')), ('zvuk', t_('Proč nemá zvuk?')), ('rozumel', t_('Pochopil jsi zadání?')), ('rozmazane', t_('Proč je rozmazané?')), ('cekani', t_('Proč to trvá dlouho?')), ('nevyslo', t_('Video se nevytvořilo')))): button(f, s_, lambda n_=n_: ask(n_), pady=5).grid(row=k // 3, column=k % 3, sticky='ew', padx=(0, 8), pady=(0, 8)); f.columnconfigure(k % 3, weight=1)
        box.pack(fill='x'); R._hq = (e, ask); n and show_(n); w.focus_set()
    def tell_us(kind_='chyba'):
        from zvuk import poznatky as K
        X = tk.Toplevel(R, bg=BG, padx=22, pady=18); X.title(t_('Nahlásit')); X.transient(R); X.geometry('680x600'); kv = tk.StringVar(value=kind_); text(X, t_('Co se děje?'), 20, True).pack(anchor='w', pady=(0, 10)); q = tk.Frame(X, bg=BG); q.pack(anchor='w', pady=(0, 10)); bs = {}
        def pick(k): kv.set(k); [b.config(bg=SEA if n == k else BTN) for n, b in bs.items()]; sb.config(text=t_('Nahlásit chybu') if k == 'chyba' else t_('Odeslat'))
        foot = tk.Frame(X, bg=BG); foot.pack(side='bottom', fill='x', pady=(12, 0)); sb = main_button(foot, '', lambda: send(), font=F(13, 'bold'), padx=24, pady=9); sb.pack(side='left')
        for k, n in (('chyba', t_('Něco nefunguje')), ('napad', t_('Mám nápad')), ('neumi', t_('Model neumí'))): bs[k] = button(q, n, lambda k=k: pick(k)); bs[k].pack(side='left', padx=(0, 6))
        pick(kind_); w = area(X, 4, 13); w.pack(fill='x'); te = tk.BooleanVar(value=True); X.v = (kv, te); tickbox(X, t_('Přidat údaje o programu, kartě a poslední chybě'), te, lambda: see()).pack(anchor='w', pady=(10, 4)); v = tk.Text(X, height=8, width=10, wrap='word', font=F(9), bg=WHITE, fg=SOFT, relief='flat', bd=0, padx=10, pady=8); note = wrap(text(X, t_('Odešle se přesně tenhle text a nic jiného. Uvidí ho jen autor programu.') if K.HLASENI else t_('Hlášení se otevře na GitHubu, kde ho sám odešleš. Je veřejné. Fotku tam můžeš přetáhnout myší.'), 11, fg=SOFT), 620); note.pack(side='bottom', fill='x', pady=(8, 0)); v.pack(fill='both', expand=True)
        def both(): return report(kv.get(), w.get('1.0', 'end'), te.get())
        def see(*_): b = both()[1]; v.config(state='normal'); v.delete('1.0', 'end'); v.insert('1.0', b[len(w.get('1.0', 'end').strip()):].strip() if te.get() else ''); v.config(state='disabled')
        def send():
            a, b = both()
            if len(w.get('1.0', 'end').strip()) < 5 and not (te.get() and kv.get() == 'chyba' and _m.get('bad')): messagebox.showinfo(APP, t_('Napiš prosím do horního políčka pár slov, co se děje.'), parent=X); w.focus_set(); return   # after an error the report says enough by itself
            if K.HLASENI:                                                          # one click, no account needed; GitHub in the browser only when the mailbox does not answer
                sb.config(state='disabled', text=t_('Odesílám…'))
                def work(): ok = K.tell(a, b); later(lambda: X.winfo_exists() and (thanks() if ok else (sb.config(state='normal'), pick(kv.get()), github(a, b))))
                threading.Thread(target=work, daemon=True).start(); return
            github(a, b)
        def thanks(): sb.config(text='✓ ' + t_('Odesláno, děkujeme')); X.after(1500, lambda: X.winfo_exists() and X.destroy())
        def github(a, b):
            import urllib.parse; u = 'https://github.com/%s/issues/new?' % REPO; n = 4500
            while n > 300 and len(urllib.parse.urlencode(dict(title=a, body=b[:n]))) > 7000: n -= 200   # GitHub refuses longer addresses, a letter with an accent takes six characters
            R.clipboard_clear(); R.clipboard_append(a + '\n\n' + b)
            if web(u + urllib.parse.urlencode(dict(title=a, body=b[:n]))): X.destroy()
            else: messagebox.showinfo(APP, t_('Prohlížeč se neotevřel. Text hlášení je zkopírovaný, vlož ho prosím sem:') + '\n\n' + u[:-1], parent=X)
        def copy(): R.clipboard_clear(); R.clipboard_append('\n\n'.join(both())); cb.config(text='✓ ' + t_('Zkopírováno'))
        cb = button(foot, t_('Zkopírovat text'), copy, pady=10); cb.pack(side='left', padx=10); X.bind('<Escape>', lambda e: X.destroy()); see(); w.focus_set(); R._tu = dict(win=X, w=w, both=both, see=see, send=send)
    # --- every moment: where is the work
    def clock(x): x = max(0, int(x)); return '%d:%02d:%02d' % (x // 3600, x % 3600 // 60, x % 60) if x >= 3600 else '%d:%02d' % (x // 60, x % 60)
    def progress(P_, D, on_, run, v, j, mi, I_, tot, now):                         # -> step 0-4, seconds left, what is happening, detail
        make_, enc, load_ = 60 * tot, 45, 30
        if P_ and P_.get('rusim'): return None, None, t_('Ruším…'), ''
        if D: V_ = (D[0] - D[3]) / max(1, now - D[2]); return 0, (D[1] - D[0]) / V_ if V_ > 1e4 and now - D[2] > 4 else None, t_('Stahuji'), P_['text'] + '\n' + t_('%.1f z %.1f GB') % (D[0] / 1e9, D[1] / 1e9) + ('   ·   %.1f MB/s' % (V_ / 1e6) if V_ > 1e4 else '') + '\n' + t_('Jen poprvé. Okno můžeš zavřít, příště to naváže.')
        if P_ and P_.get('podil') is not None: return 3, drawing(P_, now)[1], t_('Tvořím obraz'), P_['text'] + '\n' + t_('Okno nech otevřené, můžeš dělat něco jiného.')
        if P_: q = re.search(r'(\d+) %', P_['text']); return 1, enc * (1 - (int(q[1]) / 100 if q else 0)) + load_ + make_, t_('Připravuji'), P_['text']
        if on_ and (v or j.get('faze') and j.get('jmeno') in I_):                  # the first step may take long: say at once that the picture is being made, not that the model is loading
            e = now - j['od']; rest = [x for x in mi if x in I_ and x != j.get('jmeno')]; one = e / v if v > .08 else make_ / max(1, len(mi)); z = j.get('text', ''); snd = 'zvuky' in z or 'hudbu' in z or v >= .97; d = t_(z)
            if j.get('kusu', 1) > 1: d += '   ·   ' + t_('část %d z %d') % (j['kus'], j['kusu'])
            if len(mi) > 1: d += '   ·   ' + t_('pokus %d z %d') % (len(mi) - len(rest), len(mi))
            return 4 if snd else 3, max(5, one - (j.get('cas', now) - j['od'])) + one * len(rest), t_('Tvořím zvuk') if snd else t_('Tvořím obraz'), d + '\n' + t_('Okno nech otevřené, můžeš dělat něco jiného.')
        if on_: return 2, max(5, load_ - (now - _m.setdefault('nacita', now))) + make_, t_('Načítám model'), ''
        return None, None, '', ''
    def tick(loop=True):
        try:
            if _m.pop('front', None):
                if os.path.getmtime(__file__) != BORN and not busy(): restart(); return   # the files are newer than this window: START.bat would only show the old version
                R.deiconify(); R.lift(); R.focus_force()
            run = up(); I_ = pending(); P_ = _m.get('prep'); mi = _m.get('mine') or []; f = os.path.join(HERE, 'postup.json'); j = json.load(open(f, encoding='utf-8')) if run and os.path.exists(f) else {}; v = j.get('pct', 0) if j.get('jmeno') in I_ else 0; D = P_ and P_.get('dl'); on_ = bool(P_) or (run or starting()) and bool(I_); tot = _m.get('odhad') or 5
            now = time.time(); k_, left, a, d = progress(P_, D, on_, run, v, j, mi, I_, tot, now); c = 0
            if on_ and k_ is not None:
                if D: c, b = gb(D)[0], (t_('zbývá %s') % clock(left) if left is not None else '')
                elif left is not None:                                             # counts down every second; a new measurement only moves the end; at most 20 % before the picture begins
                    E = _m.setdefault('konec', now + left); E = _m['konec'] = E + (now + left - E) * (.5 if abs(now + left - E) > 20 else .12); r = max(3, E - now); c = min(99 if k_ > 2 else 20, max(_m.get('pct', 0), 100 * (1 - r / (r + now - _m.setdefault('zacatek', now))))); _m['pct'] = c; b = t_('zbývá %s') % clock(r)
                else: b = ''
                if P_ and not D and P_.get('podil') is not None: c = drawing(P_, now)[0]
            else: b = ''; [_m.pop(x, None) for x in ('konec', 'zacatek', 'pct', 'nacita')]
            nav['new'].config(text=(t_('Tvořím') if not D else t_('Stahuji')) + ' %d %%' % c if on_ else t_('Nové video')); w = getattr(R, '_work', None)
            if cur['page'] == 'work' and w and w['bar'].winfo_exists():
                w['a'].config(text=a); w['b'].config(text=b); w['d'].config(text=d); w['pc'].config(text='%d %%' % c if k_ is not None else ''); w['bar'].put(c or 0); [l.config(text=('✓ ' if k_ is not None and n < k_ else '● ' if n == k_ else '○ ') + x, fg=GO if n == k_ else INK if k_ is not None and n < k_ else SOFT) for n, (l, x) in enumerate(zip(w['st'], (t_('Soubory'), t_('Popis'), t_('Model'), t_('Obraz'), t_('Zvuk'))))]; w['c'].config(state='disabled' if P_ and P_.get('rusim') else 'normal'); n = os.path.join(HERE, 'nahled.jpg')
                if j.get('nahled') and j.get('jmeno') in I_ and os.path.exists(n):
                    if w['t'] != j['nahled']:                                      # the picture holds start, middle and end: they take turns; portrait ones stand side by side
                        i = Image.open(n).convert('RGB'); x, y = i.size; w['p'] = [ImageTk.PhotoImage(ImageOps.pad(z, (720, 412), Image.LANCZOS, color=WHITE)) for z in ([i.crop((0, y * k // 3, x, y * (k + 1) // 3)) for k in range(3)] if y > x else [i])]; w['t'] = j['nahled']
                    w['big'].config(image=w['p'][w['k'] % len(w['p'])], text=''); w['k'] += loop
            if mi and not P_ and not set(mi) & set(I_):                            # the video asked for has ended
                bad = [x for x in mi if os.path.exists(os.path.join(OUT, x + '.mp4.chyba'))]; ok = [x for x in mi if x not in bad and os.path.exists(os.path.join(OUT, x + '.mp4'))]; _m['mine'] = []; _m['last'] = ok; R.bell()
                if cur['page'] in ('work', 'new') or not ok: page('done', os.path.join(OUT, ok[0] + '.mp4')) if ok else page('fail', (t_(re.split(r'\b(?:Nudity|Nejde): ', open(os.path.join(OUT, bad[0] + '.mp4.chyba'), encoding='utf-8', errors='replace').read().strip().split('\n')[-1][:300])[-1]) if bad else t_('Video se nevytvořilo.')))
                else: strip('done', t_('Obrázek je hotový.') if os.path.exists(os.path.join(OUT, ok[0] + '.png')) else t_('Video je hotové.'), (t_('Ukázat'), lambda: page('done', os.path.join(OUT, ok[0] + '.mp4'))))
            elif mi and not P_ and not on_ and not starting() and not alive():     # the background process ended without a result
                _m['mine'] = []; why = ''
                for x in (os.path.join(HERE, 'pozadi.txt'), os.path.join(OUT, 'stav.txt')):
                    if os.path.exists(x): y = [z for z in open(x, encoding='utf-8', errors='replace').read().split('\n') if re.search(r'Error|CHYBA|error', z)]; why = why or (y[-1][:300] if y else '')
                page('fail', t_('Výpočet se nerozběhl nebo skončil.') + ('\n\n' + why if why else ''))
            elif cur['page'] == 'work' and not on_ and not mi: page('new')
        except Exception as x: print('tick', repr(x))
        if loop: R.after(1000, tick)
    def watch_():
        n_ = 0
        while not getattr(R, '_end', False):
            _m['up'] = alive(); n_ = (n_ + 1) % 2
            if cur['page'] in ('set', 'work') and n_: later(meters, usage())
            time.sleep(1)
    def bye():                                                                     # closing the window also stops the work
        if busy() and not messagebox.askokcancel(APP, t_('Právě se tvoří video. Když okno zavřeš, přeruší se a příště se nabídne pokračování.')): return
        P_ = _m.get('prep')
        if P_: P_['stop'] = True
        store(); halt_all(); R._end = True; R.destroy()
    def wheel(e, d=0):
        f = getattr(e.widget.winfo_toplevel(), '_f', None) if hasattr(e.widget, 'winfo_toplevel') else None
        if f and f.winfo_exists() and f._bar.winfo_ismapped() and not isinstance(e.widget, (tk.Text, ttk.Combobox)): f._cv.yview_scroll(d or (-1 if e.delta > 0 else 1), 'units')
    def seen(e):                                                                   # what the keyboard has reached is scrolled into view
        w = e.widget; f = getattr(w.winfo_toplevel(), '_f', None) if hasattr(w, 'winfo_toplevel') else None
        if not (f and f.winfo_exists() and str(w).startswith(str(f) + '.') and f._bar.winfo_ismapped()): return
        c = f._cv; R.update_idletasks(); y = w.winfo_rooty() - c.winfo_rooty(); over = y + w.winfo_height() - c.winfo_height(); d = y - 12 if y < 0 or w.winfo_height() > c.winfo_height() else over + 12 if over > 0 else 0
        if d: c.yview_moveto((c.canvasy(0) + d) / max(1, f.winfo_reqheight()))
    def hop(w): w.focus_set(); return 'break'
    R.bind_all('<FocusIn>', seen); R.bind_class('Text', '<Tab>', lambda e: hop(e.widget.tk_focusNext())); R.bind_class('Text', '<Shift-Tab>', lambda e: hop(e.widget.tk_focusPrev()))
    if R._windowingsystem == 'x11': R.bind_class('Text', '<ISO_Left_Tab>', lambda e: hop(e.widget.tk_focusPrev()))
    [R.bind_class(x, y, lambda e: e.widget.invoke()) for x in ('Button', 'Checkbutton', 'Radiobutton') for y in ('<Return>', '<KP_Enter>')]
    R.bind_all('<MouseWheel>', wheel); R.bind_all('<Button-4>', lambda e: wheel(e, -1)); R.bind_all('<Button-5>', lambda e: wheel(e, 1))
    for k, w, h in (('_e', 96, 54), ('_e2', 128, 74), ('_e3', 280, 160)): i = tk.PhotoImage(width=w, height=h); i.put(BTN, to=(0, 0, w, h)); setattr(R, k, i)
    def p_edit(p=None):                                                            # changes by a text (engine/zvuk/upravy.py); speech, music, sounds and repairs are in the detailed window
        from zvuk import upravy
        m = column(720); still = bool(p) and os.path.exists(p[:-4] + '.png'); text(m, t_('Upravit obrázek') if still else t_('Úpravy videa'), 24, True).pack(anchor='w', pady=(0, 12))
        def choose():
            x = filedialog.askopenfilename(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
            if x: setting(videa=os.path.dirname(x)); page('edit', x)
        if not p: wrap(text(m, t_('Vyber video, které chceš změnit. Originál zůstane beze změny.'), 13, fg=SOFT)).pack(fill='x', pady=(0, 16)); main_button(m, t_('Vybrat video'), choose).pack(anchor='w'); return
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 14)); n = os.path.basename(p)[:-4]
        try: button(h, '', lambda: reveal(p), image=pic(thumb(p), 260, 150, True), padx=0, pady=0, bg=WHITE).pack(side='left', padx=(0, 16))
        except Exception as x: print(repr(x))
        g = tk.Frame(h, bg=BG); g.pack(side='left', fill='both', expand=True); wrap(text(g, names().get(n, os.path.basename(p)), 13, True)).pack(fill='x', pady=(0, 10)); button(g, t_('Vybrat jiné video'), choose).pack(anchor='w', pady=(0, 8)); button(g, t_('Řeč, hudba, zvuky, oprava místa'), lambda: editor(p)).pack(anchor='w')
        text(m, t_('Co se má změnit?'), 13, True).pack(anchor='w', pady=(0, 6)); w = area(m, 3, 13); w.pack(fill='x'); wrap(text(m, ('' if still else t_('Třeba: ořízni na prvních 5 sekund, zrychli 2×, vypni zvuk, přidej titulek "Ahoj"') + '\n') + t_('Nebo změna obrazu: přidej mraky na oblohu, změň trávník na sníh, odstraň stůl.'), 11, fg=SOFT)).pack(fill='x', pady=(6, 14))
        msg = tk.StringVar(); b = main_button(m, t_('Upravit'), lambda: run()); b.pack(anchor='w'); l = wrap(tk.Label(m, textvariable=msg, font=F(12), bg=BG, fg=INK, anchor='w', justify='left')); l.pack(fill='x', pady=(12, 0))
        def redraw(what):                                                          # a change of the picture itself, computed by the video model
            b.config(state='disabled'); T_ = dict(text='', stop=False)
            def tell(x): D = T_.get('dl'); later(lambda: l.winfo_exists() and msg.set(x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else '')))
            def work():
                with LOCK:
                    try:
                        O = opened(p)
                        if not O['ours'] or O['info']['cizi']: raise No(t_('Měnit obraz jde jen u videí vytvořených v OpenOars.'))
                        if O['sec'] > 20: raise No(t_('Změnit obraz jde u videa dlouhého nejvýš 20 s. Nejdřív ho prosím zkrať.'))
                        fetch_models(EYES + needed(C), tell, T_); z = place(O, what, tell); N_ = repair(O, (0, 0, 1, 1), 0, O['sec'], 0, what, 'zmenit', False, 1, tell, z); names(**{y: '%s (%s)' % (names().get(n, n), what[:40]) for y in N_}); _m['mine'] = N_; _m['odhad'] = 4 * max(1, O['sec'] / 6); start(); later(lambda: page('work')); return
                    except No as x: bad = str(x)
                    except Exception as x: bad = t_('Chyba: ') + repr(x)[:200]
                    later(lambda: l.winfo_exists() and (msg.set(bad), b.config(state='normal')))
            threading.Thread(target=work, daemon=True).start()
        def run():
            ops, rest = upravy.parse(w.get('1.0', 'end'))
            if rest and ops: msg.set(t_('Změnu obrazu napiš prosím samostatně, bez střihu, titulku a zvuku: %s') % ', '.join(rest)[:150]); return
            if rest: return redraw(w.get('1.0', 'end').strip())
            if not ops: w.focus_set(); return
            if any(o[0] == 'title' and STOP.search(o[1]) for o in ops): msg.set(t_('Tohle téma program nedělá, zkus prosím jiný text.')); return
            b.config(state='disabled'); msg.set(t_('Upravuji…')); new = 'uprava_' + time.strftime('%m%d_%H%M%S'); dst = os.path.join(OUT, new + '.mp4')
            def fin(bad):
                if not bad:
                    t = names().get(n, n); E_ = ' (' + t_('upraveno') + ')'; names(**{new: t if t.endswith(E_) else t + E_})
                    if l.winfo_exists(): page('done', dst)
                    else: strip('done', t_('Video je hotové.'), (t_('Ukázat'), lambda: page('done', dst)))
                elif l.winfo_exists(): msg.set(bad); b.config(state='normal')
            def work():
                try: upravy.edit(p, dst, ops, new); bad = ''
                except ValueError as x: bad = t_('Z videa by skoro nic nezbylo. Oprav prosím začátek a konec.') if str(x) == 'kratke' else t_('Na titulek jsem v počítači nenašel písmo.') if str(x) == 'pismo' else t_('Chyba: ') + repr(x)[:200]
                except Exception as x: bad = t_('Chyba: ') + repr(x)[:200]
                later(fin, bad)
            threading.Thread(target=work, daemon=True).start()
        w.focus_set(); R._te = dict(w=w, run=run, msg=msg)
    PAGES = dict(new=p_new, work=p_work, done=p_done, fail=p_fail, mine=p_mine, join=p_join, set=p_set, help=p_help, rules=p_rules, edit=p_edit, who=p_who); R._api = dict(S=S, cur=cur, page=page, go=go, flip=flip, editor=editor, tell_us=tell_us, strip=strip, todo=todo, ask=ask_next, offer=offer, stop_it=stop_it, busy=busy)
    if not _m.get('prep'): [os.remove(os.path.join(IN, x)) for x in os.listdir(IN) if x.endswith('.tmp')]   # left by an interrupted preparation
    done_jobs(); I_ = pending()
    if I_ and not alive() and not starting(): strip('old', t_('Minule se nedodělalo video: %s') % names().get(I_[0], I_[0])[:60], (t_('Pokračovat'), lambda: (_m.update(mine=I_), start(), page('work'))), (t_('Zahodit'), lambda: threading.Thread(target=cancel, args=(I_,), daemon=True).start()))
    R.protocol('WM_DELETE_WINDOW', bye); page(_m.pop('page', 'new')); R.after(1500, tick); wt = threading.Thread(target=watch_, daemon=True); wt.start(); import gc; gc.disable()   # parts of the window may only be thrown away by the main thread, otherwise Tk crashes
    def sweep(): gc.collect(); R.after(20000, sweep)
    R.after(20000, sweep)
    if REPO and setting().get('kontrola', True) and not _m.get('upd'): _m['upd'] = True; R.after(2000, upd, True)
    R.mainloop(); R._end = True; wt.join(5)
    return getattr(R, '_again', False)
if __name__ == '__main__' and '--encode' in sys.argv: encode_here(sys.argv[-1]); sys.exit()
def single():                                                                      # a second start only brings the first window to the front
    s = socket.socket()
    for k in range(40 if '--po' in sys.argv else 1):                               # after an update the old window needs a moment to go away
        try: s.bind(('127.0.0.1', PORT + 1)); s.listen(2); break
        except OSError: time.sleep(.25)
    else:
        try: socket.create_connection(('127.0.0.1', PORT + 1), 2).close(); return None
        except OSError: return s
    def ear():
        while True:
            try: s.accept()[0].close(); _m['front'] = True
            except OSError: return
    threading.Thread(target=ear, daemon=True).start(); return s
if __name__ == '__main__':
    _one = single()
    if not _one: sys.exit()
    setting(jazyk=UI)
    while gui(): import gc; gc.collect()
