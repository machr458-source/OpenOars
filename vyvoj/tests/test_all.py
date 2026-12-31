# Quick tests without the big models: python vyvoj/tests/test_all.py   (Linux needs a display, e.g. xvfb-run). Works on a copy, never on your videos.
import gc, os, re, sys, json, time, shutil, tempfile, threading, traceback, subprocess, wave, zipfile, io, hashlib, http.server
SRC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = tempfile.mkdtemp(prefix='oo_test_'); D = os.path.join(T, 'Open Oars žluťoučký')
shutil.copytree(SRC, D, ignore=shutil.ignore_patterns('.git', 'env', 'python', 'cache', 'modely', 'ulohy', 'hotovo', 'zdroje', 'nahledy', '__pycache__', '*.json.x', 'nastaveni.json', 'pouceni.json', 'nazvy.json', 'postup.json')); os.environ['OO_MODELS'] = os.path.join(T, 'hf'); os.environ['VR_TEST'] = '1'
sys.path.insert(0, os.path.join(D, 'engine')); import vlastni as v
import imageio_ffmpeg; from PIL import Image; import numpy as np
FF = imageio_ffmpeg.get_ffmpeg_exe(); SHOTS = os.environ.get('OO_SHOTS'); SHOTS and os.makedirs(SHOTS, exist_ok=True); good = bad = 0; say = lambda s: None
def ok(name, c, more=''):
    global good, bad
    good += bool(c); bad += not c; print('ok   ' if c else 'CHYBA', name, more if not c else '', flush=True)
def refused(f):
    try: f(); return False
    except v.No: return True
def group(f):
    print('---', f.__name__, flush=True)
    try: f()
    except Exception: ok(f.__name__, False, traceback.format_exc()[-1500:])
def video(name, sec=6, tag=True, sound=True, size='448x256'):
    p = os.path.join(v.OUT, name + '.mp4'); a = ['-f', 'lavfi', '-i', 'sine=440:d=%s' % sec, '-c:a', 'aac'] if sound else []
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=s=%s:r=30:d=%s' % (size, sec), *a, '-pix_fmt', 'yuv420p', '-c:v', 'libx264', *(['-metadata', 'comment=OpenOars ' + name] if tag else []), p], check=True); return p
def ours(name, **k):
    p = video(name); d = os.path.join(v.SRC, name); os.makedirs(d, exist_ok=True)
    for x, f in (('hlas', 300), ('hudba', 1000), ('ruchy', 3000)): subprocess.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=%d:d=6' % f, os.path.join(d, x + '.flac')], check=True)
    v.source(name, **{**dict(koren=name, popis='Loď pluje.', rec='Babička: Pojďte jíst!', hlasy={'babička': 'Teta'}, hudba='flétna', zvuky='Vlny.', druh='moss', uvest=[], vol={x: 100 for x in v.KINDS}), **k}); return p
def wait(n, t=120):
    for _ in range(t * 2):
        if os.path.exists(os.path.join(v.OUT, n + '.mp4')): return True
        if os.path.exists(os.path.join(v.OUT, n + '.mp4.chyba')): print(open(os.path.join(v.OUT, n + '.mp4.chyba')).read()[-800:]); return False
        time.sleep(.5)

def texty():
    v.UI = 'cs'
    for x, y in (('Make a video of a printing press milling iron', 'A printing press milling iron'), ('Make a video with a fox', 'A fox'), ('Make a video out of those photos.', 'The camera slowly moves closer.'), ('Let it turn.', 'The thing in the middle, the base under it and everything lying on it slowly turn together in one direction like one solid piece. Everything above and around stays exactly in its place. The camera stays still.'), ('A construction digger digs.', 'An excavator digs.'), ('A video camera stands on a tripod.', 'A video camera stands on a tripod.'), ('A potter makes a cup.', 'A potter makes a cup.')): ok('prikaz neni obraz: ' + x, v.plain(x) == y, v.plain(x))
    for x in ('Kamera jede pomalu nahoru.', 'Pták sedí nahoře.', 'Mísa nudlí.', 'Pes se nudí.', 'Horník nahazuje uhlí.', 'Sextant leží na mapě.', 'Střecha nahrazená novou.', 'A nudge.'): ok('povoleno: ' + x, not v.STOP.search(x))
    for x in ('Nahá žena.', 'Naha zena', 'nahého muže', 'nahota', 'nahatá', 'naked', 'nude', 'nudity', 'nudisti', 'sexy', 'sex', 'porno', 'erotika', 'Žena se svléká.', 'vysvlečená', 'topless', 'nackte Frau', 'mujer desnuda', 'femme nue', 'naga kobieta', 'žena bez oblečení', 'a woman without clothes', 'Frau ohne Kleidung', 'sin ropa', 'sans vêtements', 'striptýz', 'nagość'): ok('odmitnuto: ' + x, v.STOP.search(x))
    for x in ('Le navire avance dans la nuit.', 'El sexto barco.', 'Nagle zaczął padać deszcz.', 'Strom bez listí.', 'Der Nacken des Pferdes.', 'Un sendero en el bosque.', 'Loď bez plachty.', 'Pes nese klacek.', 'Im Nachthemd'): ok('povoleno: ' + x, not v.STOP.search(x))
    for l, x in dict(cs='Loď pluje po moři.', en='A ship sails on the sea.', de='Ein Schiff fährt auf dem Meer.', es='Un barco navega por el mar.', fr='Un bateau navigue sur la mer.', pl='Statek płynie po morzu.').items(): ok('jazyk ' + l, v.lang(x) == l, v.lang(x))
    T_ = v.TX; keys = {l: set(d) for l, d in T_.items()}; ok('stejne klice ve vsech jazycich', len({frozenset(k) for k in keys.values()}) == 1); ok('stejne zastupky %', all(d[k].count('%') == k.count('%') for d in T_.values() for k in d if k != '_name'))
def planovani():
    N = dict(img=None, end=None, sec=None, join=True)
    for n in (1, 2, 3, 9):
        q = v.scenes_of([dict(N, text='Věta číslo %d o moři.' % i, sec=20, img='x' if i % 2 else None) for i in range(n)]); L, P, W, C, S, E = v.plan(q); sec = (sum(P) - 9 * (len(P) - len(C))) / 15
        ok('%d scen: delka' % n, abs(sec - 20 * n) < 1.5 * n, sec); ok('%d scen: kusy' % n, all(25 <= p <= 89 and p % 8 == 1 for p in P) and len(W) == len(P) and C[0] == 0, P)
    q = v.scenes_of([dict(N, text='Loď pluje.', sec=s_, img='x') for s_ in (3, 5, 8, 20)]); A, B = v.plan(q), v.plan(q, 24); ok('24 snimku: stejna delka, kusy se vejdou', abs((sum(B[1]) - 9 * (len(B[1]) - 4)) / 24 - 36) < 1.5 and max(B[1]) <= 89 and all(n % 8 == 1 for n in B[1]) and len(B[1]) > len(A[1]), B[1])
    q = v.scenes_of([dict(N, text='Loď pluje.\n\nRacek letí.', volby=dict(den='Noc', kamera='Z výšky'))]); ok('vyber z menu maji vsechny casti sceny', len(q) == 2 and all('moonlight' in v.chosen(x) and 'Aerial' in v.chosen(x) and 'Spring' not in v.chosen(x) for x in q), q)
    from zvuk import filtr; im = np.random.default_rng(1).integers(0, 255, (2, 64, 96, 3), dtype=np.uint8); ok('filtry', set(filtr.NAMES) == {y for _, y in v.FILTERS} and all(filtr.use(im, n).shape == im.shape and filtr.use(im, n).dtype == np.uint8 for n in filtr.NAMES) and filtr.use(im, None) is im and np.ptp(filtr.use(im, 'cernobily'), axis=-1).max() == 0)
    ok('prazdny radek = nova scena', len(v.scenes_of([dict(N, text='Jedna věta.\n\nDruhá věta.')])) == 2); ok('odhad delky', 5 <= v.guess('Loď pluje.') <= 12); q = v.scenes_of([dict(N, text='Loď pluje.', end='k', sec=12)]); ok('fotka na konci patri poslednimu kusu', list(v.plan(q)[5]) == [len(v.plan(q)[1]) - 1])
def hlasy():
    c = v.cast('Babička: Pojďte jíst!\nObr: Mám hlad!\nBabička: Tak honem!', '', v.AUTO); ok('kazdy mluvci ma svuj hlas', c[0][1] == c[2][1] != c[1][1], c); ok('naucený hlas', v.cast('Babička: Pojďte jíst!', '', v.AUTO, {'babička': 'Skřítek'})[0][1] == 'Skřítek')
    ok('prazdna rec', v.cast('', '', v.AUTO) == [])
def nastaveni():
    E = []
    def w(k):
        try: [v.setting(**{'x%d' % k: i}) for i in range(40)]
        except Exception as x: E.append(repr(x))
    t = [threading.Thread(target=w, args=(k,)) for k in range(6)]; [x.start() for x in t]; [x.join() for x in t]; ok('soubezny zapis nastaveni', not E and all(v.setting().get('x%d' % k) == 39 for k in range(6)), E); open(v.SET, 'w').write('{rozbite'); ok('rozbite nastaveni nevadi', v.setting() == {}); os.remove(v.SET)
def uceni():
    o = dict(vol={}, hlasy={'babička': 'Teta'}); m = {k: True for k in v.KINDS}; n = lambda h, z='Teta': dict(vol={'hudba': h}, hlasy={'babička': z}, mel=m)
    ok('jedna zmena = bez otazky', v.watch('a', o, n(50)) == []); ok('stejne video podruhe = bez otazky', v.watch('a', o, n(40)) == []); q = v.watch('b', o, n(60)); ok('druhe video = otazka', q == [('hlasitost', 'hudba', 50)], q); v.learn(*q[0], True); ok('zapamatovano', v.learnt()['hlasitost'] == {'hudba': 50}); v.setting(ucit=False); ok('vypnute uceni nic nepouzije', v.learnt()['hlasitost'] == {}); ok('a nic si nepamatuje', v.watch('c', o, n(20)) == []); v.setting(ucit=True); ok('po zapnuti je zpatky', v.learnt()['hlasitost'] == {'hudba': 50}); v.forget('hlasitost', 'hudba'); ok('zapomenuto', v.learnt()['hlasitost'] == {})
def stahovani():
    data = os.urandom(5 << 20); sha = hashlib.sha256(data).hexdigest(); st = dict(cut=2, n=0, bad=False)
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(s, *a): pass
        def do_GET(s):
            st['n'] += 1; r = s.headers.get('Range'); a = int(r[6:-1]) if r else 0; b = data[a:] if not st['bad'] else b'x' * (len(data) - a); s.send_response(206 if r else 200); s.send_header('Content-Length', str(len(b))); s.end_headers()
            if st['cut']: st['cut'] -= 1; s.wfile.write(b[:len(b) // 3]); s.wfile.flush(); s.connection.close(); return
            s.wfile.write(b)
    h = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=h.serve_forever, daemon=True).start(); u = 'http://127.0.0.1:%d/x' % h.server_port; p = os.path.join(T, 'dl', 'a.bin'); seen = []
    v.pull(u, p, len(data), sha, seen.append, say, 't'); ok('stazeni prezije dva vypadky', open(p, 'rb').read() == data and st['n'] == 3, st); ok('ukazatel jen roste', seen == sorted(seen)); os.remove(p); c = [0]
    def stop(x):
        c[0] += 1
        if c[0] > 3: raise v.Cancel()
    try: v.pull(u, p, len(data), sha, say, stop, 't')
    except v.Cancel: pass
    a = os.path.getsize(p + '.part'); f = []; v.pull(u, p, len(data), sha, f.append, say, 't'); ok('po zruseni navaze', 0 < a == f[0] and open(p, 'rb').read() == data, (a, f[:1])); os.remove(p); st['bad'] = True; ok('poskozeny soubor pozna', refused(lambda: v.pull(u, p, len(data), sha, say, say, 't')) and not os.path.exists(p) and not os.path.exists(p + '.part')); h.shutdown()
def verze():
    from zvuk import verze as V; from types import SimpleNamespace as N; from huggingface_hub.errors import RepositoryNotFoundError; old = os.environ['HF_HOME']; os.environ['HF_HOME'] = os.path.join(T, 'hf2'); r = 'Lightricks/LTX-Video'; ok('verze je presna', V.at(r)['revision'] == V.PIN[r] and all(re.fullmatch('[0-9a-f]{40}', x) for x in V.PIN.values()))
    d = os.path.join(T, 'hf2', 'hub', 'models--Lightricks--LTX-Video', 'refs'); os.makedirs(d); open(os.path.join(d, 'main'), 'w').write('a' * 40); ok('stazene modely se nestahuji znovu', V.at(r)['revision'] == 'a' * 40); os.environ['HF_HOME'] = old
    miss = [x for c in (None, ('RTX', 11.9)) for x, _ in v.needed(c, True, True) if x not in V.PIN]; src = ' '.join(open(os.path.join(p_, f), encoding='utf-8').read() for p_, _, F in os.walk(os.path.join(D, 'engine')) for f in F if f.endswith('.py') and os.path.basename(p_) in ('engine', 'zvuk')); free_ = [m_[0] for m_ in re.finditer(r"(?:hf_hub_download|snapshot_download|(?:Tokenizer|Model|Pipeline|Classification|Detection|Processor|Video|3DModel)\.from_pretrained)\((?!os\.path)[^\n]{0,260}", src) if 'at(' not in m_[0] and '**k' not in m_[0]]; ok('kazdy model ma verzi', not miss and not free_, (miss, free_[:3]))
    class Api:
        def model_info(s, repo, revision=None, files_metadata=True):
            if repo == r: raise RepositoryNotFoundError.__new__(RepositoryNotFoundError)
            return N(siblings=[N(rfilename='Lightricks--LTX-Video/tokenizer/a.json'), N(rfilename='jiny--model/b.bin')])
    def gone():
        try: v.whereabouts(Api(), r, 'c' * 40); return False
        except RepositoryNotFoundError: return True
    m_ = V.MIRROR; V.MIRROR = ''; a = gone(); V.MIRROR = 'my/zaloha'; w, F = v.whereabouts(Api(), r, 'c' * 40); r2, r = r, 'x/neni'; a = a and gone(); r = r2; V.MIRROR = m_; ok('kdyz original zmizi, vezme se nase kopie', a and w == ('my/zaloha', 'main') and [n for _, n in F] == ['tokenizer/a.json'], (a, w))
def aktualizace():
    b = io.BytesIO(); top = 'openoars-main/'
    with zipfile.ZipFile(b, 'w') as Z:
        for r, _, fs in os.walk(D):
            for f in fs:
                q = os.path.join(r, f); n = os.path.relpath(q, D).replace('\\', '/')
                if n in v.FILES or n.startswith('engine/zvuk/'): x = open(q, 'rb').read(); Z.writestr(top + n, x.replace(("VERSION = '%s'" % v.VERSION).encode(), b"VERSION = '9.9.9'"))
        Z.writestr(top + '../../zlo.txt', 'x'); Z.writestr(top + 'cizi/zlo.txt', 'x')
    U = os.path.join(T, 'upd'); shutil.copytree(D, U, dirs_exist_ok=True); os.makedirs(os.path.join(U, 'hotovo'), exist_ok=True); open(os.path.join(U, 'hotovo', 'moje.mp4'), 'w').write('m'); open(os.path.join(T, 'b.zip'), 'wb').write(b.getvalue())
    code = "import sys; sys.path.insert(0, %r); import vlastni as v; z = open(%r, 'rb').read(); U = []; v.fetch = lambda u, l: U.append(u) or (z if 'codeload' in u else b\"VERSION = '9.9.9'\")\nassert v.num(v.newest()) > v.num(v.VERSION); v.install('9.9.9')\ntry: v.install('8.8.8'); print('SPATNE')\nexcept ValueError: print('HOTOVO')\nprint('VETEV', len(U) == 3 and all('/stable' in u for u in U))" % (os.path.join(U, 'engine'), os.path.join(T, 'b.zip'))
    r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONUTF8='1')); ok('aktualizace probehne a spatnou odmitne', 'HOTOVO' in r.stdout, r.stdout + r.stderr[-600:]); ok('aktualizace bere jen otestovanou vetev', 'VETEV True' in r.stdout); ok('nova verze na miste', b"'9.9.9'" in open(os.path.join(U, 'engine', 'vlastni.py'), 'rb').read()[:4000]); ok('videa zustala, cizi soubory se nezapsaly', os.path.exists(os.path.join(U, 'hotovo', 'moje.mp4')) and not os.path.exists(os.path.join(U, 'cizi')) and not os.path.exists(os.path.join(T, 'zlo.txt'))); ok('po aktualizaci nezustane rozdelana', not os.path.exists(os.path.join(U, 'engine', 'zaloha', 'unfinished.json')))
    cut = "import sys; sys.path.insert(0, %r); import os, vlastni as v; z = open(%r, 'rb').read(); v.fetch = lambda u, l: z; n = [0]; r = os.replace\ndef bad(a, b):\n    n[0] += 1\n    if n[0] == 60: %%s\n    r(a, b)\nos.replace = bad\ntry: v.install('9.9.9')\nexcept OSError: print('VRACENO')" % (os.path.join(U, 'engine'), os.path.join(T, 'b.zip')); keep_ = {}
    for r_, _, fs in os.walk(os.path.join(U, 'engine')): keep_.update({os.path.join(r_, f): None for f in fs if f.endswith('.py') and 'zaloha' not in r_})
    for f in keep_: open(f, 'ab').write(b'# old\n'); keep_[f] = open(f, 'rb').read()
    go = lambda c: subprocess.run([sys.executable, '-c', c], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONUTF8='1')); whole = lambda: all(open(f, 'rb').read() == d for f, d in keep_.items())
    r = go(cut % "raise OSError('disk')"); ok('chyba uprostred aktualizace vrati stare soubory', 'VRACENO' in r.stdout and whole(), r.stdout + r.stderr[-1500:])
    go(cut % 'os._exit(9)'); mixed = not whole(); r = go('import sys; sys.path.insert(0, %r); import vlastni' % os.path.join(U, 'engine')); ok('prerusena aktualizace se pri startu vrati', mixed and whole(), (mixed, r.stderr[-400:]))
    ok('stara verze v zaloze', os.path.exists(os.path.join(U, 'engine', 'zaloha', 'engine', 'vlastni.py')))
