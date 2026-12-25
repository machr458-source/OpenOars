# A night of trials on a real card, in a folder of its own (nocni), so the installed program stays as it is. Makes videos of different kinds, changes some by text, behaves as a smaller card, then learns until the morning.
# The installed program always goes first: while it has work, the trial waits and gives it the card. Writes nocni/hotovo/nocni_zkouska.txt.
import os, sys, time, json, socket, subprocess, traceback
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'engine')); import vlastni as v
MAIN = os.environ.get('OO_HLAVNI') or os.path.dirname(ROOT); QUIET = float(os.environ.get('OO_KLID', 300)); END = os.environ.get('OO_KONEC', '07:30')
VIDEOS = [('zaklad', 'Červený traktor jede po poli a v dálce stojí kostel.', {}), ('roleta', 'Moderní bílý dům s pergolou, screenová roleta pomalu sjíždí dolů.', {}), ('pohyb', 'Liška běží zasněženým lesem.', {}), ('lod', 'Dřevěná plachetnice pluje po rozbouřeném moři kolem majáku.', {}),
          ('hodne-veci', 'Na dřevěném stole stojí modrá váza, vedle leží otevřená kniha a za oknem prší.', {}), ('plynule', 'Bílá labuť plave po klidném jezeře, za ní jsou hory.', dict(fluent=True)), ('oblicej', 'Starý rybář sedí na molu a dívá se na moře.', {}), ('dve-sceny', 'Horkovzdušný balón stoupá nad loukou.\n\nBalón letí nad řekou a mostem.', {})]
CHANGES = [('zaklad', 'přidej mraky na oblohu'), ('roleta', 'přidej strom'), ('zaklad', 'změň pole na sníh'), ('lod', 'odstraň maják')]
OUT = os.path.join(v.OUT, 'nocni_zkouska.txt'); T0 = time.time(); mine = [False]
def say(*a):
    s = time.strftime('%H:%M:%S  ') + ' '.join(str(x) for x in a); print(s, flush=True); open(OUT, 'a', encoding='utf-8').write(s + '\n')
def tell(x, last=['']):
    if x.split(' %')[0][:12] != last[0]: last[0] = x.split(' %')[0][:12]; print('   ', x.split('\n')[0][:90], flush=True)
def up():                                                                          # the background process of the installed program
    try: socket.create_connection(('127.0.0.1', 47831), .5).close(); return True
    except OSError: return False
def busy():
    try: return any(x.endswith(('.zip', '.tmp')) for x in os.listdir(os.path.join(MAIN, 'ulohy')))
    except OSError: return False
def give():                                                                        # the card goes back to the installed program
    if mine[0]:
        v.halt_all(); mine[0] = False; e = {k: x for k, x in os.environ.items() if k not in ('OO_MODELS', 'OO_KARTA', 'HF_HOME')}; nt = os.name == 'nt'
        if not up(): f = open(os.path.join(MAIN, 'engine', 'pozadi.txt'), 'a'); subprocess.Popen([v.PY, os.path.join(MAIN, 'engine', 'worker.py'), '--hlidac'], cwd=MAIN, env=e, stdin=subprocess.DEVNULL, stdout=f, stderr=f, **(dict(creationflags=0x08000000 | 0x200) if nt else dict(start_new_session=True)))
def take():                                                                        # waits until the installed program has had no work for some minutes, then puts its idle background process to sleep
    if mine[0] and not busy(): return
    give(); t = time.time(); told = False
    while time.time() - t < QUIET:
        if busy():
            t = time.time()
            if not told: say('Cekam, karta pocita jinou praci'); told = True
        time.sleep(2)
    if up():
        try: c = socket.create_connection(('127.0.0.1', 47831), 1); c.sendall(b'STOP'); c.close()
        except OSError: pass
        for _ in range(60):
            if not up(): break
            time.sleep(.5)
    mine[0] = True; say('Karta je volna, pokracuji')
def wait(names, minutes):                                                          # -> {name: 'ok' or the error}
    t = time.time(); o = {}
    while len(o) < len(names) and time.time() - t < minutes * 60:
        if busy(): a = time.time(); take(); t += time.time() - a
        if not v.alive() and not v.starting(): v.start()
        for n in names:
            p = os.path.join(v.OUT, n + '.mp4')
            if n not in o and os.path.exists(p): o[n] = 'ok'
            if n not in o and os.path.exists(p + '.chyba'): o[n] = open(p + '.chyba', encoding='utf-8').read().strip().split('\n')[-1][:300]
        time.sleep(3)
    return {**{n: 'nestihlo se' for n in names}, **o}
def lines():
    try: return open(os.path.join(v.OUT, 'stav.txt'), encoding='utf-8').read().split('\n')[:-1]
    except OSError: return []
def log(before):                                                                   # the interesting lines of the background process
    L = lines(); L = L[len(before):] if L[:1] == before[:1] else L
    for x in L:
        if any(k in x for k in ('kontrola', 'skica', 'pohyb', 'nevejde', 'po castech', 'CHYBA', 'HOTOVO', 'obliceje', 'zmena', 'meni se', 'Karta', 'Nacitam', 'model', 'spicka', 'uceni')): say('     ', x)
