# OpenOars window: picture + description in seven languages -> job for worker.py. Everything runs on this computer, nothing is uploaded.
import os, sys, json, time, io, re, zipfile, threading, hashlib, socket, mmap, struct, warnings
warnings.filterwarnings('ignore')
if sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, 'w')              # started without a console
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
os.environ.setdefault('HF_HOME', os.path.join(HERE, 'modely')); os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1'); os.environ.setdefault('HF_HUB_DISABLE_XET', '1')   # plain downloads: they report every piece and can be cancelled
IN, OUT = [os.path.join(ROOT, x) for x in ('ulohy', 'hotovo')]
for d in (IN, OUT): os.makedirs(d, exist_ok=True)
PORT = 47831
VERSION = '0.3.1'; REPO = 'machr458-source/openoars'                                 # where the update button looks for a new version
SET = os.path.join(HERE, 'nastaveni.json')
def setting(**k):
    try: d = json.load(open(SET, encoding='utf-8'))
    except Exception: d = {}
    if k: d.update(k); json.dump(d, open(SET, 'w', encoding='utf-8'))
    return d
def system_lang():                                                                 # first start: the language of Windows; Czech and Slovak get Czech, everybody else English
    try:
        import ctypes; return {0x05: 'cs', 0x1b: 'cs', 0x07: 'de', 0x15: 'pl', 0x0a: 'es', 0x0c: 'fr'}.get(ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff, 'en')
    except Exception: return {'sk': 'cs'}.get(os.environ.get('LANG', '')[:2], os.environ.get('LANG', '')[:2]) if os.environ.get('LANG', '')[:2] in ('cs', 'sk', 'de', 'pl', 'es', 'fr') else 'en'
UI = setting().get('jazyk') or system_lang()
try: TX = json.load(open(os.path.join(HERE, 'jazyky.json'), encoding='utf-8'))         # translations of the window; key = Czech text
except Exception: TX = {}
def t_(x): return TX.get(UI, {}).get(x, x)
STOP = re.compile(r'\b(nah[áaéeýyoiuů]\w*|sex\w*|porn\w*|erot\w*|svl[ée]k\w*|svl[ée]ka\w*|prsa|ňadr\w*|nud\w*|naked|topless|undress\w*|breast\w*|nipple\w*|genital\w*|lingerie)\b', re.I)
class No(Exception): pass
class Cancel(Exception): pass
_m = {}
def english(text):
    text = re.sub(r'\bscreen(ov\w*)?\s+(rolet\w*)', r'venkovní látkové \2', text, flags=re.I)   # words the translation does not know
    if lang(text) == 'en': return text.strip()
    from transformers import MarianMTModel, MarianTokenizer
    l = lang(text); rev = {'cs': 'refs/pr/1', 'de': 'refs/pr/6', 'pl': 'refs/pr/1', 'es': 'refs/pr/2', 'fr': 'main', 'sk': 'refs/pr/1'}[l]
    if 'mt' + l not in _m: n = f'Helsinki-NLP/opus-mt-{l}-en'; k = dict(revision=rev); _m['mt' + l] = (MarianTokenizer.from_pretrained(n, **k), MarianMTModel.from_pretrained(n, use_safetensors=True, **k))
    t, m = _m['mt' + l]; s = [x.strip() for x in re.split(r'(?<=[.!?])\s+|\n+', text) if x.strip()]
    return ' '.join(t.batch_decode(m.generate(**t(s, return_tensors='pt', padding=True), max_new_tokens=200, num_beams=4), skip_special_tokens=True))