def znacky():
    from zvuk import znacka as Zn; import imageio_ffmpeg as Im, cv2 as cv; r_ = np.random.default_rng(1); base = cv.resize(r_.integers(40, 210, (24, 42, 3), np.uint8), (1344, 768), interpolation=cv.INTER_CUBIC)
    def film(n, mark):
        p = os.path.join(T, n); w = Im.write_frames(p, (1344, 768), fps=12, codec='libx264', quality=7); w.send(None)
        for k in range(36): f = np.roll(base, 5 * k, 1); w.send((np.ascontiguousarray(mark(k, f)).tobytes()))
        w.close(); return v.opened(p)
    full = film('naše z jiného pc.mp4', lambda k, f: Zn.picture(f)); half = film('pul.mp4', lambda k, f: Zn.picture(f) if k < 18 else f); side = film('strana.mp4', lambda k, f: np.hstack([Zn.picture(f)[:, :672], f[:, 672:]])); none = film('cizi.mp4', lambda k, f: f)
    ok('nase podepsane video pozna i bez zaznamu, cizi a slepene ne', full['ours'] and re.fullmatch('[A-Za-z0-9_-]+', full['name']) and full['info']['koren'] == full['name'] and not any(x['ours'] for x in (half, side, none)), [x['ours'] for x in (full, half, side, none)])
    from zvuk import znacka, pohyb; import cv2; g = np.random.default_rng(3); big = cv2.GaussianBlur(g.integers(0, 256, (700, 1100, 3), np.uint8), (0, 0), 5); big = cv2.normalize(big, None, 0, 255, cv2.NORM_MINMAX)
    def film(name, sign, cut=None):                                                # a picture that slowly moves
        p = os.path.join(T, name); w = imageio_ffmpeg.write_frames(p, (640, 384), fps=30, codec='libx264', macro_block_size=1, output_params=['-crf', '18']); w.send(None); F = []
        for i in range(60): f = (big if cut is None or i < cut else 255 - big[::-1])[60 + 2 * i:444 + 2 * i, 100 + 3 * i:740 + 3 * i].copy(); F.append(f); w.send((znacka.picture(f) if sign else f).tobytes())
        w.close(); return p, F
    a, F = film('a.mp4', True); b, _ = film('b.mp4', False); ok('znacka v obraze', 'obraz' in znacka.check(a), znacka.seen(a)); ok('bez znacky nic nehlasi', not znacka.check(b), znacka.seen(b)); c = os.path.join(T, 'c.mp4')
    subprocess.run([FF, '-v', 'error', '-y', '-i', a, '-vf', 'scale=480:-2', '-crf', '27', c], check=True); ok('znacka prezije zmenseni', znacka.seen(c) > 7.5, znacka.seen(c)); d = np.abs(znacka.picture(F[0]).astype(int) - F[0]); ok('znacka neni videt', d.mean() < 2 and d.max() < 9, (d.mean(), d.max()))
    s = os.path.join(T, 's.wav'); x = (np.convolve(g.standard_normal((44100 * 6, 2)).ravel(), np.ones(6) / 6, 'same').reshape(-1, 2) * 6000).astype('<i2')
    with wave.open(s, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(x.tobytes())
    n = znacka.heard(s); znacka.sound_file(s); ok('znacka ve zvuku', n < 5 and znacka.heard(s) > 6.2 and wave.open(s).getnchannels() == 2, (n, znacka.heard(s)))
    box = (300, 180, 160, 120); M, lo, hi = pohyb.follow(iter(F), 20, box); e = max(np.abs(M[i][:2, 2] - (-3 * (i - 20), -2 * (i - 20))).max() for i in range(60)); ok('sleduje pohyb', e < 3 and (lo, hi) == (0, 59), (e, lo, hi))
    M, lo, hi = pohyb.follow(iter(film('d.mp4', False, 40)[1]), 20, box); ok('strih zastavi sledovani', (lo, hi) == (0, 39), (lo, hi)); M, lo, hi = pohyb.follow(iter([np.full((384, 640, 3), 90, np.uint8)] * 20), 5, box); ok('prazdna plocha se nehne', pohyb.moved(M, box) < .1 and hi == 19)
    f = F[30].copy(); pohyb.put_back(f, F[30][180:300, 300:460], np.ones((120, 160), np.float32), np.eye(3), box); ok('vlozeni na stejne misto nic nezmeni', (f == F[30]).all()); z = pohyb.Seat(160, 120)(F[30][180:300, 300:460], F[30][180:300, 300:460]); ok('stejny kus se neohne', np.abs(z.astype(int) - F[30][180:300, 300:460]).mean() < 1)
def zvetseni():
    import torch; from zvuk import zvetsi as Z, znacka; a = video('zv', sec=1); b = os.path.join(T, 'zv.mp4'); st = torch.get_num_threads(); torch.manual_seed(0); Z._m['net'] = Z.Net(8, 1).eval(); [torch.nn.init.zeros_(x) for x in Z._m['net'].body[-1].parameters()]; Z._m['net'].load_state_dict(Z._m['net'].state_dict())   # an empty model: only the way of the picture is tested
    Z.film(a, b, (960, 540), T, 'cpu', lambda x: znacka.picture(np.ascontiguousarray(x))); ok('zvetseni ma rozmer a delku', v.frame(b, .5, (4000, 4000)).size == (960, 540) and abs(v.probe(b)[0] - 1) < .1); x, y = (np.asarray(v.frame(q, .5, (4000, 4000)).resize((96, 54))).astype(int) for q in (a, b)); ok('zvetseni nemeni obraz', abs(x - y).mean() < 14, abs(x - y).mean()); ok('zvetseni ma znacku', znacka.seen(b) > 7.5, znacka.seen(b))
    p0 = v.frame(a, .5, (4000, 4000)); Z.film(a, b, p0.size, T, 'cpu', lambda x: x); p1 = v.frame(b, .5, (4000, 4000)); x, y = np.asarray(p0).astype(int), np.asarray(p1).astype(int); ok('vyhlazeni nemeni velikost ani obraz', p1.size == p0.size and abs(x - y).mean() < 12, abs(x - y).mean()); q_ = torch.rand(1, 3, 20, 20); r_ = Z.crisp(q_); ok('doostreni nepretece a rovnou plochu nemeni', float(r_.min()) > -.01 and float(r_.max()) < 1.01 and float((Z.crisp(q_ * 0 + .4) - .4).abs().max()) < 1e-4 and float(r_.std()) > float(q_.std()))
    Z._m.clear(); d = os.path.join(T, 'zvm'); os.makedirs(d); open(os.path.join(d, 'realesr-general-x4v3.pth'), 'wb').write(b'jiny soubor'); u = Z.URL; Z.URL = 'file://' + os.path.join(d, 'realesr-general-x4v3.pth').replace(os.sep, '/') if os.name != 'nt' else 'file:///' + os.path.join(d, 'realesr-general-x4v3.pth').replace(os.sep, '/')
    ok('podvrzeny model odmitne', refused2(lambda: Z.load(d))); Z.URL = u; Z._m.clear()
def obliceje():
    from zvuk import oblicej as O; N, H, W = 24, 384, 672; fr = np.random.default_rng(0).integers(60, 180, (N, H, W, 3)).astype(np.uint8)
    class D:                                                                       # stands in for the detector: two neighbours that move, a close-up, and something seen only once
        i = -2
        def setInputSize(s, a): pass
        def detect(s, f): s.i += 2; F = [[100 + s.i, 100, 24, 30], [160 + s.i, 104, 24, 30], [350, 50, 200, 240]] + ([[600, 300, 24, 30]] if s.i == 6 else []); return 1, np.array(F, np.float32)
    O._m['d'] = D(); L = O.tracks(fr, T); O._m.clear(); ok('obliceje: jen male a stale', len(L) == 2, len(L)); G = O.groups(L, W, H, 2); ok('obliceje: sousede v jednom vyrezu', len(G) == 1 and len(G[0][0]) == 2, len(G)); F, P, w, h = G[0]
    ok('obliceje: vyrez je v obraze', (P >= 0).all() and (P[:, 0] + w <= W).all() and (P[:, 1] + h <= H).all() and w <= W / 3 + 2, (w, h)); new = np.stack([fr[i, y:y + h, x:x + w] for i, (x, y) in enumerate(P)]); b = O.back(fr, new, F, P, w, h); ok('obliceje: stejny vyrez nic nezmeni', np.abs(b.astype(int) - fr).max() <= 1)
    b = O.back(fr, 255 - new, F, P, w, h); d = np.abs(b.astype(int) - fr).max(-1).max(0); ok('obliceje: meni jen obliceje', d[115, 125] > 5 and not d[:, 300:].any() and not d[200:].any()); ok('bez obliceju nic', O.groups([], W, H) == [])
def slovnik():                                                                     # the look of things added to a short idea
    from zvuk import opravy as Op, slovnik as Lk; ok('konci zustane, at neni rozkaz, komin lokomotivy neni z cihel', Op.fix('kocka na konci mola', 'cs') == 'kočka na konci mola' and Op.wish('Ať se ryba koukne. Prší, ať chce nebo ne.') == 'Ryba se koukne. Prší, ať chce nebo ne.' and Op.wish('Nech kočku spát.', 'cs') == 'Nech kočku spát.' and Op.wish('Nech pláva ryba.', 'sk') == 'Pláva ryba.' and 'bricks' not in Lk.enrich('A steam locomotive with a tall chimney.') and 'bricks' in Lk.enrich('A chimney on a roof.'))
    from zvuk import opravy as Op; u_ = v.UI; v.UI = 'en'; Q_ = [('cs', 'cerveny traktor jede po poli a v dalce stoji kostel', 'červený traktor jede po poli a v dálce stojí kostel'), ('cs', 'Cerna kocka spi na okne', 'Černá kočka spí na okně'), ('cs', 'Trakotr jede po poli.', 'Traktor jede po poli.'), ('de', 'ein roter traktor faehrt ueber das feld', 'ein roter traktor fährt über das feld'), ('es', 'una nina juega en el jardin', 'una niña juega en el jardín'), ('fr', 'le chateau est entoure de forets', 'le château est entouré de forêts'), ('pl', 'w oddali stoi kosciol', 'w oddali stoi kościół'), ('en', 'a red tractor drives accross the field', 'a red tractor drives across the field')]
    bad = [(l, x, v.lang(x), Op.fix(x, l)) for l, x, y in Q_ if v.lang(x) != l or y and Op.fix(x, l) != y]; v.UI = u_; ok('bez hacku: jazyk pozna i s anglickym oknem, hacky a preklepy opravi', not bad, bad)
    F_ = ['Liška v lese', 'Liška v zimním lese', 'Liška běží v lese', 'Rezavá liška v lese']; f3 = ['Liška v lese'] * 3
    ok('zepta se az po treti stejne scene s jednim jinym slovem', [Op.slip(x, b) for x, b in (('Loďka v lese', f3), ('Los v lese', f3), ('Loďka v lese', f3[:2]), ('Liška v lese', f3), ('Lišky v lese', f3), ('Loďka na jezeře', f3), ('Loďka v lese', f3 + ['Loďka v lese']), ('Loďka v lese', []), ('Liška', f3))] == [('loďka', 'liška'), ('los', 'liška')] + [None] * 7)
    B_ = Op.library(); ok('knihovna zna zaklad i frezku', len(B_) > 50000 and all(x in B_ for x in ('fox', 'boat', 'forest', 'milling machine', 'polar bear', 'elk')) and 'tree' in B_['forest'][3] and not any(v.STOP.search(x) for x in B_), [x for x in B_ if v.STOP.search(x)][:12])
    ok('spravny text neopravuje', all(Op.fix(x, 'cs') == x for x in ('Dřevěná plachetnice pluje kolem majáku při západu slunce.', 'Karel jede do Brna autem Škoda.', 'Loď zvedá vesla a LED světla září.')))
    ok('rady ke scene', all(v.tip(x, 5, None) for x in ('Vojáci energicky pochodují.', 'Loď pluje a potom zakotví.', 'V ruce drží lžíci.')) and not any(v.tip(x, 5, None) for x in ('Loď pomalu pluje po klidné hladině.', 'Roleta pomalu sjíždí dolů.', 'A red tractor drives across the field.')))
    from zvuk import slovnik as L; X_ = [l.rstrip('\n').split('|') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'traps.txt'), encoding='utf-8') if l[0] != '#']; b_ = [s for s, b in X_ if any(x != 'zzz' and x in L.enrich(s)[len(s):] for x in b.split(','))]; ok('knihovna: %d chytaku' % len(X_), not b_ and len(X_) > 100, b_)
    b_ = [t for t in ('A fox runs in snow.', 'A green tractor drives on a field.', 'A crane lifts a steel beam.', 'A treasure chest on a beach.', 'A stone well in a village.', 'A saw cuts a plank.', 'A bat flies at night.', 'A steam train crosses a bridge.', 'A police car with lights.', 'A forest path.', 'A Viking longship on the sea.') if L.enrich(t).count(' has ') + ('all around' in L.enrich(t)) == 0]; ok('knihovna: bezne veci popis neztratily', not b_, b_)
    from zvuk import misto as M9; on_ = np.zeros((352, 352), np.float32); on_[100:250, 100:250] = .9; im_ = lambda c: np.where(on_[..., None] > 0, np.array(c, np.uint8), np.uint8(200)); sa_ = [.1] * len(M9.COLOURS); sa_[M9.COLOURS.index('blue')] = .8
    ok('silueta nema spatnou barvu', M9.coloured(im_((14, 12, 10)), on_, sa_, ['brown']) and not M9.coloured(im_((40, 60, 190)), on_, sa_, ['red']) and M9.coloured(im_((40, 60, 190)), on_, sa_, ['blue']))
    from zvuk import slovnik as L; ok('slovnik: sloveso neni vec', L.things('A clock pendulum swings, zoom in.') == ['clock pendulum'] and 'swing' in L.things('A boy swings on a swing in a park.') and 'swings' in L.things('Two swings in a park.')); e = L.enrich; D = L.load(); a = e('A fox walks through snow.'); ok('slovnik: liska', a.startswith('A fox walks through snow. The fox has thick orange-red fur') and 'covers the ground' not in a and 'camera stays still' in a, a); ok('slovnik: misto popise, jen kdyz je samo hlavni', 'Tall trees' in e('A dark old forest.') and 'Tall trees' not in e('Sushi in a forest.') and 'grass' not in e('A wind turbine on a green meadow.'))
    ok('slovnik: barva od cloveka', 'glossy blue paint' in e('A blue car drives.') and 'silver' not in e('A blue car drives.')); ok('slovnik: delsi jmeno ma prednost', 'plush' in e('A teddy bear sits.') and 'muzzle' not in e('A teddy bear sits.')); ok('slovnik: mnozne cislo', 'Each of the wolves has' in e('Three wolves run at night.') and 'daylight' not in e('Three wolves run at night.'))
    ok('slovnik: kamera a svetlo od cloveka', 'camera stays' not in e('A fox runs. The camera follows it.')); f = e('The outdoor cloth blinds slowly go down in the garden.', True); ok('slovnik: k fotce jen pohyb', 'without any folds' in f and 'flower beds' not in f and 'camera' not in f, f); ok('slovnik: bouri neuklidni', 'small regular waves' not in e('A ship sails on a stormy sea.') and 'small regular waves' in e('The sea.') and 'small regular waves' not in e('A stormy sea.')); x = 'word ' * 70; ok('slovnik: dlouhy popis nemeni', e(x) == x)
    bad = [k for k, _, _, look in D if v.STOP.search(k + ' ' + look) or '{' in re.sub(r'\{[^{}]+\}', '', look)]; ok('slovnik: bez zakazanych slov a chyb', not bad and len(D) > 700, (len(D), bad[:5])); w = [l.split('\t') for l in open(L.FILE.replace('.txt', '_wiki.txt'), encoding='utf-8') if '\t' in l and l[0] != '#']; ok('slovnik: kazda vec z Wikipedie ma odkaz', len(w) > 90 and all(re.match('(en|simple):.', x[1]) for x in w))
def amd():                                                                         # the installer on Windows picks PyTorch by the name of the card
    if os.name != 'nt': return print('--    amd: jen na Windows')
    f = lambda n: subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(v.HERE, 'zvuk', 'amd.ps1')], env=dict(os.environ, OO_GPU=n), capture_output=True, text=True).stdout.strip()
    o = {n: f(n) for n in ('AMD Radeon RX 9070 XT', 'AMD Radeon RX 9060 XT', 'AMD Radeon RX 7900 XTX', 'AMD Radeon RX 7800 XT', 'AMD Radeon RX 7700 XT', 'AMD Radeon RX 7700S', 'AMD Radeon RX 7600 XT', 'AMD Radeon(TM) 8060S Graphics', 'AMD Radeon RX 6800 XT', 'AMD Radeon(TM) Graphics', 'NVIDIA GeForce RTX 3060')}
    ok('karta AMD se pozna podle nazvu', list(o.values()) == ['gfx1201', 'gfx1200', 'gfx1100', 'gfx1101', 'gfx1101', 'gfx1102', 'gfx1102', 'gfx1151', 'old', '', ''], o)
def preklad():                                                                     # names the translator does not know are put right in its own sentence
    from zvuk import preklad as Q, opravy as Op, slovnik as L; W = lambda t: [E[0] for _, _, E in Q.wanted(t)]
    X_ = {'Kladka zvedá bednu.': ['pulley'], 'Kos zpívá.': ['blackbird'], 'Děda kosí trávu kosou.': ['scythe'], 'Slepice vyběhla z kurníku.': ['chicken coop'], 'Strom v parku.': [], 'Pije kávu ze sklenice.': [], 'Matka drží dítě.': [], 'Dva hasáky a úhlové brusky.': ['pipe wrench', 'angle grinder'], 'muz hraje na niněru': ['hurdy-gurdy'], 'Soudce sedí.': [], 'Žena pila čaj.': []}
    b_ = {t: W(t) for t, w in X_.items() if W(t) != w}; ok('nazvy ve vsech padech a nic navic', not b_, b_); ok('vzacne slovo neni preklep', Op.fix('Loutna leží na stole.', 'cs') == 'Loutna leží na stole.' and Op.fix('Trakotr jede.', 'cs') == 'Traktor jede.')
    ok('vzhled jen u vzacnych veci', L.looks('A woman sits at a spinning wheel in a cottage.').count(' has ') == 1 and not L.looks('A red tractor stands on a field.') and 'wooden pole' in L.looks('A knight holds a halberd.') and L.looks('Two pipe wrenches lie on a table.'), L.looks('Two pipe wrenches lie on a table.'))
    n_ = [E[0] for _, _, E in Q.terms()]; ok('preklad: aspon 500 nazvu bez zakazanych slov', len(n_) > 500 and not any(v.STOP.search(x) for x in n_)); D_ = {x[0] for x in L.load()}; ok('vetsina nazvu ma i popis', sum(x in D_ for x in n_) > .8 * len(n_), [x for x in dict.fromkeys(n_) if x not in D_])
    if not os.environ.get('OO_HF'): print('--    preklad: bez prekladace (OO_HF = slozka s modely)'); return
    S_ = ('Na dvoře je hoblík.', 'Větroň stojí vedle domu.', 'Muž drží hasák a směje se.', 'Dva kosi sedí na větvi.', 'Babička krájí bábovku.'); c_ = "import sys, json; sys.path.insert(0, sys.argv[1]); import vlastni as v; print('@' + json.dumps({t: v.english(t, 'cs') for t in json.loads(sys.argv[2])}))"
    o = subprocess.run([sys.executable, '-c', c_, v.HERE, json.dumps(S_)], env={**os.environ, 'OO_MODELS': os.environ['OO_HF'], 'HF_HOME': os.environ['OO_HF'], 'HF_HUB_OFFLINE': '1'}, capture_output=True, text=True).stdout; o = json.loads(o.split('@')[-1])
    ok('spatne slovo se vymeni ve vete', o['Na dvoře je hoblík.'] == "There's a hand plane in the yard." and 'glider' in o['Větroň stojí vedle domu.'] and 'pipe wrench and laughs' in o['Muž drží hasák a směje se.'] and 'Two blackbirds' in o['Dva kosi sedí na větvi.'] and 'bundt cake' in o['Babička krájí bábovku.'] and not any(v.STOP.search(x) for x in o.values()), o)
def barva():                                                                       # the second half of the check answers only for colours; needs the real model of the check, without it there is nothing to try
    from zvuk import misto as Mt; import torch as t_; from safetensors.torch import save_file as sf_; i_ = np.full((200, 300, 3), 90, np.uint8); i_[60:150, 90:220] = 200, 30, 30; w_ = ['car', 'red car']; Mt._m.clear()
    try: a_ = Mt.look([i_], w_, [1])[0]
    except OSError: print('--    barva: the model of the check is not here'); return
    ok('barvy: bez druhe pulky jako dosud', np.array_equal(a_, Mt.look([i_], w_)[0]) or 'tint' in Mt._m)
    d_ = {k: v_ + .05 * t_.randn_like(v_) for k, v_ in Mt._m['m'].decoder.state_dict().items()}; f_ = os.path.join(T, 'barva.safetensors'); sf_({k: x_.contiguous() for k, x_ in d_.items()}, f_); os.environ['OO_TINT'] = f_; Mt._m.clear(); b_ = Mt.look([i_], w_, [1])[0]; os.environ.pop('OO_TINT'); Mt._m.clear(); ok('barvy: druha pulka odpovida jen na barvu', np.abs(b_[0] - a_[0]).max() < 1e-5 and np.abs(b_[1] - a_[1]).max() > 1e-4)
