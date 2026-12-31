# Which of two attempts was better, in a small database (SQLite) in this computer. No descriptions of videos, pictures or names of people are kept here.
import os, json, time, sqlite3, contextlib; from zvuk import denik, noc
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'poznatky.db')
@contextlib.contextmanager
def db():
    c = sqlite3.connect(FILE, timeout=10)
    try:
        c.execute('CREATE TABLE IF NOT EXISTS volby(id INTEGER PRIMARY KEY, model TEXT, cislo INTEGER, vyhral INTEGER, kdy TEXT, poslano INTEGER DEFAULT 0, UNIQUE(model, cislo))'); c.execute('CREATE TABLE IF NOT EXISTS odeslano(co TEXT PRIMARY KEY, stav TEXT)'); yield c; c.commit()
    finally: c.close()
def vote(model, seed, won):                                                        # won = +1 or -1, the direction of the better attempt
    with db() as c: c.execute('INSERT OR REPLACE INTO volby(model, cislo, vyhral, kdy) VALUES(?,?,?,?)', (model, int(seed), 1 if won > 0 else -1, time.strftime('%Y-%m-%d')))
def voted(model, seed):
    with db() as c: r = c.execute('SELECT vyhral FROM volby WHERE model=? AND cislo=?', (model, int(seed))).fetchone(); return r and r[0]
SCHRANKA = ''                                                                      # address of the mailbox (vyvoj/schranka); empty = nothing is sent by itself and the window does not offer it
HLASENI = 'https://openoars.machr458.workers.dev/'                                                                       # address of the same mailbox for reports of errors; empty = the button opens GitHub in the browser instead
def tell(title, text):                                                             # sends one report that the user has seen and confirmed -> did it arrive?
    import urllib.request
    if not HLASENI: return False
    try: urllib.request.urlopen(urllib.request.Request(HLASENI, json.dumps(dict(hlaseni=dict(nadpis=title[:120], text=text[:6000]))).encode(), {'User-Agent': 'openoars', 'Content-Type': 'application/json'}), timeout=20).close(); return True
    except OSError as x: print('hlaseni', repr(x)[:120]); return False
def test(m):                                                                       # finished common test as text: its number, model, random number of the computer, marks of pictures; '' = not finished
    t = noc.state(m).get('test') or {}; return json.dumps([t['kolo'], m, t['cislo'], t['v']]) if len(t.get('v') or '') >= 2 * noc.TEAM * noc.STEPS else ''
def post():                                                                        # sends finished common tests to the mailbox, only when the user has switched it on; -> how many
    import urllib.request; n = 0
    for m in ('13b', '2b'):
        k = test(m)
        with db() as c: old = c.execute('SELECT stav FROM odeslano WHERE co=?', ('test ' + m,)).fetchone()
        if not SCHRANKA or not k or old and old[0] == k: continue
        try: urllib.request.urlopen(urllib.request.Request(SCHRANKA, ('{"test": %s}' % k).encode(), {'User-Agent': 'openoars', 'Content-Type': 'application/json'}), timeout=20).close()
        except OSError as x: print('schranka', repr(x)[:120]); continue            # no internet or the mailbox is full, next time
        with db() as c: c.execute('INSERT OR REPLACE INTO odeslano VALUES(?,?)', ('test ' + m, k))
        n += 1
    return n
def more():                                                                        # -> [(what, state, line)] besides the choices: a setting found by night learning that passed its exams, and things missing in finished videos
    from zvuk.slovnik import load, COL; from zvuk.opravy import library; import re; mine = {f for f, *_ in load()}; B = library(); known = lambda x: (lambda w: w in mine or w in B or w[:-1] in mine)(re.sub(r'^(?:%s)\s+' % COL, '', x))
    with db() as c: S = dict(c.execute('SELECT co, stav FROM odeslano'))
    o = []
    for m in ('13b', '2b'):
        z = noc.used(m); k = json.dumps([m, noc.state(m)['zisk'], [round(x, 4) for x in z]])
        if any(z) and S.get('noc ' + m) != k: o.append(('noc ' + m, k, '{"noc": %s}' % k))
        k = test(m)
        if k and S.get('test ' + m) != k: o.append(('test ' + m, k, '{"test": %s}' % k))
    H = [x for x in denik.hard(most=40, after=S.get('denik', '')) if known(x[0])][:10]   # only names that stand in our dictionary or library: whatever else was in a description may be a name of a person
    if H: o.append(('denik', max(r['t'] for r in denik.read()), json.dumps(dict(chybi=H))))
    return o
def parcel():                                                                      # -> exactly the text that leaves the computer, '' = nothing new
    with db() as c: L = [json.dumps(dict(volba=list(x))) for x in c.execute('SELECT model, cislo, vyhral FROM volby WHERE poslano=0 ORDER BY id LIMIT 60')]
    return '\n'.join(L + [x for _, _, x in more()])
def sent():
    M = more()
    with db() as c:
        c.execute('UPDATE volby SET poslano=1 WHERE id IN (SELECT id FROM volby WHERE poslano=0 ORDER BY id LIMIT 60)'); c.executemany('INSERT OR REPLACE INTO odeslano VALUES(?,?)', [x[:2] for x in M])
def count():
    with db() as c: return [c.execute('SELECT COUNT(*) FROM volby' + w).fetchone()[0] for w in ('', ' WHERE poslano=0')]