def st_map(p):
    import torch
    T = {'BF16': torch.bfloat16, 'F16': torch.float16, 'F32': torch.float32}; f = open(p, 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    n = struct.unpack('<Q', m[:8])[0]; h = json.loads(m[8:8 + n]); h.pop('__metadata__', None); o = {}
    for k, v in h.items():
        a, b = v['data_offsets']; d = T[v['dtype']]; o[k] = torch.frombuffer(m, dtype=d, count=(b - a) // torch.empty(0, dtype=d).element_size(), offset=8 + n + a).reshape(v['shape'])
    return o
def encode(texts, say=lambda s: None):                                             # all texts at once in a process of its own, so the card is free again afterwards -> [(embedding, mask)]
    import subprocess, tempfile, shutil; from safetensors.torch import load_file
    d = tempfile.mkdtemp(); py = os.path.join(os.path.dirname(sys.executable), 'python.exe') if os.name == 'nt' else sys.executable; log = []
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
def encode_here(d):                                                                # the text model has 9.5 GB: its pieces visit the card one after another; without a free card the processor counts in float32 (bf16 is terribly slow on common processors)
    import torch; from transformers import T5Config, T5EncoderModel, T5Tokenizer; from huggingface_hub import hf_hub_download; from safetensors.torch import save_file
    texts = json.load(open(os.path.join(d, 'in.json'), encoding='utf-8')); R = 'city96/t5-v1_1-xxl-encoder-bf16'; w = hf_hub_download(R, 'model.safetensors'); c = T5Config.from_json_file(hf_hub_download(R, 'config.json'))
    with torch.device('meta'): m = T5EncoderModel(c)
    sd = st_map(w); sd.setdefault('encoder.embed_tokens.weight', sd['shared.weight']); m.load_state_dict(sd, strict=False, assign=True); m.eval().requires_grad_(False)
    tk = T5Tokenizer.from_pretrained('Lightricks/LTX-Video', subfolder='tokenizer'); t = tk(texts, padding='max_length', max_length=256, truncation=True, return_tensors='pt'); B = m.encoder.block; n_ = -(-len(texts) // 8); done = [0]
    def run(dev, dt):
        H = []; mv = lambda x: x.to(dev, dt if x.is_floating_point() else None) if torch.is_tensor(x) else x; done[0] = 0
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
    if 'od' not in _m: n = 'hustvl/yolos-small'; _m['od'] = (YolosImageProcessor.from_pretrained(n), YolosForObjectDetection.from_pretrained(n, use_safetensors=True))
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
QUAL = {'Rychlý náhled (896 × 512)': (448, 256, .45), 'Střední (1088 × 640)': (544, 320, .7), 'Nejlepší (1344 × 768)': (672, 384, 1.), 'Full HD (1920 × 1080, zvětšené)': (672, 384, 1.05)}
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
def speak(text, voice, say=lambda s: None, scene='', got=None, mine={}, seen=None):  # Piper: Czech speech, runs on the processor
    import subprocess, tempfile, wave, imageio_ffmpeg
    try: from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:
        if os.name == 'nt' and not _m.get('inst'):
            _m['inst'] = True; say(t_('Instaluji hlas Piper (jen poprvé)…'))
            subprocess.run([os.path.join(HERE, 'uv.exe'), 'pip', 'install', '--python', sys.executable, 'piper-tts==1.9.2'], check=True, env=dict(os.environ, UV_CACHE_DIR=os.path.join(HERE, 'cache'), UV_LINK_MODE='copy'), creationflags=0x08000000)
            import importlib; importlib.invalidate_caches()
        from piper_tts import PiperVoice, SynthesisConfig
    from huggingface_hub import hf_hub_download
    ff = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y']; nw = dict(check=True, creationflags=0x08000000 if os.name == 'nt' else 0); d = tempfile.mkdtemp(); P = []
    for i, (t, v) in enumerate(cast(text, scene, voice, mine, seen)):
        if got is not None: got.append(t_(v.split('@')[0]) + (' ' + v.split('@')[1].upper() if '@' in v else ''))
        n, speed, pitch = VOICES[v.split('@')[0]]; t = english(t) if n.startswith('en') and CZ.search(t) else t
        sp_ = 0
        if '@' in v: f_ = n == 'k'; l = v.split('@')[1]; speed = speed if f_ else speed / .82; sp_ = int(f_ and l == 'es'); n, R_ = l + n, LV[l][f_]
        else: R_ = BASE[n]
        if n not in _m: say(t_('Načítám hlas ') + t_(v.split('@')[0]) + '…'); R, b = R_; c = hf_hub_download(R, b + '.json'); _m[n] = PiperVoice.load(hf_hub_download(R, b), config_path=c)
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
        (r'(pt[áa]k|rac(ek|k)|orel|orl|vr[áa]n|\bbirds?\b|gull|eagle|crow|vogel|m[öo]we|adler|p[áa]jaro|gaviota|oiseau|mouette|ptak|mewa).{0,40}(nese|dr[žz][íi]|carr|holds|tr[äa]gt|lleva|porte|niesie)', 'Co pták nese, ať je malé a tuhé. Velký kus se zkroutí.')]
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
        for k, b in enumerate(B): o.append(dict(text=b, img=x.get('img') if k == 0 else None, end=x.get('end') if k == len(B) - 1 else None, sec=max(2, x['sec'] / len(B)) if x['sec'] else guess(b), join=bool(x.get('join')) and k == 0 and not x.get('img')))
    if o: o[0]['join'] = False
    return o
def plan(S):                                                                       # -> lines, frames of every part, which line it uses, parts that start with a cut, {part: scene whose picture starts it}, the same for the end
    lines, parts, which, cuts, shots, ends = [], [], [], [], {}, {}
    for n, x in enumerate(S):
        b = [y.strip() for y in x['text'].split('\n') if len(y.strip()) > 2] or ['']; q = min(LONG, x['sec']) + (9 / 15 if x['join'] else 0); s = split(q); s = s if len(s) >= len(b) else split(4.5 * len(b))
        if not x['join']: cuts.append(len(parts))
        if x['img']: shots[len(parts)] = n
        which += [len(lines) + i * len(b) // len(s) for i in range(len(s))]; parts += s; lines += b
        if x['end']: ends[len(parts) - 1] = n
    return lines, parts, which, cuts, shots, ends
def make(S, common, tries, tall, say, speech='', voice=AUTO, sounds='', tune=False, style='', quality='Nejlepší (1344 × 768)'):
    from PIL import Image, ImageOps
    from safetensors.torch import save
    S = scenes_of(S); text = '\n'.join(x['text'] for x in S); common = common.strip() if len(S) > 1 else ''; png = {}
    for n, x in enumerate(S):
        if len(x['text']) < 8: raise No((t_('Scéna %d') % (n + 1) + ': ' if len(S) > 1 else '') + t_('Napiš prosím aspoň jednu větu, co se má stát.'))
    if sum(x['sec'] for x in S) > 180.5: raise No(t_('Video může mít nejvýš 3 minuty. Zkrať prosím některé scény.'))
    w, h = QUAL[quality][:2]; w, h = (h, w) if tall else (w, h)
    for n, x, side in ((n, x, side) for n, x in enumerate(S) for side in ('img', 'end') if x[side]):
        say(t_('Kontroluji obrázek…')); im = ImageOps.exif_transpose(Image.open(x[side])).convert('RGB')
        if has_person(im): raise No((t_('Scéna %d') % (n + 1) + ': ' if len(S) > 1 else '') + t_('Na obrázku je člověk. Tenhle program umí rozhýbat jen obrázky bez lidí (krajina, zvíře, auto, věc).'))
        b = io.BytesIO(); ImageOps.fit(im, (2 * w, 2 * h), Image.LANCZOS).save(b, 'PNG'); png[side + str(n)] = b.getvalue()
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
    say(t_('Překládám popis…')); lines, parts, which, cuts, shots, ends = plan(S); ce = english(common) if common else ''; ens = {x: english(x) for x in dict.fromkeys(lines)}; en = ' '.join(ens.values()) + (' ' + ce if ce else '')
    if STOP.search(text + ' ' + common) or STOP.search(en) or style and (STOP.search(style) or STOP.search(english(style))): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
    mu = music(text, en, tune, style); enc = encode([x.rstrip('. ') + '. ' + calm(x) + (ce.rstrip('. ') + '. ' if ce else '') + 'Cinematic film, realistic natural motion, high detail.' for x in ens.values()], say); at = [list(ens).index(lines[i]) for i in which]
    fps = 15; tag = 'vlastni_' + time.strftime('%m%d_%H%M%S'); J = []
    tmp = os.path.join(IN, tag + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as Z:
        for n, b in png.items(): Z.writestr(n + '.png', b)
        [Z.writestr('a%d.emb' % i, save({'e': e, 'm': m})) for i, (e, m) in enumerate(enc)]
        if wav: Z.write(wav, 'a.wav')
        for i in range(tries): J.append(dict(id=f'{tag}_{i + 1}', shots={str(k): 'img%d.png' % n for k, n in shots.items()}, ends={str(k): 'end%d.png' % n for k, n in ends.items()}, emb=['a%d.emb' % i for i in at], frames=parts[0], parts=parts, cuts=cuts, hd=quality.startswith('Full'), fps=fps, seed=int(time.time()) % 100000 + i, w=w, h=h, smooth=True, vol=vol, **({'voice': 'a.wav'} if wav else {}), **({'sfx': en, 'sfxm': sounds} if sounds else {}), **({'music': mu} if mu else {})))
        Z.writestr('ulohy.json', json.dumps(J))
    for j in J: source(j['id'], koren=j['id'], popis=text.strip(), rec=speech.strip(), hlasy=seen, hudba=style or (mu and next((x.strip() for x in re.split(r'(?<=[.!?])\s+|\n+', text) if MUS.search(x)), '')) or '', zvuky=text.strip() if sounds else '', druh=sounds, uvest=used if wav else [], vol=vol)
    credit(tag, used if wav else [], [t_('POZOR: zvuky (MMAudio) jsou jen pro nekomerční použití.')] if sounds == 'mmaudio' else [])
    os.replace(tmp, os.path.join(IN, '00_' + tag + '.zip')); return en, [j['id'] + '.mp4' for j in J]
KINDS = ('hlas', 'hudba', 'ruchy'); SRC = os.path.join(HERE, 'zdroje'); LEARN = os.path.join(HERE, 'pouceni.json')
def source(name, **k):                                                             # what a video was made from: text, voices, volumes; speech, music and sounds are saved next to it by the worker
    d = os.path.join(SRC, name); f = os.path.join(d, 'info.json')
    if k: os.makedirs(d, exist_ok=True); json.dump(k, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return k
    try: return json.load(open(f, encoding='utf-8'))
    except Exception: return None
def learnt(): return lessons() if setting().get('ucit', True) else dict(hlasitost={}, hlasy={}, zmeny=[])   # switched off = everything as by default; what was learnt is kept
def lessons(d=None):                                                               # the personal "skill" of this user; stays on this computer, a readable file
    if d is not None: json.dump(d, open(LEARN + '.x', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(LEARN + '.x', LEARN); return d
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
    if not ours_ and snd: tr = {'puvodni': p}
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
    elif style != i['hudba'] or not has['hudba'] or again: tr.pop('hudba', None); job['music'] = music('', '', True, style)
    if not sounds: tr.pop('ruchy', None)
    elif sounds != i['zvuky'] or not has['ruchy']: tr.pop('ruchy', None); job.update(sfx=english(sounds), sfxm='moss')
    whole = od < .05 and do > O['sec'] - .05; root = i['koren'] if O['ours'] else 'video'; name = re.sub(r'_[uo]\d+(_\d)?$', '', O['name'] or 'video') + '_u' + time.strftime('%m%d%H%M%S')
    if whole and not wav and not job and tr == O['tr'] and all(vol.get(k, 100) == i['vol'].get(k, 100) for k in tr): raise No(t_('Nic jsi nezměnil.'))
    job.update(id=name, seed=randrange(100000), vol=vol, edit=dict(src=os.path.abspath(O['path']), od=od, do=do, copy=bool(whole and O['ours']), keep=tr)); tmp = os.path.join(IN, name + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as Z:
        if wav: Z.write(wav, 'a.wav'); job['voice'] = 'a.wav'
        Z.writestr('ulohy.json', json.dumps([job]))
    if O['ours'] or speech or style or sounds: source(name, koren=root if O['ours'] else name, popis=i['popis'], rec=speech, hlasy=seen, hudba=style, zvuky=sounds, druh=i['druh'] if 'ruchy' in tr else 'moss', uvest=used if wav else i['uvest'] if 'hlas' in tr else [], cizi=not O['ours'] or i['cizi'], vol=vol)
    credit(name, used if wav else i['uvest'] if 'hlas' in tr else [], [t_('POZOR: zvuky (MMAudio) jsou jen pro nekomerční použití.')] if 'ruchy' in tr and i['druh'] == 'mmaudio' else []); os.replace(tmp, os.path.join(IN, '10_' + name + '.zip'))
    return name, watch(root, i, dict(vol=vol, hlasy=seen, mel=has)) if O['ours'] and not i['cizi'] else []
def repair(O, box, od, do, at, what, again, hold, tries, say):                     # -> names of new videos with one place computed again
    from random import randrange; from safetensors.torch import save
    i = O['info']; do = min(do, O['sec']); od = max(0, od); x, y, w, h = box
    if not O['ours'] or i['cizi']: raise No(t_('Opravit místo jde jen u videí vytvořených v OpenOars.'))
    if len(what) < 8: raise No(t_('Napiš prosím, co na tom místě má být.'))
    if w < .05 or h < .05: raise No(t_('Označ prosím myší větší místo.'))
    if do - od < .5 or do - od > (5.9 if again else 20): raise No(t_('Vymyslet znovu jde nejvýš 5,9 s, zostřit nejvýš 20 s. Zkrať prosím úsek.'))
    say(t_('Překládám popis…')); en = english(what)
    if STOP.search(what) or STOP.search(en): raise No(t_('Tohle téma program nedělá, zkus prosím jiný text.'))
    mx, my = w * .15, h * .15; x, y, x2, y2 = max(0, x - mx), max(0, y - my), min(1, x + w + mx), min(1, y + h + my)   # some room around, so the whole movement fits in
    e, m = encode([en.rstrip('. ') + '. ' + calm(en) + 'Static camera, locked shot. Realistic natural motion, sharp fine detail.'], say)[0]
    base = re.sub(r'_[uo]\d+(_\d)?$', '', O['name']) + '_o' + time.strftime('%m%d%H%M%S'); J = []
    for k in range(tries): J.append(dict(id='%s_%d' % (base, k + 1), seed=randrange(100000), vol=i['vol'], fix=dict(box=[x, y, x2 - x, y2 - y], od=od, do=do, cele=od < .05 and do > O['sec'] - .05, vzor=min(at, O['sec'] - .1), znovu=again, drzet=hold), edit=dict(src=os.path.abspath(O['path']), od=0, do=O['sec'], copy=True, keep=O['tr'])))
    tmp = os.path.join(IN, base + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as Z: Z.writestr('a0.emb', save({'e': e, 'm': m})); Z.writestr('ulohy.json', json.dumps(J))
    for j in J: source(j['id'], **i)
    credit(base, i['uvest'] if 'hlas' in O['tr'] else [], [t_('POZOR: zvuky (MMAudio) jsou jen pro nekomerční použití.')] if i['druh'] == 'mmaudio' and 'ruchy' in O['tr'] else [])
    os.replace(tmp, os.path.join(IN, '10_' + base + '.zip')); return [j['id'] for j in J]
def credit(name, used, more=()):                                                   # some voices ask for a mention of the author
    note = [c for x, c in CREDITS.items() if any(t_(n) + ' ' + x[:2].upper() in used for n, v in VOICES.items() if v[0] == 'k')] + ([CREDIT] if any(v[0] == 'k' and t_(n) in used for n, v in VOICES.items()) else []) + list(more)
    if note: open(os.path.join(OUT, name + ' - ' + t_('co uvest') + '.txt'), 'w', encoding='utf-8').write('\n'.join(note) + '\n')
def alive():
    try: socket.create_connection(('127.0.0.1', PORT), .3).close(); return True
    except OSError: return False
def start():
    if alive() or _m.get('bg') and _m['bg'].poll() is None: return                 # running, or still loading
    import subprocess; nt = os.name == 'nt'; py = os.path.join(HERE, 'env', 'Scripts', 'python.exe') if nt else sys.executable; say = open(os.path.join(HERE, 'pozadi.txt'), 'w')
    _m['bg'] = subprocess.Popen([py, os.path.join(HERE, 'worker.py'), '--hlidac'], cwd=ROOT, **(dict(creationflags=0x08000000 | 0x200) if nt else dict(start_new_session=True)), stdin=subprocess.DEVNULL, stdout=say, stderr=say, env=dict(os.environ, PYTHONUTF8='1', HF_HOME=os.path.join(HERE, 'modely')))
def starting(): return bool(_m.get('bg')) and _m['bg'].poll() is None              # the background process was started and has not ended
def halt_all():                                                                    # stops the work even while it is still loading, and waits until it is really gone
    if alive(): stop()
    elif starting():
        try:
            import psutil; P = psutil.Process(_m['bg'].pid); [x.kill() for x in P.children(recursive=True) + [P]]
        except Exception: _m['bg'].kill()
    for _ in range(40):
        if not alive() and not starting(): break
        time.sleep(.25)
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
def loaded():                                                                      # size of everything downloaded so far: tells the window that a download is moving
    n = 0
    for d, _, fs in os.walk(os.environ['HF_HOME']):
        for f in fs:
            p = os.path.join(d, f)
            try: n += 0 if os.path.islink(p) else os.path.getsize(p)
            except OSError: pass
    return n
def needed(c, tune=False, moss=False):                                             # -> [(place, files)] of the big models for this card; small ones (translation, voices) come by themselves
    v = c[1] * 1.0737 if c else 0; big = v > 10.5 and not os.environ.get('VR_TEST'); L = [('city96/t5-v1_1-xxl-encoder-bf16', ['model.safetensors', 'config.json']), ('Lightricks/LTX-Video', ['tokenizer/*'] + ([] if big else ['ltxv-2b-0.9.8-distilled.safetensors'])), ('Lightricks/ltxv-spatial-upscaler-0.9.7', ['latent_upsampler/*'])]
    if big: L += [('QuantStack/LTXV-13B-0.9.8-distilled-GGUF', ['LTXV-13B-0.9.8-distilled-%s.gguf' % ('Q8_0' if v > 22 else 'Q6_K' if v > 15 else 'Q4_K_S')]), ('Lightricks/LTX-Video-0.9.8-13B-distilled', ['transformer/config.json', 'vae/config.json', 'vae/diffusion_pytorch_model.safetensors'])]
    return L + ([('ACE-Step/acestep-v15-xl-turbo-diffusers', ['*'])] if tune else []) + ([('OpenMOSS-Team/MOSS-SoundEffect-v2.0', ['text_encoder/*', 'tokenizer/*', '*/config.json', 'transformer/*', 'vae/vae_128d_48k.pth'])] if moss else [])
def label(r): return t_('model pro hudbu') if 'ACE' in r else t_('model pro zvuky') if 'MOSS' in r else t_('model pro porozumění textu') if 't5' in r else t_('model pro video')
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
def fetch_models(L, tell, P_):                                                     # downloads what is missing and keeps P_['dl'] = [done, all, since, done at that time, next since, next done] for the window
    import fnmatch, shutil; from huggingface_hub import HfApi, try_to_load_from_cache
    L = missing(L)
    if not L: return
    tell(t_('Zjišťuji, co je potřeba stáhnout…')); todo = []; H = os.path.join(os.environ['HF_HOME'], 'hub')
    for r, p in L:
        d = os.path.join(H, 'models--' + r.replace('/', '--')); ref = os.path.join(d, 'refs', 'main'); c = open(ref).read().strip() if os.path.exists(ref) else None; i = HfApi().model_info(r, revision=c, files_metadata=True)
        for x in i.siblings:
            if not any(fnmatch.fnmatch(x.rfilename, q) for q in p) or isinstance(try_to_load_from_cache(r, x.rfilename), str): continue
            sha = getattr(x.lfs, 'sha256', None) if x.lfs else None; dst = os.path.join(d, 'snapshots', i.sha, *x.rfilename.split('/')); B = os.path.join(d, 'blobs'); old = sorted((os.path.join(B, f) for f in (os.listdir(B) if sha and os.path.isdir(B) else ()) if f.startswith(sha) and f.endswith('.incomplete')), key=os.path.getsize)
            if old and not os.path.exists(dst + '.part'):                          # a piece left by an older version is used, too
                try: os.makedirs(os.path.dirname(dst), exist_ok=True); os.replace(old[-1], dst + '.part')
                except OSError: pass
            todo.append((r, i.sha, ref, x.rfilename, x.size or 0, sha, dst))
    have = sum(os.path.getsize(x[6] + '.part') for x in todo if os.path.exists(x[6] + '.part')); D = [have, sum(x[4] for x in todo), time.time(), have, time.time(), have]; os.makedirs(H, exist_ok=True); free = shutil.disk_usage(H).free
    if D[1] - have > free - 2e9: raise No(t_('Na disku je málo místa: modely potřebují ještě %.0f GB a volných je jen %.0f GB.') % ((D[1] - have) / 1e9 + 2, free / 1e9))
    P_['dl'] = D; part = {x[6]: os.path.getsize(x[6] + '.part') if os.path.exists(x[6] + '.part') else 0 for x in todo}
    for r, c, ref, f, z, sha, dst in todo:
        def seen(n):
            part[dst] = n; D[0] = sum(part.values())
            if time.time() - D[4] > 15: D[2:4] = D[4:6]; D[4:6] = [time.time(), D[0]]
        os.makedirs(os.path.dirname(ref), exist_ok=True); os.path.exists(ref) or open(ref, 'w').write(c); pull('https://huggingface.co/%s/resolve/%s/%s' % (r, c, f), dst, z, sha, seen, tell, t_('Stahuji: ') + label(r) + '. ' + t_('Okno můžeš zavřít, příště to naváže.'))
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
def newest(): return re.search(rb"^VERSION = '([\d.]+)'", fetch(f'https://raw.githubusercontent.com/{REPO}/main/engine/vlastni.py', 2 << 20), re.M)[1].decode()
FILES = ('engine/vlastni.py', 'engine/worker.py', 'engine/jazyky.json', 'engine/requirements.txt', 'START.bat', 'start.sh', 'README.md', 'README.cs.md', 'LICENSE', 'LICENCES.md')   # only these and engine/zvuk/ are ever replaced; settings, models and videos stay
def install(v):                                                                    # everything is checked first, then swapped; the old files stay in engine/zaloha
    Z = zipfile.ZipFile(io.BytesIO(fetch(f'https://codeload.github.com/{REPO}/zip/refs/heads/main', 20 << 20))); top = Z.namelist()[0].split('/')[0] + '/'
    if Z.testzip(): raise ValueError('damaged download')
    rq = os.path.join(HERE, 'requirements.txt'); old = open(rq, 'rb').read() if os.path.exists(rq) else b''
    new = {n[len(top):]: Z.read(n) for n in Z.namelist() if not n.endswith('/') and '..' not in n and '\\' not in n and (n[len(top):] in FILES or n[len(top):].startswith('engine/zvuk/'))}
    for f in new:
        if f.endswith('.py'): compile(new[f], f, 'exec')
    json.loads(new[FILES[2]])
    if f"VERSION = '{v}'".encode() not in new[FILES[0]]: raise ValueError('damaged download')
    for f, d in new.items():
        p, q = [os.path.join(b, *f.split('/')) for b in (ROOT, os.path.join(HERE, 'zaloha'))]
        for x in (p, q): os.makedirs(os.path.dirname(x), exist_ok=True)
        if os.path.exists(p): open(q, 'wb').write(open(p, 'rb').read())
        open(p + '.new', 'wb').write(d); f.endswith('.sh') and os.chmod(p + '.new', 0o755); os.replace(p + '.new', p)
    uv = os.path.join(HERE, 'uv.exe' if os.name == 'nt' else 'uv')
    if new.get('engine/requirements.txt', old).split() != old.split() and os.path.exists(uv):   # the new version needs other libraries
        import subprocess; stop(); subprocess.run([uv, 'pip', 'install', '--python', sys.executable, '-r', rq], check=True, env=dict(os.environ, UV_CACHE_DIR=os.path.join(HERE, 'cache'), UV_LINK_MODE='copy'), creationflags=0x08000000 if os.name == 'nt' else 0)
def stop():
    try: c = socket.create_connection(('127.0.0.1', PORT), 1); c.sendall(b'STOP'); c.close()
    except OSError: pass
def card():                                                                        # -> name, GB of the NVIDIA card (None when there is none)
    import subprocess
    try:
        o = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=15, creationflags=0x08000000 if os.name == 'nt' else 0).stdout.strip().split('\n')
        n, m = max((x.rsplit(',', 1) for x in o if ',' in x), key=lambda x: float(x[1])); return n.strip(), float(m) / 1024
    except Exception: return None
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
    except Exception: pass
    return o
def advice(c):                                                                     # -> text for the window, recommended quality, minutes for one part in the best quality before anything is measured
    if not c: return t_('Nenašel jsem grafickou kartu NVIDIA. Video se na tomhle počítači spočítat nedá.'), 'Rychlý náhled (896 × 512)', 9
    n, g = c; k = list(QUAL)
    if g < 5.5: return t_('Karta %s má jen %d GB paměti, to na video nejspíš nestačí.') % (n, round(g)), k[0], 9
    big = g > 10.5; q = k[2] if big or g > 9 else k[1] if g > 7 else k[0]
    return t_('Karta: %s, %d GB  –  model %s, doporučená kvalita: %s') % (n, round(g), '13B' if big else '2B', t_(q)), q, 2.5 if big else 1.5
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
NAMES = os.path.join(HERE, 'nazvy.json')
def names(**k):                                                                    # titles of the videos for the list in the window, taken from the description
    try: d = json.load(open(NAMES, encoding='utf-8'))
    except Exception: d = {}
    if k: d = dict(list(d.items())[-200:], **k); json.dump(d, open(NAMES, 'w', encoding='utf-8'), ensure_ascii=False)
    return d
def finished(n):                                                                   # -> newest finished videos [(path, title, time)]
    d = names(); o = []
    for f in os.listdir(OUT):
        if f.endswith('.mp4') and f.count('.') == 1: p = os.path.join(OUT, f); o.append((os.path.getmtime(p), p, d.get(f[:-4], f[:-4])))
    return [(p, t, time.strftime('%H:%M' if time.strftime('%j%Y') == time.strftime('%j%Y', time.localtime(m)) else '%d.%m.', time.localtime(m))) for m, p, t in sorted(o, reverse=True)[:n]]
def pending():                                                                     # jobs without a result
    return [i for z in sorted(os.listdir(IN)) if z.endswith('.zip') for i in jobs(z) if not os.path.exists(os.path.join(OUT, i + '.mp4')) and not os.path.exists(os.path.join(OUT, i + '.mp4.chyba'))]
INK, SOFT, BG, SIDE, WHITE, HEAD, HEAD2, LINE, SEA, GO, GO2 = '#14282e', '#48626a', '#eef2f3', '#dde7e9', '#ffffff', '#0b111d', '#a9b6c6', '#6f8a91', '#1f6272', '#b8420f', '#96340a'
def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, font
    from PIL import Image, ImageTk
    LOCK = _m.setdefault('lock', threading.Lock())                                 # one preparation at a time, also after a cancelled one
    APP = 'OpenOars – AI Video Creator'
    if os.name == 'nt':                                                            # own icon on the taskbar instead of the one of Python
        try: import ctypes; ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('OpenOars.AIVideoCreator')
        except Exception: pass
    R = tk.Tk(className='openoars'); R.title(APP + ' ' + VERSION); R.configure(bg=BG)
    R.geometry('%dx%d' % (min(1180, R.winfo_screenwidth() - 20), min(780, R.winfo_screenheight() - 90))); R.minsize(900, 520)
    have = set(font.families(R)); FF = next((x for x in ('Segoe UI', 'Noto Sans', 'Ubuntu', 'Cantarell', 'Inter', 'Open Sans', 'DejaVu Sans') if x in have), 'TkDefaultFont')
    F = lambda size=11, *w: (FF, size, *w)
    S = ttk.Style(R); S.theme_use('clam'); R.option_add('*TCombobox*Listbox.font', F()); R.option_add('*TCombobox*Listbox.background', WHITE); R.option_add('*TCombobox*Listbox.foreground', INK)
    for x in ('TCombobox', 'TSpinbox'):
        S.configure(x, fieldbackground=WHITE, background=WHITE, foreground=INK, bordercolor=LINE, lightcolor=WHITE, darkcolor=WHITE, arrowcolor=INK, arrowsize=14, padding=6)
        S.map(x, fieldbackground=[('disabled', BG), ('readonly', WHITE)], foreground=[('disabled', LINE), ('readonly', INK)], selectbackground=[('readonly', WHITE)], selectforeground=[('readonly', INK)], bordercolor=[('focus', SEA)])
    S.configure('Horizontal.TScale', background=SEA, troughcolor=SIDE, bordercolor=SIDE, lightcolor=SEA, darkcolor=SEA, sliderlength=18); S.map('Horizontal.TScale', background=[('active', HEAD)])
    S.configure('Horizontal.TProgressbar', background=SEA, troughcolor=WHITE, bordercolor=SIDE, lightcolor=SEA, darkcolor=SEA, thickness=12)
    def text(p, s='', size=11, bold=False, fg=INK, **k): return tk.Label(p, text=s, font=F(size, 'bold') if bold else F(size), fg=fg, bg=p['bg'], anchor='w', justify='left', **k)
    def button(p, s, cmd, **k):
        k = {**dict(font=F(), fg=INK, bg=WHITE, activebackground=SIDE, activeforeground=INK, relief='flat', bd=0, highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA, padx=14, pady=6, cursor='hand2'), **k}
        if os.name == 'nt' and k['bg'] == p['bg']: k['bg'] = {WHITE: '#e6edef', HEAD: '#1c2a3b', SIDE: WHITE}.get(k['bg'], k['bg'])   # Windows draws no border around flat buttons
        return tk.Button(p, text=s, command=cmd, **k)
    def area(p, h, size=11): return tk.Text(p, height=h, width=10, wrap='word', font=F(size), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', bd=0, padx=10, pady=8, highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA, undo=True)
    def combo(p, var, vals, w): return ttk.Combobox(p, textvariable=var, values=vals, state='readonly', width=w, font=F(), height=14)
    def wrap(l): l.bind('<Configure>', lambda e: l.config(wraplength=max(120, e.width - 4))); return l
    def later(f, *a):                                                              # from a thread to the window; the window may be closed meanwhile
        try: R.after(0, f, *a)
        except (tk.TclError, RuntimeError): pass
    info = tk.StringVar(); say = lambda s: later(info.set, s); C = card(); ct, best, mins = advice(C)
    if not C or C[1] < 5.5: info.set(ct)
    # --- header and settings
    H = tk.Frame(R, bg=HEAD, padx=24, pady=6); H.pack(fill='x')
    try:
        ic = Image.open(os.path.join(HERE, 'zvuk', 'ikona.png')); R._l = [ImageTk.PhotoImage(ic), ImageTk.PhotoImage(ic.resize((44, 44), Image.LANCZOS))]; R.iconphoto(True, R._l[0]); tk.Label(H, image=R._l[1], bg=HEAD, bd=0).pack(side='left', padx=(0, 8))
        if os.name == 'nt': R.iconbitmap(default=os.path.join(HERE, 'zvuk', 'ikona.ico'))
    except Exception as x: print('ikona', repr(x))
    text(H, 'Open', 15, fg=WHITE, padx=0, bd=0).pack(side='left'); text(H, 'Oars', 15, True, '#35b6f2', padx=0, bd=0).pack(side='left'); text(H, 'AI Video Creator ' + VERSION, 10, fg=HEAD2).pack(side='left', padx=12)
    N = tk.Frame(R, bg=SIDE, padx=24, pady=10); B = tk.Frame(R, bg=BG); B.pack(fill='both', expand=True)
    def settings(): N.pack_forget() if N.winfo_ismapped() else N.pack(fill='x', before=B)
    button(H, t_('Nastavení'), settings, fg=WHITE, bg=HEAD, activebackground=SEA, activeforeground=WHITE, highlightbackground='#5d7f88', highlightcolor=WHITE).pack(side='right')
    adv = tk.BooleanVar(value=setting().get('rezim') == 'pokrocile'); mb = {}
    def mode(v):
        adv.set(v); setting(rezim='pokrocile' if v else 'standard'); [x.config(bg=SEA if k == v else HEAD) for k, x in mb.items()]; layout(); paint()
    mf = tk.Frame(H, bg=HEAD); mf.pack(side='right', padx=(0, 14))
    for v, n in ((False, t_('Standard')), (True, t_('Pokročilé'))): mb[v] = button(mf, n, lambda v=v: mode(v), fg=WHITE, bg=SEA if adv.get() == v else HEAD, activebackground=SEA, activeforeground=WHITE, highlightbackground='#5d7f88', highlightcolor=WHITE, font=F(10), padx=12); mb[v].pack(side='left')
    if C: text(H, '%s, %d GB' % (C[0].replace('NVIDIA ', '').replace('GeForce ', ''), round(C[1])), 10, fg=HEAD2).pack(side='right', padx=14)
    K = tk.Frame(R, bg='#cfe3d6', padx=24, pady=8); kt = text(K, '', 11); kt.pack(side='left'); todo = []                   # strip asking whether to remember something
    def ask_next():
        [x.destroy() for x in K.winfo_children()[1:]]; K.pack_forget()
        if not todo: return
        t, k, v = todo[0]; kt.config(text=(t_('%s děláš vždycky jinak hlasitě. Nastavit příště na %d %%?') % (kind(k), v)) if t == 'hlasitost' else t_('%s: má příště mluvit hlasem %s?') % (who(k), t_(v)))
        def answer(y): learn(t, k, v, y); todo.pop(0); known(); ask_next()
        button(K, t_('Ne'), lambda: answer(False), pady=4).pack(side='right'); button(K, t_('Ano, zapamatovat'), lambda: answer(True), pady=4, bg=HEAD, fg=WHITE, activebackground=SEA, activeforeground=WHITE).pack(side='right', padx=8); K.pack(fill='x', after=H)
    W = tk.Frame(R, bg='#f6d9a8', padx=24, pady=8); wt = text(W, '', 11); wt.pack(side='left')     # quiet strip offering a new version
    def update(v):
        W.pack_forget(); say(t_('Stahuji novou verzi…'))
        def w():
            try: install(v); say(t_('Nová verze je nainstalovaná.')); later(R.after, 800, restart)
            except Exception as x: say(t_('Aktualizace se nepovedla: ') + repr(x)[:200])
        threading.Thread(target=w, daemon=True).start()
    def offer(v):
        wt.config(text=t_('Je tu nová verze %s.') % v); [x.destroy() for x in W.winfo_children()[1:]]
        button(W, t_('Teď ne'), lambda: (setting(preskocit=v), W.pack_forget()), pady=4).pack(side='right'); button(W, t_('Aktualizovat'), lambda: update(v), pady=4, bg=HEAD, fg=WHITE, activebackground=SEA, activeforeground=WHITE).pack(side='right', padx=8); W.pack(fill='x', after=H)
    def upd(quiet=False):                                                          # quiet = the check at start: says nothing when there is no news or no internet
        if not quiet: say(t_('Hledám novou verzi…'))
        def w():
            try:
                v = newest()
                if num(v) > num(VERSION):
                    if not quiet: say('')
                    if not quiet or setting().get('preskocit') != v: later(offer, v)
                elif not quiet: say(t_('Máš nejnovější verzi (%s).') % VERSION)
            except Exception as x: quiet or say(t_('Kontrola se nepovedla: ') + repr(x)[:200])
        threading.Thread(target=w, daemon=True).start()
    def restart():
        import subprocess; draft(); stop(); subprocess.Popen([sys.executable, os.path.abspath(__file__)], cwd=ROOT); R.destroy()
    def change(l):
        global UI
        if l != UI: draft(); UI = l; setting(jazyk=l); R._again = True; R.destroy()
    LN = {'Čeština': 'cs', **{v.get('_name', k): k for k, v in TX.items()}}; lv = tk.StringVar(value=next((k for k, v in LN.items() if v == UI), 'English'))
    n1 = tk.Frame(N, bg=SIDE); n1.pack(fill='x'); text(n1, t_('Jazyk')).pack(side='left'); lc = combo(n1, lv, list(LN), 12); lc.pack(side='left', padx=10); lc.bind('<<ComboboxSelected>>', lambda e: change(LN[lv.get()]))
    if REPO: button(n1, t_('Zkontrolovat novou verzi'), upd).pack(side='left', padx=10)
    if REPO:
        au = tk.BooleanVar(value=setting().get('kontrola', True)); tk.Checkbutton(n1, text=t_('Kontrolovat při spuštění'), variable=au, command=lambda: setting(kontrola=au.get()), font=F(), bg=SIDE, fg=INK, activebackground=SIDE, activeforeground=INK, selectcolor=WHITE, highlightthickness=0, bd=0).pack(side='left', padx=6)
        if au.get() and not _m.get('upd'): _m['upd'] = True; R.after(2000, upd, True)
    text(N, ct, 10, fg=SOFT).pack(anchor='w', pady=(8, 0)); n2 = tk.Frame(N, bg=SIDE); n2.pack(fill='x', pady=(8, 0))
    def known():                                                                   # what was learnt, each thing can be forgotten
        [x.destroy() for x in n2.winfo_children()]; L_ = lessons(); I_ = [(t, k, v) for t in ('hlasitost', 'hlasy') for k, v in L_[t].items()]; lv_ = tk.BooleanVar(value=setting().get('ucit', True)); n2.v = lv_; tk.Checkbutton(n2, text=t_('Učit se z mých úprav'), variable=lv_, command=lambda: (setting(ucit=lv_.get()), known()), font=F(10), bg=SIDE, fg=INK, activebackground=SIDE, activeforeground=INK, selectcolor=WHITE, highlightthickness=0, bd=0).pack(side='left', padx=(0, 12))
        if not lv_.get(): text(n2, t_('vypnuto, vše jede ve výchozím nastavení'), 10, fg=SOFT).pack(side='left'); return
        text(n2, t_('Co jsem se naučil z tvých úprav') + ':', 10).pack(side='left')
        if not I_: text(n2, t_('zatím nic'), 10, fg=SOFT).pack(side='left', padx=6)
        for t, k, v in I_[:6]: button(n2, told(t, k, v) + '   ✕', lambda t=t, k=k: (forget(t, k), known()), font=F(10), padx=8, pady=3).pack(side='left', padx=4)
        if len(I_) > 6: text(n2, '+%d' % (len(I_) - 6), 10).pack(side='left')
    known()
    # --- right side: preview, progress, finished videos
    Q = tk.Frame(B, bg=SIDE, padx=24, pady=20, width=400); Q.pack(side='right', fill='y'); Q.pack_propagate(False); PW, PH = 352, 202
    empty = tk.PhotoImage(width=PW, height=PH); empty.put('#c8d6d9', to=(0, 0, PW, PH)); big = tk.Label(Q, image=empty, text=t_('Tady uvidíš náhled, jakmile se začne počítat.'), compound='center', wraplength=280, font=F(), fg=INK, bg=SIDE, bd=0); big.pack()
    p1 = tk.Frame(Q, bg=SIDE); pt, pr = text(p1, '', 12, True), text(p1, '', 11); pt.pack(anchor='w', fill='x', pady=(12, 4)); wrap(pt); bar = ttk.Progressbar(p1, maximum=100); bar.pack(fill='x'); pr.pack(anchor='w', fill='x', pady=4); wrap(pr)
    def halt():
        if not alive(): R._next = False; start(); info.set(t_('Výpočet na pozadí se spouští.'))
        elif messagebox.askyesno(APP, t_('Zastavit výpočet? Fronta zůstane a příště se bude pokračovat.')): stop(); info.set(t_('Výpočet zastaven.'))
    hs = button(Q, '', halt); hd = tk.Frame(Q, bg=SIDE); hl = text(hd, '', 10); hl.pack(side='left')
    def clear():
        if not messagebox.askyesno(APP, t_('Smazat čekající videa z fronty?')): return
        try: cancel(pending())
        except Exception as x: info.set(t_('Chyba: ') + repr(x)[:200])
    button(hd, t_('Smazat'), clear, font=F(10), pady=3).pack(side='right')
    U = tk.Frame(Q, bg=SIDE); U.pack(side='bottom', fill='x', pady=(10, 0)); [U.columnconfigure(x, weight=1, uniform='u') for x in (0, 1)]; MT = {}
    for x, (k, n) in enumerate((('cpu', t_('Procesor')), ('gpu', t_('Karta')), ('ram', 'RAM'), ('vram', t_('Paměť karty')))):
        f = tk.Frame(U, bg=SIDE); f.grid(row=x // 2, column=x % 2, sticky='ew', padx=(0, 8) if x % 2 == 0 else (8, 0), pady=3); g = tk.Frame(f, bg=SIDE); g.pack(fill='x'); text(g, n, 9, fg=SOFT).pack(side='left'); l = text(g, '–', 9); l.pack(side='right'); y = tk.Canvas(f, height=5, width=10, bg=WHITE, highlightthickness=0, bd=0); y.pack(fill='x'); MT[k] = (l, y, y.create_rectangle(0, 0, 0, 5, fill=SEA, width=0))
    V = tk.Frame(Q, bg=SIDE); V.pack(side='bottom', fill='x'); v1 = tk.Frame(V, bg=SIDE); v1.pack(fill='x', pady=(0, 6)); text(v1, t_('Hotová videa'), 11, True).pack(side='left'); button(v1, t_('Otevřít složku'), lambda: reveal(OUT), pady=4).pack(side='right'); button(V, t_('Upravit jiné video'), lambda: other(), pady=4).pack(side='bottom', anchor='w', pady=(6, 0)); VL = tk.Frame(V, bg=SIDE); VL.pack(fill='x')
    def meters(o):
        for k, v, d in o: l, y, r = MT[k]; l.config(text=d if k in ('ram', 'vram') else '%d %%' % round(v) + ('  ' + d if d else '')); y.coords(r, 0, 0, y.winfo_width() * min(100, v) / 100, 5); y.itemconfig(r, fill=GO if v >= 95 and k in ('ram', 'vram') else SEA)   # memory nearly full = orange
    def watch_():
        o = grew = 0
        while not getattr(R, '_end', False):
            later(meters, usage())
            if getattr(R, '_b', False):                                            # only while something may be downloading
                n = loaded(); grew = time.time() if o and n > o + 10 ** 6 else grew; o = n; R._dl = (n / 1e9, time.time() - grew < 12)
            else: o = 0
            time.sleep(2)
    threading.Thread(target=watch_, daemon=True).start()
    def videos():
        L = finished(3)
        if L == getattr(R, '_v', None): return
        R._v = L; [x.destroy() for x in VL.winfo_children()]
        if not L: text(VL, t_('Zatím tu nic není.'), 10, fg=SOFT).pack(anchor='w')
        for p, t, w in L:
            r = tk.Frame(VL, bg=WHITE); r.pack(fill='x', pady=2); button(r, t_('Upravit'), lambda p=p: editor(p), font=F(10), fg=SEA, highlightbackground=WHITE, padx=8, pady=5).pack(side='right'); text(r, w, 10, fg=SOFT, padx=2).pack(side='right')
            button(r, t if len(t) < 22 else t[:20].rstrip() + '…', lambda p=p: reveal(p), anchor='w', highlightthickness=1, highlightbackground=WHITE, padx=8, pady=5).pack(side='left', fill='x', expand=True)
    # --- editing of a finished video
    def other():
        p = filedialog.askopenfilename(initialdir=setting().get('videa') or OUT, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
        if p: setting(videa=os.path.dirname(p)); editor(p)
    def editor(p):
        try: O = opened(p); im = frame(p, O['sec'] / 2, (230, 150))
        except No as x: messagebox.showinfo(APP, str(x)); return
        except Exception as x: messagebox.showinfo(APP, t_('Tohle video neumím otevřít.')); print(repr(x)); return
        i, tr = O['info'], O['tr']; E = tk.Toplevel(R, bg=BG); E.title(t_('Upravit video')); E.transient(R); E.geometry('760x%d' % min(740, R.winfo_screenheight() - 90)); E.minsize(620, 420)
        foot = tk.Frame(E, bg=BG, padx=20, pady=12); foot.pack(side='bottom', fill='x'); c = tk.Canvas(E, bg=BG, highlightthickness=0, bd=0); s_ = ttk.Scrollbar(E, command=c.yview); c.config(yscrollcommand=s_.set, yscrollincrement=30); s_.pack(side='right', fill='y'); c.pack(fill='both', expand=True)
        M = tk.Frame(c, bg=BG, padx=20, pady=16); mw = c.create_window(0, 0, window=M, anchor='nw'); c.bind('<Configure>', lambda e: c.itemconfig(mw, width=e.width)); M.bind('<Configure>', lambda e: c.config(scrollregion=(0, 0, 1, M.winfo_reqheight())))
        E._wheel = c; h = tk.Frame(M, bg=BG); h.pack(fill='x'); E._i = ImageTk.PhotoImage(im); tk.Label(h, image=E._i, bg=BG, bd=0).pack(side='left', padx=(0, 16)); h2 = tk.Frame(h, bg=BG); h2.pack(side='left', fill='both', expand=True)
        wrap(text(h2, names().get(os.path.basename(p)[:-4]) or os.path.basename(p), 13, True)).pack(fill='x'); wrap(text(h2, t_('Naše video. Z tvých úprav se můžu něco naučit.') if O['ours'] and not i['cizi'] else t_('Tohle video nevzniklo tady nebo k němu nemám podklady. Upravit jde, učit se z něj nebudu.'), 10, fg=SOFT)).pack(fill='x', pady=4)
        q = tk.Frame(h2, bg=BG); q.pack(anchor='w', pady=(4, 0)); a, b_ = tk.StringVar(value='0'), tk.StringVar(value='%.1f' % O['sec']); 
        for n, v in ((t_('Od (s)'), a), (t_('Do (s)'), b_)): text(q, n, 10).pack(side='left', padx=(0, 6)); ttk.Spinbox(q, from_=0, to=round(O['sec'], 1), increment=.5, textvariable=v, width=6, font=F()).pack(side='left', padx=(0, 14))
        vols = {}
        def box(t, k):
            f = tk.Frame(M, bg=WHITE, padx=14, pady=10); f.pack(fill='x', pady=(12, 0)); g = tk.Frame(f, bg=WHITE); g.pack(fill='x'); text(g, t, 11, True).pack(side='left'); vols[k] = tk.IntVar(value=i['vol'].get(k, 100))
            l = text(g, '%d %%' % vols[k].get(), 10, width=6); l.pack(side='right', padx=(8, 0)); ttk.Scale(g, from_=0, to=200, orient='horizontal', length=190, value=vols[k].get(), command=lambda x: (vols[k].set(round(float(x) / 5) * 5), l.config(text='%d %%' % vols[k].get()))).pack(side='right'); text(g, t_('Hlasitost'), 10, fg=SOFT).pack(side='right', padx=8); return f
        def line(f, v): x = tk.Entry(f, font=F(), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA); x.insert(0, v); x.pack(fill='x', pady=(6, 0), ipady=5); return x
        if 'puvodni' in tr: box(t_('Původní zvuk'), 'puvodni')
        f = box(t_('Řeč'), 'hlas'); sp2 = area(f, 2); sp2.insert('1.0', i['rec']); sp2.pack(fill='x', pady=(6, 0)); vr = tk.Frame(f, bg=WHITE); vr.pack(fill='x'); vs = {}; LV_ = [t_(AUTO)] + [t_(v) for v in (VOICES if UI == 'cs' else EN)]; made = [None]
        def people(*_):                                                            # one voice for every speaker found in the text
            N_ = list(dict.fromkeys(m[1].split(' (')[0].strip().lower() if m else '' for m in (re.match(r'([^:.!?]{2,24}):\s*(.+)', x.strip()) for x in sp2.get('1.0', 'end').split('\n') if x.strip())))[:6]
            if N_ == made[0]: return
            made[0] = N_; [x.destroy() for x in vr.winfo_children()]
            for n in N_: vs.setdefault(n, tk.StringVar(value=t_(i['hlasy'].get(n) or learnt()['hlasy'].get(n) or AUTO))); r = tk.Frame(vr, bg=WHITE); r.pack(fill='x', pady=(6, 0)); text(r, who(n) if n else t_('Hlas'), width=16).pack(side='left'); combo(r, vs[n], LV_, 26).pack(side='left')
        sp2.bind('<KeyRelease>', people); people()
        f = box(t_('Hudba'), 'hudba'); m2 = line(f, i['hudba'] or (t_('podle děje') if 'hudba' in tr else '')); i['hudba'] = m2.get(); again = tk.BooleanVar()
        if 'hudba' in tr: tk.Checkbutton(f, text=t_('Složit jinou melodii'), variable=again, font=F(10), bg=WHITE, fg=INK, activebackground=WHITE, activeforeground=INK, selectcolor=WHITE, highlightthickness=0, bd=0).pack(anchor='w', pady=(6, 0))
        f = box(t_('Zvuky'), 'ruchy'); z2 = line(f, i['zvuky']); wrap(text(f, t_('Prázdné políčko = bez zvuku. Obraz se nepočítá znovu, takže je úprava rychlá.'), 10, fg=SOFT)).pack(fill='x', pady=(6, 0))
        ei = tk.StringVar(); es = lambda s: later(ei.set, s)
        def save():
            try: od, do = [float(x.get().replace(',', '.')) for x in (a, b_)]
            except ValueError: ei.set(t_('Začátek a konec musí být čísla.')); return
            sb2.config(state='disabled'); do = O['sec'] if abs(do - O['sec']) < .06 else do; A = (sp2.get('1.0', 'end').strip(), {n: back(v.get(), VOICES) for n, v in vs.items() if n in (made[0] or []) and back(v.get(), VOICES) != AUTO}, m2.get().strip(), z2.get().strip(), {k: v.get() for k, v in vols.items()}, again.get())
            def done(n, Q_): E.destroy(); info.set(t_('Úprava zařazena. Původní video zůstává.')); todo.extend(x for x in Q_ if x not in todo); ask_next()
            def w():
                T_ = dict(text='', stop=False)
                def tell(x): T_['text'] = x; D = T_.get('dl'); es(x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else ''))
                try:
                    q_ = i['hudba'] != A[2] and A[2] or A[5], i['zvuky'] != A[3] and A[3]; fetch_models(needed(None, *q_)[3:], tell, T_); n, Q_ = change_video(O, od, do, *A, es); t = names().get(os.path.basename(p)[:-4], os.path.basename(p)[:-4]); E_ = ' (' + t_('upraveno') + ')'; names(**{n: t if t.endswith(E_) else t + E_}); _m['mine'] = [n]; start(); later(done, n, Q_)
                except No as x: es(str(x)); later(lambda: sb2.config(state='normal'))
                except Exception as x: es(t_('Chyba: ') + repr(x)[:200]); later(lambda: sb2.config(state='normal'))
            threading.Thread(target=w, daemon=True).start()
        sb2 = button(foot, t_('Uložit jako nové video'), save, font=F(12, 'bold'), fg=WHITE, bg=GO, activebackground=GO2, activeforeground=WHITE, disabledforeground='#f0d5c9', highlightbackground=GO, padx=22, pady=8); sb2.pack(side='left'); button(foot, t_('Přehrát'), lambda: reveal(p)).pack(side='left', padx=10); O['ours'] and not i['cizi'] and button(foot, t_('Opravit místo'), lambda: place(p, O, E)).pack(side='left'); wrap(tk.Label(foot, textvariable=ei, font=F(10), bg=BG, fg=INK, anchor='w', justify='left')).pack(side='left', fill='x', expand=True)
        E.bind('<Escape>', lambda e: E.destroy()); R._ed = dict(place=lambda: place(p, O, E), win=E, save=save, sp=sp2, vs=vs, mus=m2, snd=z2, vols=vols, a=a, b=b_, again=again, people=people, msg=ei)
    def place(p, O, E):
        X = tk.Toplevel(R, bg=BG, padx=20, pady=16); X.title(t_('Opravit místo')); X.transient(R); sh = R.winfo_screenheight(); im = frame(p, 0, (860, min(480, sh - 540))); CW, CH = im.size; S_ = dict(box=None, at=0., job=None, pic=None)
        wrap(text(X, t_('Najdi vteřinu, kde je místo v pořádku nebo aspoň dobře vidět, a myší ho označ.'), 11)).pack(fill='x', pady=(0, 8)); C_ = tk.Canvas(X, width=CW, height=CH, bg=SIDE, highlightthickness=0, cursor='crosshair'); C_.pack(anchor='w')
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
        C_.bind('<Button-1>', down); C_.bind('<B1-Motion>', move); text(X, t_('Co na tom místě má být'), 11, True).pack(anchor='w'); w_ = area(X, 2); w_.pack(fill='x', pady=(4, 8))
        md = tk.StringVar(value='zostrit'); ho = tk.BooleanVar(value=True); rk = dict(font=F(), bg=BG, fg=INK, activebackground=BG, activeforeground=INK, selectcolor=WHITE, highlightthickness=0, bd=0, anchor='w')
        for v, n in (('zostrit', t_('Zostřit detaily (tvar a pohyb zůstanou)')), ('znovu', t_('Vymyslet znovu podle tohoto snímku a popisu (nejvýš 5,9 s)'))): tk.Radiobutton(X, text=n, value=v, variable=md, **rk).pack(anchor='w')
        tk.Checkbutton(X, text=t_('Vrátit se na konci k tomuto snímku (drží tvar, vhodné pro klidné věci)'), variable=ho, **rk).pack(anchor='w', padx=(22, 0))
        q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=(8, 0)); a, b_, tn = tk.StringVar(value='0'), tk.StringVar(value='%.1f' % O['sec']), tk.StringVar(value='2')
        for n, v, m in ((t_('Od (s)'), a, O['sec']), (t_('Do (s)'), b_, O['sec']), (t_('Počet pokusů'), tn, 4)): text(q, n, 10).pack(side='left', padx=(0, 6)); ttk.Spinbox(q, from_=0 if m != 4 else 1, to=round(m, 1), increment=.5 if m != 4 else 1, textvariable=v, width=5, font=F()).pack(side='left', padx=(0, 14))
        ei = tk.StringVar(); q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=(12, 0))
        def run():
            try: od, do = [float(x.get().replace(',', '.')) for x in (a, b_)]; nt_ = min(4, max(1, int(tn.get())))
            except ValueError: ei.set(t_('Začátek a konec musí být čísla.')); return
            if not S_['box']: ei.set(t_('Označ prosím myší větší místo.')); return
            sb3.config(state='disabled'); T_ = dict(text='', stop=False); A = (S_['box'], od, do, S_['at'], w_.get('1.0', 'end').strip(), md.get() == 'znovu', ho.get(), nt_)
            def tell(x): T_['text'] = x; D = T_.get('dl'); later(ei.set, x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else ''))
            def done(): X.destroy(); E.destroy(); info.set(t_('Oprava zařazena. Původní video zůstává.')); R._next = False; show()
            def w():
                with LOCK:
                    try: fetch_models(needed(C), tell, T_); n = repair(O, *A, tell); t = names().get(os.path.basename(p)[:-4], os.path.basename(p)[:-4]); names(**{y: '%s (%s %d)' % (t, t_('oprava'), z + 1) for z, y in enumerate(n)}); _m['mine'] = n; start(); later(done)
                    except No as x: tell(str(x)); later(lambda: sb3.config(state='normal'))
                    except Exception as x: tell(t_('Chyba: ') + repr(x)[:200]); later(lambda: sb3.config(state='normal'))
            threading.Thread(target=w, daemon=True).start()
        sb3 = button(q, t_('Opravit'), run, font=F(12, 'bold'), fg=WHITE, bg=GO, activebackground=GO2, activeforeground=WHITE, disabledforeground='#f0d5c9', highlightbackground=GO, padx=22, pady=8); sb3.pack(side='left'); wrap(tk.Label(q, textvariable=ei, font=F(10), bg=BG, fg=INK, anchor='w', justify='left')).pack(side='left', fill='x', expand=True, padx=12)
        X.bind('<Escape>', lambda e: X.destroy()); X.lift(); X.focus_set(); R._pl = dict(win=X, S=S_, what=w_, run=run, down=down, move=move, md=md, msg=ei, a=a, b=b_, tn=tn, slide=slide)
    # --- left side: scrolls on small screens, the main button always stays visible
    L0 = tk.Frame(B, bg=BG); L0.pack(side='left', fill='both', expand=True); G = tk.Frame(L0, bg=BG, padx=24, pady=14); G.pack(side='bottom', fill='x')
    cv = tk.Canvas(L0, bg=BG, highlightthickness=0, bd=0); sb = ttk.Scrollbar(L0, command=cv.yview); cv.config(yscrollcommand=sb.set); cv.pack(side='left', fill='both', expand=True); L = tk.Frame(cv, bg=BG, padx=24, pady=18); lw = cv.create_window(0, 0, window=L, anchor='nw')
    def fit_(*_):
        cv.config(scrollregion=(0, 0, 1, L.winfo_reqheight())); need = L.winfo_reqheight() > cv.winfo_height() + 2
        if need and not sb.winfo_ismapped(): sb.pack(side='right', fill='y', before=cv)
        elif not need and sb.winfo_ismapped(): sb.pack_forget(); cv.yview_moveto(0)
    cv.bind('<Configure>', lambda e: (cv.itemconfig(lw, width=e.width), fit_())); L.bind('<Configure>', fit_)
    def wheel(e, d=0):
        top = getattr(e.widget, 'winfo_toplevel', lambda: R)(); ec = getattr(top, '_wheel', None)
        if ec: isinstance(e.widget, (tk.Text, ttk.Combobox, ttk.Spinbox)) or ec.yview_scroll(d or (-1 if e.delta > 0 else 1), 'units'); return
        if sb.winfo_ismapped() and str(e.widget).startswith(str(cv)) and not isinstance(e.widget, (tk.Text, ttk.Combobox, ttk.Spinbox)): cv.yview_scroll(d or (-1 if e.delta > 0 else 1), 'units')
    R.bind_all('<MouseWheel>', wheel); R.bind_all('<Button-4>', lambda e: wheel(e, -1)); R.bind_all('<Button-5>', lambda e: wheel(e, 1)); cv.config(yscrollincrement=30)
    text(L, t_('Co se má stát?'), 17, True).pack(anchor='w'); SB = tk.Frame(L, bg=BG); SB.pack(fill='x'); SC = []; more = tk.Frame(L, bg=BG); more.pack(fill='x', pady=(8, 0)); total = tk.StringVar(); CF = tk.Frame(L, bg=BG); cm = tk.StringVar()
    text(L, t_('Přidat k videu'), 11, True).pack(anchor='w', pady=(16, 6)); row = tk.Frame(L, bg=BG); row.pack(fill='x'); D = tk.Frame(L, bg=BG); D.pack(fill='x')
    on = {k: False for k in ('speech', 'music', 'sound')}
    KEYS = (('speech', t_('Řeč'), t_('nikdo nemluví'), t_('zapnuto')), ('music', t_('Hudba'), t_('bez hudby'), t_('zapnuto')), ('sound', t_('Zvuky'), t_('beze zvuků'), t_('zapnuto')))
    cards, panel = {}, {k: tk.Frame(D, bg=WHITE, padx=14, pady=12) for k in on}
    HELP = ((t_('Kamera'), (t_('Kamera se pomalu přibližuje.'), t_('Kamera krouží kolem.'), t_('Záběr z velké výšky.'), t_('Detail zblízka.'))), (t_('Světlo'), (t_('Západ slunce.'), t_('Ranní světlo.'), t_('Noc a měsíc.'), t_('Světlo svíček.'))), (t_('Počasí'), (t_('Fouká silný vítr.'), t_('Prší.'), t_('Padá sníh.'), t_('Je mlha.'))), (t_('Styl'), (t_('Jako z filmu.'), t_('Kreslená pohádka.'), t_('Starý film.'), t_('Hračky z plastelíny.'))))
    blank = tk.PhotoImage(width=128, height=74); blank.put('#dde7e9', to=(0, 0, 128, 74)); R._b = blank
    def pick(c, side='img'):
        p = filedialog.askopenfilename(initialdir=setting().get('obrazky') or os.path.expanduser('~'), filetypes=[(t_('Obrázky'), '*.jpg *.jpeg *.png *.webp *.bmp'), ('*', '*')])
        if p: setting(obrazky=os.path.dirname(p)); photo(c, p, side)
    def photo(c, p, side='img'):
        if p:
            try: from PIL import ImageOps; c['pic' + side] = ImageTk.PhotoImage(ImageOps.fit(ImageOps.exif_transpose(Image.open(p)).convert('RGB'), (128, 74)))
            except Exception as x: info.set(t_('Chyba: ') + repr(x)[:200]); return
        c[side] = p or None; w = c['pb' if side == 'img' else 'eb']; w.config(image=c['pic' + side] if p else blank, text='' if p else t_('+ Fotka')); layout()
    def scene(text_='', img=None, sec='', join=True, at=None, end=None):                      # one card: picture, text, helpers, length and how it follows the previous one
        c = dict(img=None, end=None, sec=tk.StringVar(value=str(sec)), join=tk.StringVar(value=t_('navazuje') if join else t_('střih'))); f = c['f'] = tk.Frame(SB, bg=WHITE, padx=12, pady=10); c['h'] = h = tk.Frame(f, bg=WHITE); c['n'] = text(h, '', 11, True); c['n'].pack(side='left')
        button(h, '✕', lambda: drop(c), font=F(10), padx=8, pady=2, highlightbackground=WHITE).pack(side='right'); button(h, '↑', lambda: up(c), font=F(10), padx=8, pady=2, highlightbackground=WHITE).pack(side='right')
        r = tk.Frame(f, bg=WHITE); r.pack(fill='x'); c['pb'] = tk.Button(r, image=blank, text=t_('+ Fotka'), compound='center', font=F(10), fg=INK, bg=WHITE, relief='flat', bd=0, padx=0, pady=0, highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA, cursor='hand2', command=lambda: pick(c)); c['pb'].pack(side='left', anchor='n', padx=(0, 10)); c['eb'] = tk.Button(r, image=blank, font=F(10), bg=WHITE, relief='flat', bd=0, padx=0, pady=0, highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA, cursor='hand2', command=lambda: pick(c, 'end')); c['tx'] = t = area(r, 3, 12); t.pack(side='left', fill='x', expand=True); t.insert('1.0', text_)
        g = c['g'] = tk.Frame(f, bg=WHITE); g.pack(fill='x', pady=(8, 0))
        for n, xs in HELP:
            m = tk.Menubutton(g, text='+ ' + n, font=F(10), fg=SEA, bg=WHITE, activebackground=SIDE, activeforeground=INK, relief='flat', padx=6, pady=3, cursor='hand2', takefocus=True); mm = tk.Menu(m, tearoff=0, font=F(), bg=WHITE, fg=INK, activebackground=SEA, activeforeground=WHITE); m.config(menu=mm); m.pack(side='left')
            for x in xs: mm.add_command(label=x, command=lambda x=x: put(c, x))
        c['g2'] = g2 = tk.Frame(f, bg=WHITE); g2.pack(fill='x'); lk = dict(font=F(10), padx=6, pady=3, highlightbackground=WHITE, fg=SEA); c['del'] = button(g2, '✕ ' + t_('Bez fotky'), lambda: photo(c, None), **lk); c['e0'] = button(g2, '+ ' + t_('Fotka na konci'), lambda: pick(c, 'end'), **lk); c['e1'] = button(g2, '✕ ' + t_('Fotka na konci'), lambda: photo(c, None, 'end'), **lk); c['tip'] = wrap(text(f, '', 10, fg='#8a4b00'))
        c['auto'] = text(g, 's', 10, fg=SOFT); c['auto'].pack(side='right'); ttk.Spinbox(g, from_=2, to=LONG, textvariable=c['sec'], width=4, font=F(10)).pack(side='right', padx=(6, 4)); text(g, t_('Délka'), 10).pack(side='right'); c['jc'] = combo(g, c['join'], [t_('navazuje'), t_('střih')], 9)
        c['sec'].trace_add('write', count); t.bind('<KeyRelease>', count); t.bind('<<Paste>>', lambda e: R.after(50, spread, c)); SC.insert(len(SC) if at is None else at, c)
        layout(); [photo(c, y, x) for x, y in (('img', img), ('end', end)) if y and os.path.exists(y)]
        return c
    def put(c, x): t = c['tx']; y = t.get('1.0', 'end').rstrip(); t.delete('1.0', 'end'); t.insert('1.0', (y + ('' if y[-1:] in '.!?…' else '.') + ' ' if y else '') + x); t.focus_set(); count()
    def spread(c):                                                                 # a pasted story with empty lines becomes several scenes
        if not adv.get(): return
        B = [b.strip() for b in re.split(r'\n\s*\n', c['tx'].get('1.0', 'end').strip()) if b.strip()]
        if len(B) < 2: return
        c['tx'].delete('1.0', 'end'); c['tx'].insert('1.0', B[0]); k = SC.index(c); [scene(b, None, '', False, k + 1 + n) for n, b in enumerate(B[1:36])]
    def drop(c):
        if len(SC) < 2: return
        SC.remove(c); c['f'].destroy(); layout()
    def up(c): k = SC.index(c); SC.remove(c); SC.insert(max(0, k - 1), c); layout()
    def layout():                                                                  # Standard shows one scene without details, the other scenes only wait for Pokročilé
        A_ = adv.get()
        for n, c in enumerate(SC):
            c['f'].pack_forget()
            if n and not A_: continue
            c['f'].pack(fill='x', pady=(8, 0)); c['n'].config(text=t_('Scéna %d') % (n + 1)); c['h'].pack(fill='x', pady=(0, 6), before=c['h'].master.winfo_children()[1]) if A_ and len(SC) > 1 else c['h'].pack_forget()
            c['g'].pack(fill='x', pady=(8, 0), before=c['g2']) if A_ else c['g'].pack_forget(); c['jc'].pack(side='right', padx=(6, 6)) if n and not c['img'] else c['jc'].pack_forget(); [c[x].pack_forget() for x in ('del', 'e0', 'e1', 'eb')]; c['img'] and c['del'].pack(side='left'); A_ and c['e1' if c['end'] else 'e0'].pack(side='left')
            if A_ and c['end']: c['eb'].pack(side='right', anchor='n', padx=(10, 0), before=c['tx'])
            c['g2'].config(height=1)
        more.pack(fill='x', pady=(8, 0), after=SB) if A_ else more.pack_forget(); CF.pack(fill='x', pady=(10, 0), after=more) if A_ and len(SC) > 1 else CF.pack_forget(); [x.grid() if A_ else x.grid_remove() for x in OF]; [x.master.columnconfigure(k, weight=w if A_ else 0) for x, k, w in zip(OF, (0, 2), (5, 2))]; count()
    OF = []                                                                        # quality and attempts: only in Pokročilé
    def best_(): return back(ql.get(), QUAL) if adv.get() else best
    def tries_(): return min(4, max(1, tr.get())) if adv.get() else 1
    def read(all_=False):
        S_ = [dict(text=c['tx'].get('1.0', 'end').strip(), img=c['img'], end=c['end'], sec=min(LONG, max(2, float(c['sec'].get().replace(',', '.')))) if c['sec'].get().strip() else None, join=c['join'].get() == t_('navazuje') and not c['img']) for c in SC]
        return S_ if all_ or adv.get() else [dict(S_[0], end=None, sec=None)]
    def draft():                                                                   # the unfinished story survives a change of language, an update and closing the window
        try: setting(koncept=dict(sceny=read(True), spolecne=cm.get(), rec=sp.get('1.0', 'end').strip()))
        except Exception: pass
    button(more, '+ ' + t_('Přidat scénu'), lambda: (scene()['tx'].focus_set(), R.after(80, lambda: cv.yview_moveto(max(0, (SC[-1]['f'].winfo_y() + SB.winfo_y() - 60) / max(1, L.winfo_reqheight())))))).pack(side='left'); tk.Label(more, textvariable=total, font=F(10), fg=SOFT, bg=BG).pack(side='left', padx=12)
    text(CF, t_('Co mají scény společné (hrdina, místo, styl)'), 10).pack(anchor='w', pady=(0, 4)); tk.Entry(CF, textvariable=cm, font=F(), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA).pack(fill='x', ipady=5); wrap(text(CF, t_('Připíše se ke každé scéně, aby si byly podobné. Dlouhé video potřebuje víc scén, nejlépe každou s vlastní fotkou.'), 10, fg=SOFT)).pack(fill='x', pady=(4, 0))
    def flip(k):
        on[k] = not on[k]
        paint()
        if on[k] and k != 'speech': info.set(t_('Poprvé se stáhne ještě asi 11 GB. Když chceš jen vyzkoušet video, nech to vypnuté.') if missing(needed(None, k == 'music', k == 'sound')[3:]) else '')
        if on[k] and k == 'speech': sp.focus_set()
    def paint():
        for k, n, off, yes in KEYS:
            a = on[k]; cards[k].config(text=n + '\n' + (yes if a else off), bg=SEA if a else WHITE, fg=WHITE if a else INK, activebackground=SEA if a else SIDE, activeforeground=WHITE if a else INK, highlightbackground=SEA if a else LINE); panel[k].pack_forget()
        for k in on:
            if on[k] and (adv.get() or k == 'speech'): panel[k].pack(fill='x', pady=(8, 0))
        vq.pack(fill='x', pady=(8, 0)) if adv.get() else vq.pack_forget()
        D.config(height=1); count()
    for i, (k, *_) in enumerate(KEYS): cards[k] = button(row, '', lambda k=k: flip(k), anchor='w', justify='left', pady=8, padx=12); cards[k].grid(row=0, column=i, sticky='nsew', padx=(0 if i == 0 else 4, 0 if i == 2 else 4)); row.columnconfigure(i, weight=1, uniform='x')
    P = panel['speech']; text(P, t_('Co má zaznít'), 11, True).pack(anchor='w'); sp = area(P, 2); sp.pack(fill='x', pady=6); wrap(text(P, t_('Rozhovor: každou větu na nový řádek, třeba  Babička: Pojďte jíst!'), 10, fg=SOFT)).pack(anchor='w', fill='x')
    vq = q = tk.Frame(P, bg=WHITE); q.pack(fill='x', pady=(8, 0)); vo = tk.StringVar(value=t_(AUTO)); text(q, t_('Hlas')).pack(side='left'); combo(q, vo, [t_(AUTO)] + [t_(v) for v in (VOICES if UI == 'cs' else EN)], 24).pack(side='left', padx=10)
    def hear():
        t, v, sc = sp.get('1.0', 'end').strip(), back(vo.get(), VOICES), '\n'.join(c['tx'].get('1.0', 'end').strip() for c in SC); hb.config(state='disabled')
        def w():
            try:
                if t: g = []; o, d = speak(t, v, say, sc, g, learnt()['hlasy']); say(t_('Řeč trvá %.1f s. Mluví: %s') % (d, ', '.join(dict.fromkeys(g)))); play(o)
                else: say(t_('Nejdřív napiš, co má zaznít.'))
            except Exception as x: say(t_('Chyba hlasu: ') + repr(x)[:250])
            later(lambda: hb.config(state='normal'))
        threading.Thread(target=w, daemon=True).start()
    hb = button(q, t_('Poslechnout'), hear); hb.pack(side='left')
    P = panel['music']; text(P, t_('Jaká hudba má hrát'), 11, True).pack(anchor='w'); mu = tk.StringVar(); tk.Entry(P, textvariable=mu, font=F(), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA).pack(fill='x', pady=6, ipady=6); text(P, t_('Nech prázdné a vybere se podle děje.'), 10, fg=SOFT).pack(anchor='w')
    SN = {t_('Podle popisu'): 'moss', t_('Podle obrazu (jen nekomerčně)'): 'mmaudio'}; P = panel['sound']; snd = tk.StringVar(value=list(SN)[0]); text(P, t_('Zvuky vymyslet'), 11, True).pack(side='left'); combo(P, snd, list(SN), 32).pack(side='left', padx=10)
    # --- one line of settings
    o = tk.Frame(L, bg=BG); o.pack(fill='x', pady=(16, 0)); tr = tk.IntVar(value=2); ql = tk.StringVar(value=t_(best)); SH = [t_('Na šířku'), t_('Na výšku')]; shp = tk.StringVar(value=SH[0])
    for i, (n, w, wg) in enumerate(((t_('Kvalita'), lambda p: combo(p, ql, [t_(x) for x in QUAL], 24), 5), (t_('Tvar'), lambda p: combo(p, shp, SH, 9), 3), (t_('Počet pokusů'), lambda p: ttk.Spinbox(p, from_=1, to=4, textvariable=tr, width=4, font=F()), 2))):
        f = tk.Frame(o, bg=BG); f.grid(row=0, column=i, sticky='ew', padx=(0 if i == 0 else 5, 0 if i == 2 else 5)); o.columnconfigure(i, weight=wg); text(f, n, 10).pack(anchor='w', pady=(0, 4)); w(f).pack(fill='x'); i != 1 and OF.append(f)
    est = tk.StringVar()
    def count(*_):
        try:
            for c, x in zip(SC, read(True)): g_ = x['sec'] or guess(x['text']); c['auto'].config(text='s' if x['sec'] else t_('s (samo asi %d)') % g_); h = tip(x['text'], g_ if adv.get() else 0, x['end']); c['tip'].config(text=h); c['tip'].pack(fill='x', pady=(4, 0)) if h else c['tip'].pack_forget()
            S_ = scenes_of(read()); pa = plan(S_)[1]; k = len(pa); tt = ' '.join(x['text'] for x in S_); m = max(1, round((k * pace(mins) * QUAL[best_()][2] + (2 if on['sound'] else 0) + (1 if on['music'] or MUS.search(tt) else 0)) * tries_()))
            est.set(t_('Výpočet asi %d min.') % m); total.set(t_('Scén: %d, celkem %d s') % (len(S_), round(sum(x['sec'] for x in S_))) if len(S_) > 1 else t_('Délku nemusíš vyplňovat. Scéna může mít nejvýš %d s, na delší video přidej další.') % LONG)
        except Exception: est.set('')
    [x.trace_add('write', count) for x in (tr, ql)]
    # --- main button
    def go():
        draft()
        try: a = (read(), cm.get() if adv.get() else '', tries_(), shp.get() == SH[1])
        except (tk.TclError, ValueError): info.set(t_('Délka a počet pokusů musí být čísla.')); return
        k = dict(speech=sp.get('1.0', 'end').strip() if on['speech'] else '', voice=back(vo.get(), VOICES) if adv.get() else AUTO, sounds=(SN[snd.get()] if adv.get() else 'moss') if on['sound'] else '', tune=on['music'], style=mu.get().strip() if on['music'] and adv.get() else '', quality=best_()); T_ = dict(text=t_('Připravuji'), od=time.time(), stop=False); _m['prep'] = T_; R._next = False; info.set(''); show()
        def tell(x):                                                               # every message is also the place where a cancelled job ends
            if T_['stop']: raise Cancel()
            T_['text'] = x
        def w():
            with LOCK:
                try:
                    tell(T_['text']); fetch_models(needed(C, k['tune'] or MUS.search(' '.join(x['text'] for x in a[0])), k['sounds'] == 'moss'), tell, T_); en, fs = make(*a, tell, **k); t = a[0][0]['text'].split('\n')[0].strip(); names(**{f[:-4]: t + (' (%d)' % (i + 1) if len(fs) > 1 else '') for i, f in enumerate(fs)}); _m['mine'] = [f[:-4] for f in fs]; start(); L_ = learnt(); U_ = [told('hlasitost', x, y) for x, y in L_['hlasitost'].items() if x == 'hlas' and k['speech'] or x == 'hudba' and k['tune'] or x == 'ruchy' and k['sounds']] + ([told('hlasy', x, y) for x, y in L_['hlasy'].items() if x and x + ':' in k['speech'].lower()] if k['speech'] else []); say(t_('Zařazeno: ') + t[:80] + '\n' + t_('Model dostal: ') + en[:200] + ('\n' + t_('Podle tvých úprav: ') + ', '.join(U_) if U_ else ''))
                except Cancel: pass
                except No as x: m = str(x); T_['stop'] or (say(m), later(lambda: messagebox.showinfo(APP, m)))
                except Exception as x: T_['stop'] or say(t_('Chyba: ') + repr(x)[:250])
                if _m.get('prep') is T_: _m['prep'] = None
                later(show)
        threading.Thread(target=w, daemon=True).start()
    def main():                                                                    # the big button: create, cancel, or add to the queue
        P_ = _m.get('prep')
        if not locked(): go()
        elif P_: P_['stop'] = True; _m['prep'] = None; info.set(t_('Zrušeno.')); show()
        elif messagebox.askyesno(APP, t_('Zrušit video? Co se už spočítalo, se zahodí.')):
            I_ = pending(); z = next((jobs(z) for z in sorted(os.listdir(IN)) if z.endswith('.zip') and I_ and I_[0] in jobs(z)), []); _m['prep'] = dict(text=t_('Ruším…'), od=time.time(), stop=False); show()
            def w():
                try: cancel(z)
                except Exception as x: say(t_('Chyba: ') + repr(x)[:200])
                _m['prep'] = None; _m['mine'] = []; say(t_('Zrušeno.')); later(show)
            threading.Thread(target=w, daemon=True).start()
    def locked(): return not getattr(R, '_next', False) and bool(_m.get('prep') or (alive() or starting()) and pending())
    def grey(w, off):                                                              # the whole left side at once
        for x in w.winfo_children():
            if isinstance(x, (ttk.Combobox, ttk.Spinbox)): x.state(['disabled' if off else '!disabled'])
            elif isinstance(x, (tk.Text, tk.Entry, tk.Button, tk.Menubutton, tk.Checkbutton)): x.config(state='disabled' if off else 'normal')
            if isinstance(x, tk.Text): x.config(fg=LINE if off else INK, bg=BG if off else WHITE)
            if isinstance(x, tk.Entry) and not isinstance(x, ttk.Entry): x.config(disabledbackground=BG, disabledforeground=LINE)
            grey(x, off)
    def show():
        k = locked(); wait = (alive() or starting()) and pending()
        if k != getattr(R, '_k', None): R._k = k; grey(L, k); b.config(text=t_('Zrušit') if k else '', bg=HEAD if k else GO, activebackground=SEA if k else GO2, highlightbackground=HEAD if k else GO)
        if not k: b.config(text=t_('Přidat do fronty') if wait else t_('Vytvořit video'))
        nx.pack(side='left', padx=(10, 0)) if k and not _m.get('prep') else nx.pack_forget(); el.pack_forget() if k else el.pack(side='left', padx=16)
    g1 = tk.Frame(G, bg=BG); g1.pack(fill='x'); b = button(g1, t_('Vytvořit video'), main, font=F(14, 'bold'), fg=WHITE, bg=GO, activebackground=GO2, activeforeground=WHITE, disabledforeground='#f0d5c9', highlightbackground=GO, highlightcolor=INK, padx=32, pady=10); b.pack(side='left'); el = tk.Label(g1, textvariable=est, font=F(), fg=SOFT, bg=BG); el.pack(side='left', padx=16)
    def another(): R._next = True; show(); SC[0]['tx'].focus_set()
    nx = button(g1, t_('Připravit další video'), another, pady=10)
    il = tk.Label(G, textvariable=info, font=F(10), fg=INK, bg=BG, anchor='w', justify='left'); il.pack(fill='x', pady=(8, 0)); wrap(il)
    T = lambda s: '%d min' % round(s / 60) if s > 90 else '%d s' % s
    def tick():
        try:
            run = alive(); f = os.path.join(HERE, 'postup.json'); j = json.load(open(f, encoding='utf-8')) if run and os.path.exists(f) else {}; v = j.get('pct', 0); I_ = pending(); P_ = _m.get('prep'); boot = not run and starting() and I_; m = []; work = bool(j.get('jmeno')) and v < 1 and not P_
            D = P_ and P_.get('dl')
            if D: step, x = t_('Krok 1 ze 3: stahuji modely') + '  –  %d %%' % gb(D)[0], P_['text'] + '\n' + gb(D)[1]
            elif P_: step, x = t_('Krok 1 ze 3: příprava'), P_['text']
            elif work: step, x = t_('Krok 3 ze 3: výpočet'), t_(j.get('text', ''))
            elif boot or run and I_: step, x = t_('Krok 2 ze 3: načítám model'), t_('Spouštím výpočet…') if boot else t_(j.get('text', 'Pracuje…'))
            else: step = x = ''
            if step:
                pt.config(text=step); m.append(x); e = time.time() - (P_ or j if P_ or work else _m).get('od', time.time())
                if work: m.append('%d %%' % round(v * 100) + (t_('  –  zbývá asi ') + T(max(0, e / v * (1 - v))) + (' left' if UI == 'en' else ' übrig' if UI == 'de' else '') if .1 < v < 1 else '') + (t_('  –  kus %d z %d') % (j['kus'], j['kusu']) if j.get('kusu', 1) > 1 else ''))
                if work and j.get('fronta'): m.append(t_('Ve frontě ještě: %d') % j['fronta'])
                if not work and not P_: _m.setdefault('od', time.time()); e = time.time() - _m['od']
                g_ = getattr(R, '_dl', None)                                       # (GB so far, still growing), filled by the meters thread
                m.append(t_('Běží %d:%02d') % divmod(int(e), 60) + (t_('  –  stahuji modely, zatím %.1f GB') % g_[0] if g_ and g_[1] and not work else ''))
            if work or not step: _m.pop('od', None)
            pr.config(text='\n'.join(m)); md = 'determinate' if work or D else 'indeterminate'
            if str(bar['mode']) != md: bar.stop(); bar.config(mode=md, value=0); md == 'indeterminate' and step and bar.start(25)
            elif md == 'indeterminate' and step and not getattr(R, '_b', False): bar.start(25)
            R._b = bool(step) and not work and not D
            if work or D: bar['value'] = gb(D)[0] if D else v * 100
            if step and not p1.winfo_ismapped(): p1.pack(fill='x', after=big)
            if not step and p1.winfo_ismapped(): bar.stop(); p1.pack_forget()
            hs.config(text=t_('Zastavit výpočet') if run else t_('Spustit výpočet')); on_ = bool(I_) and not P_ and not boot   # stop = pause, the queue stays
            if on_ and not hs.winfo_ismapped(): hs.pack(anchor='e', pady=8)
            if not on_ and hs.winfo_ismapped(): hs.pack_forget()
            hl.config(text=t_('Ve frontě čeká: %d') % len(I_)); idle = on_ and not run
            if idle and not hd.winfo_ismapped(): hd.pack(fill='x')
            if not idle and hd.winfo_ismapped(): hd.pack_forget()
            mi = _m.get('mine') or []                                              # the video asked for last: say how it ended
            if mi and not set(mi) & set(I_):
                bad = [x for x in mi if os.path.exists(os.path.join(OUT, x + '.mp4.chyba'))]; _m['mine'] = []; R._next = False
                if bad: info.set(t_('Nepovedlo se: ') + open(os.path.join(OUT, bad[0] + '.mp4.chyba'), encoding='utf-8', errors='replace').read().strip().split('\n')[-1][:250])
                else: info.set(t_('Video je hotové. Najdeš ho vpravo dole.')); R.bell()
            show()
            n = os.path.join(HERE, 'nahled.jpg')
            if j.get('nahled') and os.path.exists(n):
                if getattr(R, '_t', 0) != j['nahled']:                             # the picture holds start, middle and end: they take turns; portrait ones fit side by side
                    i = Image.open(n).convert('RGB'); w, h = i.size; I = [i.crop((0, h * k // 3, w, h * (k + 1) // 3)) for k in range(3)] if h > w else [i]; R._f = [ImageTk.PhotoImage(x.resize((PW, max(1, x.height * PW // x.width)), Image.LANCZOS)) for x in I]; R._t = j['nahled']; R._k = 0
                big.config(image=R._f[R._k % len(R._f)], text=''); R._k += 1
            videos()
        except Exception: pass
        R.after(1500, tick)
    def bye():                                                                     # closing the window also stops the work
        if alive() or starting():
            try: busy = json.load(open(os.path.join(HERE, 'postup.json'), encoding='utf-8')); busy = busy.get('jmeno') and busy.get('pct', 0) < 1
            except Exception: busy = False
            if (busy or starting() and pending()) and not messagebox.askokcancel(APP, t_('Právě se počítá video. Zavřením okna se výpočet zastaví.\nHotové kusy zůstanou a příště se naváže.')): return
            halt_all()
        draft(); R.destroy()
    R._api = dict(flip=flip, editor=editor, todo=todo, ask=ask_next, known=known, settings=settings, offer=offer, scene=scene, photo=photo, SC=SC, cm=cm, spread=spread, up=up, drop=drop, sp=sp, go=go, info=info, on=on, main=main, show=show, mode=mode, another=another, tr=tr, ql=ql)   # for tests
    R.protocol('WM_DELETE_WINDOW', bye); paint(); k_ = setting().get('koncept') or {}
    for n, x in enumerate(k_.get('sceny') or [{}]): scene(x.get('text', ''), x.get('img'), int(x['sec']) if x.get('sec') else '', x.get('join', True), None, x.get('end'))
    cm.set(k_.get('spolecne', ''))
    if k_.get('rec'): sp.insert('1.0', k_['rec'])
    if not _m.get('prep'): [os.remove(os.path.join(IN, x)) for x in os.listdir(IN) if x.endswith('.tmp')]   # left by an interrupted preparation
    layout(); tick(); SC[0]['tx'].focus_set(); R.mainloop(); R._end = True
    return getattr(R, '_again', False)
if __name__ == '__main__' and '--encode' in sys.argv: encode_here(sys.argv[-1]); sys.exit()
if __name__ == '__main__':
    setting(jazyk=UI)
    while gui(): pass