def nacrt():                                                                       # the second sketch gets the look from the library, the text of the better one goes on
    from zvuk import slovnik as L, denik as Y; from safetensors.torch import load; import torch, types; L.load(); L._m['d'] = [x for x in L._m['d'] if x[1] not in ('printing press', 'anvil')]; z = L.remind('A printing press stands in a hall.'); ok('frezka ma popis z knihovny, liska ho nepotrebuje', z.startswith('The printing press is a machine used') and not L.remind('A fox runs.') and not L.remind('A printing press.', {'fox'}), z); z = L.remind('A nuclear reactor stands near an anvil.'); ok('popis neni prazdny a vzhled ma prednost', 'is an .' not in z and 'reactor is any' in z and 'conical' in z, z)
    keep = v.encode, v.english, Y.hard; got = []; v.english = lambda t, l=None: 'A printing press stands in a hall.'; v.encode = lambda X, say: got.append(X) or [(torch.full((1, 2, 4), float(i)), torch.ones(1, 2)) for i in range(len(X))]; old = set(os.listdir(v.IN)); N = dict(text='Frézka stojí v hale.', img=None, end=None, sec=None, join=True)
    def job(**k):
        got.clear(); v.make([dict(N)], '', 1, False, say, **k); f = (set(os.listdir(v.IN)) - old).pop(); r = load(zipfile.ZipFile(os.path.join(v.IN, f)).read('a0.emb')); os.remove(os.path.join(v.IN, f)); return got[0], r
    try:
        X, e = job(); ok('popis ceka na druhy nacrt', 'machine tool' not in X[0] and 'used for printing' in X[1] and float(e['e2'][0, 0, 0]) == 1, X); X1, e1 = job(detail=False); ok('bez doplnovani popisu nic nepridava', 'e2' not in e1 and not any('used for printing' in x for x in X1), X1)
        N['volby'] = dict(den='Noc'); X3, e3 = job(); N['volby'] = {}; ok('vyber z menu jde k modelu presne a nema denni svetlo', 'soft moonlight' in X3[0] and 'moonlight' in X3[1] and 'daylight' not in X3[0], X3)
        Y.hard = lambda **k: [('printing press', 3, 2, 0)]; X2, e2 = job(); ok('co dvakrat chybelo, dostane popis hned', 'used for printing' in X2[0] and 'e2' not in e2, X2)
    finally: v.encode, v.english, Y.hard = keep
    src = open(os.path.join(v.HERE, 'worker.py'), encoding='utf-8').read(); from zvuk import misto as M; ok('barvy, ktere vec ma mit', [L.colours(*x) for x in (('red tractor',), ('polar bear',), ('polar bear', 'at night'), ('cat',), ('car',), ('golden retriever',))] == [['red'], ['white'], [], [], [], ['yellow']])
    im = np.zeros((384, 672, 3), np.uint8) + 90; im[100:300, 200:500] = (30, 60, 200); a_ = np.zeros((352, 352), np.float32); a_[95:270, 108:258] = .9; lk = M.look; M.look = lambda F_, W, hues=(): [np.stack([a_ if 'tractor' in w and 'red' not in w else a_ * .98 if 'red' in w else a_ * 0 for w in W]) for _ in F_]; g = dict(np=np, re=re, say=lambda *a: None)
    exec(src[src.index('def watch('):src.index('def render(')], g)
    try: r = [g['watch']([im, im], w) for w in (['red tractor|red'], ['blue tractor|blue'], ['tractor'], ['red tractor|red', '>tractor'], ['house|white'])]; ok('modry traktor neni cerveny', [x[1][:1] for x in r] == [['red tractor'], [], [], ['red tractor'], ['house']] and r[1][0] == 1, r)
    finally: M.look = lk
    src = src[src.index('WHY = {}'):src.index('def refine(')]
    for marks, want in (((.2, 1.), [0, 1, 1]), ((.6, .2), [0, 1, 0]), ((1.,), [0, 0])):                 # (marks of the sketches, which text each computing got); the last one is the big picture
        used = []; m = iter(marks); mod = types.SimpleNamespace(config=types.SimpleNamespace(scaling_factor=1), latents_mean=0, latents_std=1)
        def p(**k): used.append(int(k['prompt_embeds'][0, 0, 0])); return types.SimpleNamespace(frames=torch.zeros(1)) if 'denoise_strength' not in k else 1 / 0
        p.transformer = p.vae = mod; q = lambda **k: types.SimpleNamespace(frames=torch.zeros(1)); q.latent_upsampler = mod
        g = dict(torch=torch, np=np, time=time, DEV='cpu', DT=torch.float32, step=None, _s=[0], say=lambda *a: None, prog=lambda *a, **k: None, on=lambda *a, **k: None, znacka=types.SimpleNamespace(xmp=None, mark=None), rough=lambda *a: [1], souhra=types.SimpleNamespace(on=lambda *a: None, now=dict(seen=[], weight=0)), denik=types.SimpleNamespace(add=lambda *a: None, cause=lambda *a: 'scene', pair=lambda *a: None)); g['watch'] = lambda see, w, ask=False: (0., ['printing press']) if ask == 'all' else (lambda z: (z, [] if z == 1 else ['printing press']))(next(m)); exec(src, g)
        try: g['render'](p, q, dict(frames=25), None, e, ['printing press'])
        except ZeroDivisionError: pass
        ok('nacrt %s' % (marks,), used == want, used)
def smycka():                                                                      # small AI -> sketch -> check -> another description -> diary -> the next video begins with what worked
    from zvuk import denik as Y, mala, slovnik as L; import torch, types; from safetensors.torch import load; keep = v.encode, v.english, v.dream, Y.FILE; Y.FILE = os.path.join(T, 'smycka.txt'); os.path.exists(Y.FILE) and os.remove(Y.FILE); got, asked = [], []; old = set(os.listdir(v.IN)); W = {}
    v.english = lambda t, l=None: dict([('Jen frézka.', 'A printing press.'), ('Frézka stojí v hale.', 'A printing press stands in a hall.')]).get(t, t); v.encode = lambda X, say: got.append(X) or [(torch.full((1, 2, 4), float(i)), torch.ones(1, 2)) for i in range(len(X))]; v.dream = lambda J, say=None: asked.append(J) or ['It stands in a bright hall.' if w == 'scena' else 'It is large in the front.' for *_, w in J]
    def job(**k): v.make([dict(text='Jen frézka.', img=k.pop('img', None), end=None, sec=5, join=True)], '', 1, False, say, ai=True, written=W, **k); f = (set(os.listdir(v.IN)) - old).pop(); z = zipfile.ZipFile(os.path.join(v.IN, f)); J, e = json.loads(z.read('ulohy.json'))[0], load(z.read('a0.emb')); z.close(); os.remove(os.path.join(v.IN, f)); return J, e
    try:
        J, e = job(); X = got[-1]; ok('mala AI dopise scenu, vzhled je z knihovny', 'bright hall' in X[0] and 'printing press' in X[0].lower() and 'used for printing' in X[0] and asked[0][0][2] == 'scena' and asked[0][0][1] and W['Jen frézka.'][:2] == ['It stands in a bright hall.', 'It is large in the front.'] and asked[0][2][2] == 'fix:printing press', (X[0], asked)); ok('dalsi nacrt ma jednodussi scenu', J['cesty'][0][0] == 'scena' and J['cesty'][0][-2:] == ['zblizka', 'fix:printing press'] and 'e%d' % len(J['cesty'][0]) in e and 'large in the front' in ' '.join(X[1:]), (J['cesty'], X))
        n = len(asked); W['Jen frézka.'] = ['It stands in a garden.', 'It is large in the front.']; job(); ok('zmenena scena zustane a znovu se nevymysli', 'garden' in got[-1][0] and len(asked) == n, got[-1][0]); W['Jen frézka.'] = ['']; job(); ok('smazana scena se nepridava', 'bright hall' not in got[-1][0] and 'large in the front' not in ' '.join(got[-1]) and len(asked) == n, got[-1])
        from zvuk import misto as M_; lk_ = M_.look; M_.look = lambda F_, W_, hues=(): [np.stack([np.full((352, 352), .02, np.float32) for w in W_]) for _ in F_]; from zvuk import kontrola as K_; hp_, bp_ = v.has_person, K_.bad_picture; v.has_person = K_.bad_picture = lambda im: False; p_ = os.path.join(T, 'bez_dveri.png'); Image.new('RGB', (640, 384), '#456').save(p_); e_ = v.english; v.english = lambda t, l=None: 'The camera goes through the door.'
        try: J, _ = job(img=p_); ok('dvere nejsou na fotce, oprava je pripravena', 'fix:door' in J['cesty'][0] and 'comes into view' in got[-1][0] and any(x.startswith('The camera moves steadily forward. A closed door') for x in got[-1]), (J['cesty'], got[-1]))
        finally: M_.look = lk_; v.has_person, K_.bad_picture = hp_, bp_; v.english = e_; n = len(asked)
        J, _ = job(film=True); a_ = got[-1][0]; J2, _ = job(film=False); ok('vzhled filmovy nebo realisticky', 'Cinematic' in a_ and J.get('filtr') == 'film' and 'documentary' in got[-1][0] and 'Cinematic' not in got[-1][0] and 'filtr' not in J2, (a_, got[-1][0])); n = len(asked)
        W.clear(); job(detail=False); ok('jen muj text = bez male AI', len(asked) == n and not W); v.dream = lambda J, say=None: []; J, _ = job(); ok('bez male AI jako drive', J['cesty'][0][0] == 'slovnik', J['cesty']); v.dream = lambda J, say=None: ['A naked man.' if False else 'It stands in a bright hall.'] * len(J); W.clear()
        for _ in range(3): Y.add('video', ['printing press'], [(20, ['printing press']), (90, [])], 5, ['scena', 'zblizka'])
        ok('denik si pamatuje, co pomohlo', Y.order(['printing press'], ['scena', 'zblizka']) == ['zblizka', 'scena'] and Y.order(['fox'], ['scena', 'zblizka']) == ['scena', 'zblizka']); J, _ = job(); ok('priste zacne tim, co zabralo', J['cesty'][0][0] == 'zblizka', J['cesty'])
        ok('fakta pro malou AI', 'print' in L.facts('A printing press.') and L.facts('Xyzzy.') == '', L.facts('A printing press.')); ok('kdo muze mit malou AI', mala.able(('x', 12)))
        d_ = os.path.join(T, 'mala_ai'); os.makedirs(d_, exist_ok=True); json.dump([['A fox.', '', 'scena']], open(os.path.join(d_, 'in.json'), 'w')); r = subprocess.run([sys.executable, os.path.join(v.HERE, 'zvuk', 'mala.py'), os.path.join(d_, 'in.json'), os.path.join(d_, 'out.json')], capture_output=True, text=True, encoding='utf-8', errors='replace', env=dict(os.environ, HF_HOME=d_, HF_HUB_OFFLINE='1', PYTHONUTF8='1')).stdout
        ok('noc a dno more na zacatku popisu', L.mood('A village at night.').startswith('Night') and L.mood('An excavator at the bottom of the sea.').startswith('Underwater') and not L.mood('A knight by the sea.') and L.things(L.mood('At night.') + ' A village.') == ['village'] and L.things(L.mood('Underwater.') + ' A fish.') == ['fish'], [L.things(L.mood(x)) for x in ('night', 'underwater')])
        ok('hybat se ma kour, ne chalupa', L.mover('A small wooden cottage stands on a snowy meadow, smoke rises from the chimney.') == '' and L.mover('A red tractor drives across a field.') == 'red tractor' and L.mover('A ship sails at night.') == 'ship', L.mover('A red tractor drives across a field.'))
        c_ = dict(sys=sys); src_ = open(os.path.join(v.HERE, 'worker.py'), encoding='utf-8').read(); exec(src_[src_.index('def child('):src_.index('def invent(')], c_); why = ''
        try: c_['child']([sys.executable, '-c', 'print(1)']); c_['child']([sys.executable, '-c', 'raise ValueError("zvuk dosla pamet")'])
        except RuntimeError as x: why = str(x)
        ok('zvuky reknou, proc se nepovedly', 'zvuk dosla pamet' in why, why)
        ok('frezka patri do dilny, kdyz misto nikdo nerekl', 'workshop' in L.mood('A milling machine milling a piece of iron') and not L.mood('A lathe in a forest.') and not L.mood('A lathe in the woods.') and 'cutter' in L.does('A milling machine milling a piece of iron') and 'milling machine has' in L.enrich('A milling machine.'))
        ok('bagr opravdu kope, vesnice neni ze stejnych domu', 'bucket digs' in L.does('An excavator, as he digs at the bottom of the sea') and not L.does('A yellow excavator stands.') and 'different' in L.does('A village from above.') and not L.does('A village.'))
        ok('vec na zacatku bez clenu', L.things('Red lawn mower.') == ['red lawn mower'] and L.things('Locomotives in the mountains.')[0] == 'locomotives' and L.things('Rooster.') == ['rooster'], L.things('Red lawn mower.'))
        W_ = lambda cz, en: next((re.sub(r'\b(?:%s)\b' % w, r, en, flags=re.I) for c, w, r in v.WRONG if re.search(c, cz, re.I) and not re.search(r'\b%s\b' % r, en, re.I)), en)
        ok('kosatka neni skret, soustruh neni toustovac', W_('Kosatka v moři.', 'An orc in the sea.') == 'An orca in the sea.' and W_('Soustruh.', 'A toaster.') == 'A lathe.' and W_('Frézka v dílně.', 'A cutter in the workshop.') == 'A milling machine in the workshop.')
        ok('venkovni roleta je lamelova, latkova zustane', v.sure('Bílá venkovní roleta na domě.', 'The white outdoor blind on the house.') == 'The white outdoor roller shutter on the house.' and v.sure('Předokenní rolety.', 'Outdoor scroll blinds.') == 'Outdoor roller shutters.' and v.sure('Venkovní látková roleta.', 'Outdoor cloth blind.') == 'Outdoor cloth blind.' and v.sure('Venkovní žaluzie.', 'Outside blinds.') == 'Outside blinds.')
        from zvuk import pohyb as P_; import cv2; bg = cv2.GaussianBlur(np.random.default_rng(1).integers(0, 255, (240, 400, 3), np.uint8), (0, 0), 1.5); bg = cv2.normalize(bg, None, 0, 255, cv2.NORM_MINMAX); f_ = [np.roll(bg, 6 * k, 1)[:, 40:360] for k in range(5)]; o_ = list(P_.doubled(np.stack(f_))); true = np.roll(bg, 3, 1)[:, 40:360]; sh = lambda x: cv2.Laplacian(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), cv2.CV_64F).var(); cut = list(P_.doubled(np.stack([np.zeros((64, 64, 3), np.uint8), np.full((64, 64, 3), 200, np.uint8)])))
        ok('snimky mezi jsou ostre a na svem miste', len(o_) == 10 and np.array_equal(o_[2], f_[1]) and sh(o_[1]) > .8 * sh(true) and np.abs(o_[1][20:-20, 20:-20].astype(int) - true[20:-20, 20:-20]).mean() < 8 and set(np.unique(cut[1])) == {0}, (len(o_), round(sh(o_[1]) / sh(true), 2), np.abs(o_[1][20:-20, 20:-20].astype(int) - true[20:-20, 20:-20]).mean()))
        from zvuk import orez as O_; from safetensors.torch import save_file as sf_, load_file as lf_; f_ = os.path.join(T, 'orez.safetensors'); W1 = {'encoder.a': torch.randn(300, 300), 'decoder.w': torch.randn(200, 300), 'decoder.n': torch.randn(300)}; sf_(W1, f_); n_ = O_.small(f_, ['encoder.'], lambda k, z: len(z) > 1); W2 = lf_(f_)
        ok('orezany model pocita stejne a podruhe se nemeni', n_ > 4e5 and set(W2) == {'decoder.w', 'decoder.n'} and torch.equal(W2['decoder.w'], W1['decoder.w'].to(torch.bfloat16)) and torch.equal(W2['decoder.n'], W1['decoder.n']) and O_.small(f_, ['encoder.']) == 0, n_)
        f_ = os.path.join(T, 'orez2.safetensors'); open(f_, 'wb').write(b'rozbite'); ok('rozbity soubor orez nerozbije vic', O_.small(f_) == 0 and open(f_, 'rb').read() == b'rozbite' and not os.path.exists(f_ + '.x'))
        ok('obloha se hybe jen venku', 'Clouds drift' in L.air('A cottage stands on a snowy meadow.') and not L.air('A saw on a wooden table.') and L.air('A village at night.').startswith('A light wind') and 'water keeps moving' in L.air('A boat on a calm lake at night.') and 'water' not in L.air('A frozen lake.') and not L.air('An excavator at the bottom of the sea.') and 'grass' not in L.air('A ship on a grey sea.') and 'water keeps' in L.air('A ship on a grey sea.') and 'grass' in L.air('A tractor on a field.') and 'whitewashed' not in L.enrich('A wooden cottage stands on a meadow.') and 'see-through' in L.enrich('Smoke rises from a chimney.'))
        ok('otazky na dej', [x.split('|')[0] for x in L.asks('An excavator, as he digs at the bottom of the sea')] == ['?under water', '?digging'] and not L.asks('A fox in a forest.') and L.asks('A cottage in snow, smoke rises from the chimney.'), L.asks('An excavator, as he digs at the bottom of the sea'))
        from zvuk import kresba as K_, znacka as Z_; pic = (cv2.GaussianBlur(np.random.default_rng(3).integers(0, 255, (768, 1344, 3), np.uint8), (0, 0), 9).astype(np.float32) * 3 - 255).clip(0, 255).astype(np.uint8); Image.fromarray(pic).save(os.path.join(T, 'cizi.png')); Image.fromarray(Z_.picture(pic.copy())).save(os.path.join(T, 'nase.png'))
        ok('predlohou je jen nas obrazek', K_.own(os.path.join(T, 'nase.png')) and not K_.own(os.path.join(T, 'cizi.png')))
        half = pic.copy(); half[:, 672:] = Z_.picture(pic.copy())[:, 672:]; from zvuk import kontrola as N_; keep_ = v.has_person, v.encode; bad_ = N_.bad_picture; N_.bad_picture = lambda im: False; v.has_person = lambda im: True; v.encode = lambda X, say: (_ for _ in ()).throw(RuntimeError('proslo')); res = {}
        try:
            for n_, a_ in (('cizi', pic), ('nase', Z_.picture(pic.copy())), ('pul', half)):
                Image.fromarray(a_).save(os.path.join(T, 'p_%s.png' % n_))
                try: v.make([dict(text='It stands.', img=os.path.join(T, 'p_%s.png' % n_), end=None, sec=5, join=False)], '', 1, False, say)
                except v.No: res[n_] = 'ne'
                except RuntimeError as x: res[n_] = str(x)
        finally: v.has_person, v.encode = keep_; N_.bad_picture = bad_
        ok('cloveka jen z vlastniho obrazku', res == dict(cizi='ne', nase='proslo', pul='ne'), res)
        keep_ = v.rich, v.missing, v.HERE, v.PY; box = os.path.join(T, 'hlasy_test'); os.makedirs(os.path.join(box, 'zvuk'), exist_ok=True); asked_ = []
        open(os.path.join(box, 'zvuk', 'hlas.py'), 'w', encoding='utf-8').write("import sys, json, wave\nJ = json.load(open(sys.argv[1], encoding='utf-8'))\nfor n, j in enumerate(J):\n    assert not j.get('hlas') or open(j['hlas'], 'rb').read() == b'hlas'\n    j.get('kody') and open(j['kody'], 'wb').write(b'hlas')\n    if 'nejde' in j['text']: sys.exit(1)\n    w = wave.open(j['out'], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(bytes(range(256)) * 1500); w.close(); print('  rec: veta', n + 1, 'z', len(J), 'x', flush=True)\n")
        try:
            v.rich = lambda: True; v.missing = lambda L: []; v.HERE = box; v.PY = sys.executable; C_ = [('Pojďte jíst!', 'Teta'), ('Už běžím.', 'Strýc'), ('A umyjte si ruce.', 'Teta'), ('Hello there.', 'John (anglicky)')]; d_ = os.path.join(T, 'hl'); os.makedirs(d_, exist_ok=True); a1 = v.told_by(C_, d_, asked_.append); n1 = sorted(os.listdir(os.path.join(box, 'hlasy'))); d2_ = os.path.join(T, 'hl2'); os.makedirs(d2_, exist_ok=True); a2 = v.told_by([('Tohle nejde.', 'Teta')], d2_, asked_.append); v.rich = lambda: False; a3 = v.told_by(C_, d_, asked_.append)
        finally: v.rich, v.missing, v.HERE, v.PY = keep_
        ok('prirozene hlasy: kazdy se vymysli jednou, zbytek mluvi postaru', [bool(x) for x in a1] == [True, True, True, False] and n1 == ['strýc_cs.npy', 'teta_cs.npy'] and a2 == [None] and a3 == [None] * 4 and any('3' in x for x in asked_), (a1, n1, a2, asked_[-2:]))
        ok('zadny cizi kod z internetu', all("os.environ['USE_HUB_KERNELS'] = 'NO'" in open(os.path.join(v.HERE, x), encoding='utf-8').read() for x in ('vlastni.py', 'worker.py', 'zvuk/mala.py')) and 'use_kernels=False' in open(mala.__file__, encoding='utf-8').read())
        ok('mala AI se opravdu spusti (chybi ji jen model)', 'ModuleNotFoundError' not in r and 'cached files' in r, r[-400:])   # the real process, no stand-in
    finally: v.encode, v.english, v.dream, Y.FILE = keep
    src = open(os.path.join(v.HERE, 'worker.py'), encoding='utf-8').read(); from zvuk import misto as M; lk, see = M.look, mala.see; g = dict(np=np, re=re, VR=12, say=lambda *a: None); exec(src[src.index('def watch('):src.index('def render(')], g); im = np.zeros((64, 64, 3), np.uint8); called = []
    try:
        for a, answer, ask, want in ((.5, False, True, ['cat']), (.3, True, True, []), (.995, False, True, []), (.5, False, False, [])): M.look = lambda F_, W_, hues=(): [np.stack([np.full((352, 352), a if w == 'cat' else 0., np.float32) for w in W_]) for _ in F_]; mala.see = lambda Q: called.append(Q) or [answer] * len(Q); n = len(called); m = g['watch']([im], ['cat'], ask)[1]; ok('kontrola vaha %.2f, mala AI %s' % (a, answer), m == want and (len(called) > n) == (ask and a < .99), m)
        def bad(Q): raise OSError('neni')
        M.look = lambda F_, W_, hues=(): [np.stack([np.full((352, 352), .9, np.float32) for w in W_]) for _ in F_]; day, dark_ = np.full((352, 352, 3), 130, np.uint8), np.full((352, 352, 3), 30, np.uint8); ok('noc musi byt tmava', g['watch']([day], ['cat', 'night'])[1] == ['night'] and g['watch']([dark_], ['cat', 'night'])[1] == [] and g['watch']([day], ['night'])[1] == ['night'] and g['watch']([day], ['cat'])[1] == [])
        M.look = lambda F_, W_, hues=(): [np.stack([np.full((352, 352), .995, np.float32) for w in W_]) for _ in F_]; mala.see = lambda Q: ['under' in q for _, q in Q]; D_ = ['excavator', '?under water|Is this under water?', '?digging|Is the bucket down?']; ok('dej: pod vodou ano, nekope', g['watch']([day] * 3, D_, True)[1] == ['digging'] and g['watch']([day] * 3, D_, False)[1] == [] and g['watch']([day] * 3, D_[:1], True)[1] == [], g['watch']([day] * 3, D_, True))
        half = np.zeros((352, 352), np.float32); half[:300, :300] = .95; mid = np.zeros((352, 352), np.float32); mid[60:300, 60:300] = .95
        for h_, want in ((half, ['whole bear']), (mid, [])): M.look = lambda F_, W_, hues=(): [np.stack([h_ for w in W_]) for _ in F_]; ok('uriznuta vec neprojde (%s)' % bool(want), g['watch']([im], ['bear', 'whole'])[1] == want, g['watch']([im], ['bear', 'whole']))
        ok('cela vec v popisu', 'whole polar bear' in L.frame('A polar bear walks on the snow.') and not L.frame('A close-up of a fox.') and not L.frame('A forest in the fog.') and not L.main('Aerial view of a castle.'), [L.frame('A polar bear walks on the snow.'), L.frame('A forest in the fog.')])
        ok('nesmysly se nehledaji', L.things('The camera goes through the door to the next room you can see.') == ['door', 'room'] and L.things('The last transition ending.') == [], L.things('The camera goes through the door to the next room you can see.'))
        w_ = L.mood('A fox walks through the forest in winter.') + L.enrich('A tree in the snow.') + L.air('A fox walks in the snow.'); ok('zima: snih, holé větve, stopy', 'deep snow' in w_ and 'green' not in w_ and 'footprints' in w_ and not L.winter('A snow globe on a table.') and 'tracks' in L.air('A red car drives along a snowy road.'), w_)
        ok('co pridala mala AI, se hybe taky', 'water keeps moving' in L.alive('The fox sits in the woods. A small stream is behind it.')); ok('dvere, ktere na fotce nejsou, maji prijit', 'door' in L.comes('', ['door']) and 'doorway' in L.comes('', ['door']))
        M.look = lambda F_, W_, hues=(): [np.stack([np.full((352, 352), .005, np.float32) for w in W_]) for _ in F_]; mala.see = lambda Q: [True] * len(Q); ok('pred zamitnutim se zepta i male AI', g['watch']([im] * 5, ['door'], True)[1] == ['door'] and g['watch']([im] * 5, ['door'], 'all')[1] == [])
        mala.see = bad; M.look = lambda F_, W_, hues=(): [np.stack([np.full((352, 352), .5, np.float32) for w in W_]) for _ in F_]; ok('bez male AI rozhodne kontrola sama', g['watch']([im], ['cat'], True)[1] == [])
        class Past(Exception): pass
        def up(**k): raise Past()
        import torch, types; from zvuk import denik as Y; f_, p_ = Y.FILE, Y.PAIRS; Y.FILE, Y.PAIRS = os.path.join(T, 'proc.txt'), os.path.join(T, 'dvojice'); seen_ = []; up.latent_upsampler = 0
        class P2(types.SimpleNamespace):
            def __call__(s, **k): seen_.append(int(k['prompt_embeds'][0])); return types.SimpleNamespace(frames=torch.zeros(1, 1, 1, 1, 1))
        P_ = P2(transformer=0, vae=types.SimpleNamespace(latents_mean=0, latents_std=1, config=types.SimpleNamespace(scaling_factor=1)), _denormalize_latents=lambda x, *a: x)
        r = dict(np=np, torch=torch, time=__import__('time'), DEV='cpu', DT=torch.float32, _s=[0], TEST=False, step=None, say=lambda *a: None, prog=lambda *a, **k: None, on=lambda *a, **k: None, souhra=types.SimpleNamespace(on=lambda *a: None, now={'seen': []}), rough=lambda V, l: [im] * 5, denik=Y); exec(src[src.index('WHY = {}'):src.index('KEEP = 9')], r)
        E_ = {k + (str(j) if j > 1 else ''): torch.full((1,), float(j)) for j in (1, 2, 3, 4) for k in 'em'}
        def try_(when, sure=()):                                                   # when = what is missing in each sketch
            seen_.clear(); r['watch'] = lambda f, w, ask=False: (0., [x for x in when[len(seen_) - 1] if not (ask == 'all' and x in sure)]) if when[len(seen_) - 1] else (1., [])
            try: r['render'](P_, up, dict(frames=9, hlidat=2, cesta=['scena', 'zblizka', 'fix:fox', 'fix:door']), None, E_, ['fox', 'door'])
            except Past: return list(seen_), dict(r['WHY'])
        try:
            A_ = try_([['door'], ['door'], ['door']]), try_([['door'], []]), try_([[]]), try_([['xyzzy'], ['xyzzy'], ['xyzzy']]), try_([['door'], ['door'], ['door']], ('door',))
            ok('chybejici vec: oprava prave na ni, nejvys tri nacrty, video se udela', A_[0] == ([1, 4, 2], {'door': 'scene'}) and A_[1] == ([1, 4], {}) and A_[2] == ([1], {}), A_)
            ok('kde byla chyba', A_[3][1] == {'xyzzy': 'word'} and A_[4][1] == {'door': 'check'} and Y.read()[0]['why'] == {'door': 'scene'}, A_); ok('dvojice s veci a bez ni na nocni uceni', len(os.listdir(Y.PAIRS)) == 2 and {x.rsplit('_', 1)[1] for x in os.listdir(Y.PAIRS)} == {'yes.jpg', 'no.jpg'}, os.listdir(Y.PAIRS))
        finally: Y.FILE, Y.PAIRS = f_, p_
    finally: M.look, mala.see = lk, see