def one(k, text, kw, C, minutes=90):
    t = time.time(); a = lines(); q = v.advice(C)[1]
    try:
        take(); f = v.make([dict(text=x, img=None, end=None, sec=None, join=True) for x in text.split('\n\n')], '', 1, False, tell, quality=q, faces=not v.weak(C), sketches=1 if v.weak(C) else 2, **kw)[1]; n = f[0][:-4]; v.names(**{n: 'Noční zkouška: ' + k}); r = wait([n], minutes)[n]; i = v.source(n) or {}
        say('VIDEO', k, '|', r, '|', round((time.time() - t) / 60, 1), 'min |', q, '| chybi:', i.get('chybi') or 'nic', '|', n); log(a); return n if r == 'ok' else None
    except Exception as x: say('VIDEO', k, '| CHYBA', repr(x)[:300]); print(traceback.format_exc())
def change(k, n, what):
    t = time.time(); a = lines()
    if not n: return say('ZMENA', what, '| preskoceno, video', k, 'neni')
    try:
        take(); O = v.opened(os.path.join(v.OUT, n + '.mp4')); z = v.place(O, what, tell); N = v.repair(O, (0, 0, 1, 1), 0, min(O['sec'], 20), 0, what, 'zmenit', False, 1, tell, z); r = wait(N, 60)[N[0]]
        say('ZMENA', what, '|', r, '|', round((time.time() - t) / 60, 1), 'min |', N[0]); log(a)
    except Exception as x: say('ZMENA', what, '| CHYBA', repr(x)[:300])
def teach():                                                                       # vyvoj/uceni/rozhodci.py; it keeps its progress, so the installed program can take the card at any time
    log_ = os.path.join(v.OUT, 'uceni_rozhodci.txt'); env = dict(os.environ, PYTHONUTF8='1', PYTHONUNBUFFERED='1'); bad = 0
    while bad < 3:
        take(); v.halt_all(); say('Ucim podle kontroly'); f = open(log_, 'a', encoding='utf-8'); k = subprocess.Popen([v.PY, os.path.join(ROOT, 'vyvoj', 'uceni', 'rozhodci.py')], env=env, stdout=f, stderr=f, stdin=subprocess.DEVNULL)
        try:
            while k.poll() is None and not busy(): time.sleep(2)
            if k.poll() == 0: L = [x for x in open(log_, encoding='utf-8').read().split('\n') if any(w in x for w in ('Vybrano', 'VYSLEDEK', 'PROSEL', 'krok', 'Zavri', 'malo'))]; [say('     ', x) for x in L[:1] + L[-5:]]; return
            if k.poll() is not None: bad += 1; say('Uceni skoncilo chybou', k.returncode, open(log_, encoding='utf-8').read().strip().split('\n')[-1][:200]); time.sleep(20)
        finally: k.poll() is None and (k.kill(), k.wait())
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # no sleep
    if '--fronta' in sys.argv:                                                     # only what waits in nocni/ulohy
        say('Fronta'); take(); v.start()
        while any(x.endswith('.zip') for x in os.listdir(v.IN)):
            if busy(): take()
            if not v.alive() and not v.starting(): v.start()
            time.sleep(3)
        if os.path.exists(os.path.join(ROOT, 'vyvoj', 'uceni', 'rozhodci.py')): teach(); take()
        return say('Fronta hotova')
    C = v.card(); open(OUT, 'w').close(); say('OpenOars', v.VERSION, 'zkusebni | karta', C, '| model', v.size_of(C)); v.fetch_models(v.needed(C) + v.EYES, tell, {}); done = {}
    for k, text, kw in VIDEOS: done[k] = one(k, text, kw, C)
    for k, what in CHANGES: change(k, done.get(k), what)
    if C and C[1] > 9:                                                             # the same card pretends to have only 8 GB, the big model then works piece by piece
        try: v.halt_all(); os.environ['OO_KARTA'] = '8.6'; v.setting(velky=True); c = v.card(); say('Zkousim 8GB kartu:', c, v.size_of(c)); one('jako-8GB-karta', VIDEOS[0][1], {}, c, 120)
        finally: v.halt_all(); os.environ.pop('OO_KARTA', None); v.setting(velky=None)
    say('Videa hotova za', round((time.time() - T0) / 60), 'min')
    h, m = map(int, END.split(':')); left = (h * 60 + m - time.localtime().tm_hour * 60 - time.localtime().tm_min) % 1440 * 60
    if C and left < 12 * 3600:                                                     # the rest of the night: night learning
        take(); v.night_ready(C, tell, {}); v.setting(noc=True); a = lines(); say('Nocni uceni do', END); wait(['nic'], left / 60); v.setting(noc=False); log(a)
        try: s = json.load(open(os.path.join(ROOT, 'engine', 'noc.json'), encoding='utf-8')); say('UCENI', json.dumps(s)[:1500])
        except (OSError, ValueError) as x: say('UCENI bez vysledku', repr(x)[:100])
    say('KONEC, celkem', round((time.time() - T0) / 60), 'min')
if __name__ == '__main__':
    try: main()
    except BaseException as x: say('SPADLO', repr(x)[:300]); raise
    finally: give()
