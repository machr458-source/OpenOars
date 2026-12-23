# OpenOars window: picture + description in seven languages -> job for worker.py. Everything runs on this computer, nothing is uploaded.
import os, sys, json, time, io, re, zipfile, threading, socket, mmap, struct, warnings
warnings.filterwarnings('ignore')
if sys.stdout is None: sys.stdout = sys.stderr = open(os.devnull, 'w')              # started without a console
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
os.environ.setdefault('HF_HOME', os.path.join(HERE, 'modely')); os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')
IN, OUT = [os.path.join(ROOT, x) for x in ('ulohy', 'hotovo')]
for d in (IN, OUT): os.makedirs(d, exist_ok=True)
PORT = 47831
VERSION = '0.1.1'; REPO = 'machr458-source/openoars'                                 # where the update button looks for a new version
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
_m = {}
def english(text):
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
def encode(text):
    import torch
    from transformers import T5Config, T5EncoderModel, T5Tokenizer
    from huggingface_hub import hf_hub_download
    if 't5' not in _m:
        R = 'city96/t5-v1_1-xxl-encoder-bf16'; w = hf_hub_download(R, 'model.safetensors'); c = T5Config.from_json_file(hf_hub_download(R, 'config.json'))
        with torch.device('meta'): m = T5EncoderModel(c)
        sd = st_map(w); sd.setdefault('encoder.embed_tokens.weight', sd['shared.weight']); m.load_state_dict(sd, strict=False, assign=True)
        _m['t5'] = (T5Tokenizer.from_pretrained('Lightricks/LTX-Video', subfolder='tokenizer'), m.eval())
    tk, m = _m['t5']; t = tk(text, padding='max_length', max_length=256, truncation=True, return_tensors='pt')
    with torch.no_grad(): return m(input_ids=t.input_ids, attention_mask=t.attention_mask)[0].contiguous(), t.attention_mask.contiguous()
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
WORDS = {k: set(v.split()) for k, v in WORDS.items()}; MARK = {'cs': 'ěřů', 'sk': 'ľĺŕôä', 'de': 'ßäöü', 'es': 'ñ¿¡', 'fr': 'àâçèêëîïœùû', 'pl': 'ąćęłńśźż'}
def lang(t):                                                                       # which of the seven languages a text is written in
    w = re.findall(r"\w+", t.lower()); p = {l: sum(x in WORDS[l] for x in w) + 2 * sum(c in t.lower() for c in MARK.get(l, '')) for l in WORDS}
    if CZ.search(t): p['en'] = 0
    p[UI] = p.get(UI, 0) + .5; return max(p, key=p.get)
LV = {'de': (PV('de_DE', 'thorsten'), PV('de_DE', 'kerstin', 'low')), 'pl': (PV('pl_PL', 'darkman'), PV('pl_PL', 'gosia')), 'es': (PV('es_ES', 'davefx'), PV('es_ES', 'sharvard')), 'fr': (PV('fr_FR', 'gilles', 'low'), PV('fr_FR', 'siwis'))}
def fit(v, t):                                                                     # a character speaks the language of its sentence
    l = lang(t); return v if v not in EN or l == 'cs' else 'Lili (jen slovensky)' if l == 'sk' else EN[v] if l == 'en' else v + '@' + l
def cast(text, scene, voice):                                                      # -> [(sentence, voice)], picks the voices by speaker, grammar and language
    out, known, names = [], {}, [v.split(' (')[0].lower() for v in VOICES]; keys = list(VOICES)
    def rule(x):
        x = x + ' | ' + english(x) if x.strip() and lang(x) not in ('cs', 'sk', 'en') else x
        h = [(m.start(), v) for p, v in RULES for m in [p.search(x)] if m]; return min(h)[1] if h else None
    def sex(t): return 'Kasandra' if re.search(r'\b(jsem|bych|som)\b[^.!?]{0,25}\w+la\b|\w+la (jsem|bych|som)\b', t, re.I) else 'Jirka' if re.search(r'\b(jsem|bych|som)\b[^.!?]{0,25}\w+l\b|\w+l (jsem|bych|som)\b', t, re.I) else None
    for x in (x.strip() for x in text.split('\n') if x.strip()):
        m = re.match(r'([^:.!?]{2,24}):\s*(.+)', x); n = m[1].split(' (')[0].strip().lower() if m else ''
        if n in names and UI == 'cs': out.append((m[2], keys[names.index(n)])); continue
        t = m[2] if m else x
        if voice != AUTO and not m: out.append((t, voice if UI == 'cs' else fit(voice, t))); continue
        if n not in known:
            v = (rule(n) if n else None) or sex(t) or (None if n else rule(scene)) or ('Kasandra' if n and re.search('[ae]$', n) else None)
            if n and v in [k for k in known.values()]: v = None                     # every speaker gets a different voice
            if not v: v = next(k for k in (['Kasandra', 'Teta', 'Holka'] if n and re.search('[ae]$', n) else []) + ['Jirka', 'Strýc', 'Mladík', 'Vypravěč', 'Teta', 'Kasandra', 'Skřítek', 'Jirka'] if k not in known.values() or k == 'Jirka' and len(known) > 7)
            if n: known[n] = v
        else: v = known[n]
        out.append((t, fit(v, t)))
    return out