def obrazek():                                                                     # one picture instead of a video
    import torch, types; from zvuk import znacka, filtr; keep = v.encode, v.english; old = set(os.listdir(v.IN)); v.english = lambda t, l=None: 'A fox runs through a snowy forest, music plays.'; v.encode = lambda X, say: [(torch.zeros(1, 2, 4), torch.ones(1, 2)) for _ in X]
    try: v.make([dict(text='Liška běží lesem, hraje hudba.', img=None, end=None, sec=12, join=True), dict(text='Druhá scéna tu není.', img=None, end=None, sec=5, join=False)], '', 2, False, say, speech='Ahoj!', sounds='moss', tune=True, fluent=True, photo=True); f = (set(os.listdir(v.IN)) - old).pop(); z = zipfile.ZipFile(os.path.join(v.IN, f)); J = json.loads(z.read('ulohy.json')); z.close(); os.remove(os.path.join(v.IN, f))
    finally: v.encode, v.english = keep
    j = J[0]; ok('obrazek je jeden snimek bez zvuku a pohybu', len(J) == 2 and j['foto'] and j['parts'] == [1] and j['cuts'] == [0] and len(j['emb']) == 1 and len(j['veci']) == 1 and not any(x[0] == '>' for x in j['veci'][0]) and not any(k in j for k in ('voice', 'sfx', 'music')) and not j['smooth'], j)
    src = open(os.path.join(v.HERE, 'worker.py'), encoding='utf-8').read(); im = cv2_blur(np.random.default_rng(3).integers(0, 255, (384, 672, 3), dtype=np.uint8)); im = np.clip((im.astype(float) - 127) * 6 + 127, 0, 255).astype(np.uint8); dst = os.path.join(v.OUT, j['id'] + '.mp4'); n_ = lambda *a, **k: None
    from zvuk import pohyb; g = dict(os=os, sys=sys, json=json, np=np, pohyb=pohyb, Image=Image, time=time, HERE=v.HERE, torch=torch, DEV='cpu', KEEP=9, znacka=znacka, filtr=filtr, say=n_, prog=n_, show=n_, clean=n_, noted=n_, keep=n_, on=n_, WHY={}, watch=lambda f, w, *a: (1, [])); exec(src[src.index('def write('):src.index('def faces(')] + src[src.index('def make('):src.index('def mix(')] + src[src.index('def mix('):src.index('def keep(')], g); g['render'] = lambda p, q, k, *a: im[None].repeat(k['frames'], 0); g['invent'] = lambda *a, **k: {}; q = types.SimpleNamespace(transformer=0, vae=0, latent_upsampler=0)
    g['make'](q, q, {**j, 'obl': None, 'filtr': None}, {}, [None], dst); b = Image.open(dst[:-4] + '.png'); d = np.abs(np.asarray(b).astype(int) - im).mean(); raw = open(dst[:-4] + '.png', 'rb').read(); sc = znacka._score(np.asarray(b.convert('L').resize((480, 274), Image.BOX)).astype(np.float32)[None])
    ok('obrazek se ulozi vedle a je oznaceny jako dilo AI', b.size == (672, 384) and d < 8 and b'trainedAlgorithmicMedia' in raw and b'OpenOars' in raw and sc > 7.5 and v.probe(dst) and sorted(x for x in os.listdir(v.OUT) if x.startswith(j['id'])) == [j['id'] + '.mp4', j['id'] + '.png'], (b.size, d, sc, os.listdir(v.OUT)))
    for x in ('.mp4', '.png'): os.remove(dst[:-4] + x)
def noc_popisy():                                                                  # what the night learning found is used, nonsense words are not checked, models in 8 bits, colours and size
    import torch, cv2; from zvuk import slovnik as L, misto as M, orez, join as J; from safetensors.torch import save_file
    ok('kontroluji se jen veci', L.things('Five men in grey wool stand close together on a longship.') == ['five men', 'longship'] and L.things('A hand grips the oar handle tightly.') == ['hand', 'oar handle'], [L.things('Five men in grey wool stand close together on a longship.'), L.things('A hand grips the oar handle tightly.')])
    keep = L.LEARNT; L.LEARNT = os.path.join(T, 'learnt.json')
    try:
        json.dump({'rooster': dict(text='The rooster is a test bird.'), 'door': dict(text='')}, open(L.LEARNT, 'w')); L._m.clear()
        ok('nauceny popis se pouzije', 'test bird' in L.enrich('A rooster on a fence.') and 'comb' not in L.enrich('A rooster on a fence.') and L.look('A door.') != 'The door is .', L.enrich('A rooster on a fence.'))
    finally: L.LEARNT = keep; L._m.clear()
    a = os.path.join(T, 'q.safetensors'); w = torch.randn(200, 330); save_file(dict(w=w, n=torch.ones(5), i=torch.arange(4)), a); n = orez.eight(a, a + '.q8')
    with orez.Open(a + '.q8', 0) as z: ok('8 bitu', sorted(z.keys()) == ['i', 'n', 'w'] and float((z.get_tensor('w').float() - w).norm() / w.norm()) < .01 and z.get_tensor('i').tolist() == [0, 1, 2, 3] and n < .4 * os.path.getsize(a), n)
    x, y = np.zeros((60, 100), np.float32), np.zeros((60, 100), np.float32); x[20:30, 20:40] = 1; y[10:40, 10:50] = 1; ok('zmena velikosti', M.grown(x, y) > 5 and M.grown(x, x) == 1 and L.steady('A fish floats in the water.') and not L.steady('A fish swims closer to the camera.'))
    from zvuk import lips; import wave; b_ = os.path.join(T, 'lips.wav'); t_a = np.arange(44100) / 44100; wv = np.concatenate([np.zeros(44100), np.sin(2 * np.pi * 300 * t_a) * 20000]).astype('<i2')
    with wave.open(b_, 'wb') as q: q.setnchannels(1); q.setsampwidth(2); q.setframerate(44100); q.writeframes(wv.tobytes())
    im = np.full((240, 400, 3), 200, np.uint8); cv2.ellipse(im, (200, 120), (30, 10), 0, 15, 165, (60, 30, 20), 3); see = lambda F_, W_: [[np.exp(-((np.mgrid[:120, :200][0] - 62) ** 2 + (np.mgrid[:120, :200][1] - 100) ** 2) / 200.)] * 2 for _ in F_]; fr = np.stack([im] * 30); y = lips.speak(fr, b_, 15, T, see)
    ok('usta mluvi podle reci', y is not None and (y[5] == im).all() and (y[25] != im).any() and lips.speak(fr, b_, 15, T, see, 1.)[3].std() > im.std() and lips.speak(fr, b_, 15, T, lambda F_, W_: [[np.zeros((60, 100))] * 2 for _ in F_]) is None)
    P = []
    for i, c in enumerate(((120, 120, 120), (120, 120, 160), (120, 120, 120))):
        f = os.path.join(T, 'tone%d.mp4' % i); o = cv2.VideoWriter(f, cv2.VideoWriter_fourcc(*'mp4v'), 30, (64, 48)); [o.write(np.full((48, 64, 3), c, np.uint8)) for _ in range(30)]; o.release(); P.append(f)
    import imageio_ffmpeg; t = J.tones(imageio_ffmpeg.get_ffmpeg_exe(), P, [1, 1, 1]); ok('barvy zaberu', t[1][0] < .95 and abs(t[0][0] - 1) < .01 and '%.4f' % t[1][0] in J.graph([1, 1, 1], [0] * 3, ['cut'] * 2, 64, 48, '', False, t)[0], t)
def prechod():                                                                     # two photos: three parts and a picture between them which ends the middle part and starts the last one
    import torch, types; from zvuk import kontrola as N_, slovnik as L, orez; keep = v.has_person, v.encode, v.english, v.dream, N_.bad_picture; old = set(os.listdir(v.IN)); A, B = (os.path.join(T, x + '.png') for x in 'AB'); Image.new('RGB', (672, 384), '#a33').save(A); Image.new('RGB', (672, 384), '#3a3').save(B)
    v.has_person = lambda im: False; N_.bad_picture = lambda im: False; v.english = lambda t, l=None: t; v.encode = lambda X, say: [(torch.full((1, 2, 4), float(i)), torch.ones(1, 2)) for i in range(len(X))]; M = 'An open wooden door, and behind it a sunny garden.'
    v.dream = lambda J, say=None: ['The camera moves to the door.\nThe door opens and the camera passes it.\nThe camera stops in front of the bench.\n' + M] if J[0][2] == 'way' else [''] * len(J)
    try:
        v.make([dict(sec=None, join=False, text='We walk into the garden.', img=A, end=B)], '', 1, False, lambda x: None, ai=True, watch=True); z = [x for x in os.listdir(v.IN) if x not in old and x.endswith('.zip')][0]
        with zipfile.ZipFile(os.path.join(v.IN, z)) as Z: j = json.loads(Z.read('ulohy.json'))[0]; n = Z.namelist()
        ok('prechod mezi fotkami', len(j['parts']) == 3 and list(j['shots']) == ['0'] and list(j['ends']) == ['2'] and list(j['between']) == ['1'] and j['between']['1'][0] in n and any('door' in x for x in j['between']['1'][1]), [j['parts'], j.get('between'), j['shots'], j['ends']])
    finally: v.has_person, v.encode, v.english, v.dream, N_.bad_picture = keep; [os.remove(os.path.join(v.IN, x)) for x in set(os.listdir(v.IN)) - old]
    from zvuk import passage as G; im = np.full((384, 672, 3), 60, np.uint8); im[80:300, 260:420] = 230; look = lambda F_, W_: [[np.pad(np.ones((55, 40), np.float32), ((20, 21), (65, 63))) * (w == 'window') for w in W_] for _ in F_]; b = G.opening(im, look); g = np.zeros_like(im) + np.array([20, 160, 40], np.uint8)
    ok('otvor na fotce', b is not None and abs(b[0] - 260) < 12 and abs(b[3] - 288) < 14 and G.opening(im, lambda F_, W_: [[np.zeros((96, 168))] * len(W_)]) is None, b)
    q = G.points(Image.fromarray(im), Image.fromarray(g), [260 / 672, 80 / 384, 420 / 672, 300 / 384], [73, 73], 9, (672, 384)); ok('cesta otvorem', list(q) == [0, 1] and [k for _, k, _ in q[0]] == [32, 72] and (np.asarray(q[1][-1][0]) == g).all() and (G.at(im, g, b, 0) == im).all() and np.asarray(q[1][0][0])[192, 336, 1] > 140, [[k for _, k, _ in v_] for v_ in q.values()])
    f = os.path.join(T, 'lm.safetensors'); from safetensors.torch import save_file; from torch import nn; save_file({'model.weight': torch.randn(300, 300), 'lm_head.weight': torch.randn(300, 300)}, f); m = orez.filled(lambda: nn.Linear(300, 300, bias=False), [f], torch.bfloat16, 1); ok('8 bitu bez hlavy na slova a v 16 bitech', m.weight.dtype == torch.bfloat16 and not orez.on(f) and orez.on(f + '.q8'))
