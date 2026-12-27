# The final test on a real card, all through the program itself: small AI -> sketch -> check -> another description -> diary, round after round; but first ten videos with different settings, speech, music and sounds.
#   python naostro.py [rounds, 4] [--jen-videa]        results in vysledek.txt, pictures and videos in hotovo; can be stopped at any time, next time it continues
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path.insert(0, ENG)
import vlastni as v; from zvuk import denik, mala
F = lambda n: os.path.join(HERE, n); ROUNDS = int(sys.argv[1]) if sys.argv[1:] and sys.argv[1].isdigit() else 4
WISH = ['Červená sekačka na trávu.', 'Kohout.', 'Pila na dřevěném stole.', 'Kosatka v moři.', 'Staré rádio.', 'Brouk na listu.', 'Frézka v dílně.', 'Liška v lese.', 'Modrý traktor na poli.', 'Lední medvěd na ledu.', 'Lokomotiva v horách.', 'Kuchyňské váhy.']   # the first seven were (almost) never drawn in the night test
N_ = dict(img=None, end=None, sec=None, join=False, volby={}); S_ = lambda t, **k: dict(N_, text=t, **k); G = 'udělej z těch fotek video'
FILMS = [('01_liska', [S_('Udělej video s liškou')], {}),                                                     # 1-5 and 7 are the exact words of the author, mistakes too; pictures (*.png) lie next to this file and are not a part of the project
    ('02_gameboy', [S_(G, img='gameboy_1.png'), S_(G, img='gameboy_2.png'), S_(G, img='gameboy_3.png')], {}),
    ('03_otaci_se', [S_('At se to otáčí', img='stul.png')], dict(tall=True)),
    ('04_frezka', [S_('Udělej video jak frézka obrábí kus železa')], {}),
    ('05_bagr_na_dne', [S_('Bagr jak bagruje na dne more')], {}),
    ('06_kote', [S_('Šedé kotě vylézá z papírové krabice a rozhlíží se.')], dict(quality='Full HD (1920 × 1080, zvětšené)')),
    ('07_vesnice_v_noci', [S_('udělej noční scénu pohled na vesnici shora kde kamera krouží nad vesnici')], dict(fluent=True)),
    ('08_chalupa_rozhovor', [S_('Malá dřevěná chalupa stojí na zasněžené louce, z komína stoupá kouř.', sec=8)], dict(speech='Babička: Pojďte jíst!\nDěda: Už běžím, co je dobrého?', sounds='moss', tune=True)),
    ('09_hrad_vypravec', [S_('Starý hrad stojí na skále nad řekou.', sec=8, volby=dict(den='Ráno', pocasi='Mlha', kamera='Přibližuje se'))], dict(speech='Za sedmero horami stál starý hrad. A v tom hradu nikdo nebydlel.', voice='Vypravěč', tune=True, style='klidná harfa a flétna', look='film')),
    ('10_z_obrazku', [S_('Modrý traktor stojí na poli.')], dict(photo=True)),
    ('11_vesnice_v_noci_znovu', [S_('udělej noční scénu pohled na vesnici shora kde kamera krouží nad vesnici')], dict(fluent=True)),   # the same words again after the repairs of 27 December: night, sea floor, the small AI
    ('12_bagr_na_dne_znovu', [S_('Bagr jak bagruje na dne more')], {}), ('13_liska_znovu', [S_('Udělej video s liškou')], {}),
    ('14_chalupa_ruchy_znovu', [S_('Malá dřevěná chalupa stojí na zasněžené louce, z komína stoupá kouř.', sec=8)], dict(speech='Babička: Pojďte jíst!\nDěda: Už běžím, co je dobrého?', sounds='moss', tune=True)),
    ('15_frezka_znovu', [S_('Udělej video jak frézka obrábí kus železa')], {}), ('16_otaci_se_zblizka', [S_('At se to otáčí', img='stul_blizko.png')], dict(tall=True, fluent=True)),
    ('17_prechod', [S_('udelat prechod, ze to odejde z toho studia treba do leva dmerma a dostane se to do toho atelieru.', sec=5)], {}), ('18_otaci_se_novy_popis', [S_('At se to otáčí', img='stul.png')], dict(tall=True))]   # 17: the author's words only, without his photos (there are people on them). 16: the middle of the turning part lost its shape: closer photo, 24 pictures a second
                                    # first a picture, then the button "animate"
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(F('vysledek.txt'), 'a', encoding='utf-8').write(s + '\n')
def state(): return json.load(open(F('stav.json'), encoding='utf-8')) if os.path.exists(F('stav.json')) else {}
def put(k, x): d = state(); d[k] = x; json.dump(d, open(F('stav.json.x'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(F('stav.json.x'), F('stav.json'))
def run(Z, **k):                                                                  # one job like from the window -> (file, minutes, trouble)
    t = time.time(); last = ['']; Z = [dict(x, img=x['img'] and (x['img'] if os.path.isabs(x['img']) else F(x['img']))) for x in Z]
    def tell(x):
        if x != last[0] and '%' not in x: last[0] = x; print('   ', x, flush=True)
    try: _, fs = v.make(Z, '', 1, k.pop('tall', False), tell, watch=True, ai=True, written=k.pop('written', {}), **k)
    except v.No as x: return '', 0, 'program odmitl: ' + str(x)
    p = os.path.join(v.OUT, fs[0]); v.start(); quiet = 0
    while not os.path.exists(p) and not os.path.exists(p + '.chyba'):
        time.sleep(2); quiet = 0 if v.starting() or v.alive() else quiet + 1
        if quiet > 15: return p, 0, 'vypocet spadl: ' + open(os.path.join(ENG, 'pozadi.txt'), encoding='utf-8', errors='replace').read()[-400:]
    return p, (time.time() - t) / 60, '' if os.path.exists(p) else open(p + '.chyba', encoding='utf-8').read()[-400:]
def loop():
    v.fetch_models(v.needed(v.card()) + v.EYES + [(mala.REPO, mala.FILES)], lambda x: print('   ', x, flush=True), {}); say('Smycka: %d zadani, %d kol' % (len(WISH), ROUNDS)); W = {}
    for n in range(ROUNDS):
        for i, w in enumerate(WISH):
            k = '%d_%d' % (n + 1, i)
            if k in state(): continue
            a = len(denik.read()); p, m, bad = run([S_(w, sec=5)], photo=True, quality='Střední (1088 × 640)', written=W); D = denik.read()[a:]; r = D[-1] if D else {}; T_ = r.get('pokusy') or []
            put(k, dict(zadani=w, soubor=os.path.basename(p), veci=r.get('veci'), poprve=bool(T_) and not T_[0][1], nakonec=any(not x[1] for x in T_), pokusu=len(T_), cesty=r.get('cesty'), minut=round(m, 1), chyba=bad)); say('kolo', n + 1, w, '|', ' -> '.join('%s %s' % (c or 'popis', 'chybi ' + ', '.join(x[1]) if x[1] else 'v poradku') for c, x in zip(r.get('cesty') or [''] * 9, T_)) or 'bez kontroly', '| %.1f min' % m, bad[-200:])
        S = [x for q, x in state().items() if q.startswith('%d_' % (n + 1))]; say('KOLO %d: hned na prvni pokus %d z %d, nakonec %d z %d, pokusu prumerne %.1f, %.1f min na obrazek' % (n + 1, sum(x['poprve'] for x in S), len(S), sum(x['nakonec'] for x in S), len(S), sum(x['pokusu'] for x in S) / len(S), sum(x['minut'] for x in S) / len(S)))
def films():                                                                       # ten videos with different settings; for the sound: is every track there and how loud is it
    import numpy as np, subprocess, imageio_ffmpeg
    def level(f): x = np.frombuffer(subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); return [round(len(x) / 16000, 1), round(20 * float(np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1)] if len(x) else [0, -180]
    v.fetch_models(v.needed(v.card(), True, True) + v.EYES + [(mala.REPO, mala.FILES)], lambda x: print('   ', x, flush=True), {})
    for name, Z, k in FILMS:
        if name in state(): continue
        a = len(denik.read()); W = {}; p, m, bad = run(Z, written=W, **k)
        if k.get('photo') and not bad: v.names(**{os.path.basename(p)[:-4]: name + ' (obrázek)'}); say('OBRAZEK', name, '| %.1f min |' % m, os.path.basename(p)[:-4] + '.png'); p, m2, bad = run([S_('Traktor pomalu jede po poli, kola se otáčejí.', img=p[:-4] + '.png', sec=5)]); m += m2
        o = dict(soubor=os.path.basename(p), minut=round(m, 1), chyba=bad, scena=W, naroky=[dict(veci=r['veci'], cesty=r.get('cesty'), pokusy=r['pokusy']) for r in denik.read()[a:]])
        if not bad: d = os.path.join(v.SRC, os.path.basename(p)[:-4]); o['stopy'] = {f[:-5]: level(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith('.flac')}; o['delka'] = v.probe(p)[0]; v.names(**{os.path.basename(p)[:-4]: name})
        put(name, o); say('VIDEO', name, '| %.1f min |' % m, o['soubor'], '| zvuk [s, dB]:', o.get('stopy') or 'zadny', '|', ' ; '.join(' -> '.join('%s %s' % (c or 'popis', 'chybi ' + ', '.join(q[1]) if q[1] else 'v poradku') for c, q in zip(r['cesty'] or [''] * 9, r['pokusy'])) for r in o['naroky']), bad[-300:])
VOICES = [('babicka', 'an elderly woman with a warm kind voice', 'Pojďte jíst, děti! Oběd už je na stole a polévka stydne.'), ('deda', 'an old man with a deep friendly voice', 'Už běžím! A co je dneska dobrého?'),
    ('vypravec', 'a calm male storyteller with a low voice', 'Za sedmero horami stál starý hrad. A v tom hradu už sto let nikdo nebydlel.'), ('mlada_zena', 'a young woman with a clear lively voice', 'Dobrý den! Dnes vám ukážu, jak se na frézce obrábí kus železa.')]
def voices():                                                                      # can the music model, which is already here, speak Czech with invented voices? only to listen, hotovo/hlasy
    import subprocess; d = os.path.join(v.OUT, 'hlasy'); os.makedirs(d, exist_ok=True); v.halt_all()
    for name, who, text in VOICES:
        f = os.path.join(d, name + '.wav')
        if os.path.exists(f): continue
        r = subprocess.run([sys.executable, os.path.join(ENG, 'zvuk', 'hudba.py'), f, '10', '7', 'spoken word, audiobook recording, ' + who + ' speaks Czech naturally and slowly, dry close microphone, no music, no singing, no instruments', '[Spoken Word]\n' + text], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        say('HLAS', name, 'hotovo' if os.path.exists(f) else 'nejde: ' + r.stdout.decode('utf-8', 'replace')[-300:])
if __name__ == '__main__':
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try: voices(); films(); '--jen-videa' in sys.argv or loop(); say('HOTOVO')
    except BaseException as x: import traceback; say('CHYBA', repr(x)[:300], traceback.format_exc()[-700:]); raise
    finally: v.halt_all()