def speak(text, voice, say=lambda s: None, scene='', got=None):  # Piper: Czech speech, runs on the processor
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
    for i, (t, v) in enumerate(cast(text, scene, voice)):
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
def plan(text, secs):                                                              # -> frames of every part, which line it uses, parts that start with a cut
    B = [[x.strip() for x in b.split('\n') if len(x.strip()) > 2] for b in re.split(r'\n\s*\n', text.strip())]; B = [b for b in B if b] or [['']]
    if len(B) == 1 and secs > 24:                                                  # long and no cuts given: cut back to the picture every ~20 s
        k = -(-int(secs) // 20); L = B[0]; B = [L[i * len(L) // k:max(i * len(L) // k + 1, (i + 1) * len(L) // k)] for i in range(k)]
    secs = min(180, max(secs, 2 * len(B))); parts, which, cuts, o = [], [], [], 0; lines = []
    for b in B:
        s = split(secs / len(B)); s = s if len(s) >= len(b) else split(4.5 * len(b)); cuts.append(len(parts)); parts += s; which += [o + i * len(b) // len(s) for i in range(len(s))]; o += len(b); lines += b
    return lines, parts, which, cuts
def make(path, text, secs, tries, tall, say, speech='', voice=AUTO, sounds='', tune=False, style='', quality='Nejlepší (1344 × 768)'):
    from PIL import Image, ImageOps
    from safetensors.torch import save
    if len(text.strip()) < 8: raise No(t_('Napiš prosím aspoň jednu větu, co se má stát.'))
    w, h = QUAL[quality][:2]; w, h = (h, w) if tall else (w, h); png = None
    if path:
        im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
        say(t_('Kontroluji obrázek…'))
        if has_person(im): raise No(t_('Na obrázku je člověk. Tenhle program umí rozhýbat jen obrázky bez lidí (krajina, zvíře, auto, věc).'))
        b = io.BytesIO(); ImageOps.fit(im, (2 * w, 2 * h), Image.LANCZOS).save(b, 'PNG'); png = b.getvalue()
    wav = None
    if speech.strip():
        if STOP.search(speech) or STOP.search(english(speech)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný text.'))
        used = []; wav, d = speak(speech.strip(), voice, say, text, used)
        if d > 175: raise No(t_('Řeč trvá %.0f vteřin, do videa se vejde nejvýš 175. Zkrať ji prosím.') % d)
        secs = max(secs, d + .4)
    say(t_('Překládám popis…')); lines, parts, which, cuts = plan(text, secs); ens = {x: english(x) for x in dict.fromkeys(lines)}; en = ' '.join(ens.values())
    if STOP.search(text) or STOP.search(en) or style and (STOP.search(style) or STOP.search(english(style))): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
    mu = music(text, en, tune, style); say(t_('Připravuji pokyny (poprvé se stahuje asi 10 GB)…')); enc = [encode(x.rstrip('. ') + '. Cinematic film, realistic natural motion, high detail.') for x in ens.values()]; at = [list(ens).index(lines[i]) for i in which]
    fps = 15; tag = 'vlastni_' + time.strftime('%m%d_%H%M%S'); J = []
    tmp = os.path.join(IN, tag + '.tmp')
    with zipfile.ZipFile(tmp, 'w') as Z:
        if png: Z.writestr('a.png', png)
        [Z.writestr('a%d.emb' % i, save({'e': e, 'm': m})) for i, (e, m) in enumerate(enc)]
        if wav: Z.write(wav, 'a.wav')
        for i in range(tries): J.append(dict(id=f'{tag}_{i + 1}', images=[['a.png', 0, 1.0]] if png else [], emb=['a%d.emb' % i for i in at], frames=parts[0], parts=parts, cuts=cuts, hd=quality.startswith('Full'), fps=fps, seed=int(time.time()) % 100000 + i, w=w, h=h, smooth=True, **({'voice': 'a.wav'} if wav else {}), **({'sfx': en, 'sfxm': sounds} if sounds else {}), **({'music': mu} if mu else {})))
        Z.writestr('ulohy.json', json.dumps(J))
    note = [c for x, c in CREDITS.items() if any(t_(n) + ' ' + x[:2].upper() in used for n, v in VOICES.items() if v[0] == 'k')] + ([CREDIT] if wav and any(v[0] == 'k' and t_(n) in used for n, v in VOICES.items()) else []) + ([t_('POZOR: zvuky (MMAudio) jsou jen pro nekomerční použití.')] if sounds == 'mmaudio' else [])
    if note: open(os.path.join(OUT, tag + ' - ' + t_('co uvest') + '.txt'), 'w', encoding='utf-8').write('\n'.join(note) + '\n')
    os.replace(tmp, os.path.join(IN, '00_' + tag + '.zip')); return en, [j['id'] + '.mp4' for j in J]
def alive():
    try: socket.create_connection(('127.0.0.1', PORT), .3).close(); return True
    except OSError: return False
def start():
    if alive(): return
    import subprocess; nt = os.name == 'nt'; py = os.path.join(HERE, 'env', 'Scripts', 'python.exe') if nt else sys.executable; say = open(os.path.join(HERE, 'pozadi.txt'), 'w')
    subprocess.Popen([py, os.path.join(HERE, 'worker.py'), '--hlidac'], cwd=ROOT, **(dict(creationflags=0x08000000 | 0x200) if nt else dict(start_new_session=True)), stdin=subprocess.DEVNULL, stdout=say, stderr=say, env=dict(os.environ, PYTHONUTF8='1', HF_HOME=os.path.join(HERE, 'modely')))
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
def pending():                                                                     # is there a job without a result?
    for z in os.listdir(IN):
        if not z.endswith('.zip'): continue
        if z not in _m:
            try: _m[z] = [j['id'] for j in json.loads(zipfile.ZipFile(os.path.join(IN, z)).read('ulohy.json'))]
            except Exception: continue
        if any(not os.path.exists(os.path.join(OUT, i + '.mp4')) and not os.path.exists(os.path.join(OUT, i + '.mp4.chyba')) for i in _m[z]): return True
    return False
INK, SOFT, BG, SIDE, WHITE, HEAD, HEAD2, LINE, SEA, GO, GO2 = '#14282e', '#48626a', '#eef2f3', '#dde7e9', '#ffffff', '#12333c', '#b9ced3', '#6f8a91', '#1f6272', '#b8420f', '#96340a'
def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, font
    from PIL import Image, ImageTk
    APP = 'OpenOars – AI Video Creator'
    R = tk.Tk(className='openoars'); R.title(APP + ' ' + VERSION); R.configure(bg=BG)
    R.geometry('%dx%d' % (min(1180, R.winfo_screenwidth() - 20), min(780, R.winfo_screenheight() - 90))); R.minsize(900, 520)
    have = set(font.families(R)); FF = next((x for x in ('Segoe UI', 'Noto Sans', 'Ubuntu', 'Cantarell', 'Inter', 'Open Sans', 'DejaVu Sans') if x in have), 'TkDefaultFont')
    F = lambda size=11, *w: (FF, size, *w)
    S = ttk.Style(R); S.theme_use('clam'); R.option_add('*TCombobox*Listbox.font', F()); R.option_add('*TCombobox*Listbox.background', WHITE); R.option_add('*TCombobox*Listbox.foreground', INK)
    for x in ('TCombobox', 'TSpinbox'):
        S.configure(x, fieldbackground=WHITE, background=WHITE, foreground=INK, bordercolor=LINE, lightcolor=WHITE, darkcolor=WHITE, arrowcolor=INK, arrowsize=14, padding=6)
        S.map(x, fieldbackground=[('readonly', WHITE)], foreground=[('readonly', INK)], selectbackground=[('readonly', WHITE)], selectforeground=[('readonly', INK)], bordercolor=[('focus', SEA)])
    S.configure('Horizontal.TProgressbar', background=SEA, troughcolor=WHITE, bordercolor=SIDE, lightcolor=SEA, darkcolor=SEA, thickness=12)
    def text(p, s='', size=11, bold=False, fg=INK, **k): return tk.Label(p, text=s, font=F(size, 'bold') if bold else F(size), fg=fg, bg=p['bg'], anchor='w', justify='left', **k)
    def button(p, s, cmd, **k): return tk.Button(p, text=s, command=cmd, **{**dict(font=F(), fg=INK, bg=WHITE, activebackground=SIDE, activeforeground=INK, relief='flat', bd=0, highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA, padx=14, pady=6, cursor='hand2'), **k})
    def area(p, h, size=11): return tk.Text(p, height=h, width=10, wrap='word', font=F(size), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', bd=0, padx=10, pady=8, highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA, undo=True)
    def combo(p, var, vals, w): return ttk.Combobox(p, textvariable=var, values=vals, state='readonly', width=w, font=F(), height=14)
    def wrap(l): l.bind('<Configure>', lambda e: l.config(wraplength=max(120, e.width - 4))); return l
    def later(f, *a):                                                              # from a thread to the window; the window may be closed meanwhile
        try: R.after(0, f, *a)
        except (tk.TclError, RuntimeError): pass
    info = tk.StringVar(); say = lambda s: later(info.set, s); C = card(); ct, best, mins = advice(C)
    if not C or C[1] < 5.5: info.set(ct)
    # --- header and settings
    H = tk.Frame(R, bg=HEAD, padx=24, pady=9); H.pack(fill='x')
    text(H, 'OpenOars', 14, True, WHITE).pack(side='left'); text(H, 'AI Video Creator ' + VERSION, 11, fg=HEAD2).pack(side='left', padx=12)
    N = tk.Frame(R, bg=SIDE, padx=24, pady=10); B = tk.Frame(R, bg=BG); B.pack(fill='both', expand=True)
    def settings(): N.pack_forget() if N.winfo_ismapped() else N.pack(fill='x', before=B)
    button(H, t_('Nastavení'), settings, fg=WHITE, bg=HEAD, activebackground=SEA, activeforeground=WHITE, highlightbackground='#5d7f88', highlightcolor=WHITE).pack(side='right')
    if C: text(H, '%s, %d GB' % (C[0].replace('NVIDIA ', '').replace('GeForce ', ''), round(C[1])), 10, fg=HEAD2).pack(side='right', padx=14)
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
        import subprocess; stop(); subprocess.Popen([sys.executable, os.path.abspath(__file__)], cwd=ROOT); R.destroy()
    def change(l):
        global UI
        if l != UI: UI = l; setting(jazyk=l); R._again = True; R.destroy()
    LN = {'Čeština': 'cs', **{v.get('_name', k): k for k, v in TX.items()}}; lv = tk.StringVar(value=next((k for k, v in LN.items() if v == UI), 'English'))
    n1 = tk.Frame(N, bg=SIDE); n1.pack(fill='x'); text(n1, t_('Jazyk')).pack(side='left'); lc = combo(n1, lv, list(LN), 12); lc.pack(side='left', padx=10); lc.bind('<<ComboboxSelected>>', lambda e: change(LN[lv.get()]))
    if REPO: button(n1, t_('Zkontrolovat novou verzi'), upd).pack(side='left', padx=10)
    if REPO:
        au = tk.BooleanVar(value=setting().get('kontrola', True)); tk.Checkbutton(n1, text=t_('Kontrolovat při spuštění'), variable=au, command=lambda: setting(kontrola=au.get()), font=F(), bg=SIDE, fg=INK, activebackground=SIDE, activeforeground=INK, selectcolor=WHITE, highlightthickness=0, bd=0).pack(side='left', padx=6)
        if au.get() and not _m.get('upd'): _m['upd'] = True; R.after(2000, upd, True)
    text(N, ct, 10, fg=SOFT).pack(anchor='w', pady=(8, 0))
    # --- right side: preview, progress, finished videos
    Q = tk.Frame(B, bg=SIDE, padx=24, pady=20, width=400); Q.pack(side='right', fill='y'); Q.pack_propagate(False); PW, PH = 352, 202
    empty = tk.PhotoImage(width=PW, height=PH); empty.put('#c8d6d9', to=(0, 0, PW, PH)); big = tk.Label(Q, image=empty, text=t_('Tady uvidíš náhled, jakmile se začne počítat.'), compound='center', wraplength=280, font=F(), fg=INK, bg=SIDE, bd=0); big.pack()
    p1 = tk.Frame(Q, bg=SIDE); pt, pr = text(p1, '', 12, True), text(p1, '', 11); pt.pack(anchor='w', fill='x', pady=(12, 4)); wrap(pt); bar = ttk.Progressbar(p1, maximum=100); bar.pack(fill='x'); pr.pack(anchor='w', fill='x', pady=4); wrap(pr)
    def halt():
        if not alive(): start(); info.set(t_('Výpočet na pozadí se spouští.'))
        elif messagebox.askyesno(APP, t_('Zastavit výpočet? Fronta zůstane a příště se bude pokračovat.')): stop(); info.set(t_('Výpočet zastaven.'))
    hs = button(Q, '', halt)
    V = tk.Frame(Q, bg=SIDE); V.pack(side='bottom', fill='x'); v1 = tk.Frame(V, bg=SIDE); v1.pack(fill='x', pady=(0, 6)); text(v1, t_('Hotová videa'), 11, True).pack(side='left'); button(v1, t_('Otevřít složku'), lambda: reveal(OUT), pady=4).pack(side='right'); VL = tk.Frame(V, bg=SIDE); VL.pack(fill='x')
    def videos():
        L = finished(4)
        if L == getattr(R, '_v', None): return
        R._v = L; [x.destroy() for x in VL.winfo_children()]
        if not L: text(VL, t_('Zatím tu nic není.'), 10, fg=SOFT).pack(anchor='w')
        for p, t, w in L:
            r = tk.Frame(VL, bg=WHITE); r.pack(fill='x', pady=2); text(r, w, 10, fg=SOFT, padx=10).pack(side='right')
            button(r, t if len(t) < 32 else t[:30].rstrip() + '…', lambda p=p: reveal(p), anchor='w', highlightthickness=1, highlightbackground=WHITE, padx=8, pady=5).pack(side='left', fill='x', expand=True)
    # --- left side: scrolls on small screens, the main button always stays visible
    L0 = tk.Frame(B, bg=BG); L0.pack(side='left', fill='both', expand=True); G = tk.Frame(L0, bg=BG, padx=24, pady=14); G.pack(side='bottom', fill='x')
    cv = tk.Canvas(L0, bg=BG, highlightthickness=0, bd=0); sb = ttk.Scrollbar(L0, command=cv.yview); cv.config(yscrollcommand=sb.set); cv.pack(side='left', fill='both', expand=True); L = tk.Frame(cv, bg=BG, padx=24, pady=18); lw = cv.create_window(0, 0, window=L, anchor='nw')
    def fit_(*_):
        cv.config(scrollregion=(0, 0, 1, L.winfo_reqheight())); need = L.winfo_reqheight() > cv.winfo_height() + 2
        if need and not sb.winfo_ismapped(): sb.pack(side='right', fill='y', before=cv)
        elif not need and sb.winfo_ismapped(): sb.pack_forget(); cv.yview_moveto(0)
    cv.bind('<Configure>', lambda e: (cv.itemconfig(lw, width=e.width), fit_())); L.bind('<Configure>', fit_)
    def wheel(e, d=0):
        if sb.winfo_ismapped() and str(e.widget).startswith(str(cv)) and not isinstance(e.widget, (tk.Text, ttk.Combobox, ttk.Spinbox)): cv.yview_scroll(d or (-1 if e.delta > 0 else 1), 'units')
    R.bind_all('<MouseWheel>', wheel); R.bind_all('<Button-4>', lambda e: wheel(e, -1)); R.bind_all('<Button-5>', lambda e: wheel(e, 1)); cv.config(yscrollincrement=30)
    text(L, t_('Co se má stát?'), 17, True).pack(anchor='w'); tx = area(L, 4, 13); tx.pack(fill='x', pady=(6, 4)); text(L, t_('Nový řádek je další děj, prázdný řádek je střih.'), 10, fg=SOFT).pack(anchor='w')
    text(L, t_('Přidat k videu'), 11, True).pack(anchor='w', pady=(16, 6)); row = tk.Frame(L, bg=BG); row.pack(fill='x'); D = tk.Frame(L, bg=BG); D.pack(fill='x')
    on = {k: False for k in ('img', 'speech', 'music', 'sound')}; path = tk.StringVar()
    KEYS = (('img', t_('Obrázek'), t_('jen podle popisu'), t_('začne obrázkem')), ('speech', t_('Řeč'), t_('nikdo nemluví'), t_('zapnuto')), ('music', t_('Hudba'), t_('bez hudby'), t_('zapnuto')), ('sound', t_('Zvuky'), t_('beze zvuků'), t_('zapnuto')))
    cards, panel = {}, {k: tk.Frame(D, bg=WHITE, padx=14, pady=12) for k in on}
    def pick():
        p = filedialog.askopenfilename(initialdir=setting().get('obrazky') or os.path.expanduser('~'), filetypes=[(t_('Obrázky'), '*.jpg *.jpeg *.png *.webp *.bmp'), ('*', '*')])
        if p:
            try: i = Image.open(p); i.thumbnail((150, 84)); R._i = ImageTk.PhotoImage(i.convert('RGB'))
            except Exception as x: info.set(t_('Chyba: ') + repr(x)[:200]); return
            setting(obrazky=os.path.dirname(p)); path.set(p); pv.config(image=R._i)
    def flip(k):
        on[k] = not on[k]
        if k == 'img' and on[k] and not path.get():
            pick()
            if not path.get(): on[k] = False
        paint()
        if on[k] and k == 'speech': sp.focus_set()
    def paint():
        for k, n, off, yes in KEYS:
            a = on[k]; cards[k].config(text=n + '\n' + (yes if a else off), bg=SEA if a else WHITE, fg=WHITE if a else INK, activebackground=SEA if a else SIDE, activeforeground=WHITE if a else INK, highlightbackground=SEA if a else LINE); panel[k].pack_forget()
        for k in on:
            if on[k]: panel[k].pack(fill='x', pady=(8, 0))
        D.config(height=1); count()
    for i, (k, *_) in enumerate(KEYS): cards[k] = button(row, '', lambda k=k: flip(k), anchor='w', justify='left', pady=8, padx=12); cards[k].grid(row=0, column=i, sticky='nsew', padx=(0 if i == 0 else 4, 0 if i == 3 else 4)); row.columnconfigure(i, weight=1, uniform='x')
    P = panel['img']; pv = tk.Label(P, bg=WHITE); pv.pack(side='left', padx=(0, 12)); q = tk.Frame(P, bg=WHITE); q.pack(side='left', fill='x', expand=True); button(q, t_('Vybrat obrázek'), pick).pack(anchor='w'); wrap(text(q, t_('Krajina, zvíře nebo věc. Obrázky s lidmi program odmítne.'), 10, fg=SOFT)).pack(anchor='w', fill='x', pady=(6, 0))
    P = panel['speech']; text(P, t_('Co má zaznít'), 11, True).pack(anchor='w'); sp = area(P, 2); sp.pack(fill='x', pady=6); wrap(text(P, t_('Rozhovor: každou větu na nový řádek, třeba  Babička: Pojďte jíst!'), 10, fg=SOFT)).pack(anchor='w', fill='x')
    q = tk.Frame(P, bg=WHITE); q.pack(fill='x', pady=(8, 0)); vo = tk.StringVar(value=t_(AUTO)); text(q, t_('Hlas')).pack(side='left'); combo(q, vo, [t_(AUTO)] + [t_(v) for v in (VOICES if UI == 'cs' else EN)], 24).pack(side='left', padx=10)
    def hear():
        t, v, sc = sp.get('1.0', 'end').strip(), back(vo.get(), VOICES), tx.get('1.0', 'end').strip(); hb.config(state='disabled')
        def w():
            try:
                if t: g = []; o, d = speak(t, v, say, sc, g); say(t_('Řeč trvá %.1f s. Mluví: %s') % (d, ', '.join(dict.fromkeys(g)))); play(o)
                else: say(t_('Nejdřív napiš, co má zaznít.'))
            except Exception as x: say(t_('Chyba hlasu: ') + repr(x)[:250])
            later(lambda: hb.config(state='normal'))
        threading.Thread(target=w, daemon=True).start()
    hb = button(q, t_('Poslechnout'), hear); hb.pack(side='left')
    P = panel['music']; text(P, t_('Jaká hudba má hrát'), 11, True).pack(anchor='w'); mu = tk.StringVar(); tk.Entry(P, textvariable=mu, font=F(), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', highlightthickness=1, highlightbackground=LINE, highlightcolor=SEA).pack(fill='x', pady=6, ipady=6); text(P, t_('Nech prázdné a vybere se podle děje.'), 10, fg=SOFT).pack(anchor='w')
    SN = {t_('Podle popisu'): 'moss', t_('Podle obrazu (jen nekomerčně)'): 'mmaudio'}; P = panel['sound']; snd = tk.StringVar(value=list(SN)[0]); text(P, t_('Zvuky vymyslet'), 11, True).pack(side='left'); combo(P, snd, list(SN), 32).pack(side='left', padx=10)
    # --- one line of settings
    o = tk.Frame(L, bg=BG); o.pack(fill='x', pady=(16, 0)); sec = tk.IntVar(value=4); tr = tk.IntVar(value=2); ql = tk.StringVar(value=t_(best)); SH = [t_('Na šířku'), t_('Na výšku')]; shp = tk.StringVar(value=SH[0])
    for i, (n, w, wg) in enumerate(((t_('Délka (s)'), lambda p: ttk.Spinbox(p, from_=2, to=180, textvariable=sec, width=5, font=F()), 2), (t_('Kvalita'), lambda p: combo(p, ql, [t_(x) for x in QUAL], 24), 5), (t_('Tvar'), lambda p: combo(p, shp, SH, 9), 3), (t_('Počet pokusů'), lambda p: ttk.Spinbox(p, from_=1, to=4, textvariable=tr, width=4, font=F()), 2))):
        f = tk.Frame(o, bg=BG); f.grid(row=0, column=i, sticky='ew', padx=(0 if i == 0 else 5, 0 if i == 3 else 5)); o.columnconfigure(i, weight=wg); text(f, n, 10).pack(anchor='w', pady=(0, 4)); w(f).pack(fill='x')
    est = tk.StringVar()
    def count(*_):
        try:
            _, pa, _, cu = plan(tx.get('1.0', 'end'), sec.get()); k = len(pa); m = max(1, round((k * pace(mins) * QUAL[back(ql.get(), QUAL)][2] + (2 if on['sound'] else 0) + (1 if on['music'] or MUS.search(tx.get('1.0', 'end')) else 0)) * tr.get()))
            est.set(t_('Kusů: %d, střihů: %d, výpočet asi %d min.') % (k, len(cu) - 1, m) if k > 1 else t_('Výpočet asi %d min.') % m)
        except Exception: est.set('')
    [x.trace_add('write', count) for x in (sec, tr, ql)]; tx.bind('<KeyRelease>', count)
    # --- main button
    def go():
        try: a = (path.get() if on['img'] else '', tx.get('1.0', 'end').strip(), min(180, max(2, sec.get())), min(4, max(1, tr.get())), shp.get() == SH[1])
        except tk.TclError: info.set(t_('Délka a počet pokusů musí být čísla.')); return
        b.config(state='disabled'); k = dict(speech=sp.get('1.0', 'end').strip() if on['speech'] else '', voice=back(vo.get(), VOICES), sounds=SN[snd.get()] if on['sound'] else '', tune=on['music'], style=mu.get().strip() if on['music'] else '', quality=back(ql.get(), QUAL))
        def w():
            try:
                en, fs = make(*a, say, **k); t = a[1].split('\n')[0].strip(); names(**{f[:-4]: t + (' (%d)' % (i + 1) if len(fs) > 1 else '') for i, f in enumerate(fs)}); start(); say(t_('Zařazeno: ') + t[:80])
            except No as x: m = str(x); say(m); later(lambda: messagebox.showinfo(APP, m))
            except Exception as x: say(t_('Chyba: ') + repr(x)[:250])
            later(lambda: b.config(state='normal'))
        threading.Thread(target=w, daemon=True).start()
    g1 = tk.Frame(G, bg=BG); g1.pack(fill='x'); b = button(g1, t_('Vytvořit video'), go, font=F(14, 'bold'), fg=WHITE, bg=GO, activebackground=GO2, activeforeground=WHITE, disabledforeground='#f0d5c9', highlightbackground=GO, highlightcolor=INK, padx=32, pady=10); b.pack(side='left'); tk.Label(g1, textvariable=est, font=F(), fg=SOFT, bg=BG).pack(side='left', padx=16)
    il = tk.Label(G, textvariable=info, font=F(10), fg=INK, bg=BG, anchor='w', justify='left'); il.pack(fill='x', pady=(8, 0)); wrap(il)
    T = lambda s: '%d min' % round(s / 60) if s > 90 else '%d s' % s
    def tick():
        try:
            run = alive(); f = os.path.join(HERE, 'postup.json'); j = json.load(open(f, encoding='utf-8')) if run and os.path.exists(f) else {}; v = j.get('pct', 0); wait = not run and pending(); m = []; busy = bool(j.get('jmeno')) and v < 1
            if j.get('jmeno'):
                e = time.time() - j['od']; pt.config(text=t_(j.get('text', ''))); m.append('%d %%' % round(v * 100) + (t_('  –  zbývá asi ') + T(max(0, e / v * (1 - v))) + (' left' if UI == 'en' else ' übrig' if UI == 'de' else '') if .1 < v < 1 else ''))
                if j.get('kusu', 1) > 1: m[0] += t_('  –  kus %d z %d') % (j['kus'], j['kusu'])
                if j.get('fronta'): m.append(t_('Ve frontě ještě: %d') % j['fronta'])
            elif run: pt.config(text=t_(j.get('text', 'Pracuje…')))
            pr.config(text='\n'.join(m)); bar['value'] = v * 100; b.config(text=t_('Přidat do fronty') if busy else t_('Vytvořit video'))
            if run and not p1.winfo_ismapped(): p1.pack(fill='x', after=big)
            if not run and p1.winfo_ismapped(): p1.pack_forget()
            hs.config(text=t_('Zastavit výpočet') if run else t_('Spustit výpočet'))   # without a running worker the button is offered only when something may be waiting
            if (run or wait) and not hs.winfo_ismapped(): hs.pack(anchor='e', pady=8)
            if not (run or wait) and hs.winfo_ismapped(): hs.pack_forget()
            n = os.path.join(HERE, 'nahled.jpg')
            if j.get('nahled') and os.path.exists(n):
                if getattr(R, '_t', 0) != j['nahled']:                             # the picture holds start, middle and end: they take turns; portrait ones fit side by side
                    i = Image.open(n).convert('RGB'); w, h = i.size; I = [i.crop((0, h * k // 3, w, h * (k + 1) // 3)) for k in range(3)] if h > w else [i]; R._f = [ImageTk.PhotoImage(x.resize((PW, max(1, x.height * PW // x.width)), Image.LANCZOS)) for x in I]; R._t = j['nahled']; R._k = 0
                big.config(image=R._f[R._k % len(R._f)], text=''); R._k += 1
            videos()
        except Exception: pass
        R.after(1500, tick)
    def bye():                                                                     # closing the window also stops the work
        if alive():
            try: busy = json.load(open(os.path.join(HERE, 'postup.json'), encoding='utf-8')); busy = busy.get('jmeno') and busy.get('pct', 0) < 1
            except Exception: busy = False
            if busy and not messagebox.askokcancel(APP, t_('Právě se počítá video. Zavřením okna se výpočet zastaví.\nHotové kusy zůstanou a příště se naváže.')): return
            stop()
        R.destroy()
    R._api = dict(flip=flip, settings=settings, offer=offer, tx=tx, sp=sp, go=go, info=info, on=on, sec=sec, tr=tr, ql=ql)   # for tests
    R.protocol('WM_DELETE_WINDOW', bye); paint(); tick(); tx.focus_set(); R.mainloop()
    return getattr(R, '_again', False)
if __name__ == '__main__':
    setting(jazyk=UI)
    while gui(): pass