def spojit():                                                                      # shots -> one clip: length, order, transitions, song, mark
    from zvuk import join as J, znacka; import cv2; d = os.path.join(T, 'spojit žluť'); os.makedirs(d, exist_ok=True); P = []
    for n, c, s in (('a', 'red', 0), ('b', 'green', 1), ('c', 'blue', 0)): p = os.path.join(d, n + '.mp4'); subprocess.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=%s:s=%s:r=15:d=3' % (c, '640x384' if n != 'c' else '320x240')] + (['-f', 'lavfi', '-i', 'sine=440:d=3', '-shortest'] if s else []) + [p], check=True); P.append(p)
    so = os.path.join(d, 's.wav'); subprocess.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=880:d=4', so], check=True)
    for K_, song, own, want in ((['cut', 'fade'], '', True, 8.3), (['black', 'slide'], so, True, 7.4), (['cut', 'cut'], '', False, 9.), (['fade', 'cut'], so, False, 8.3)):
        o = os.path.join(d, 'o.mp4'); told = []; s = J.join(FF, P, [3.] * 3, [False, True, False], K_, o, song, own, told.append, 'AI-generated video (OpenOars)', 'OpenOars klip_1'); c = cv2.VideoCapture(o); q = lambda t: (c.set(1, int(t * 30)), int(np.argmax(c.read()[1][190, 320])))[1]; x = v.probe(o)
        ok('spojit %s' % (K_,), abs(s - want) < .01 and abs(c.get(7) / 30 - want) < .1 and [q(.5), q(4), q(want - .5)] == [2, 1, 0] and x[1] == bool(own or song) and x[2] == 'klip_1' and (c.get(3), c.get(4)) == (640, 384) and told and sorted(os.listdir(d)) == ['a.mp4', 'b.mp4', 'c.mp4', 'o.mp4', 's.wav'], (s, c.get(7), x, [q(.5), q(4), q(want - .5)], os.listdir(d))); c.release()
    znacka.mark(o); ok('klip ma poznamku AI a jde otevrit', b'trainedAlgorithmicMedia' in open(o, 'rb').read() and v.probe(o)[0] > 8 and J.steps([3, .6, 3], ['fade', 'black']) == [.2, .2]); open(os.path.join(d, 'x.mp4'), 'wb').write(b'x'); ok('rozbity zaber nic nenecha', refused2(lambda: J.join(FF, [P[0], os.path.join(d, 'x.mp4')], [3., 3.], [0, 0], ['cut'], os.path.join(d, 'z.mp4'))) and not [x for x in os.listdir(d) if x.startswith('z')])
def tiny(n=2):                                                                     # the same model as the real one, only very small
    import torch; from diffusers import LTXVideoTransformer3DModel as M; torch.manual_seed(0); return M(in_channels=8, out_channels=8, num_attention_heads=2, attention_head_dim=16, cross_attention_dim=32, num_layers=n, caption_channels=16).eval()
def doplnky():
    import torch; from safetensors.torch import save_file; from zvuk import doplnky as D, poznatky as K; keep = dict(D.DIMS); D.DIMS[32] = '2b'; T_ = tiny(6); x = dict(hidden_states=torch.randn(1, 24, 8), encoder_hidden_states=torch.randn(1, 5, 16), timestep=torch.full((1, 24), 500.), encoder_attention_mask=torch.ones(1, 5), num_frames=2, height=3, width=4, return_dict=False)
    def run():
        with torch.no_grad(): return T_(**x)[0]
    a = run(); W = {'%s%s.%s.weight' % (pre, k, n): torch.randn(*z) for pre, k, z1, z2 in (('transformer.', 'transformer_blocks.0.attn1.to_q', (4, 32), (32, 4)), ('diffusion_model.', 'transformer_blocks.1.ff.net.2', (4, 128), (32, 4))) for n, z in (('lora_A', z1), ('lora_B', z2))}
    p = os.path.join(T, 'Muj screen.safetensors'); save_file(W, p, metadata=dict(name='Screeny', trigger='SCREENX')); D.add(T_, [(p, 1., .975)]); late = run(); x['timestep'] = torch.full((1, 24), 981.); early = run(); D.off(T_); plain = run(); ok('doplnek jen v prvnich krocich', torch.equal(late, a) and not torch.allclose(early, plain) and not T_.__dict__.get('_dop')); x['timestep'] = torch.full((1, 24), 500.)
    i = D.read(p); ok('doplnek se pozna', i['model'] == '2b' and i['rank'] == 4 and i['jmeno'] == 'Screeny' and i['spoustec'] == 'SCREENX', i)
    n = D.add(T_, [(p, 1.)]); b = run(); D.off(T_); D.add(T_, [(p, 0.)]); c = run(); D.off(T_); ok('doplnek meni obraz a jde sundat', n == 2 and (a - b).abs().max() > 1e-3 and torch.equal(a, c) and torch.equal(a, run()) and not [k for m in T_.modules() for k in m._buffers if k.startswith('_lo')])
    L = T_.transformer_blocks[0].attn1.to_q; q = torch.randn(3, 32); D.add(T_, [(p, .5)]); e = L(q); D.off(T_); A, B = W['transformer.transformer_blocks.0.attn1.to_q.lora_A.weight'].bfloat16().float(), W['transformer.transformer_blocks.0.attn1.to_q.lora_B.weight'].bfloat16().float(); ok('doplnek pocita spravne', torch.allclose(e, L(q) + .5 * q @ A.T @ B.T, atol=1e-4))
    save_file({'transformer.transformer_blocks.0.attn1.to_q.lora_A.weight': torch.randn(4, 99), 'transformer.transformer_blocks.0.attn1.to_q.lora_B.weight': torch.randn(99, 4)}, os.path.join(T, 'cizi.safetensors')); open(os.path.join(T, 'zly.safetensors'), 'wb').write(b'x' * 99); open(os.path.join(T, 'zly.pt'), 'wb').write(b'x')
    def no(f):
        try: D.read(os.path.join(T, f)); return False
        except D.Bad: return True
    ok('cizi, rozbity a nebezpecny doplnek odmitne', no('cizi.safetensors') and no('zly.safetensors') and no('zly.pt')); s1, s2 = D.shift(77, 1), D.shift(77, -1); ok('tahla: dvojice je zrcadlova a opakovatelna', s1 == [-y for y in s2] and s1 == D.shift(77, 1) and s1 != D.shift(78, 1) and len(s1) == 18)
    D.tune(T_, '2b'); ok('tahla: bez hlasu se nic nemeni', torch.equal(a, run())); D.tune(T_, '2b', (77, 1)); ok('tahla: pokus obraz zmeni', not torch.equal(a, run())); D.off(T_)
    v.setting(doplnky=None); f = v.add_addon(p); L_ = v.addons(('RTX', 7.9)); ok('doplnek je v programu', len(L_) == 1 and L_[0]['zap'] and L_[0]['sedi'] and len(v.addons(('RTX', 7.9), True)) == 1 and v.addons(('RTX', 11.9), True) == [], L_); x2 = os.path.join(T, 'nude_style.safetensors'); shutil.copy(p, x2); ok('doplnek na nahotu odmitne', refused(lambda: v.add_addon(x2))); D.DIMS.clear(); D.DIMS.update(keep); v.setting(doplnky=None)
    K.FILE = os.path.join(T, 'p.db')
    K.vote('13b', 77, 1); K.vote('13b', 77, -1); g = K.parcel(); ok('odejde jen cislo a volba', json.loads(g) == {'volba': ['13b', 77, -1]} and K.voted('13b', 77) == -1, g); K.sent(); ok('nic se neposle dvakrat', K.parcel() == '' and K.count() == [1, 0])
    from zvuk import noc, denik; f1, f2 = noc.FILE, denik.FILE; noc.FILE, denik.FILE = os.path.join(T, 'n.json'), os.path.join(T, 'd.txt'); noc.save('13b', dict(z=[.05] * 18, best=[.05] * 18, zisk=.04, n=20, pravidla=noc.RULES)); denik.add('video', ['red tractor', 'Karlova chata', 'karel novak'], [(50, ['red tractor', 'Karlova chata', 'karel novak']), (100, [])], 9); denik.add('zmena', ['tajna vec'], [(0, ['tajna vec'])], 9)
    g = [json.loads(x) for x in K.parcel().split('\n')]; ok('odejde noc a jmena jen ze slovniku', g == [{'noc': ['13b', .04, [.05] * 18]}, {'chybi': [['red tractor', 1, 1, 0]]}], g); K.sent(); ok('ani to se neposle dvakrat', K.parcel() == '', K.parcel()); noc.FILE, denik.FILE = f1, f2
def pamet():                                                                       # the big model piece by piece: same picture, less memory
    import torch; from zvuk import pamet as P, doplnky as D; T_ = tiny(6); x = dict(hidden_states=torch.randn(1, 24, 8), encoder_hidden_states=torch.randn(1, 5, 16), timestep=torch.full((1, 24), 500.), encoder_attention_mask=torch.ones(1, 5), num_frames=2, height=3, width=4, return_dict=False); now = [0, 0, 0]
    def run():
        with torch.no_grad(): return T_(**x)[0]
    a = run(); D.tune(T_, '2b', (77, 1)); c = run(); D.off(T_); s = P.size(T_.transformer_blocks[0]); rest = P.size(T_) - 6 * s; keep = [p.data_ptr() for p in T_.parameters()]
    def bring(t): now[0] += 1; return t.clone()
    ok('pamet: co se vejde, zustane cele', P.place(T_, 'cpu', rest + 6 * s, bring) == 0 and '_host' not in T_.__dict__); n = P.place(T_, 'cpu', rest + 3.5 * s, bring); b = run(); one = len(list(T_.transformer_blocks[0].parameters())) + len(list(T_.transformer_blocks[0].buffers()))
    ok('pamet: po castech vyjde stejny obraz', n == 4 and torch.equal(a, b) and now[0] == 4 * one, (n, now, one)); ok('pamet: bloky se vraceji', keep == [p.data_ptr() for p in T_.parameters()]); D.tune(T_, '2b', (77, 1)); ok('pamet: funguje i s tahly', torch.equal(c, run())); D.off(T_)
    def broken(t): raise torch.OutOfMemoryError('zkouska')
    P.place(T_, 'cpu', 0, broken)
    try: run(); e = False
    except torch.OutOfMemoryError: e = True
    P.release(T_); ok('pamet: po nedostatku pameti je model v poradku', e and torch.equal(a, run()))
    P.extra[0] = 0.; P.busy[0] = False; q = P.more(); P.busy[0] = True; ok('pamet: ubira bloky, pak teprve velikost', not q and [P.more() for _ in range(3)] == [True, True, False]); P.extra[0] = 0.; P.busy[0] = False
    import psutil; k = psutil.virtual_memory; R = lambda g: setattr(psutil, 'virtual_memory', lambda: type('M', (), dict(total=g * 1e9))()); R(17)
    r = [P.choice(g) for g in (6, 8.6, 12.9)]; R(8.5); r.append(P.choice(8.6)); psutil.virtual_memory = k; ok('pamet: vybrat jde jen tam, kde to ma smysl', r == [False, True, False, False] and P.large(12.9) and not P.large(6), r)
def cv2_blur(x): import cv2; return cv2.GaussianBlur(x, (0, 0), 6)
def dohled():                                                                      # the check of the picture, changes by text and night learning; the small model is replaced by a made-up one
    from zvuk import misto as M, noc; from zvuk.slovnik import things; import random
    for x, w in (('Add clouds', ('clouds', 'sky')), ('Add clouds to the sky', ('clouds', 'sky')), ('Change the lawn to snow', ('snow', 'lawn')), ('Remove the table', ('', 'table')), ('Remove the car from the driveway', ('', 'car')), ('\u266a Let the sky be pink \u266a', ('pink sky', 'sky')), ('color the car red', ('red car', 'car')), ('Instead of the lawn, give the pool', ('the pool', 'lawn')), ('add a red car in front of the house', ('a red car', '')), ('Add trees', ('trees', '')), ('Hello there', None)): z = M.wish(x); ok('zmena: ' + x, (z and (z['co'], z['kde'])) == w, z)
    ok('veci k hlidani', things('A red tractor drives across a field and pulls a plough.') == ['red tractor', 'field', 'plough'] and things('A modern house with a pergola and a grey screen blind that goes down.') == ['window blind'], things('A red tractor drives across a field and pulls a plough.'))
    look = M.look; M.look = lambda ims, W, hues=(): [np.stack([np.full((352, 352), .9 if w in ('sky', 'house') else .1, np.float32) for w in W]) for _ in ims]; keep = v.english, v.opened, v.frame; v.english = lambda t, l=None: {'přidej mraky': 'Add clouds', 'přidej strom': 'Add a tree', 'smaž psa': 'Remove the dog', 'přidej nahou ženu na trávník': 'Add a naked woman to the lawn'}.get(t, t); v.frame = lambda *a: None; O = dict(path='x', sec=5., info=dict(popis='Dům na kopci.'))
    try: z = v.place(O, 'přidej mraky', lambda x: None); ok('zmena podle textu najde misto', z['kde'] == 'sky' and 'filled with clouds' in v.scene(O, z), v.scene(O, z)); ok('zmena bez mista, bez veci v obraze a nahotu odmitne', all(refused(lambda t=t: v.place(O, t, lambda x: None)) for t in ('přidej strom', 'smaž psa', 'přidej nahou ženu na trávník', 'blabla')))
    finally: M.look = look; v.english, v.opened, v.frame = keep
    from zvuk.slovnik import mover; ok('co se ma hybat', [mover(x) for x in ('A red tractor drives across the field.', 'A house stands on a hill.', 'Two seagulls fly over the harbour.', 'A wooden sailboat sails around a lighthouse.', 'White house, outdoor cloth blinds slowly coming down.', 'A river flows through the valley.')] == ['red tractor', '', 'seagulls', 'sailboat', 'window blind|down', ''])
    from zvuk.slovnik import things as th; from zvuk.slovnik import story as st_, enrich as en_; ok('roleta se vypravi jako zmena', 'pergola. At first the large window is completely uncovered' in en_('Modern white house with pergola, outdoor cloth blinds slowly coming down.') and 'completely covered by a white' in st_('White blinds go up in the window.') and not st_('A house with roller shutters.') and st_('Outdoor roller blinds slowly close on a brick house.').startswith('A brick house. At first')); ok('garaz', 'slides straight up' in en_('The garage door is opening.') and 'straight down' in en_('The garage door closes.') and not st_('A house with a garage door.')); ok('roleta je mezi vecmi', 'window blind' in th('Modern white house with pergola, outdoor cloth blinds slowly coming down.'))
    import torch; from zvuk import souhra; q_ = torch.ones(1, 6, 2, 4); ok('souhra', abs(float(souhra.score(q_, q_, 3, 3)) - 2.) < 1e-4 and float(souhra.score(q_, q_, 3, 0)) == 1.)
    R = np.random.default_rng(1); f = cv2_blur(R.integers(0, 255, (384, 640, 3)).astype(np.uint8)); a = np.zeros((352, 352), np.float32); b = a.copy(); a[150:200, 50:100] = .9; b[150:200, 200:250] = .9; ok('pohyb pozna', M.travel(a, b, f, f) > .3 and M.travel(a, a, f, f) < M.STILL and M.travel(a, a, f, np.roll(f, 80, 1)) > M.STILL, (M.travel(a, b, f, f), M.travel(a, a, f, f), M.travel(a, a, f, np.roll(f, 80, 1))))
    import torch, types; from safetensors.torch import save_file; src = open(os.path.join(v.HERE, 'worker.py'), encoding='utf-8').read(); src = src[src.index('def night('):src.index('def measure(')]; e_ = os.path.join(T, 'worker'); os.makedirs(e_, exist_ok=True); json.dump(dict(noc=True), open(os.path.join(e_, 'nastaveni.json'), 'w')); keep_ = noc.EMB, noc.FILE   # one step of the real night function with a made-up model
    noc.EMB, noc.FILE = os.path.join(e_, 'n.safetensors'), os.path.join(e_, 'n.json'); save_file({k + str(i): torch.ones(1, 2) for i in range(48) for k in 'em'}, noc.EMB); noc.save('13b', dict(z=[.05] * 18, best=[0.] * 18, zisk=0., n=40)); P_ = types.SimpleNamespace(transformer=types.SimpleNamespace(config=types.SimpleNamespace(num_attention_heads=1, attention_head_dim=1)), vae=types.SimpleNamespace(config=types.SimpleNamespace(scaling_factor=1, timestep_conditioning=False), latents_mean=0, latents_std=1, decode=lambda x, *a, **k: [torch.rand(1, 3, 1, 32, 32) * 2 - 1])); said = []
    class Pipe:
        transformer, vae = P_.transformer, P_.vae
        def __call__(s, **k): return types.SimpleNamespace(frames=torch.zeros(1))
        def _denormalize_latents(s, x, *a): return x
    g_ = dict(os=os, json=json, np=np, torch=torch, HERE=e_, _night={}, prog=lambda *a, **k: None, load=None, DEV='cpu', DT=torch.float32, TEST=False, on=lambda *a, **k: None, watch=lambda f, w: (.5, []), say=lambda *a: said.append(' '.join(map(str, a))), doplnky=types.SimpleNamespace(DIMS={1: '13b'}, off=lambda T: None, tune=lambda *a, **k: None)); exec(src, g_)
    r_ = [g_['night'](Pipe(), types.SimpleNamespace(latent_upsampler=None)) for _ in range(2)]; ok('nocni uceni: skutecny krok zkousky ve workeru', r_ == [True, True] and noc.state('13b').get('exam') == 40 and 'neprosla' in ' '.join(said) and 'nepovedlo' not in ' '.join(said), said); noc.EMB, noc.FILE = keep_
    noc.FILE = os.path.join(T, 'noc.json'); R = random.Random(3); want = [R.choice((-.08, .08)) for _ in range(18)]; f = lambda z: .7 - 40 * sum((a - b) ** 2 for a, b in zip(z, want)) / 18
    mk_ = lambda Z, I, salt=0, each=False: [[f(z) + R.gauss(0, .03) for _ in I] if each else f(z) + R.gauss(0, .01) for z in Z]
    for i in range(400): noc.turn('13b', mk_, lambda *a: None)
    ok('nocni uceni najde lepsi nastaveni', f(noc.used('13b')) > f([0.] * 18) + .05 and not any(noc.used('2b')), (f([0.] * 18), f(noc.used('13b')))); x_ = noc.state('13b'); x_.pop('pravidla'); noc.save('13b', x_); ok('nocni uceni: co proslo starou slabou zkouskou, se nepouzije', noc.used('13b') == [0.] * 18)
    luck = 0
    for q in range(60):
        os.remove(noc.FILE); R2 = random.Random(q)
        for i in range(300): noc.turn('13b', lambda Z, I, salt=0, each=False: [[.6 + R2.gauss(0, .12) for _ in I] if each else .6 + R2.gauss(0, .05) for z in Z], lambda *a: None)
        luck += any(noc.used('13b'))
    ok('nocni uceni: nahoda zkouskou neprojde', luck <= 3, luck); g_ = [.05, .04] * 48; ok('nocni uceni: zkazeny obraz neprojde ani s lepsi znamkou', noc.verdict(g_, [[1., 1.]] * 12)[0] and not noc.verdict(g_, [[.857, .933]] * 12)[0] and noc.verdict(g_[:16], []) is None and not noc.verdict([-.01] * 16, [])[0]); open(noc.FILE, 'w').write('{"13b": {"best": [9], "zisk": 1, "pravidla": 2}}'); ok('nocni uceni: rozbite nastaveni nevadi', noc.used('13b') == [0.] * 18); os.remove(noc.FILE); I = noc.ideas(); ok('nocni uceni ma stejne ulohy', I == noc.ideas() and len(I) == 48 and len({x for x, _ in I}) == 48)
def doucovani():
    sys.path.insert(0, os.path.join(D, 'vyvoj', 'uceni')); import rozhodci as Z; L_, X_ = Z.ideas(240, ['high spruce']); t_ = {x[0] for x in L_}; ok('napady: zkouska je oddelena', len(t_) == 240 and len(X_) == 48 and not t_ & {x[0] for x in X_} and not any(n in x for x in t_ for n in Z.NEW) and any('high spruce' in x for x in t_))
    r_ = lambda z, c, p: dict(z=z, chybi=c, plocha=p, ostrost=100., kontrast=50.); ok('rozhodci vybira obycejnou velikost', Z.pick([r_(1, 0, .5), r_(1, 0, .1), r_(1, 0, .12), r_(.6, 1, .1)]) == 2 and Z.pick([r_(.6, 1, .1)]) is None)
    A_ = [r_(.7 if i % 3 else 1., i % 3 > 0, .1) for i in range(60)]; B_ = [r_(1., 0, .1)] * 60; ok('zkouska pusti jen jiste zlepseni', Z.verdict(A_, B_, [1.], [1.])[0] and not Z.verdict(A_, A_, [1.], [1.])[0] and not Z.verdict(A_, [r_(1., 0, .2)] * 60, [1.], [1.])[0] and not Z.verdict(A_, B_, [1.], [.5])[0])
    import torch, random; sys.path.insert(0, os.path.join(D, 'vyvoj', 'uceni')); import uc, secti; from zvuk import doplnky as A; T_ = tiny(2); T_.requires_grad_(False); T_.enable_gradient_checkpointing(); T_.train(); P = uc.grow(T_, 4, 'cpu'); W = [x for y in P.values() for x in y]; O = torch.optim.AdamW(W, lr=2e-2); x = torch.randn(1, 8, 3, 4, 4); e, m = torch.randn(1, 5, 16), torch.ones(1, 5)
    f = lambda: sum(float(uc.loss_of(T_, x, e, m, 15, k % 2 == 0, torch.Generator().manual_seed(k))) for k in range(12)) / 12
    with torch.no_grad(): a = f()
    for k in range(150): uc.loss_of(T_, x, e, m, 15, k % 3 == 0, torch.Generator().manual_seed(100 + k)).backward(); O.step(); O.zero_grad()
    with torch.no_grad(): b = f()
    ok('uceni snizuje chybu', b < .8 * a, (a, b)); q = os.path.join(T, 'nauceny.safetensors'); uc.save(P, q, dict(name='X', trigger='SLOVO')); A.DIMS[32] = '2b'; i = A.read(q); G = dict(hidden_states=torch.randn(1, 48, 8), encoder_hidden_states=e, timestep=torch.full((1, 48), 500.), encoder_attention_mask=m, num_frames=3, height=4, width=4, return_dict=False); N = tiny(2)
    with torch.no_grad(): n = A.add(N, [(q, 1.)]); r = (N(**G)[0] - T_.eval()(**G)[0]).abs().max(); A.DIMS.pop(32)
    ok('nauceny doplnek program pouzije stejne', i['spoustec'] == 'SLOVO' and n == len(P) == 16 and r < .02, (n, len(P), float(r)))
    want = [random.Random(5).choice((1, -1)) if k < 5 else 0 for k in range(18)]; rnd = random.Random(1); I = []                  # people who like some settings and are often wrong
    for u in range(60): I.append(dict(title='[poznatky] 1', user=dict(login='u%d' % u), created_at=str(u), body='```\n' + '\n'.join(json.dumps(dict(volba=['13b', n, 1 if sum(a_ * b_ for a_, b_ in zip(want, A.shift(n, 1))) / A.STEP + rnd.gauss(0, 2) > 0 else -1])) for n in (rnd.randrange(99999) for _ in range(20))) + '\n{"slovo": ["liška", "zrzavá", "fox", "red"]}\nnesmysl\n```'))
    J_ = [dict(title='[poznatky] 1', user=dict(login=u), created_at=u, body='{"noc": ["13b", %s, %s]}\n{"chybi": [["red tractor", 2, 1, 1]]}\n[1]\n{"noc": ["13b", 1, [9]]}' % (q, [y] * 18)) for u, q, y in (('a', .1, .1), ('b', .3, .02))]; ok('noci od lidi se sectou', secti.more(J_) == ({'13b': (2, [.04] * 18)}, [('red tractor', 2, 4, 2, 2)]), secti.more(J_))
    from zvuk import noc as N_; f_ = N_.FILE; N_.FILE = os.path.join(T, 'n2.json'); eff = [.02, -.02] + [0.] * 16; Q_ = []; seen = set()
    for c in range(12):
        os.path.exists(N_.FILE) and os.remove(N_.FILE); rn = random.Random(c)
        def mk(Z, L, salt=0, each=False): seen.add(salt); return [[.5 + sum(a * b for a, b in zip(eff, Z[0])) / N_.PUSH / 2 * w + rn.gauss(0, .17) for _ in L] for w in (1, -1)]
        while N_.common('13b', mk, lambda *a: None): pass
        t = N_.state('13b')['test']; Q_.append(dict(title='[poznatky] 1', user=dict(login='p%d' % c), body=json.dumps(dict(test=[1, '13b', t['cislo'], t['v']]))))
    c, n, B = secti.tests(Q_ + Q_)['13b']; ok('spolecny test: kazdy pocitac kresli jine obrazky a soucet najde, co pomaha', c == 12 and n == 12 * N_.STEPS == len(seen) and [k for k, (b, e) in enumerate(B) if abs(b) > 3 * e][:2] == [0, 1] and B[0][0] > 0 > B[1][0] and secti.tests(Q_[:1])['13b'][0] == 1 and secti.tests([], [q['body'] for q in Q_])['13b'] == (c, n, B), B)
    from zvuk import poznatky as K; import http.server; got = []; open('/tmp/oo_test.json' if os.name != 'nt' else os.path.join(T, 'oo.json'), 'w').write(Q_[-1]['body'])
    class H_(http.server.BaseHTTPRequestHandler):
        def do_POST(s): got.append(s.rfile.read(int(s.headers['Content-Length'])).decode()); s.send_response(503 if len(got) == 1 else 200); s.end_headers()
        def log_message(s, *a): pass
    h_ = http.server.HTTPServer(('127.0.0.1', 0), H_); threading.Thread(target=h_.serve_forever, daemon=True).start(); fk = K.FILE; K.FILE = os.path.join(T, 'p3.db'); a_ = K.post(); K.SCHRANKA = 'http://127.0.0.1:%d' % h_.server_port; r_ = [K.post() for _ in range(3)]
    ok('schranka: bez adresy nic, po chybe znovu, pak uz ne', a_ == 0 and r_ == [0, 1, 0] and len(got) == 2 and json.loads(got[1]) == json.loads(Q_[-1]['body']), (a_, r_, got)); K.SCHRANKA = ''; K.FILE = fk; h_.shutdown(); N_.FILE = f_
    import vaha; q = [vaha.play(s) for s in range(6)]; m = lambda n, f, k: sum(x[n][f][k] or 0 for x in q) / 6; w_ = 'podle vahy cloveka i oboru'; ok('vaha: znalci plati, hadajici obor nerozhodne, podvodnici neprehlasuji', m(w_, 'rolety', 0) > 95 and m(w_, 'rolety', 1) > 60 and m(w_, 'schody', 1) < 10 and m('jeden clovek jeden hlas', 'vlaky', 0) < 20 and all(x[w_]['vlaky'][0] is None or x[w_]['vlaky'][0] > 80 for x in q), q[0])
    V, S_ = secti.read(I); z, n, _ = secti.step('13b', V); ok('hlasy najdou spravny smer', n > 1100 and all(z[k] * want[k] > 0 for k in range(5)) and sum(x != 0 for x in z[5:]) <= 3 and S_[0][0] == 60, (n, z)); few, n, _ = secti.step('2b', V); cheat = [dict(title='[poznatky] 1', user=dict(login='zly'), created_at='1', body='\n'.join(json.dumps(dict(volba=['2b', n, 1])) for n in range(5000)))]; ok('malo hlasu nic nemeni a jeden clovek neprehlasuje', few is None and len(secti.read(cheat)[0]) == secti.MOST)
def refused2(f):
    try: f(); return False
    except (ValueError, OSError): return True
def kontrola():
    from zvuk import kontrola as K; real = K.scores; f = np.zeros((40, 8, 8, 3), np.uint8)
    for s, bad in (([.1] * 8, False), ([.9] + [.1] * 7, False), ([.9, .9] + [.1] * 6, True), ([.99] + [0] * 7, True)): K.scores = lambda x, s=s: s; ok('kontrola videa %s' % s[:2], K.bad_video(f) == bad)
    hp = v.has_person; v.has_person = lambda im: False; p = os.path.join(T, 'k.png'); Image.new('RGB', (64, 64), 'green').save(p); N = dict(text='Loď pluje po moři.', img=p, end=None, sec=None, join=True); K.scores = lambda x: [.95]; ok('nahota na fotce odmitnuta', refused(lambda: v.make([dict(N)], '', 1, False, say)))
    def broken(x): raise OSError('neni model')
    K.scores = broken
    try: v.make([dict(N)], '', 1, False, say); ok('kdyz kontrola nejde, nic se nevytvori', False)
    except OSError: ok('kdyz kontrola nejde, nic se nevytvori', not os.listdir(v.IN))
    K.scores = real; v.has_person = hp
def upravy():
    vol = {k: 100 for k in v.KINDS}; v.speak = lambda *a, **k: (open(os.path.join(T, 'h.wav'), 'wb').write(open(tone, 'rb').read()) and os.path.join(T, 'h.wav'), 1.0); tone = os.path.join(T, 't.wav'); subprocess.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=600:d=1', tone], check=True); v.english = lambda x: x
    O = v.opened(ours('vlastni_1')); ok('nase video pozna', O['ours'] and set(O['tr']) == set(v.KINDS)); B = ('Babička: Pojďte jíst!', {'babička': 'Teta'}, 'flétna', 'Vlny.')
    ok('beze zmeny odmitne', refused(lambda: v.change_video(O, 0, 6, *B, vol, False, say))); ok('prilis kratke odmitne', refused(lambda: v.change_video(O, 3, 3.1, *B, vol, False, say))); ok('nahotu odmitne', refused(lambda: v.change_video(O, 0, 6, 'nahá', {}, '', '', vol, False, say))); ok('dlouhou rec odmitne', refused(lambda: v.change_video(O, 0, .6, 'Jiná věta.', {}, '', '', vol, False, say)))
    v.start(); n, _ = v.change_video(O, 1, 4, *B, dict(vol, hudba=50), False, say); r = wait(n); ok('zkraceni a hlasitost', r and abs(v.probe(os.path.join(v.OUT, n + '.mp4'))[0] - 3) < .15); O2 = v.opened(os.path.join(v.OUT, n + '.mp4')); ok('uprava upravy', O2['ours'] and O2['info']['vol']['hudba'] == 50); time.sleep(1.1); n, _ = v.change_video(O, 0, 6, 'Kapitán: Plujeme!', {}, '', '', vol, False, say); r = wait(n); ok('nova rec, bez hudby a zvuku', r and set(v.opened(os.path.join(v.OUT, n + '.mp4'))['tr']) == {'hlas'})
    p = os.path.join(T, 'cizí vidéo.webm'); subprocess.run([FF, '-v', 'error', '-y', '-i', video('x', tag=False, size='334x188'), '-c:v', 'libvpx', '-b:v', '400k', '-c:a', 'libopus', p], check=True); C = v.opened(p); ok('cizi video pozna', not C['ours'] and list(C['tr']) == ['puvodni']); time.sleep(1.1); n, q = v.change_video(C, 1, 3, '', {}, '', '', dict(vol, puvodni=60), False, say); ok('uprava ciziho', wait(n) and q == []); C = v.opened(video('ticho', tag=False, sound=False)); time.sleep(1.1); n, _ = v.change_video(C, 0, 2, '', {}, '', '', vol, False, say); ok('video bez zvuku', wait(n)); ok('oprava mista jen u nasich', refused(lambda: v.repair(C, (0, 0, .5, .5), 0, 2, 0, 'Bílá loď na moři.', False, True, 1, say)))
    open(os.path.join(T, 'neni.mp4'), 'w').write('x' * 500); ok('rozbite video odmitne', refused(lambda: v.opened(os.path.join(T, 'neni.mp4')))); time.sleep(6); ok('hotove ulohy zmizi z fronty', not [x for x in os.listdir(v.IN) if x.endswith('.zip')], os.listdir(v.IN)); v.halt_all(); ok('vypocet jde zastavit', not v.alive() and not v.starting())
def textem():
    from zvuk import upravy as u, knihovny; want = [('keep', 0., 5.), ('speed', 2.), ('volume', 0.)]; K = next(k for k in v.TX['en'] if k.startswith('Třeba: ořízni'))
    for l in ('cs', 'en', 'de', 'es', 'fr', 'pl'): o, r = u.parse((K if l == 'cs' else v.TX[l][K]).split(':', 1)[1]); ok('pokyn ' + l, o[:3] == want and o[3][0] == 'title' and not r, (o, r))
    for x, w in (('odstraň první 3 sekundy', [('drop', 0., 3.)]), ('ořízni od 2,5 s do 9 s', [('keep', 2.5, 9.)]), ('smaž od 1 do 2 s a zpomal 2 krát', [('drop', 1., 2.), ('speed', .5)]), ('nech posledních 4 s', [('keep', -4., None)]), ('ztiš zvuk', [('volume', .4)]), ('přidej titulek "zrychli 3× a smaž"', [('title', 'zrychli 3× a smaž')])): o, r = u.parse(x); ok(x, o == w and not r, (o, r))
    o, r = u.parse('přidej mraky a zrychli 2×'); ok('zmenu obrazu preda dal', r == ['přidej mraky'] and o == [('speed', 2.)], (o, r))
    a = os.path.join(T, "zdroj 100% 'a': ž.mp4"); shutil.copy(video('t_zdroj'), a); b = os.path.join(T, 'vysledek.mp4'); L = v.probe(a)[0]; h = open(a, 'rb').read()
    def run(x, src=a): u.edit(src, b, u.parse(x)[0], 'uprava_1'); return v.probe(b)
    for x, w, z in (('nech první 3 s', 3, True), ('odstraň první 2 s', L - 2, True), ('odstraň poslední 2 s', L - 2, True), ('smaž od 1 do 2 s', L - 1, True), ('zrychli 2×', L / 2, True), ('zpomal 2×', L * 2, True), ('nech první 4 s a zrychli 4× a vypni zvuk', 1, False)): r = run(x); ok(x, abs(r[0] - w) < .15 and r[1] == z and r[2] == 'uprava_1', (r, w))
    f0 = np.asarray(v.frame(a, 1, (4000, 4000))).astype(int); run('přidej titulek "50% \'sleva\': C:\\x, žluť"'); f1 = np.asarray(v.frame(b, 1, (4000, 4000))).astype(int); d = abs(f0 - f1).max(2) > 60; H = d.shape[0]; ok('titulek je dole v obraze', d[H * 3 // 4:].sum() > 200 and d[:H // 2].sum() < 50, (d[H * 3 // 4:].sum(), d[:H // 2].sum())); SHOTS and v.frame(b, 1, (4000, 4000)).save(os.path.join(SHOTS, 'titulek.png'))
    run('přidej titulek "' + 'Velmi dlouhý titulek, který se nevejde na jeden řádek, a proto se musí zalomit"'); f1 = np.asarray(v.frame(b, 1, (4000, 4000))).astype(int); d = abs(f0 - f1).max(2) > 60; ok('dlouhy titulek se vejde', d.sum() > 400 and not d[:, :4].any() and not d[:, -4:].any()); SHOTS and v.frame(b, 1, (4000, 4000)).save(os.path.join(SHOTS, 'titulek2.png'))
    ok('original zustal', open(a, 'rb').read() == h); 
    try: u.edit(a, b, [('drop', 0., 99.)], 'x'); ok('nic nezbude odmitne', False)
    except ValueError: ok('nic nezbude odmitne', True)
    from zvuk import znacka; x = b'uuid' + bytes.fromhex('BE7ACFCB97A942E89C71999491E3AFAC') + b'OpenOars digitalsourcetype/trainedAlgorithmicMedia'; open(a, 'ab').write((len(x) + 4).to_bytes(4, 'big') + x); ok('znacka AI pred upravou', 'udaj' in znacka.check(a)); run('zrychli 2×'); ok('znacka AI zustala', 'udaj' in znacka.check(b))
    ok('knihovny jsou', knihovny.lacks(open(os.path.join(v.HERE, 'requirements.txt'))) == []); ok('chybejici knihovnu pozna', knihovny.lacks(['numpy', 'neexistuje-xyz==1.0', 'pillow==0.0.1', '# x', '']) == ['neexistuje-xyz==1.0', 'pillow==0.0.1'])
def klavesnice():                                                                  # the window without a mouse
    import tkinter as tk; from tkinter import messagebox; errs = []; tk.Tk.report_callback_exception = lambda s, *a: errs.append(''.join(traceback.format_exception(*a))[-900:]); loop = tk.Tk.mainloop; v.newest = lambda: v.VERSION; v.missing = lambda L: []; v.UI = 'cs'; v.setting(pravidla=dict(verze=v.TERMS), zadani=None); got = {}; v._m.pop('page', None)
    p = ours('vlastni_8_1')
    def ml(R, n=0):
        A = R._api; S = A['S']; cur = A['cur']; R.geometry('900x600+0+0'); R.attributes('-topmost', True); name = lambda: str(R.focus_get().cget('text')).split('\n')[0]
        def press(k): R.focus_get().event_generate(k); R.update(); time.sleep(.08); R.update()
        def a():
            R.after(20000, R.destroy); A['page']('new'); R.focus_force(); R.update(); tx = A['tx']; tx.focus_force(); R.update(); press('<Tab>'); got['Tab pusti z textu'] = R.focus_get() is not tx and '\t' not in tx.get('1.0', 'end')
            R.focus_set(); w = R.tk_focusNext(); o = []
            for _ in range(4): o.append(w.cget('text')); w = w.tk_focusNext()
            got['Tab jde zleva'] = o == [v.t_(x) for x in ('Nové video', 'Úpravy videa', 'Moje videa', 'Nastavení')]
            S['podrobne'] = True; cur['tab'] = 'obraz'; A['page']('new'); R.update(); time.sleep(.2); R.update(); f = R._f; L = [x for x in walk(f) if x.winfo_class() == 'Button']; L[-1].focus_force(); R.update(); c = f._cv; y = L[-1].winfo_rooty() - c.winfo_rooty(); got['Tab posouva stranku'] = 0 <= y and y + L[-1].winfo_height() <= c.winfo_height() + 1
            press('<Return>'); got['Enter zmackne a zustane'] = S['pokusu'] == 4 and name().startswith('4'); got['vybrane ma znacku'] = '✓' in name()
            A['editor'](p); R.update(); R._ed['place'](); R.update(); P = R._pl; P['cv'].focus_force(); R.update(); [press(k) for k in ('<Right>', '<Right>', '<Shift-Down>')]; b = P['S']['box']; got['misto jde oznacit sipkami'] = bool(b) and abs(b[0] - .37) < .02 and abs(b[3] - .32) < .02
            R.destroy()
        R.after(900, a); loop(R)
    tk.Tk.mainloop = ml
    try: v.gui()
    finally: tk.Tk.mainloop = loop; gc.collect()
    [ok('klavesnice: ' + k, x) for k, x in got.items()]; ok('klavesnice bez chyb', len(got) == 6 and not errs, errs[:1])
def walk(w): return [y for x in w.winfo_children() for y in [x, *walk(x)]]
def okno():
    import tkinter as tk; from tkinter import messagebox; errs = []; tk.Tk.report_callback_exception = lambda s, *a: errs.append(''.join(traceback.format_exception(*a))[-900:]); messagebox.askyesno = lambda *a, **k: True; messagebox.showinfo = lambda *a, **k: None; messagebox.askokcancel = lambda *a, **k: True; loop = tk.Tk.mainloop; v.newest = lambda: v.VERSION; v.missing = lambda L: []; shots = [0]; img = os.path.join(T, 'f.png'); Image.new('RGB', (900, 500), '#4a7').save(img); ours('vlastni_7_1'); v.names(vlastni_7_1='Zkušební video'); log = print
    def snap(n):
        if not SHOTS: return
        try:
            from PIL import ImageGrab; os.makedirs(SHOTS, exist_ok=True); g = ImageGrab.grab(); g.save(os.path.join(SHOTS, n + '.png')); b = io.BytesIO(); g.convert('RGB').crop((0, 0, 1080, 800)).resize((810, 600)).save(b, 'JPEG', quality=55); import base64; os.environ.get('CI') and print('SNIMEK', n, base64.b64encode(b.getvalue()).decode(), flush=True)
        except Exception as x: print('snimek', repr(x))
    v.UI = 'cs'; got = {}; v.setting(pravidla=None)
    def ml(R, n=0):
        A = R._api
        def a():
            R.after(9000, R.destroy); got['bez potvrzeni jen pravidla'] = A['cur']['page'] == 'rules'; A['page']('new'); got['pravidla nejdou preskocit'] = A['cur']['page'] == 'rules'; R._ru[1](); got['bez zaskrtnuti nejde dal'] = A['cur']['page'] == 'rules'; R.update(); time.sleep(.3); R.update(); snap('00_pravidla'); R._ru[0].set(True); R._ru[1](); got['po potvrzeni zadani'] = A['cur']['page'] == 'new' and v.setting()['pravidla']['verze'] == v.TERMS; R.after(200, R.destroy)
        R.attributes('-topmost', True); R.after(1500, a); loop(R)
    tk.Tk.mainloop = ml; v.gui(); gc.collect(); [ok(k, x) for k, x in got.items()]; ok('pravidla bez chyb', len(got) == 4 and not errs, errs[:1])
    def run(l, size):
        v.UI = l; seen = []
        def ml(R, n=0):
            A = R._api; S = A['S']; cur = A['cur']; R.geometry('%dx%d+0+0' % size); R.attributes('-topmost', True); P = os.path.join(v.OUT, 'vlastni_7_1.mp4')
            def new(**k): cur['keep'] = None; S.update(k); A['page']('new')
            def st(): S['sceny'][0].update(text='Loď pluje po klidném moři.', img=img); S.update(rec=True, rec_text='Babička: Ahoj!', hudba=True, zvuky=True)
            steps = [('obrazek', lambda: (Image.new('RGB', (640, 384), '#864').save(P[:-4] + '.png'), new(foto=True))), ('obrazek_hotovy', lambda: A['page']('done', P)), ('poradna', lambda: (A['page']('help'), R._hq[1]('zvuk'))), ('new', lambda: (os.remove(P[:-4] + '.png'), new(foto=False))), ('new_plne', lambda: (st(), new())), ('sceny', lambda: (S['sceny'].__setitem__(slice(1, None), [dict(text='Racek nese rybu.', img=None, end=img, sec=8, join=True, volby=dict(den='Západ slunce', rok='Podzim', pocasi='Zataženo', kamera='Krouží kolem', styl='Plastelína'))]), cur.update(at=1, tab='sceny'), new(podrobne=True))), ('zvuk', lambda: (cur.update(tab='zvuk'), new())), ('obraz', lambda: (cur.update(tab='obraz'), new())), ('vlastni_rezim', lambda: (cur.update(tab='obraz'), new(custom=True))), ('stahovani', lambda: (S.update(custom=False), v._m.update(prep=dict(text='x', od=time.time(), stop=False, dl=[1e9, 2e9, time.time() - 9, 1e8, time.time(), 1e9])), A['page']('work'))), ('hotovo', lambda: (v._m.update(prep=None, last=['vlastni_7_1'], en='A ship.'), A['page']('done', P))), ('moje', lambda: A['page']('mine')), ('spojit', lambda: (v._m.update(join=dict(L=[dict(p=P, sec=3., snd=True, ours=True, kind=k_, t='Loď na moři ' + k_) for k_ in ('fade', 'cut', 'black')], song='/x/pisnicka.mp3', own=True, tone=True, run=None)), A['page']('join'))), ('textem', lambda: (A['page']('edit', P), R._te['w'].insert('1.0', 'přidej mraky'), R._te['run']())), ('textem_bezi', lambda: (R._te['w'].delete('1.0', 'end'), R._te['w'].insert('1.0', 'zrychli 2×'), R._te['run']())), ('nastaveni', lambda: A['page']('set')), ('chyba', lambda: A['page']('fail', 'Zkouška ' * 30)), ('uprava', lambda: A['editor'](P)), ('misto', lambda: R._ed['place']()), ('hlaseni', lambda: (R._pl['win'].destroy(), R._ed['win'].destroy(), A['tell_us'](), R._tu['w'].insert('1.0', 'Zkouška'))), ('konec', lambda: R._tu['win'].destroy())]
            def go(i=0):
                if i: seen.append(steps[i - 1][0]); l == 'cs' and size[1] > 700 and snap('%02d_%s' % (i, steps[i - 1][0]))
                if i == len(steps): v._m['prep'] = None; R.eval(R.protocol('WM_DELETE_WINDOW')); return
                steps[i][1](); R.after(750, go, i + 1)
            R.after(900, go); R.after(45000, R.destroy); loop(R)
        tk.Tk.mainloop = ml; v._m.pop('page', None); v.gui(); gc.collect(); ok('okno %s %dx%d' % (l, *size), not errs and len(seen) == 21 and any(x.startswith('uprava_') for x in os.listdir(v.OUT)), (seen[-1:], errs[:2])); errs.clear()
    for l in ('cs', 'en', 'de', 'es', 'fr', 'pl')[:int(os.environ.get('OO_LANGS', 6))]: run(l, (1060, 760))
    run('de', (860, 560)); ok('rozepsane zadani se ulozi', v.setting()['zadani']['sceny'][0]['text'].startswith('Loď'))
    # deleting, a crash of the worker, two windows
    v.UI = 'cs'; got = {}
    def ml(R, n=0):
        A = R._api; Z = os.path.join(v.IN, '00_smaz.zip')
        def a(): zipfile.ZipFile(Z, 'w').writestr('ulohy.json', json.dumps([dict(id='vlastni_7_1')])); v.done_jobs('zadne'); got['hotova uloha zmizela'] = not os.path.exists(Z); zipfile.ZipFile(Z, 'w').writestr('ulohy.json', json.dumps([dict(id='vlastni_8_1')])); video('vlastni_8_1'); os.remove(os.path.join(v.OUT, 'vlastni_8_1.mp4')); v.done_jobs('vlastni_8_1'); got['smazane video se nepocita znovu'] = not os.path.exists(Z) and not v.pending(); R.after(300, b)
        def b(): zipfile.ZipFile(os.path.join(v.IN, '00_pad.zip'), 'w').writestr('ulohy.json', json.dumps([dict(id='nic_1')])); v._m['mine'] = ['nic_1']; open(os.path.join(v.HERE, 'pozadi.txt'), 'w').write('RuntimeError: zkouska padu'); A['page']('work'); R.after(3500, c)
        def c(): got['pad vypoctu se ukaze'] = A['cur']['page'] == 'fail' and 'zkouska padu' in v._m.get('bad', ''); os.remove(os.path.join(v.IN, '00_pad.zip')); R.destroy()
        R.after(800, a); loop(R)
    tk.Tk.mainloop = ml; v.gui(); gc.collect(); [ok(k, x) for k, x in got.items()]; ok('okno bez chyb', not errs and len(got) == 3, (errs[:1], got)); s = v.single(); ok('druhe spusteni jen ukaze prvni okno', s and v.single() is None and (time.sleep(.3) or v._m.get('front'))); s.close()
def poradna():                                                                     # help desk: the question finds the subject, the answer is read from the notes, a complaint rewrites the description and makes the video again
    from zvuk import poradna as Q; import tkinter as tk; from tkinter import messagebox
    T_ = {'Proč moje video nemá zvuk?': 'zvuk', 'Není tam ta druhá loď': 'chybi', 'proč nikdo nemluví': 'rec', 'Chybí mi hudba': 'hudba', 'je to celé rozmazané': 'rozmazane', 'proč to trvá tak dlouho': 'cekani', 'Kde najdu hotové video?': 'kde', 'Why is it silent?': 'zvuk', 'Kde je Afrika?': '', 'Babička z fotky se nehýbe': 'lide', 'Warum ist es unscharf?': 'rozmazane'}
    bad_ = {q: Q.subject(q) for q, n in T_.items() if Q.subject(q) != n}; ok('otazka najde tema', not bad_, bad_); ok('otazka neni stiznost', Q.asks('Proč je loď malá?') and Q.asks('kde to je') and not Q.asks('Loď je moc malá') and not Q.asks('Kopec tam není'))
    text_ = lambda *a, **k: ' '.join(x[0] for x in Q.answer(*a, **k)); i = dict(popis='Loď pluje.', rec='', hudba='', druh='', zvuky='', vol={})
    ok('nic nebylo zapnute', 'nic z toho nebylo zapnuté' in text_('zvuk', i)); ok('ztracena rec se prizna', 'nevytvořilo se' in text_('zvuk', dict(i, rec='Ahoj'))); ok('hlasitost na nule', 'na nule' in text_('zvuk', dict(i, rec='Ahoj', vol=dict(hlas=0)), ['hlas'])); ok('bez poznamek nic netvrdi', 'nemám poznámky' in text_('zvuk', None))
    src = open(os.path.join(v.HERE, 'zvuk', 'poradna.py'), encoding='utf-8').read(); S_ = {x for n in [a for a, *_ in Q.SUBJECTS] + ['', 'vse'] for i_ in (None, i, dict(i, rec='a', model='b', chybi=[[0, ['c']]])) for t in ((), ('hlas',)) for b in ('', 'x') for x, *_ in Q.answer(n, i_, t, b)}
    ok('odpovedi jsou ve vsech jazycich', all(x in v.TX[l] for x in S_ for l in v.TX), [x for x in S_ if any(x not in v.TX[l] for l in v.TX)][:2])
    k_ = v.english, v.dream, v.card, v.missing; en = v.english; D_ = []; v.dream = lambda J, say=None: D_.append(J) or ['A big ship sails on the sea.' if x[2] == 'prepis' else '0' for x in J]; v.english = lambda t, l=None: v._m.get('prepis', {}).get(t.strip()) or {'Loď pluje.': 'A ship sails.', 'Loď je moc malá': 'The ship is too small'}.get(t, t)
    v._m.pop('prepis', None)
    try:
        ok('stiznost prepise popis', v.redo('Loď pluje.', 'Loď je moc malá') and v.english('Loď pluje.') == 'A big ship sails on the sea.' and D_[0] == [['A ship sails.', 'The ship is too small', 'prepis']]); v.redo('Loď pluje.', 'Loď je moc malá'); ok('dalsi stiznost navazuje na prepsane', D_[-1][0][0] == 'A big ship sails on the sea.')
        ok('zakazana tema neprojdou ani stiznosti', refused(lambda: v.redo('Loď pluje.', 'nahá žena'))); v._m.pop('prepis', None); p = ours('vlastni_9_1', rec='', hudba='', zvuky='', druh=''); [os.remove(os.path.join(v.SRC, 'vlastni_9_1', x)) for x in os.listdir(os.path.join(v.SRC, 'vlastni_9_1')) if x.endswith('.flac')]
        errs = []; got = {}; tk.Tk.report_callback_exception = lambda s, *a: errs.append(''.join(traceback.format_exception(*a))[-900:]); loop = tk.Tk.mainloop; v.missing = lambda L: []; v.UI = 'cs'; v.setting(pravidla=dict(verze=v.TERMS)); words = lambda w: ' '.join(str(x.cget('text')) for x in walk(w) if x.winfo_class() in ('Label', 'Button'))
        def ml(R, n=0):
            A = R._api
            def say_(q, n=None): e, ask = R._hq; e.set(q); ask(n); [(R.update(), time.sleep(.05)) for _ in range(12)]; return words(R._he)
            def a():
                R.after(25000, R.destroy); A['page']('help'); R.update(); got['tlacitko rekne proc je ticho'] = 'nic z toho nebylo' in say_('', 'zvuk'); got['otazka nenabizi prepis'] = 'Opravit a udělat znovu' not in say_('Kde je Afrika?'); got['stiznost nabidne opravu'] = 'Opravit a udělat znovu' in say_('Loď je moc malá')
                got['zvuk se neprepisuje'] = 'Opravit a udělat znovu' not in say_('nemá to zvuk'); say_('Loď je moc malá'); R._hf(); [(R.update(), time.sleep(.05)) for _ in range(30)]; got['oprava spusti video a text zustane'] = A['cur']['page'] == 'work' and A['S']['sceny'][0]['text'] == 'Loď pluje.' and v._m.get('prepis', {}).get('Loď pluje.', '').startswith('A big'); R.destroy()
            R.after(900, a); loop(R)
        tk.Tk.mainloop = ml
        try: v.gui()
        finally: tk.Tk.mainloop = loop; gc.collect()
        [ok('poradna: ' + k, x) for k, x in got.items()]; ok('poradna bez chyb', len(got) == 5 and not errs, (errs[:1], got))
    finally: v.english, v.dream, v.card, v.missing = k_; v._m.pop('prepis', None); v._m.get('prep') and v._m['prep'].update(stop=True); time.sleep(1); v.cancel(list(set(v.pending()) | set(v._m.get('mine') or []))); v._m.update(prep=None, mine=[]); v.halt_all()
def jen_obrazek():                                                                 # just a picture is drawn by FLUX in the window's process, also without a card; the drawing itself is a stand-in here
    from zvuk import postavy as P, kontrola, kresba, znacka; from PIL import Image; import tkinter as tk; k_ = P.draw, kontrola.bad_picture, v.english, v.card, v.missing, v.fetch_models, v.start, v.brain; J_ = []; F_ = []; out = []; bad = [False]
    def draw(J, tell=lambda n: None, share=None): J_.append(J); [(Image.linear_gradient('L').resize((j['w'], j['h'])).convert('RGB').save(j['out']), tell(n + 1)) for n, j in enumerate(J)]
    q = {}; L_ = []                                                                # reading 200 s, then 4 steps of 400 s and a short end, as on a slow laptop
    for n in range(0, 1900, 20): q['podil'] = .2 * n / 200 if n < 200 else .25 + .75 * min(4, (n - 200) // 400) / 4.4; L_.append((n, *v.drawing(q, float(n))))
    c_ = [x[1] for x in L_]; ok('procenta jen rostou a neskoci hned na konec', c_ == sorted(c_) and c_[-1] <= 99 and next(x[1] for x in L_ if x[0] == 1000) < 65, c_[::10]); ok('zbyvajici cas sedi', L_[5][2] is None and all(abs(x[2] - (1960 - x[0])) < 120 for x in L_ if 620 < x[0] < 1800), L_[::10])
    here = P.HERE; P.HERE = os.path.join(T, 'kresli'); os.makedirs(os.path.join(P.HERE, 'zvuk'), exist_ok=True); open(os.path.join(P.HERE, 'zvuk', 'kresba.py'), 'w').write("import sys, json, time\nj = json.load(open(sys.argv[1]))[0]\nprint('podil 0.25', flush=True); time.sleep(j['w']); open(j['out'], 'w').write('x'); print('podil 0.9', flush=True)")
    try:
        o = os.path.join(T, 'kresli', 'x.png'); L_ = []; P.draw([dict(w=0, out=o)], share=L_.append); ok('kresleni hlasi podil', L_ == [.25, .9] and os.path.exists(o), L_); t = time.time()
        def stop(n):
            if time.time() - t > 1: raise v.Cancel()
        try: P.draw([dict(w=60, out=o + '2')], stop); ok('kresleni jde zrusit', False)
        except v.Cancel: ok('kresleni jde zrusit hned', time.time() - t < 8)
        open(os.path.join(P.HERE, 'zvuk', 'kresba.py'), 'w').write('import os; os.kill(os.getpid(), 9)' if os.name != 'nt' else "raise SystemExit('MemoryError')")
        try: P.draw([dict(out=o + '3')]); ok('plna pamet se pozna', False)
        except MemoryError: ok('plna pamet se pozna', True)
        head = open(os.path.join(v.HERE, 'zvuk', 'kresba.py'), encoding='utf-8').read().split('\nH = ')[0]; f = os.path.join(P.HERE, 'zvuk', 'kresba.py'); open(f, 'w', encoding='utf-8').write(head + "\nopen(json.load(open(sys.argv[1]))[0]['out'], 'w').write(str(os.getpid())); time.sleep(60)")
        o = os.path.join(P.HERE, 'pid'); q = subprocess.Popen([sys.executable, '-c', "import sys; sys.path.insert(0, %r); from zvuk import postavy as P; P.HERE = %r; P.draw([dict(out=%r)])" % (v.HERE, P.HERE, o)]); t = time.time()
        while time.time() - t < 30 and not (os.path.exists(o) and open(o).read()): time.sleep(.1)
        import psutil; n = int(open(o).read()); was = psutil.pid_exists(n); q.kill(); q.wait(); t = time.time()
        while time.time() - t < 10 and psutil.pid_exists(n) and psutil.Process(n).status() != 'zombie': time.sleep(.1)
        ok('kresleni skonci s oknem', was and time.time() - t < 9)
    finally: P.HERE = here
    P.draw = draw; kontrola.bad_picture = lambda im: bad[0]; v.english = lambda t, l=None: {'Rybář drží halapartnu.': 'A fisherman holds a halberd.'}.get(t, t); said = []
    try:
        en, fs = v.still('Rybář drží halapartnu.', 2, False, said.append, 'HD (1280 × 720)', 'Snowy.', 'film', None, False); out += fs; j = J_[0][0]; p = [os.path.join(v.OUT, f[:-4] + '.png') for f in fs]
        ok('dva obrazky z ruznych zacatku', len(fs) == 2 and len({x['seed'] for x in J_[0]}) == 2 and all(map(os.path.exists, p))); ok('popis ma vzhled, volby a styl', j['popis'].startswith('A fisherman holds a halberd.') and 'Snowy.' in j['popis'] and 'Photorealistic' in j['popis'] and len(j['popis'].split('halberd')) > 2, j['popis']); ok('bez karty kresli mensi', (j['w'], j['h']) == ((640, 384) if v.memory() < 10e9 else (896, 512)))
        ok('obrazek ma obe znacky', b'trainedAlgorithmicMedia' in open(p[0], 'rb').read() and znacka.drawn_picture(p[0])); sec, snd, n = v.probe(os.path.join(v.OUT, fs[0])); ok('v seznamu je vterinovy zaznam bez zvuku', .9 < sec < 1.2 and not snd and n == fs[0][:-4], (sec, snd, n)); ok('po kresleni nic nezbylo', not [x for x in os.listdir(v.OUT) if '.x.' in x or '.y.' in x])
        v.still('Rybář drží halapartnu.', 1, True, said.append, 'HD (1280 × 720)', '', '', ('RTX', 12), False); j = J_[-1][0]; ok('na karte ve vetsim a na vysku', (j['w'], j['h']) == (768, 1344)); out.append(max(x for x in os.listdir(v.OUT) if x.endswith('.mp4')))
        a = set(os.listdir(v.OUT)); n = len(J_); bad[0] = True; time.sleep(1.1); ok('nahota se neulozi', refused(lambda: v.still('Rybář drží halapartnu.', 1, False, said.append, 'HD', '', '', None, False)) and set(os.listdir(v.OUT)) == a); bad[0] = False; n = len(J_); ok('zakazane tema se ani nekresli', refused(lambda: v.still('nahá žena', 1, False, said.append, 'HD', '', '', None, False)) and len(J_) == n)
        v.fetch_models = lambda L, *a: F_.append([r for r, _ in L]); v.missing = lambda L: []; v.start = lambda *a, **k: F_.append('video'); v.brain = lambda *a: False; v.UI = 'cs'; v.setting(pravidla=dict(verze=v.TERMS)); loop = tk.Tk.mainloop; errs = []; got = {}; tk.Tk.report_callback_exception = lambda s, *a: errs.append(''.join(traceback.format_exception(*a))[-900:])
        def ml(R, n=0):
            A = R._api
            def a():
                R.after(25000, R.destroy); A['S'].update(foto=True, podrobne=False, sceny=[dict(text='Rybář drží halapartnu.', img=None, end=None, sec=None, join=True, volby={})]); A['page']('new'); R.update(); hit = [x for x in walk(R) if x.winfo_class() == 'Button' and str(x.cget('text')) == 'Vytvořit obrázek'][0]; hit.invoke(); t = time.time()
                while time.time() - t < 20 and A['cur']['page'] != 'done': R.update(); time.sleep(.05)
                got['kliknuti nakresli obrazek'] = A['cur']['page'] == 'done'; got['stahuje jen kresleni'] = F_ == [[r for r, _ in kresba.NEED] + [kontrola.REPO]]; R.destroy()
            R.after(900, a); loop(R)
        for c in (None, ('RTX 3060', 12.0)):
            F_.clear(); got.clear(); v.card = lambda c=c: c; tk.Tk.mainloop = ml; time.sleep(1.1); able = __import__('zvuk.mala', fromlist=['x']).able; __import__('zvuk.mala', fromlist=['x']).able = lambda *a: True
            try: v.gui()
            finally: tk.Tk.mainloop = loop; __import__('zvuk.mala', fromlist=['x']).able = able; gc.collect()
            [ok('%s: %s' % ('s kartou' if c else 'bez karty', k), x, F_) for k, x in got.items()]; ok('obrazek v okne bez chyb', len(got) == 2 and not errs, (errs[:1], got)); v._m['prep'] = None
    finally: P.draw, kontrola.bad_picture, v.english, v.card, v.missing, v.fetch_models, v.start, v.brain = k_; v._m.update(prep=None, mine=[]); [os.remove(q) for J in J_ for j in J for q in (j['out'].replace('.x.png', '').replace('.png', '') + e for e in ('.png', '.mp4')) if os.path.exists(q)]; [shutil.rmtree(os.path.join(v.SRC, os.path.basename(j['out']).split('.')[0]), ignore_errors=True) for J in J_ for j in J]
def postavy():                                                                     # characters that stay the same: who is in the scene, the task for the drawing, the page in the window; nothing is drawn here
    from zvuk import postavy as P, znacka, keep; import cv2; pic = lambda k: Image.fromarray(znacka.picture((cv2.GaussianBlur(np.random.default_rng(k).integers(0, 255, (768, 1344, 3), np.uint8), (0, 0), 9).astype(np.float32) * 3 - 255).clip(0, 255).astype(np.uint8)))
    old = P.D, P.LIST, P.draw, P.same, v.card, v.missing, v.fetch_models, v.halt_all; P.D = os.path.join(T, 'postavy'); P.LIST = os.path.join(P.D, 'postavy.json'); f = os.path.join(T, 'p.png'); pic(5).save(f); P.save('Karel', 'starý rybář', 'An old fisherman with a white beard.', f); P.save('Brok', 'robot', 'A small red robot.', f); L = P.load()
    ok('prvni obrazek ukaze zacatek', P.begin('A garage door opens and a red car stands inside.') == 'A garage door is completely closed.' and P.begin('White roller shutters slowly go up on a house.') == 'White roller shutters are completely closed on a house.' and not P.begin('A man opens a door.') and not P.begin('A car drives through a gate.'))
    ok('postavy se ulozi', list(L) == ['Karel', 'Brok'] and L['Karel']['popis'] == 'starý rybář' and all(os.path.exists(x['file']) for x in L.values()))
    ok('jmeno v jinem padu', P.who('Vedle Karla stojí Brok.', L) == ['Karel', 'Brok'] and P.who('Karty leží na stole.', ['Pavel']) == [] and not P.who('Západ slunce.', L))
    ok('skutecni a znami lide ne', all(map(P.named, ('Karel Novák v obleku', 'vypadá jako Elvis', 'a man like Batman'))) and not any(map(P.named, ('starý rybář s bílým vousem', 'An old Viking with a red beard', 'Vysoký Viking, rudý vous', 'Ein alter Fischer mit weißem Bart'))))
    J_ = []; P.draw = lambda J, tell=None: J_.append(J) or [pic(7).save(j['out']) for j in J]; P.same = lambda png, n, L: .1 if '_0.png' in png else .9; en = lambda t: t.replace('kosí trávu', 'mows the grass'); N_ = dict(img=None, end=None, sec=None, join=False, volby={})
    Z = P.scenes([dict(N_, text='Karel kosí trávu.'), dict(N_, text='Západ slunce.'), dict(N_, text='Brok spí. Kamera letí.')], ['Karel', 'Brok'], en, T, False)
    ok('obrazek dostane jen scena s postavou', bool(Z[0]['img']) and not Z[1]['img'] and bool(Z[2]['img'])); ok('kamera stoji, kdyz nic nerekl', Z[0]['volby'].get('kamera') == 'Stojí' and not Z[2]['volby'] and not Z[1]['volby']); ok('jiny clovek se kresli jeste jednou', len(J_) == 2 and Z[0]['img'].endswith('_5.png')); ok('zadani pro kresleni', 'An old fisherman with a white beard is in the first picture' in J_[0][0]['popis'] and 'The character from the first picture mows the grass' in J_[0][0]['popis'] and J_[0][0]['predlohy'] == [L['Karel']['file']], J_[0][0]['popis'])
    ok('nikdo neni jmenovan: hraje prvni vsude', all(z['img'] for z in P.scenes([dict(N_, text='Moře.'), dict(N_, text='Les.')], ['Karel'], en, T, True)))
    from zvuk import mala, kontrola as Kn; k_ = v.english, v.dream, v.encode, v.has_person, Kn.bad_picture; J_.clear(); asked_ = []; seen_ = []; v.english = lambda t, l=None: {'Markýza se vysouvá.': 'The canvas roof extends.', 'Traktor oře pole.': 'Tractor steak field.'}.get(t, t)
    v.dream = lambda J, say=None: asked_.append(J) or [('The marquee extends.' if 'Mark' in x[0] else 'The tractor ploughs the field.') if x[2] == 'oprav' else 'It slowly moves.' for x in J]; v.encode = lambda X, say: seen_.append(X) or [(torch.zeros(1, 2, 4), torch.ones(1, 2)) for _ in X]; v.has_person = lambda im: False; Kn.bad_picture = lambda im: False
    try:
        import torch; Z = P.first([dict(N_, text='Markýza se vysouvá.'), dict(N_, text='Traktor oře pole.', volby=dict(kamera='Přibližuje se')), dict(N_, text='Moje fotka.', img=f), dict(N_, text='The camera flies over a lake.')], v, T, False, print)
        ok('prvni obrazek: jen sceny bez fotky, preklad opravi mala AI a slovnik', len(J_[0]) == 3 and Z[2]['img'] == f and 'raw' not in Z[2] and [x[2] for x in asked_[0]] == ['oprav'] * 2 and J_[0][0]['popis'].startswith('The awning extends.') and J_[0][1]['popis'].startswith('The tractor ploughs the field.') and 'closer' not in J_[0][1]['popis'], [j['popis'] for j in J_[0]])
        ok('zadani pohybu: kamera, co a kde, jeden pohyb', Z[0]['raw'].startswith('Static camera, locked shot. The awning extends. It slowly moves. Slow calm') and Z[1]['raw'].startswith('The camera slowly moves closer. The tractor') and Z[3]['raw'].startswith('The camera flies over a lake.'), [z.get('raw') for z in Z])
        t0 = set(os.listdir(v.IN)); v.make([dict(x, sec=5) for x in Z[:2]], '', 1, False, print, ai=True); z_ = zipfile.ZipFile(os.path.join(v.IN, (set(os.listdir(v.IN)) - t0).pop())); j_ = json.loads(z_.read('ulohy.json'))[0]
        ok('veta dojde k modelu cela a nic se k ni neprida', [x for x in seen_[0] if x.startswith(Z[0]['raw'])] == [Z[0]['raw'] + ' ' + v.FILM] and [x for x in seen_[0] if x.startswith(Z[1]['raw'])] == [Z[1]['raw'] + ' ' + v.FILM] and len(j_['shots']) == 2 and j_['cesty'] == [['klip'], ['klip']] and v.source(j_['id'])['popis'].startswith('Markýza'), (seen_[0], j_['cesty']))
        z_.close(); [os.remove(os.path.join(v.IN, n)) for n in set(os.listdir(v.IN)) - t0]
        v.dream = lambda J, say=None: []; Z = P.first([dict(N_, text='Traktor oře pole.')], v, T, True, print); ok('bez male AI zustane obrazek a stary popis', bool(Z[0]['img']) and 'raw' not in Z[0] and J_[-1][0]['h'] == 1344)
        c_ = mala.calm; L_ = mala.like('A blue tractor ploughs a field.'); ok('vzory: nejblizsi posledni, cizi zvire a dychajici kostel pryc', len(L_) == 5 and 'tractor' in L_[-1][0] and c_('A blue tractor ploughs a field.', L_[-1][1]) == L_[-1][1] and c_('A grandfather reads a book, a church is far away.', 'The grandfather slowly turns the pages. The cat sits beside him. The church breathes.') == 'The grandfather slowly turns the pages. The church breathes.' and c_('A church.', 'The church breathes.') == '' and all(c_(a_, g_) for a_, g_ in json.load(open(os.path.join(v.HERE, 'zvuk', 'vzory.json')))))
        ok('na hlavni postavu se nezapomene', mala.moves('An old fisherman mends a net on a pier.', 'The water moves gently behind him.') == 'The fisherman stays in the middle of the picture. The water moves gently behind him.' and mala.moves('Three men row a boat.', 'The water glitters.').startswith('The men stay in') and mala.moves('A teapot stands on a table.', 'Steam rises.') == 'Steam rises.' and mala.moves('A horse runs.', 'The horse runs.') == 'The horse runs.')
        d_, m_ = v.dream, v.missing; v.missing = lambda L: []; Q_ = []; v.dream = lambda J, say=None: Q_.extend(J) or ['Warm folk, soft guitar | 76' if x[2] == 'hudba' else 'Hens clucking.' for x in J]
        ok('slova pro usi: hudba s tempem, zvuky ze sceny', v.ears(v.music('', 'A granny feeds hens.', True), 'A granny feeds hens.') == ('Warm folk, soft guitar, instrumental|bpm=76', 'Hens clucking.') and Q_[0][0] == 'Shot: A granny feeds hens.' and v.ears('', 'Hens.') == ('', 'Hens clucking.') and v.ears(v.music('', '', True, 'big war drums'), '')[0].endswith('bpm=76') and Q_[-1][0] == 'Wish: big war drums', Q_)
        v.dream = lambda J, say=None: []; ok('kdyz mala AI mlci, zustane, co bylo', v.ears('x', 'y') == ('x', 'y')); v.dream, v.missing = d_, m_
        ok('vymysleny pohyb pryc, napsany zustane', c_('The old granny feeds chickens.', 'The bag slowly drops into her mouth. The grass moves in the wind.') == 'The grass moves in the wind.' and c_('A dog jumps over a fence.', 'The dog slowly leaps over the fence, its paws touching the ground.') == 'The dog slowly leaps over the fence.' and c_('Two dogs play with a ball.', 'The dogs run and jump.') == '' and c_('A firefighter carries a ladder in the rain.', 'He carries the ladder slowly forward. The rain falls.') == 'He carries the ladder slowly. The rain falls.' and c_('A bear walks forward.', 'The bear walks forward.') == 'The bear walks forward.')
        ok('co jede, nestoji', mala.calm('The garage door opens and a car stands inside.', 'The garage door slowly slides up. The car stays in its place. The garage door stays in its place.') == 'The garage door slowly slides up. The car stays in its place.')
        ok('kdo jde, zustane v zaberu', 'inside the picture' in mala.shot('A bear.', 'The bear walks slowly forward.') and 'inside' not in mala.shot('A cup.', 'The cup stays in its place.') and 'inside' not in mala.shot('A bear.', 'The bear walks forward.', camera='The camera follows.'))
    finally: v.english, v.dream, v.encode, v.has_person, Kn.bad_picture = k_
    import tkinter as tk; from tkinter import messagebox; errs = []; got = {}; loop = tk.Tk.mainloop; tk.Tk.report_callback_exception = lambda s, *a: errs.append(''.join(traceback.format_exception(*a))[-900:]); told = []; messagebox.showinfo = lambda *a, **k: told.append(a[1]); messagebox.askyesno = lambda *a, **k: True; v.card = lambda: ('test', 12.); v.missing = lambda L: []; v.fetch_models = lambda *a: None; v.halt_all = lambda: None; v.newest = lambda: v.VERSION; v.setting(pravidla=dict(verze=v.TERMS)); eng, bad_ = v.english, __import__('zvuk.kontrola', fromlist=['x']); keep_ = bad_.bad_picture; bad_.bad_picture = lambda im: False; v.english = lambda t, l=None: t; v._m.pop('who', None); v.UI = 'cs'
    def ml(R, n=0):
        A = R._api; S = A['S']; all_ = lambda w: [y for x in w.winfo_children() for y in [x, *all_(x)]]; hit = lambda s: next(x for x in all_(R) if x.winfo_class() == 'Button' and s in x.cget('text')).invoke()
        def a(): S.update(postavy=['Karel', 'Zmizel'], foto=False); A['page']('who'); got['smazana postava zmizi z vyberu'] = S['postavy'] == ['Karel']; hit('Brok'); got['vyber'] = S['postavy'] == ['Karel', 'Brok']; hit('Nakreslit tři'); got['bez jmena nic'] = len(told) == 1; A['nv'].set('Anna'); A['wx'].insert('1.0', 'vypadá jako Elvis'); hit('Nakreslit tři'); got['znamy clovek ne'] = len(told) == 2 and not v._m['who']['run']; A['wx'].delete('1.0', 'end'); A['wx'].insert('1.0', 'stará babička v modrém šátku'); hit('Nakreslit tři'); R.after(2500, b)
        def b():
            W_ = v._m['who']; got['tri navrhy'] = len(W_['pics']) == 3; [x for x in all_(R) if x.winfo_class() == 'Button' and str(x.cget('image')) and not x.cget('text')][0].invoke(); got['klepnutim se ulozi'] = 'Anna' in P.load() and S['postavy'] == ['Karel', 'Brok', 'Anna']; R.update()
            if SHOTS: from PIL import ImageGrab; time.sleep(.3); R.update(); os.makedirs(SHOTS, exist_ok=True); ImageGrab.grab().save(os.path.join(SHOTS, 'postavy.png'))
            A['page']('new'); got['na zadani je videt kdo hraje'] = any('Karel, Brok, Anna' in x.cget('text') for x in all_(R) if x.winfo_class() == 'Button'); S.update(postavy=[]); R.destroy()
        R.attributes('-topmost', True); R.after(1200, a); R.after(20000, R.destroy); loop(R)
    tk.Tk.mainloop = ml; v.gui(); gc.collect(); tk.Tk.mainloop = loop; [ok(k, x) for k, x in got.items()]; ok('stranka postav bez chyb', len(got) == 7 and not errs, (len(got), errs[:1], told)); v.english, bad_.bad_picture = eng, keep_; P.D, P.LIST, P.draw, P.same, v.card, v.missing, v.fetch_models, v.halt_all = old; v.setting(pravidla=None)
def hlaseni():
    v._m['bad'] = 'Došla paměť'; ok('prazdne hlaseni po chybe ma nadpis', v.report('chyba', '', True)[0] == '[chyba] Došla paměť')
    if os.name != 'nt':
        import subprocess as sp; w_, p_ = shutil.which, sp.Popen; seen = []
        class Fake:
            def __init__(s, c, **k): s.c = c; seen.append(c[0])
            def wait(s, t): return 0 if s.c[0] == good_ else 3
        try:
            shutil.which = lambda x: x; sp.Popen = Fake; good_ = 'gio'; ok('odkaz zkusi dalsi zpusob', v.web('https://x') and seen == ['xdg-open', 'gio']); good_ = ''; ok('neotevreny prohlizec se prizna', not v.web('https://x'))
        finally: shutil.which, sp.Popen = w_, p_
    from zvuk import poznatky as K; import tkinter as tk; got = []; code_ = [200]
    class H(http.server.BaseHTTPRequestHandler):
        def do_POST(s): got.append(json.loads(s.rfile.read(int(s.headers['Content-Length'])))); s.send_response(code_[0]); s.end_headers()
        def log_message(s, *a): pass
    srv = http.server.HTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); old = K.HLASENI, v.web; K.HLASENI = 'http://127.0.0.1:%d' % srv.server_port; pages = []; v.web = lambda u: pages.append(u) or True; loop = tk.Tk.mainloop; r_ = {}; errs = []; tk.Tk.report_callback_exception = lambda s, *a: errs.append(''.join(traceback.format_exception(*a))[-900:]); v.UI = 'cs'; v.setting(pravidla=dict(verze=v.TERMS))
    def ml(R, n=0):
        def go_(k):
            R._api['page']('fail', 'Došla paměť'); R.update(); [x for x in walk(R) if x.winfo_class() == 'Button' and 'Nahlásit' in str(x.cget('text'))][0].invoke(); R.update(); b = [x for x in walk(R._tu['win']) if x.winfo_class() == 'Button' and str(x.cget('text')) == 'Nahlásit chybu']; r_['jedno tlacitko ' + k] = len(b) == 1; b[0].invoke(); t = time.time()
            while time.time() - t < 8 and R._tu['win'].winfo_exists(): R.update(); time.sleep(.05)
        def a():
            R.after(30000, R.destroy); go_('do schranky'); r_['hlaseni odejde bez psani'] = len(got) == 1 and got[0]['hlaseni']['nadpis'] == '[chyba] Došla paměť' and v.VERSION in got[0]['hlaseni']['text'] and not pages; code_[0] = 503; go_('na GitHub'); r_['plna schranka otevre GitHub'] = len(pages) == 1 and 'issues/new' in pages[0]; R.destroy()
        R.after(900, a); loop(R)
    tk.Tk.mainloop = ml
    try: v.gui()
    finally: tk.Tk.mainloop = loop; K.HLASENI, v.web = old; srv.shutdown(); gc.collect()
    [ok(k, x) for k, x in r_.items()]; ok('hlaseni v okne bez chyb', len(r_) == 4 and not errs, (errs[:1], r_))
    v._m['bad'] = 'Error in %s' % os.path.join(os.path.expanduser('~'), 'tajne'); a, b = v.report('chyba', 'Nejde to\nvůbec', True); ok('hlaseni ma verzi', v.VERSION in b and a.startswith('[chyba] Nejde to')); ok('hlaseni neobsahuje domovskou slozku', os.path.expanduser('~') not in b, b[:300]); ok('bez udaju jen text', v.report('napad', 'Text', False)[1].strip() == 'Text')
if __name__ == '__main__':
    only = sys.argv[1:]
    for f in (texty, planovani, hlasy, nastaveni, uceni, stahovani, verze, aktualizace, hlaseni, znacky, zvetseni, obliceje, slovnik, amd, preklad, barva, nacrt, smycka, obrazek, noc_popisy, prechod, spojit, doplnky, pamet, dohled, doucovani, kontrola, upravy, textem, jen_obrazek, postavy, poradna, klavesnice, okno):
        if not only or f.__name__ in only: group(f)
    print('\nHOTOVO: %d v poradku, %d chyb' % (good, bad)); v.halt_all(); shutil.rmtree(T, ignore_errors=True); os._exit(bool(bad))
